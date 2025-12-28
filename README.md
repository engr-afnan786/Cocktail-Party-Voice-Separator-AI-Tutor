# Cocktail Party Voice Separator & AI Tutor-Smart Voice Separator & AI Tutor Pipeline 🎧🤖

MS Machine Learning Semester Project | NUST

📌 Project Overview

This project solves the "Cocktail Party Problem"—the challenge of isolating a specific speaker's voice from a noisy environment with multiple simultaneous speakers.

We utilize a ReSpeaker 4-Mic Array for spatial audio acquisition, Auxiliary Independent Vector Analysis (AuxIVA) for blind source separation, and an OpenAI-based pipeline (Whisper + GPT-4o) to provide individual AI tutoring to separated speakers simultaneously.

Key Features

Hardware: Raspberry Pi 4 + ReSpeaker 4-Mic Array HAT.

Low-Latency Server: Custom Flask server using native ALSA recording (arecord) to prevent voltage brownouts.

DSP Engine: Blind Source Separation using AuxIVA with energy-based source selection.

AI Tutor: Parallel processing of separated tracks using STT (Whisper), LLM (GPT-4o), and TTS.


🛠️ System Architecture

Acquisition (Pi): Captures 4-channel raw audio using arecord (low-CPU mode) to ensure hardware stability.

Transmission: Sends WAV data to the PC via a lightweight Flask API.

Separation (PC): engine.py applies the AuxIVA algorithm to unmix the audio into distinct voice tracks.

Intelligence (PC): ai_brain.py transcribes, reasons, and generates audio responses for all speakers in parallel using the OpenAI API.

🚀 Quick Start

For detailed installation instructions, please refer to the SETUP_GUIDE.md included in this repository.

Brief Usage:

Start the Pi Server: python3 ai_server.py

Start the PC ai_dashboard: streamlit run dashboard.py

Enter Pi IP, click "Record & Separate", then "Generate AI Responses".

📜 License

This project is for educational purposes at NUST SEECS.