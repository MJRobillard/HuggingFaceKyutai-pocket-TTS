from pocket_tts_agent import TTSAgent


def main() -> None:
    agent = TTSAgent(voice="alba")
    text = "The 1920 archival records indicate a significant policy shift."
    output = agent.write_wav("output.wav", text)
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
