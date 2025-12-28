import numpy as np
import pyroomacoustics as pra
import noisereduce as nr
from scipy.stats import kurtosis
from scipy.signal import butter, lfilter

class AudioProcessor:
    def bandpass_filter(self, data, lowcut, highcut, fs, order=5):
        """
        Removes frequencies outside the human voice range.
        """
        nyq = 0.5 * fs
        low = lowcut / nyq
        high = highcut / nyq
        b, a = butter(order, [low, high], btype='band')
        y = lfilter(b, a, data)
        return y

    def separate_sources(self, audio_data, fs, n_sources=3):
        """
        Separates audio and returns the Top N Loudest tracks.
        """
        # 1. STFT Analysis
        fft_size = 4096
        hop = fft_size // 2
        
        # --- IMPROVEMENT 1: Pre-Process (Optional but recommended) ---
        # Sometimes filtering before AuxIVA helps, but let's do it after 
        # to ensure AuxIVA has full spatial context. 
        
        X = pra.transform.stft.analysis(audio_data, fft_size, hop)
        
        # 2. Run AuxIVA (Always on all recorded channels for best math)
        print(f"🚀 AuxIVA Processing on {audio_data.shape[1]} channels...")
        # Increased iterations slightly for better convergence
        sep_algo = pra.bss.auxiva(X, n_iter=40, proj_back=True)
        
        # 3. Synthesis (Back to Time Domain)
        separated_pre = pra.transform.stft.synthesis(sep_algo, fft_size, hop)
        
        k_scores = []
        n_outputs = separated_pre.shape[1]
        
        for i in range(n_outputs):
            track = separated_pre[:, i]
            # fisher=True means Gaussian noise is ~0. Speech is > 0.
            k = kurtosis(track, fisher=True)
            k_scores.append(k)

        k_scores = np.array(k_scores)
        
        # Sort by Kurtosis Descending (Highest to Lowest)
        top_indices = np.argsort(k_scores)[::-1][:n_sources]
        
        print(f"📈 Kurtosis Scores: {np.round(k_scores, 2)}")
        print(f"🎯 Selected 'Most Human' Tracks: {top_indices}")

        # 4. Format Output with Post-Processing
        results = []
        for i in top_indices:
            sig = separated_pre[:, i]

            # --- IMPROVEMENT 2: Bandpass Filter (80Hz - 7000Hz) ---
            # Removes low rumble (AC/Fan) and high hiss.
            try:
                sig = self.bandpass_filter(sig, 100, 4000, fs)
            except Exception as e:
                print(f"Filter warning: {e}")

            # Normalize to prevent clipping (0.9 max volume)
            max_val = np.max(np.abs(sig))
            if max_val > 0:
                sig = sig / max_val * 0.9
            
            # --- IMPROVEMENT 3: Gentler Noise Reduction ---
            print(f"   Running noise reduction on track {i}...")
            sig = nr.reduce_noise(
                y=sig,
                sr=fs,
                stationary=True,       # Kept True for speed/stability
                prop_decrease=0.95,    # REDUCED from 0.96 to 0.85 (Less robotic)
                n_std_thresh_stationary=1.5 # Slightly lowered to catch softer noise
            )
            
            # Match original length
            if len(sig) > len(audio_data):
                sig = sig[:len(audio_data)]
                
            results.append(sig)
            
        return results