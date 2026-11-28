# Start with a small CPU-friendly model. First run downloads it once;
# after that, transcription can run locally without internet.
WHISPER_MODEL = "base.en"   # use "base" for multilingual speech
DEVICE = "cpu"
COMPUTE_TYPE = "int8"
SAMPLE_RATE = 16000
RECORD_SECONDS = 5
HOTKEY_NOTE = "Safety: this first milestone only transcribes speech; it does not control your PC."
