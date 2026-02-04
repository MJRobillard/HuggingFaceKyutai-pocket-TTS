from __future__ import annotations

import argparse

from .comparison import compare_engines


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare Pocket TTS vs Azure TTS.")
    parser.add_argument("text", help="Text to synthesize")
    parser.add_argument("--output-dir", default="output", help="Directory to write WAV files")
    parser.add_argument("--emotion", default=None, help="Azure speaking style (e.g., neutral, cheerful)")
    parser.add_argument("--pocket-voice", default=None, help="Pocket TTS voice (default: alba)")
    parser.add_argument("--azure-voice", default=None, help="Azure voice (default: en-US-AriaNeural)")
    args = parser.parse_args()

    try:
        compare_engines(
            args.text,
            output_dir=args.output_dir,
            emotion=args.emotion or None,
            pocket_voice=args.pocket_voice or None,
            azure_voice=args.azure_voice or None,
        )
    except ModuleNotFoundError as exc:
        if exc.name == "pocket_tts":
            print("Missing dependency: pocket_tts")
            print("Install it in this environment with:")
            print("  pip install pocket-tts scipy numpy")
            return 2
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
