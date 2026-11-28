# Offline Voice-to-Action System Controller

An offline AI desktop assistant that enables users to interact with and control their computer using natural voice commands, without requiring an internet connection.

## Overview

The Offline Voice-to-Action System Controller combines local speech recognition, language-model reasoning, screen perception and desktop automation to transform spoken instructions into computer actions.

Designed for privacy and offline accessibility, the system processes voice commands locally, analyzes application interfaces and executes supported actions through controlled automation.

## Features

- **Offline voice recognition** – Converts speech into text locally.
- **Local AI reasoning** – Interprets natural-language commands using a locally hosted LLM.
- **Desktop automation** – Launches supported applications and performs approved actions.
- **Screen analysis** – Understands visible application content using UI Automation and OCR.
- **Document assistance** – Reads supported documents and answers context-based questions.
- **Voice typing** – Types dictated text into applications.
- **File navigation** – Searches for files and navigates directories.
- **Safety controls** – Restricts supported actions and handles unsupported commands safely.

## Architecture

![System Architecture](assets/architecture.png)

Speech Input → Speech Recognition → Command Interpretation → Action Planning → Safety Checks → Desktop Execution

Screen and document understanding operate alongside this pipeline, providing context for AI-assisted responses.

## Technology Stack

- Python
- Faster-Whisper
- Ollama
- Qwen 2.5
- Piper TTS
- PyAutoGUI
- Pywinauto
- Tesseract OCR
- OpenCV

## Privacy

The core assistant is designed to operate locally without requiring an internet connection for its tested functions. Speech processing, AI reasoning and supported desktop actions are handled using local components.

## Project Status

Functional prototype. Core offline workflows have been implemented and tested.

## Future Improvements

- More reliable handling of ambiguous commands
- Expanded desktop application support
- Improved screen-element recognition
- More advanced action verification
- Enhanced safety validation
- Additional voice interaction capabilities
## Demo

### Video Demonstration

[▶ Watch the Demo Video](https://drive.google.com/file/d/1EuNhSCVC0Mnml9s2oabI_kJPSyfTMX7s/view?usp=sharing)

### Offline Execution

![Offline Demo](assets/screenshots/offline_demo.jpeg)

### Screen Analysis

![Screen Analysis](assets/screenshots/screen_analysis-1.jpeg)
![Screen Analysis](assets/screenshots/screen_analys
is-2.jpeg)