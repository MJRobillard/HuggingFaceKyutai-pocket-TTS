from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union
import azure.cognitiveservices.speech as speechsdk

from .agent import TTSAgent, _write_wav
from dotenv import load_dotenv

load_dotenv()

AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY")
AZURE_REGION = os.getenv("AZURE_REGION")

DEFAULT_POCKET_VOICE = "azelma"
DEFAULT_AZURE_VOICE = "en-US-AriaNeural"
DEFAULT_EMOTION = "neutral"


@dataclass
class ComparisonResult:
    text: str
    emotion: str
    pocket_voice: str
    azure_voice: str
    pocket_audio: Optional[bytes]
    azure_audio: Optional[bytes]
    azure_ssml: str


def build_azure_ssml(text: str, voice: str, emotion: str) -> str:
    # Azure uses mstts:express-as to control speaking style.
    return (
        "<speak version=\"1.0\" "
        "xmlns=\"http://www.w3.org/2001/10/synthesis\" "
        "xmlns:mstts=\"https://www.w3.org/2001/mstts\" "
        "xml:lang=\"en-US\">"
        f"<voice name=\"{voice}\">"
        f"<mstts:express-as style=\"{emotion}\">"
        f"{text}"
        "</mstts:express-as>"
        "</voice>"
        "</speak>"
    )


def _synthesize_azure(ssml: str, key: str, region: str) -> bytes:
    # Lazy import so the package is optional unless Azure is used.

    speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm
    )
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)
    result = synthesizer.speak_ssml_async(ssml).get()
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        return result.audio_data
    if result.reason == speechsdk.ResultReason.Canceled:
        cancellation_details = result.cancellation_details
        message = f"Azure synthesis canceled: {cancellation_details.reason}"
        if cancellation_details.reason == speechsdk.CancellationReason.Error:
            message += f" Error details: {cancellation_details.error_details}"
        raise RuntimeError(message)
    raise RuntimeError(f"Azure synthesis failed: {result.reason}")


def _write_azure_wav(path: Union[str, Path], audio: bytes) -> None:
    Path(path).write_bytes(audio)


def compare_engines(
    text: str,
    emotion: Optional[str] = DEFAULT_EMOTION,
    pocket_voice: Optional[str] = DEFAULT_POCKET_VOICE,
    azure_voice: Optional[str] = DEFAULT_AZURE_VOICE,
    azure_key: Optional[str] = None,
    azure_region: Optional[str] = None,
    pocket_agent: Optional[TTSAgent] = None,
    output_dir: Optional[Union[str, Path]] = None,
) -> ComparisonResult:
    resolved_pocket_voice = pocket_voice or DEFAULT_POCKET_VOICE
    resolved_azure_voice = azure_voice or DEFAULT_AZURE_VOICE
    resolved_emotion = emotion or DEFAULT_EMOTION

    agent = pocket_agent or TTSAgent(voice=resolved_pocket_voice)
    pocket_array = agent.synthesize(text)
    pocket_audio = pocket_array.tobytes()

    key = azure_key or os.getenv("AZURE_SPEECH_KEY")
    region = azure_region or os.getenv("AZURE_REGION")
    ssml = build_azure_ssml(text, resolved_azure_voice, resolved_emotion)

    azure_audio = None
    if key and region:
        azure_audio = _synthesize_azure(ssml, key, region)
    print(f"Output directory: {output_dir}")
    if output_dir is not None:
        out_dir = Path(output_dir).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"Output directory: {out_dir}")
        _write_wav(out_dir / "pocket.wav", agent.sample_rate, pocket_array)
        if azure_audio is not None:
            _write_azure_wav(out_dir / "azure.wav", azure_audio)
            print(f"Azure audio written to {out_dir / 'azure.wav'}")

    return ComparisonResult(
        text=text,
        emotion=resolved_emotion,
        pocket_voice=resolved_pocket_voice,
        azure_voice=resolved_azure_voice,
        pocket_audio=pocket_audio,
        azure_audio=azure_audio,
        azure_ssml=ssml,
    )
