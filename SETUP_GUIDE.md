# 🛠️ Environment Setup & Run Guide

This guide details how to set up the Smart Voice Separator project from scratch on both the Raspberry Pi (Server) and the Laptop (Client).

🟢 Part 1: Raspberry Pi Setup (The Server)

Hardware Required: Raspberry Pi 4 Model B, ReSpeaker 4-Mic Array HAT, SD Card (32GB+), Official USB-C Power Supply.

Step 1: Install Drivers

The ReSpeaker HAT requires specific audio drivers to be recognized by the Linux kernel.

Open the terminal on your Raspberry Pi.

Clone the driver repository and install:

git clone [https://github.com/respeaker/seeed-voicecard](https://github.com/respeaker/seeed-voicecard)
cd seeed-voicecard
sudo ./install.sh
sudo reboot


After reboot, verify the driver is active:

arecord -l


You should see a device named seeed-4mic-voicecard.

Step 2: Configure Python Environment

Navigate to the server_pi folder of this project:

cd server_pi


Install the required Python libraries:

pip install -r requirements.txt


Note: spidev and gpiozero are required for LED control.

Step 3: Run the Server

Start the Flask server. It will automatically detect the microphone index and run in "Low Power Mode".

python3 ai_server.py


Take note of the IP address displayed (e.g., 192.168.1.XX).

🔵 Part 2: PC Setup (The Client)

Hardware Required: Any Laptop/PC with Python 3.9+ installed.

Step 1: Install Dependencies

Navigate to the client_pc folder:

cd client_pc


Create a virtual environment (optional but recommended):

python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate


Install libraries:

pip install -r requirements.txt


Note: pyroomacoustics may require Microsoft Visual C++ Build Tools on Windows.

Step 2: Configure OpenAI API Key

Open ai_brain.py in a text editor.

Locate the line: API_KEY = "sk-proj-..."

Paste your actual OpenAI API Key inside the quotes.

Step 3: Run the Dashboard

Launch the interface:

streamlit run ai_dashboard.py


This will open the tool in your web browser (usually http://localhost:8501).

⚡ Troubleshooting Common Issues

1. Pi Crashes / Restarts during Recording

Cause: Voltage drop (Brownout) due to high power draw from LEDs + Audio + WiFi.

Fix: Ensure you are using the official Raspberry Pi Power Supply. The code is already optimized to use arecord for minimal CPU usage.

2. "I2S Sync Error" on Pi

Cause: Driver conflict between the LED ring and Audio stream.

Fix: The server.py script automatically disables LEDs during the critical recording phase. Ensure no other scripts are accessing the GPIO pins.

3. PC says "Connection Failed"

Cause: Network timeout or wrong IP.

Fix:

Check the Pi's IP address: hostname -I

Ensure both devices are on the same Wi-Fi network.

Increase the timeout in dashboard.py if your network is slow.