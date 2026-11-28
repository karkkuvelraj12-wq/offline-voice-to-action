import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel

from config import (
    WHISPER_MODEL,
    DEVICE,
    COMPUTE_TYPE,
    SAMPLE_RATE,
    RECORD_SECONDS
)

_model = None


def get_model():
    global _model

    if _model is None:

        print(
            f"Loading local Whisper model: "
            f"{WHISPER_MODEL} ..."
        )

        _model = WhisperModel(
            WHISPER_MODEL,
            device=DEVICE,
            compute_type=COMPUTE_TYPE
        )

    return _model


def transcribe_once():

    print("\nListening...")

    print(
        f"Recording for {RECORD_SECONDS} seconds... "
        "Speak clearly."
    )

    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    audio = np.squeeze(audio)

    # Normalize audio volume
    peak = np.max(np.abs(audio))

    if peak > 0:

        audio = audio / peak

    # Load local Whisper model
    model = get_model()

    # Transcribe audio
    segments, info = model.transcribe(
        audio,
        language="en",
        beam_size=5,
        vad_filter=False,
        condition_on_previous_text=False,
        temperature=0
    )

    recognized_text = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    return recognized_text