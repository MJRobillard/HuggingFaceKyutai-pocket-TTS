from __future__ import annotations

import argparse
from pathlib import Path

from pocket_tts_agent.agent import TTSAgent

DEFAULT_TEXT = "This is a CI synthesis check using the default Emma voice state."
DEFAULT_OUTPUT = Path("output/Emma_01.wav")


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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate speech from a saved voice state for CI checks."
    )
    parser.add_argument(
        "--voice-state",
        type=Path,
        default=None,
        help="Path to a .pt/.PT voice state file. Defaults to Emma.PT (or Emma.pt).",
    )
    parser.add_argument(
        "--text",
        default=DEFAULT_TEXT,
        help="Text to synthesize.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output WAV file path. Parent directory is created if needed.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    state_path = args.voice_state or _default_voice_state_path()
    if not state_path.exists():
        raise FileNotFoundError(f"Missing voice state: {state_path}")

    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    voice_state = _load_voice_state(state_path)

    # Initialize once, then swap in the precomputed voice state to avoid prompt loading.
    agent = TTSAgent(voice="alba")
    if agent._voice_cache is None:
        raise RuntimeError("Voice cache was not initialized.")
    agent._voice_cache.voice = str(state_path)
    agent._voice_cache.state = voice_state

    agent.write_wav(output_path, args.text)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
