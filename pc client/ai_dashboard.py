import streamlit as st
import requests
import io
import soundfile as sf
from ai_engine import AudioProcessor
from ai_brain import AI_Responder

st.set_page_config(page_title="AI Tutor", layout="wide")
st.markdown("## 🎙️ AI Tutor: Dashboard")

# --- INITIALIZE SESSION STATE ---
# This acts as the "memory" to hold data between button clicks
if 'separated_sources' not in st.session_state:
    st.session_state['separated_sources'] = None
if 'fs' not in st.session_state:
    st.session_state['fs'] = None
if 'ai_results' not in st.session_state:
    st.session_state['ai_results'] = None

# --- CONFIGURATION ---
c1, c2, c3 = st.columns(3)
pi_ip = c1.text_input("Pi IP Address", "192.168.1.XX") 
duration = c2.number_input("Duration (s)", 3, 20, 5)
n_src = c3.number_input("Speakers", 2, 3, 3)

status = st.empty()

# ==========================================
# STEP 1: RECORD & SEPARATE
# ==========================================
if st.button("🔴 RECORD & SEPARATE", type="primary", use_container_width=True):
    
    # Clear previous AI results to avoid confusion
    st.session_state['ai_results'] = None
    
    status.info(f"🎤 Recording {duration}s on Pi...")
    try:
        # 1. Record
        url = f"http://{pi_ip}:5000/record"
        resp = requests.post(url, json={"duration": duration}, timeout=60)
        
        if resp.status_code == 200:
            audio_bytes = io.BytesIO(resp.content)
            data, fs = sf.read(audio_bytes)
            st.session_state['fs'] = fs # Save sample rate
            
            # 2. Separate
            status.info("✨ Separating Speakers...")
            processor = AudioProcessor()
            sources = processor.separate_sources(data, fs, n_sources=n_src)
            
            # SAVE TO STATE (Crucial Step)
            st.session_state['separated_sources'] = sources
            status.success("✅ Audio Separated! Listen below.")
            
        else:
            status.error(f"Pi Error: {resp.text}")
            
    except Exception as e:
        status.error(f"Connection Failed: {e}")

# ==========================================
# STEP 2: DISPLAY & AI INTERACTION
# ==========================================
# Only run this section if we have separated audio in memory
if st.session_state['separated_sources'] is not None:
    
    fs = st.session_state['fs']
    sources = st.session_state['separated_sources']
    
    st.divider()
    
    # 1. Show Separated Audio Players
    cols = st.columns(len(sources))
    for i, sig in enumerate(sources):
        with cols[i]:
            st.markdown(f"###  Speaker {i+1}")
            st.audio(sig, sample_rate=fs)

    st.divider()

    # 2. The "AI Response" Trigger
    # This button appears only after separation exists
    if st.button(" GENERATE AI RESPONSES", type="secondary", use_container_width=True):
        
        status.info("🧠 AI is listening & thinking...")
        
        # Call the AI Logic
        bot = AI_Responder()
        ai_output = bot.process_parallel(sources, fs)
        
        # Save results to state so they stay on screen
        st.session_state['ai_results'] = ai_output
        status.success("AI Responses Ready!")

    # 3. Show AI Results (if they exist)
    if st.session_state['ai_results'] is not None:
        
        # We use the same columns layout to put answers under the speakers
        cols = st.columns(len(sources))
        
        for i, result in enumerate(st.session_state['ai_results']):
            user_text, ai_text, ai_audio = result
            
            with cols[i]:
                st.info("AI Analysis:")
                if user_text:
                    st.markdown(f"**You:** _{user_text}_")
                    st.markdown(f"**AI:** {ai_text}")
                    if ai_audio:
                        st.audio(ai_audio, format="audio/mp3")
                else:
                    st.warning("No speech detected.")