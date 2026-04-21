import numpy as np
import matplotlib.pyplot as plt

class OscilloscopeVirtuel:
    def __init__(self, fs=100000, N=5000):
        self.fs = fs
        self.N = N
        self.buffer = np.zeros(N)
        self.index = 0
        self.full = False
        self.prev = 0.0
        self.triggered = False
        self.trigger_index = None

    def add_sample(self, x, threshold=0.5, slope="rising"):
        # Détection du trigger (on attend que le buffer soit plein pour avoir du recul)
        if self.full and not self.triggered:
            if slope == "rising":
                if self.prev < threshold and x >= threshold:
                    self.trigger_index = self.index
                    self.triggered = True
            elif slope == "falling":
                if self.prev > threshold and x <= threshold:
                    self.trigger_index = self.index
                    self.triggered = True

        self.prev = x
        self.buffer[self.index] = x
        self.index = (self.index + 1) % self.N
        if self.index == 0:
            self.full = True

    def get_waveform(self, pre_ratio=0.2):
        if not self.triggered:
            return None, None
            
        Npre = int(self.N * pre_ratio)
        start = (self.trigger_index - Npre) % self.N
        idx = (start + np.arange(self.N)) % self.N
        
        waveform = self.buffer[idx]
        time_axis = (np.arange(self.N) - Npre) / self.fs
        return time_axis, waveform

# --- SCRIPT D'EXÉCUTION (Ce que ça demande pour fonctionner) ---

# 1. On prépare l'oscilloscope
fs = 10000  # Fréquence de 10kHz
oscillo = OscilloscopeVirtuel(fs=fs, N=1000)

# 2. On génère un signal de test (Sinusoïde 50Hz + Bruit)
t_source = np.linspace(0, 0.5, 5000) 
signal_source = np.sin(2 * np.pi * 50 * t_source) + np.random.normal(0, 0.1, 5000)

# 3. ON REMPLIT : On envoie les points un par un
for point in signal_source:
    oscillo.add_sample(point, threshold=0.0, slope="rising")
    
    # 4. DÈS QUE LE TRIGGER EST TROUVÉ, ON RÉCUPÈRE ET ON ARRÊTE
    if oscillo.triggered:
        temps, signal_stable = oscillo.get_waveform(pre_ratio=0.5)
        break

# 5. AFFICHAGE DU SCHÉMA
if signal_stable is not None:
    plt.figure(figsize=(10, 4))
    plt.plot(temps * 1000, signal_stable) # Temps en millisecondes
    plt.axvline(0, color='r', linestyle='--', label='Trigger (T=0)')
    plt.title("Oscilloscope Virtuel : Signal Stabilisé")
    plt.xlabel("Temps (ms)")
    plt.ylabel("Amplitude")
    plt.legend()
    plt.grid(True)
    plt.show()
else:
    print("Erreur : Le trigger n'a pas été détecté.")