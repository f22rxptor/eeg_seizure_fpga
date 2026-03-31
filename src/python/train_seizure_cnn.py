"""
train_seizure_cnn.py
====================
CNN training script for epileptic seizure detection using CHB-MIT EEG dataset.

Usage:
    python train_seizure_cnn.py

Requirements:
    pip install -r requirements.txt

Dataset:
    Download CHB-MIT from: https://physionet.org/content/chbmit/1.0.0/
    Place at: C:/eeg_data/chb-mit-scalp-eeg-database-1.0.0/
"""

import os
import glob
import numpy as np
import matplotlib.pyplot as plt
import mne
from scipy.signal import butter, filtfilt, iirnotch
from sklearn.model_selection import train_test_split
from sklearn.utils import class_weight
from sklearn.metrics import accuracy_score, confusion_matrix, ConfusionMatrixDisplay
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks

# ── Configuration ──────────────────────────────────────────────
FS          = 256       # Sampling rate (Hz)
N_CHANNELS  = 23        # EEG channels
WIN_SEC     = 4         # Window length (seconds)
WIN_LEN     = FS * WIN_SEC    # 1024 samples
STEP_LEN    = FS              # 1-second step
EPOCHS      = 50
BATCH_SIZE  = 32
DATA_DIR    = r"C:\eeg_data\chb-mit-scalp-eeg-database-1.0.0"
OUTPUT_DIR  = "outputs"

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── Preprocessing ──────────────────────────────────────────────
def preprocess(data):
    """Apply bandpass, notch filter and z-score normalization."""
    # Bandpass 0.5–40 Hz
    b, a = butter(4, [0.5 / 128, 40 / 128], btype="band")
    data = filtfilt(b, a, data, axis=-1)
    # Notch 50 Hz (power line noise)
    b2, a2 = iirnotch(50 / (FS / 2), 30)
    data = filtfilt(b2, a2, data, axis=-1)
    # Z-score normalize per channel
    mu  = data.mean(axis=-1, keepdims=True)
    std = data.std(axis=-1,  keepdims=True) + 1e-8
    return (data - mu) / std


# ── Data loader ────────────────────────────────────────────────
def load_patient(patient_dir, max_files=6):
    """Load and window EEG data for one patient."""
    X, y = [], []
    edf_files = glob.glob(os.path.join(patient_dir, "*.edf"))[:max_files]

    # Parse seizure times from summary file
    seizure_times = {}
    summary_files = glob.glob(os.path.join(patient_dir, "*summary.txt"))
    if summary_files:
        with open(summary_files[0]) as f:
            current_file, events = None, []
            for line in f:
                if "File Name:" in line:
                    if current_file:
                        seizure_times[current_file] = events
                    current_file = line.split(":")[1].strip()
                    events = []
                if "Seizure Start Time" in line:
                    t = int(line.split(":")[1].strip().split()[0])
                    events.append(("start", t))
                if "Seizure End Time" in line:
                    t = int(line.split(":")[1].strip().split()[0])
                    events.append(("end", t))
            if current_file:
                seizure_times[current_file] = events

    for edf_path in edf_files:
        fname = os.path.basename(edf_path)
        print(f"  Loading {fname}...")
        try:
            raw  = mne.io.read_raw_edf(edf_path, preload=True, verbose=False)
            data = raw.get_data()[:N_CHANNELS]   # (channels, samples)
            data = preprocess(data)
            n_samp = data.shape[1]

            # Build seizure label array
            labels = np.zeros(n_samp, dtype=int)
            events = seizure_times.get(fname, [])
            i = 0
            while i < len(events) - 1:
                s = events[i][1] * FS
                e = events[i + 1][1] * FS
                labels[min(s, n_samp):min(e, n_samp)] = 1
                i += 2

            # Sliding windows
            for start in range(0, n_samp - WIN_LEN, STEP_LEN):
                window = data[:, start:start + WIN_LEN].T   # (1024, 23)
                label  = 1 if labels[start:start + WIN_LEN].mean() > 0.3 else 0
                X.append(window)
                y.append(label)

        except Exception as e:
            print(f"  Warning: could not load {fname}: {e}")
            continue

    return np.array(X, dtype=np.float32), np.array(y, dtype=np.int32)


