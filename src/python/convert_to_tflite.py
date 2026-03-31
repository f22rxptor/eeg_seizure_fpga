"""
convert_to_tflite.py
====================
Convert trained Keras CNN to TFLite INT8 for ZedBoard ARM deployment.

Usage:
    python convert_to_tflite.py

Run AFTER train_seizure_cnn.py
"""

import numpy as np
import tensorflow as tf
import os

MODEL_DIR  = "outputs/seizure_cnn_final"
OUTPUT_DIR = "outputs"
CALIB_N    = 200    # number of calibration samples for INT8


def representative_dataset():
    """Generate calibration data for INT8 quantization."""
    # Use real EEG samples if available, else synthetic
    calib_path = os.path.join(OUTPUT_DIR, "calibration_data.npy")
    if os.path.exists(calib_path):
        data = np.load(calib_path)
        print(f"  Using real calibration data: {data.shape}")
    else:
        print("  Using synthetic calibration data (replace with real EEG for best accuracy)")
        data = np.random.randn(CALIB_N, 1024, 23).astype(np.float32) * 0.5

    for i, sample in enumerate(data[:CALIB_N]):
        yield [sample[np.newaxis].astype(np.float32)]


print("=" * 50)
print("TFLite INT8 Conversion")
print("=" * 50)

# ── Load model ─────────────────────────────────────────────────
print(f"\n[1/3] Loading model from {MODEL_DIR}...")
converter = tf.lite.TFLiteConverter.from_saved_model(MODEL_DIR)

# ── INT8 Quantization ──────────────────────────────────────────
print("[2/3] Applying INT8 quantization...")
converter.optimizations                = [tf.lite.Optimize.DEFAULT]
converter.representative_dataset      = representative_dataset
converter.target_spec.supported_ops   = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type        = tf.int8
converter.inference_output_type       = tf.int8

tflite_model = converter.convert()

# ── Save ───────────────────────────────────────────────────────
out_path = os.path.join(OUTPUT_DIR, "seizure_cnn_int8.tflite")
with open(out_path, "wb") as f:
    f.write(tflite_model)

size_mb = len(tflite_model) / 1e6
print(f"\n[3/3] Saved: {out_path}")
print(f"      Size:  {size_mb:.2f} MB")

# ── Verify ─────────────────────────────────────────────────────
interp = tf.lite.Interpreter(out_path)
interp.allocate_tensors()
inp = interp.get_input_details()[0]
out = interp.get_output_details()[0]

print(f"\n✅ Verification:")
print(f"   Input  shape: {inp['shape']}  dtype: {inp['dtype']}")
print(f"   Output shape: {out['shape']}  dtype: {out['dtype']}")
print(f"   Input  quantization: scale={inp['quantization'][0]:.6f}  zp={inp['quantization'][1]}")
print(f"   Output quantization: scale={out['quantization'][0]:.6f}  zp={out['quantization'][1]}")
print(f"\n⚠️  NOTE: Write down the scale and zero_point values above.")
print(f"   You need them in seizure_inference.py on the ZedBoard.")
print(f"\n✅ Copy {out_path} to your ZedBoard SD card.")
