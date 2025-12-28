import io
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor
import soundfile as sf

# ==========================================
# 🔑 PASTE YOUR KEY HERE
# ==========================================
API_KEY = "sk......................"  # <--- REPLACE THIS
# ==========================================

class AI_Responder:
    def __init__(self):
        self.client = OpenAI(api_key=API_KEY)
        self.system_instruction = (
            "You are a helpful AI Tutor listening to a student. "
            "Answer concisely in 1 or 2 sentences max. "
            "ALWAYS respond in English, even if the user input looks like another language."
        )

    def process_single_audio(self, audio_data, fs, speaker_id):
        try:
            # 1. PREPARE AUDIO
            wav_buffer = io.BytesIO()
            sf.write(wav_buffer, audio_data, fs, format='WAV')
            wav_buffer.seek(0)
            wav_buffer.name = f"speaker_{speaker_id}.wav" 

            # 2. TRANSCRIBE (Whisper)
            transcription = self.client.audio.transcriptions.create(
                model="whisper-1", 
                file=wav_buffer, 
                language="en"  # <--- FORCE ENGLISH HERE
            )
            user_text = transcription.text.strip()
            
            if len(user_text) < 2 or "subtitle" in user_text.lower():
                return None, None, None

            # 3. THINK (GPT-4o-mini)
            completion = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self.system_instruction},
                    {"role": "user", "content": user_text}
                ]
            )
            ai_text = completion.choices[0].message.content

            # 4. SPEAK (TTS)
            voices = ["alloy", "echo", "fable"]
            selected_voice = voices[(speaker_id - 1) % len(voices)]

            speech_response = self.client.audio.speech.create(
                model="tts-1", voice=selected_voice, input=ai_text
            )
            
            audio_out = io.BytesIO(speech_response.content)
            audio_out.seek(0)
            
            return user_text, ai_text, audio_out

        except Exception as e:
            print(f"❌ Error on Speaker {speaker_id}: {e}")
            return f"[Error: {e}]", "", None

    def process_parallel(self, separated_sources, fs):
        results = []
        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_single_audio, audio, fs, i+1) 
                for i, audio in enumerate(separated_sources)
            ]
            for f in futures:
                results.append(f.result())
        return results