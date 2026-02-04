from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

from pocket_tts_agent.agent import TTSAgent

DEFAULT_PDF_PATH = Path("data/Mayr_Reading.pdf")
DEFAULT_PAGE_RANGE = "99-100"


def _default_voice_state_path() -> Path:
    for candidate in (Path("Emma.PT"), Path("Emma.pt")):
        if candidate.exists():
            return candidate
    raise FileNotFoundError("Missing default voice state. Expected Emma.PT or Emma.pt.")


def _load_voice_state(state_path: Path) -> object:
    import torch

    try:
        return torch.load(state_path, map_location="cpu", weights_only=False)
    except TypeError:
        return torch.load(state_path, map_location="cpu")


def _parse_page_range(page_range: str) -> tuple[int, int]:
    match = re.fullmatch(r"\s*(\d+)\s*[-:]\s*(\d+)\s*", page_range)
    if not match:
        raise ValueError(f"Invalid page range: {page_range}. Use START-END, e.g. 99-100.")
    start_page = int(match.group(1))
    end_page = int(match.group(2))
    if start_page < 1 or end_page < start_page:
        raise ValueError(f"Invalid page range: {page_range}.")
    return start_page, end_page


def _looks_like_page_marker(line: str) -> bool:
    normalized = line.strip().lower()
    if not normalized:
        return False
    return bool(
        re.fullmatch(r"(page\s*)?\d+", normalized)
        or re.fullmatch(r"\d+\s*(/|of)\s*\d+", normalized)
    )


def _strip_headers_and_footers(page_lines: list[list[str]]) -> list[list[str]]:
    top_lines = [lines[0] for lines in page_lines if lines]
    bottom_lines = [lines[-1] for lines in page_lines if lines]
    repeated_top = {line for line, count in Counter(top_lines).items() if count > 1}
    repeated_bottom = {line for line, count in Counter(bottom_lines).items() if count > 1}

    cleaned: list[list[str]] = []
    for lines in page_lines:
        lines = list(lines)
        while lines and (lines[0] in repeated_top or _looks_like_page_marker(lines[0])):
            lines.pop(0)
        while lines and (lines[-1] in repeated_bottom or _looks_like_page_marker(lines[-1])):
            lines.pop()
        cleaned.append(lines)
    return cleaned


def _extract_pdf_text(pdf_path: Path, start_page: int, end_page: int) -> str:
    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    if end_page > total_pages:
        raise ValueError(
            f"Page range {start_page}-{end_page} exceeds PDF page count ({total_pages})."
        )

    page_lines: list[list[str]] = []
    for page_number in range(start_page, end_page + 1):
        raw_text = reader.pages[page_number - 1].extract_text() or ""
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        page_lines.append(lines)

    cleaned_pages = _strip_headers_and_footers(page_lines)
    text_chunks = [" ".join(lines) for lines in cleaned_pages if lines]
    text = "\n\n".join(text_chunks).strip()
    if not text:
        raise ValueError("No extractable body text found in the selected page range.")
    return text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract body text from a PDF page range and synthesize speech."
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        default=DEFAULT_PDF_PATH,
        help="Path to input PDF. Defaults to data/Mayr_Reading.pdf.",
    )
    parser.add_argument(
        "--pages",
        default=DEFAULT_PAGE_RANGE,
        help="1-based page range in START-END format. Defaults to 99-100.",
    )
    parser.add_argument(
        "--voice-state",
        type=Path,
        default=None,
        help="Path to .pt/.PT voice state. Defaults to Emma.PT (or Emma.pt).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output WAV path. Defaults to output/<pdf_name>_p<start>-<end>.wav.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    pdf_path = args.pdf
    if not pdf_path.exists():
        raise FileNotFoundError(f"Missing PDF: {pdf_path}")

    start_page, end_page = _parse_page_range(args.pages)
    output_path = args.output or Path("output") / f"{pdf_path.stem}_p{start_page}-{end_page}.wav"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    text = _extract_pdf_text(pdf_path, start_page, end_page)
    state_path = args.voice_state or _default_voice_state_path()
    if not state_path.exists():
        raise FileNotFoundError(f"Missing voice state: {state_path}")

    voice_state = _load_voice_state(state_path)

    agent = TTSAgent(voice="alba")
    if agent._voice_cache is None:
        raise RuntimeError("Voice cache was not initialized.")
    agent._voice_cache.voice = str(state_path)
    agent._voice_cache.state = voice_state

    agent.write_wav(output_path, text)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
