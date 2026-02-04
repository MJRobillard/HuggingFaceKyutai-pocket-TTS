from __future__ import annotations

import os
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk


def build_ssml(text: str, voice: str, emotion: str, intensity: float = 1.0) -> str:
    return (
        "<speak version=\"1.0\" "
        "xmlns=\"http://www.w3.org/2001/10/synthesis\" "
        "xmlns:mstts=\"https://www.w3.org/2001/mstts\" "
        "xml:lang=\"en-US\">"
        f"<voice name=\"{voice}\">"
        f"<mstts:express-as style=\"{emotion}\" styledegree=\"{intensity}\">"
        f"{text}"
        "</mstts:express-as>"
        "</voice>"
        "</speak>"
    )

def synthesize_ssml(ssml: str, key: str, region: str, output_path: Path) -> None:
    speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm
    )
    audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config,
        audio_config=audio_config,
    )
    result = synthesizer.speak_ssml_async(ssml).get()
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        print(f"Wrote {output_path}")
        return
    if result.reason == speechsdk.ResultReason.Canceled:
        cancellation_details = result.cancellation_details
        message = f"Azure synthesis canceled: {cancellation_details.reason}"
        if cancellation_details.reason == speechsdk.CancellationReason.Error:
            message += f" Error details: {cancellation_details.error_details}"
        raise RuntimeError(message)
    raise RuntimeError(f"Azure synthesis failed: {result.reason}")


def soothing_gradual_demo(key: str, region: str) -> None:
    # Calming, feminine voice + gradual emotion intensity showcase
    voice = "en-US-EmmaNeural"
    emotion = "calm"
    intensities = [0.6, 0.9, 1.2, 1.5]
    text = (
        "Breathe in <emphasis level='strong'>slowly</emphasis>. "
        "You are <prosody pitch='+10%'>safe</prosody>, and everything can wait."
    )

    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    for intensity in intensities:
        ssml = build_ssml(text=text, voice=voice, emotion=emotion, intensity=intensity)
        out_path = output_dir / f"azure_{voice}_{emotion}_{intensity:.1f}.wav"
        synthesize_ssml(ssml=ssml, key=key, region=region, output_path=out_path)