# ── CNN Architecture ────────────────────────────────────────────
def build_cnn(input_shape):
    """Build 3-block CNN for EEG seizure detection."""
    inp = layers.Input(shape=input_shape)           # (1024, 23)
    x   = layers.Reshape((1024, 23, 1))(inp)        # add channel dim

    # Block 1
    x = layers.Conv2D(32, (3, 3), padding="same", activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(32, (3, 3), padding="same", activation="relu")(x)
    x = layers.MaxPooling2D((4, 2))(x)
    x = layers.Dropout(0.25)(x)

    # Block 2
    x = layers.Conv2D(64, (3, 3), padding="same", activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(64, (3, 3), padding="same", activation="relu")(x)
    x = layers.MaxPooling2D((4, 2))(x)
    x = layers.Dropout(0.25)(x)

    # Block 3
    x = layers.Conv2D(128, (3, 3), padding="same", activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((4, 1))(x)
    x = layers.Dropout(0.3)(x)

    # Classifier head
    x   = layers.GlobalAveragePooling2D()(x)
    x   = layers.Dense(256, activation="relu")(x)
    x   = layers.Dropout(0.5)(x)
    out = layers.Dense(2, activation="softmax")(x)  # [Normal, Seizure]

    return models.Model(inp, out)


# ── Main ────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("EEG Seizure Detection — CNN Training")
    print("=" * 50)

    # Load data
    print("\n[1/5] Loading CHB-MIT dataset...")
    patient_dir = os.path.join(DATA_DIR, "chb01")
    X, y = load_patient(patient_dir)
    print(f"      Loaded {len(X)} windows | seizure ratio: {y.mean():.3f}")

    # Split
    print("\n[2/5] Splitting train/test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42)
    print(f"      Train: {len(X_train)} | Test: {len(X_test)}")

    # Class weights
    cw = class_weight.compute_class_weight(
        "balanced", classes=np.unique(y_train), y=y_train)
    cw_dict = dict(enumerate(cw))
    print(f"      Class weights: {cw_dict}")

    # Build model
    print("\n[3/5] Building CNN...")
    model = build_cnn((WIN_LEN, N_CHANNELS))
    model.summary()

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    # Train
    print("\n[4/5] Training...")
    cb_list = [
        callbacks.ModelCheckpoint(
            os.path.join(OUTPUT_DIR, "best_model.h5"),
            save_best_only=True, monitor="val_accuracy", verbose=1),
        callbacks.ReduceLROnPlateau(patience=5, factor=0.5, verbose=1),
        callbacks.EarlyStopping(patience=12, restore_best_weights=True),
    ]

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        class_weight=cw_dict,
        callbacks=cb_list,
        verbose=1
    )

    # Evaluate
    print("\n[5/5] Evaluating...")
    y_pred = model.predict(X_test).argmax(axis=1)
    acc    = accuracy_score(y_test, y_pred)
    print(f"\n      ✅ Final Test Accuracy: {acc * 100:.2f}%")

    # Confusion matrix
    cm   = confusion_matrix(y_test, y_pred)
    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm, display_labels=["Normal", "Seizure"])
    disp.plot(cmap="Blues")
    plt.title("Confusion Matrix — Seizure Detection CNN")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "confusion_matrix.png"), dpi=150)
    plt.show()

    # Training curves
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
    ax1.plot(history.history["accuracy"],     label="Train")
    ax1.plot(history.history["val_accuracy"], label="Validation")
    ax1.set_title("Accuracy"); ax1.legend(); ax1.grid(True)
    ax2.plot(history.history["loss"],     label="Train")
    ax2.plot(history.history["val_loss"], label="Validation")
    ax2.set_title("Loss"); ax2.legend(); ax2.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "training_curves.png"), dpi=150)
    plt.show()

    # Save model
    model.save(os.path.join(OUTPUT_DIR, "seizure_cnn_final"))
    print(f"\n✅ Model saved to {OUTPUT_DIR}/seizure_cnn_final/")
    print("   Run convert_to_tflite.py next.")
