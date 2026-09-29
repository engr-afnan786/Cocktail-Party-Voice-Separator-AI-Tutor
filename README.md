<div align="center">

# 🎧 Cocktail Party Voice Separator & AI Tutor

**Multi-microphone blind source separation with an AI tutoring pipeline**

MS Machine Learning Semester Project · NUST

</div>

---

## Overview

This project addresses the **cocktail party problem**: separating multiple simultaneously speaking voices captured in the same acoustic environment.

The system combines a **ReSpeaker 4-Mic Array** and **Raspberry Pi 4** for audio capture with **Auxiliary Independent Vector Analysis (AuxIVA)** for blind source separation. Separated speech streams are then passed into an AI tutoring pipeline using speech recognition, an LLM, and text-to-speech.

---

## System Pipeline

```
ReSpeaker 4-Mic Array
        │
        ▼
Raspberry Pi 4
4-channel ALSA capture
        │
        ▼
Flask audio server
        │
        ▼
PC processing
AuxIVA blind source separation
        │
        ▼
Separated speaker tracks
        │
        ├──► Whisper speech-to-text
        ├──► GPT-4o tutoring response
        └──► Text-to-speech output
```

---

## Key Features

- **4-channel spatial audio acquisition** using ReSpeaker hardware
- **Low-overhead ALSA capture** with `arecord`
- **Blind source separation** using AuxIVA
- **Energy-based source selection**
- **Flask-based audio transport** between Raspberry Pi and PC
- **Streamlit dashboard** for interaction and visualization
- **Parallel AI response generation** for separated speakers
- Integration with **Whisper**, **GPT-4o**, and TTS

---

## Hardware

| Component | Role |
|---|---|
| Raspberry Pi 4 | Audio capture and edge server |
| ReSpeaker 4-Mic Array HAT | Multi-channel microphone acquisition |
| PC / workstation | Source separation and AI processing |

---

## Software Stack

- Python
- AuxIVA / blind source separation
- Flask
- Streamlit
- ALSA
- Whisper
- OpenAI API
- NumPy / audio-processing utilities

---

## Architecture

### Raspberry Pi
The Pi records four audio channels through ALSA and exposes captured WAV data through a lightweight Flask server.

### Processing PC
The PC receives the audio and runs the separation engine to estimate individual speaker streams.

### AI Tutor
Each separated stream can be transcribed, processed by the language model, and converted back to speech independently.

---

## Quick Start

Detailed environment and hardware instructions are available in `SETUP_GUIDE.md`.

### Start the Raspberry Pi server

```bash
python3 ai_server.py
```

### Start the PC dashboard

```bash
streamlit run dashboard.py
```

Then:

1. Enter the Raspberry Pi IP address.
2. Select **Record & Separate**.
3. Review the separated speaker tracks.
4. Select **Generate AI Responses** to run the tutoring pipeline.

---

## Project Goal

The project explores how **array signal processing**, **blind source separation**, and **generative AI** can be combined into a single multi-speaker interactive system.

It is intended as an academic engineering prototype rather than a production speech-separation service.

---

## License / Use

Developed as an educational project at NUST.
