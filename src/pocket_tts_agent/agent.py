from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union

import numpy as np

VoicePrompt = Union[str, Path]


def _write_wav(path: Union[str, Path], sample_rate: int, audio: np.ndarray) -> None:
    from scipy.io import wavfile as _wavfile

    _wavfile.write(str(path), sample_rate, audio)


@dataclass
class _VoiceCache:
    voice: VoicePrompt
    state: object


class TTSAgent:
    """Thin wrapper that caches model and voice state for repeated synthesis."""

    def __init__(self, voice: VoicePrompt = "alba", model: Optional[object] = None) -> None:
        if model is None:
            from pocket_tts import TTSModel

            try:
                model = TTSModel.load_model()
            except AttributeError:
                
                model = TTSModel()
        self._model = model
        self._voice_cache: Optional[_VoiceCache] = None
        self.set_voice(voice)

    @property
    def sample_rate(self) -> int:
        return int(self._model.sample_rate)

    @property
    def voice(self) -> VoicePrompt:
        """Return the currently configured voice prompt."""
        if not self._voice_cache:
            raise RuntimeError("Voice state is not initialized")
        return self._voice_cache.voice

    def set_voice(self, voice: VoicePrompt) -> None:
        """Load and cache the voice state for future calls."""
        voice_str = str(voice)
        if Path(voice_str).exists():
            conditioning = Path(voice_str)
        else:
            conditioning = voice_str

        state = self._model.get_state_for_audio_prompt(conditioning)
        self._voice_cache = _VoiceCache(voice=voice, state=state)

    def synthesize(self, text: str) -> np.ndarray:
        """Generate audio for the provided text using the cached voice."""
        if not self._voice_cache:
            raise RuntimeError("Voice state is not initialized")
        audio = self._model.generate_audio(self._voice_cache.state, text)
        if isinstance(audio, np.ndarray):
            return audio
        return audio.numpy()

    def write_wav(self, path: Union[str, Path], text: str) -> Path:
        """Generate audio and write it to a WAV file."""
        audio = self.synthesize(text)
        _write_wav(path, self.sample_rate, audio)
        return Path(path)
