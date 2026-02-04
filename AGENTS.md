# Repository Guidelines

## Project Structure & Module Organization
- `src/pocket_tts_agent/` contains the library wrapper around `pocket_tts`.
- `tests/` holds Pytest tests (fast, no model download).
- `examples/` contains runnable demos such as `examples/basic_tts.py`.

## Build, Test, and Development Commands
- Install dependencies:
- `pip install -e .` — editable install for local development
- `uv add pocket-tts scipy numpy` — add runtime deps if using uv
- Run tests:
- `pytest` — executes the unit tests in `tests/`
- Example run:
- `python examples/basic_tts.py` — generates `output.wav`

## Coding Style & Naming Conventions
- Python-only, PEP 8 with 4-space indentation.
- `snake_case` for files/functions, `PascalCase` for classes (e.g., `TTSAgent`).
- Keep public APIs minimal and documented in docstrings.

## Testing Guidelines
- Framework: Pytest.
- Naming: `tests/test_*.py`.
- Tests should avoid downloading model weights; use stubs or monkeypatching.

## Implementation Notes (Python API)
- `TTSAgent` caches the `TTSModel` instance and voice state to avoid repeated heavy setup.
- Voice cloning uses a ~5s `.wav` path passed to `set_voice` or constructor.
- Built-in voices: `alba`, `marius`, `javert`, `jean`, `fantine`, `cosette`, `eponine`, `azelma`.

## Commit & Pull Request Guidelines
- Commit messages: short, imperative (e.g., `Add voice cloning test`).
- PRs: include a description, test results, and sample output when audio changes.
