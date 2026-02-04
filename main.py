from src.pocket_tts_agent.comparison import compare_engines
from examples.azure_emotion_demo import soothing_gradual_demo

from dotenv import load_dotenv
load_dotenv()
import os
AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY")
AZURE_REGION = os.getenv("AZURE_REGION")

soothing_gradual_demo(AZURE_SPEECH_KEY, AZURE_REGION)
'''
comparison = compare_engines(                                                                                                                      
      "The 1920 archival records indicate a significant policy shift.",                                                                 
      output_dir="output",     
      pocket_voice="azelma",
      azure_voice="en-US-AriaNeural",
      emotion="neutral",
  )  
print(
    "ComparisonResult("
    f"text_len={len(comparison.text)}, "
    f"emotion={comparison.emotion}, "
    f"pocket_voice={comparison.pocket_voice}, "
    f"azure_voice={comparison.azure_voice}, "
    f"pocket_audio_bytes={len(comparison.pocket_audio) if comparison.pocket_audio else 0}, "
    f"azure_audio_bytes={len(comparison.azure_audio) if comparison.azure_audio else 0}"
    ")"
)
'''
