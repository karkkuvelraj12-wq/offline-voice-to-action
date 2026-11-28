import subprocess
import tempfile
import os

VOICE_MODEL = "voices/en_US-lessac-medium.onnx"


def clean_tts_text(text):
    if not text:
        return ""

    return "".join(
        char for char in text
        if char.isprintable() and not (0xE000 <= ord(char) <= 0xF8FF)
    )


def speak(text):
    text = clean_tts_text(text)

    if not text.strip():
        return

    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False
        ) as temp:
            audio_path = temp.name

        subprocess.run(
            [
                "piper",
                "--model", VOICE_MODEL,
                "--output_file", audio_path
            ],
            input=text,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
            capture_output=True
        )

        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                f"(New-Object Media.SoundPlayer '{audio_path}').PlaySync()"
            ],
            check=True,
            capture_output=True
        )

    except Exception as error:
        print("TTS error:", error)

    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)