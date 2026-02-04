from __future__ import annotations

from pathlib import Path
import shutil
import subprocess

import torch
from pydub import AudioSegment

from pocket_tts_agent.agent import TTSAgent


TEXT = (
    "The twentieth century is also usually credited with having given birth to ecology. "
    "It is true that the importance of the study of the environment had never before been "
    "appreciated quite so keenly as since the 1960s, but ecological thought goes back to "
    "the ancients (Glacken, 1970). It is prominent in the writings of Buffon and Linnaeus, "
    "and played an important role in the travelogues of the great explorers of the eighteenth "
    "and nineteenth centuries (the Forsters and Humboldt, for example). For these travelers "
    "the ultimate goal was no longer collecting and describing species but understanding the "
    "interaction of organisms and their environment. Alexander von Humboldt became the father "
    "of ecological plant geography, but his interests later turned almost entirely to geophysics. "
    "Many of Darwin's discussions and considerations would be quite appropriate for a textbook "
    "of ecology. The term \"ecology\" was proposed in 1866 by Haeckel as the science dealing with "
    "\"the household of nature.\" Semper (1880) provided a first general text on the subject. "
    "In the ensuing years, there was little contact among various groups that studied \"the "
    "conditions of life\" or \"associations\" of various kinds of organisms. Möbius (1877) "
    "published his classical study of an oysterbank, Hensen and others concentrated on marine "
    "ecology, Warming on plant ecology, and still others founded limnology, the science (mostly "
    "ecological) of freshwaters."
)


def _convert_mp3_to_wav(mp3_path: Path, wav_path: Path) -> Path:
    try:

        audio = AudioSegment.from_file(mp3_path)
        audio = audio.set_channels(1).set_frame_rate(24000)
        audio.export(wav_path, format="wav")
        return wav_path
    except ModuleNotFoundError:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError(
                "MP3 input requires either pydub or ffmpeg. "
                "Install pydub with `pip install pydub` or install ffmpeg."
            ) from None
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(mp3_path),
                "-ac",
                "1",
                "-ar",
                "24000",
                str(wav_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return wav_path


def _ensure_wav(sample_path: Path, output_dir: Path) -> Path:
    if sample_path.suffix.lower() == ".wav":
        return sample_path
    wav_path = output_dir / f"{sample_path.stem}_prompt.wav"
    return _convert_mp3_to_wav(sample_path, wav_path)


def main() -> None:
    sample_paths = [Path("data/Emma.mp3")]
    for sample_path in sample_paths:
        if not sample_path.exists():
            raise FileNotFoundError(f"Missing voice sample: {sample_path}")

        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)
        prompt_path = _ensure_wav(sample_path, output_dir)

        # Use the sample as a voice prompt (voice cloning).
        agent = TTSAgent(voice=prompt_path)
        voice_state = agent._voice_cache.state
        '''output_path = output_dir / (str(sample_path).split("/")[-1].split(".")[0] + ".wav")
        agent.write_wav(output_path, TEXT)
        print(f"Wrote {output_path}")'''
        torch.save(voice_state, (str(sample_path).split("/")[-1].split(".")[0] + ".pt"))
        print(f"Saved voice state to {str(sample_path).split("/")[-1].split(".")[0] + ".pt"}")


if __name__ == "__main__":
    main()
