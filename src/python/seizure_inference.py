"""
seizure_inference.py
====================
Real-time EEG seizure detection on ZedBoard Linux (PetaLinux).

Usage:
    python3 seizure_inference.py

Deploy:
    Copy this file and seizure_cnn_int8.tflite to ZedBoard SD card.
    Connect via PuTTY (115200 baud) and run above command.
"""

import numpy as np
import time
from pathlib import Path
from scipy.signal import butter, filtfilt

try:
    import tflite_runtime.interpreter as tflite
except ImportError:
    import tensorflow.lite as tflite

# ── Configuration ──────────────────────────────────────────────
MODEL_PATH  = "seizure_cnn_int8.tflite"
ALERT_GPIO  = "/sys/class/gpio/gpio906/value"
FS          = 256       # Hz
N_CH        = 23        # EEG channels
WIN_SAMPLES = FS * 4    # 4-second window = 1024 samples
THRESHOLD   = 0.75      # seizure probability threshold
VOTE_N      = 3         # majority vote window count

# ── Load model ─────────────────────────────────────────────────
print("[BOOT] Loading TFLite model...")
interp = tflite.Interpreter(MODEL_PATH, num_threads=2)
interp.allocate_tensors()
inp_det          = interp.get_input_details()[0]
out_det          = interp.get_output_details()[0]
inp_sc, inp_zp   = inp_det["quantization"]
out_sc, out_zp   = out_det["quantization"]
print(f"[BOOT] Model loaded. Input: {inp_det['shape']} INT8")

# ── Ring buffer ────────────────────────────────────────────────
ring = np.zeros((N_CH, WIN_SAMPLES), dtype=np.float32)


# ── Preprocessing ──────────────────────────────────────────────
def preprocess(data):
    """Bandpass + z-score normalize."""
    b, a = butter(4, [0.5 / 128, 40 / 128], btype="band")
    data = filtfilt(b, a, data, axis=-1)
    mu   = data.mean(-1, keepdims=True)
    std  = data.std(-1,  keepdims=True) + 1e-8
    return ((data - mu) / std).T.astype(np.float32)   # (WIN, CH)


# ── Inference ──────────────────────────────────────────────────
def infer(window):
    """Run INT8 CNN inference. Returns seizure probability."""
    x = (window[np.newaxis] / inp_sc + inp_zp).astype(np.int8)
    interp.set_tensor(inp_det["index"], x)
    interp.invoke()
    out = interp.get_tensor(out_det["index"])
    return float((out[0, 1] - out_zp) * out_sc)


# ── GPIO alert ─────────────────────────────────────────────────
def set_gpio_alert(state: bool):
    """Drive GPIO pin HIGH for seizure, LOW for normal."""
    try:
        Path(ALERT_GPIO).write_text("1" if state else "0")
    except Exception:
        pass   # GPIO not available in simulation mode


# ── EEG acquisition (replace with real SPI read) ───────────────
def acquire_eeg_chunk():
    """
    Simulate EEG chunk acquisition.
    REPLACE THIS with actual ADS1299 SPI read:

        import spidev
        spi = spidev.SpiDev(); spi.open(1, 0)
        spi.max_speed_hz = 6_000_000
        raw = spi.readbytes(27 * FS)   # 27 bytes per sample
        # parse raw bytes to float32 array
    """
    return np.random.randn(N_CH, FS).astype(np.float32) * 0.3


# ── Main loop ──────────────────────────────────────────────────
print("[SYSTEM] Seizure detection active. Press Ctrl+C to stop.\n")

alert_on = False
votes    = []

try:
    while True:
        t0 = time.monotonic()

        # 1. Acquire 1 second of EEG
        chunk = acquire_eeg_chunk()

        # 2. Update ring buffer
        ring[:] = np.roll(ring, -FS, axis=1)
        ring[:, -FS:] = chunk

        # 3. Preprocess
        seg = preprocess(ring)

        # 4. Run CNN inference
        prob = infer(seg)

        # 5. Majority vote
        votes.append(prob > THRESHOLD)
        if len(votes) > VOTE_N:
            votes.pop(0)
        detected = sum(votes) >= 2

        # 6. Alert logic
        if detected and not alert_on:
            alert_on = True
            set_gpio_alert(True)
            print(f"🚨 [ALERT] SEIZURE DETECTED  prob={prob:.3f}  "
                  f"LEDs: 1111")
        elif not detected and alert_on:
            alert_on = False
            set_gpio_alert(False)
            print(f"✅ [CLEAR] Alert cleared.    prob={prob:.3f}  "
                  f"LEDs: 0001")
        else:
            level = "0001" if prob < 0.3 else "0011" if prob < 0.5 else "0111"
            print(f"   [INFO ] Normal.           prob={prob:.3f}  "
                  f"LEDs: {level}")

        # 7. Sleep for remainder of 1-second window
        elapsed = time.monotonic() - t0
        time.sleep(max(0, 1.0 - elapsed))

except KeyboardInterrupt:
    set_gpio_alert(False)
    print("\n[STOP] Seizure detection stopped.")
