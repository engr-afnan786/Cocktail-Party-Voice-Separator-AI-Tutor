import subprocess
import time
import re
from flask import Flask, request, send_file, jsonify

# ==========================================
# ⚙️ CONFIGURATION
# ==========================================
ENABLE_LEDS = True  # Set to False if you experience crashes

# Try importing LED libraries safely
pixel_ring = None
if ENABLE_LEDS:
    try:
        from pixel_ring import pixel_ring
        import gpiozero
        power = gpiozero.LED(5)
        power.on()
        pixel_ring.set_brightness(20)
        pixel_ring.off()
        print("💡 LEDs Initialized & Ready")
    except ImportError:
        print("⚠️ LED libraries not found. Running without lights.")
        ENABLE_LEDS = False
    except Exception as e:
        print(f"⚠️ LED Init Error: {e}. Disabling lights.")
        ENABLE_LEDS = False

app = Flask(__name__)

def get_respeaker_device_string():
    """Auto-detect ReSpeaker card index using 'arecord -l'"""
    try:
        result = subprocess.check_output(['arecord', '-l'], text=True)
        for line in result.split('\n'):
            if 'seeed' in line.lower() or 'respeaker' in line.lower():
                match = re.search(r'card (\d+):', line)
                if match:
                    dev_str = f"plughw:{match.group(1)},0"
                    print(f"✅ Auto-detected ReSpeaker: {dev_str}")
                    return dev_str
        return "plughw:1,0" # Default fallback
    except:
        return "plughw:1,0"

AUDIO_DEVICE = get_respeaker_device_string()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "online", "leds": ENABLE_LEDS})

@app.route('/record', methods=['POST'])
def record():
    try:
        data = request.get_json(silent=True) or {}
        duration = str(data.get('duration', 5))
        filename = "rec.wav"

        print(f"🎤 Recording {duration}s...")

        # 1. LIGHTS ON
        if ENABLE_LEDS and pixel_ring:
            try:
                pixel_ring.wakeup()
            except: pass

        # 2. RECORD (Using Native Linux Tool for Low Power)
        cmd = [
            "arecord", 
            "-D", AUDIO_DEVICE, 
            "-f", "S16_LE", 
            "-c", "4", 
            "-r", "16000", 
            "-d", duration, 
            filename
        ]
        subprocess.run(cmd, check=True)
        time.sleep(0.5)

        # 3. LIGHTS OFF
        if ENABLE_LEDS and pixel_ring:
            try:
                pixel_ring.off()
            except: pass

        return send_file(filename, mimetype="audio/wav", as_attachment=True)

    except Exception as e:
        # Emergency Light Off
        if ENABLE_LEDS and pixel_ring:
            try: pixel_ring.off() 
            except: pass
            
        print(f"❌ Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)