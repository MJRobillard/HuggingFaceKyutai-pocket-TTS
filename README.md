# pocket-tts-agent

Small Python wrapper around `pocket-tts` with cached model/voice state, plus CI-friendly scripts for audio generation.

## Features

- `TTSAgent` wrapper that caches `TTSModel` and voice state.
- WAV synthesis from built-in voices or cloned voice prompts.
- CI scripts:
  - `examples/ci_tts.py`: synthesize from a saved voice state (`Emma.PT` / `Emma.pt`).
  - `examples/ci_tts_from_pdf.py`: extract text from a PDF page range and synthesize audio.

## Project layout

- `src/pocket_tts_agent/` - library code
- `tests/` - unit tests (fast, no model downloads)
- `examples/` - runnable demo and CI scripts

## Install

```bash
pip install -e .
```

## Quick usage

Basic TTS:

```bash
python examples/basic_tts.py
```

CI voice-state synthesis (defaults to `Emma.PT` and writes `output/Emma.wav`):

```bash
python examples/ci_tts.py
```

PDF-to-audio (defaults to `data/Mayr_Reading.pdf` pages `99-100`):

```bash
python examples/ci_tts_from_pdf.py
```

Custom PDF and page range:

```bash
python examples/ci_tts_from_pdf.py --pdf data/Mayr_Reading.pdf --pages 99-100 --output output/Mayr.wav
```

## Testing

```bash
pytest
```

## Notes

- Built-in voices include: `alba`, `marius`, `javert`, `jean`, `fantine`, `cosette`, `eponine`, `azelma`.
- For voice cloning, pass a short `.wav` prompt to `TTSAgent(voice=...)` or `set_voice(...)`.
