from __future__ import annotations

import os
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk

from pocket_tts_agent.agent import TTSAgent, _write_wav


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
    "conditions of life\" or \"associations\" of various kinds of organisms. M\u00f6bius (1877) "
    "published his classical study of an oysterbank, Hensen and others concentrated on marine "
    "ecology, Warming on plant ecology, and still others founded limnology, the science (mostly "
    "ecological) of freshwaters."
)


def build_ssml(text: str, voice: str, emotion: str, intensity: float) -> str:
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


def synthesize_azure_ssml(ssml: str, key: str, region: str, output_path: Path) -> None:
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


def main() -> None:
    key = os.getenv("AZURE_SPEECH_KEY")
    region = os.getenv("AZURE_REGION", "eastus")
    if not key:
        raise RuntimeError("AZURE_SPEECH_KEY is not set")

    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Baseline: Pocket TTS default voice
    pocket_agent = TTSAgent(
        voice="azelma"
    )
    pocket_audio = pocket_agent.synthesize(TEXT)
    _write_wav(output_dir / "pocket_default_ecology.wav", pocket_agent.sample_rate, pocket_audio)
    print(f"Wrote {output_dir / 'pocket_default_ecology.wav'}")

    # Azure: calming feminine voice with a range of emotions
    voice = "en-US-AriaNeural"
    emotion_ladder = [
        ("calm", 0.7),
        ("gentle", 1.0),
        ("cheerful", 1.1),
        ("empathetic", 1.1),
        ("excited", 1.2),
        ("narration-professional", 1.0),
    ]

    for emotion, intensity in emotion_ladder:
        ssml = build_ssml(TEXT, voice=voice, emotion=emotion, intensity=intensity)
        out_path = output_dir / f"azure_{voice}_{emotion}_{intensity:.1f}.wav"
        synthesize_azure_ssml(ssml=ssml, key=key, region=region, output_path=out_path)


if __name__ == "__main__":
    main()
