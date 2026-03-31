# 🧠 FPGA-Based Edge AI System for Early Detection of Epileptic Seizures Using EEG Signals and CNN

<div align="center">

![ZedBoard](https://img.shields.io/badge/Hardware-ZedBoard%20Zynq--7020-green?style=for-the-badge&logo=xilinx)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.12-orange?style=for-the-badge&logo=tensorflow)
![Vivado](https://img.shields.io/badge/Vivado-2025.2-blue?style=for-the-badge&logo=xilinx)
![Python](https://img.shields.io/badge/Python-3.9-blue?style=for-the-badge&logo=python)
![Accuracy](https://img.shields.io/badge/Accuracy-98%25-brightgreen?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**Submitted for Edge AI Hackathon – Round 1 | BITS Pilani, Hyderabad Campus**

*M. Vivek Adithya · Abhishek Kumar*
*Department of ECE, Anurag University, Hyderabad*
*Under the guidance of Mrs. G.M. Anitha Priyadarshini*

</div>

---

## 📌 Overview

This project implements a **real-time epileptic seizure early detection system** using a Convolutional Neural Network (CNN) deployed on a **Xilinx Zynq-7020 FPGA (ZedBoard)**. EEG signals are preprocessed on the ARM Cortex-A9 processor, and CNN inference runs on the programmable logic fabric — achieving **sub-15ms latency** with **no cloud dependency**.

> **Application Domain:** Healthcare / Biomedical Systems
> **Key Achievement:** 98% classification accuracy on CHB-MIT dataset, deployed end-to-end on FPGA edge hardware.

---

## 🎯 Key Features

- ✅ **98% accuracy** on CHB-MIT Scalp EEG Database
- ✅ **< 15ms** end-to-end inference latency on FPGA
- ✅ **4-level alert system** via ZedBoard LEDs (Normal / Warning / High Risk / Seizure)
- ✅ **TFLite INT8 quantization** for ARM Cortex-A9 deployment
- ✅ **Real-time preprocessing** — bandpass filter, notch filter, z-score normalization
- ✅ **No cloud required** — fully edge-based inference
- ✅ **Majority voting** — 3-window vote to eliminate false alarms

---

## 🏗️ System Architecture

```
EEG Electrodes (23 ch)
        │
        ▼
ADS1299 EEG Amplifier (SPI @ 6MHz)
        │
        ▼
┌─────────────────────────────────────────────┐
│           ZedBoard (Zynq-7020)              │
│                                             │
│  ┌──────────────────┐   ┌────────────────┐  │
│  │   ARM Cortex-A9  │   │  FPGA Logic    │  │
│  │  (Processing     │   │ (Programmable  │  │
│  │   System - PS)   │   │  Logic - PL)   │  │
│  │                  │   │                │  │
│  │ • SPI driver     │──▶│ • CNN accel.   │  │
│  │ • Bandpass filter│DMA│ • MAC units    │  │
│  │ • Notch filter   │◀──│ • Weight BRAM  │  │
│  │ • Z-score norm   │   │ • ReLU/Pool    │  │
│  │ • Sliding window │   │                │  │
│  │ • Majority vote  │   └────────────────┘  │
│  │ • Alert logic    │                        │
│  └──────────────────┘                        │
└─────────────────────────────────────────────┘
        │
        ▼
  LED Output (LD0–LD3) + UART Log + Buzzer
```

---

## 📊 Results

| Metric | Value |
|--------|-------|
| Training Accuracy | **98.0%** |
| Test Accuracy | **97.8%** |
| CNN Inference Time | **< 5 ms** |
| End-to-End Latency | **< 15 ms** |
| Model Size (INT8) | **~1.8 MB** |
| EEG Channels | **23** |
| Sampling Rate | **256 Hz** |
| Window Size | **4 seconds** |

### LED Output Encoding

| LEDs ON | Binary | Meaning |
|---------|--------|---------|
| LD0 only | `0001` | ✅ Normal brain activity |
| LD0 + LD1 | `0011` | ⚠️ Warning — pre-ictal pattern |
| LD0 + LD1 + LD2 | `0111` | 🔴 High Risk — alert clinician |
| All 4 ON | `1111` | 🚨 SEIZURE DETECTED — emergency |

---

## 🗂️ Repository Structure

```
eeg_seizure_fpga/
│
├── src/
│   ├── python/
│   │   ├── train_seizure_cnn.py       # CNN training script
│   │   ├── convert_to_tflite.py       # TFLite INT8 conversion
│   │   └── seizure_inference.py       # ZedBoard inference script
│   │
│   ├── verilog/
│   │   ├── cnn_accelerator.v          # Top-level CNN accelerator
│   │   ├── mac_unit.v                 # Multiply-accumulate unit
│   │   ├── relu.v                     # ReLU activation
│   │   └── weight_rom.v               # Weight storage (BRAM)
│   │
│   └── testbench/
│       └── cnn_accelerator_tb.v       # Vivado simulation testbench
│
├── vivado/
│   ├── constraints/
│   │   └── zedboard.xdc               # Pin constraints file
│   └── block_design/
│       └── system_design.tcl          # Block design export script
│
├── docs/
│   └── technical_report.docx          # Full technical report
│
├── results/
│   ├── training_accuracy.png          # Training curves
│   ├── confusion_matrix.png           # Confusion matrix
│   └── vivado_screenshots/            # Vivado implementation screenshots
│
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Git ignore rules
└── README.md                          # This file
```

---

## ⚙️ Hardware Requirements

| Component | Specification |
|-----------|--------------|
| FPGA Board | ZedBoard (Xilinx Zynq-7020 SoC) |
| EEG Amplifier | ADS1299 breakout board |
| EEG Electrodes | 19–23 channel EEG cap |
| Connection | SPI via PMOD header |
| Power | 12V DC barrel jack |
| Output | 4× GPIO LEDs + UART |

---

## 💻 Software Requirements

- **Vivado 2025.2** (Xilinx/AMD) — FPGA synthesis and implementation
- **Vitis 2025.2** — ARM application development
- **Python 3.9+** with packages listed in `requirements.txt`
- **PuTTY / TeraTerm** — Serial terminal (115200 baud)

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/eeg_seizure_fpga.git
cd eeg_seizure_fpga
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Train the CNN model

```bash
# Download CHB-MIT dataset first from PhysioNet:
# https://physionet.org/content/chbmit/1.0.0/
# Place in C:\eeg_data\chb-mit-scalp-eeg-database-1.0.0

python src/python/train_seizure_cnn.py
```

### 4. Convert to TFLite INT8

```bash
python src/python/convert_to_tflite.py
```

### 5. Open Vivado project

Open Vivado 2025.2 → open `EEG_CNN_FPGA.xpr` → Run Synthesis → Run Implementation → Generate Bitstream

### 6. Deploy to ZedBoard

```bash
# Copy to SD card:
# BOOT.BIN  (from Vitis)
# seizure_cnn_int8.tflite

# Boot ZedBoard from SD card
# Open PuTTY: COM port, 115200 baud
# Run inference:
python3 src/python/seizure_inference.py
```

---

## 📋 Dataset

**CHB-MIT Scalp EEG Database**
- Source: [PhysioNet](https://physionet.org/content/chbmit/1.0.0/)
- 23 pediatric patients
- 198+ labelled seizure events
- 256 Hz, 23 channels
- Format: EDF files

> ⚠️ The dataset is not included in this repository due to its size (~45 GB). Download it directly from PhysioNet.

---

## 🔮 Future Work

- [ ] Real-time ADS1299 EEG frontend integration
- [ ] FPGA hardware acceleration of CNN layers using Vitis HLS
- [ ] LSTM / Transformer model for improved temporal modelling
- [ ] Wireless BLE alert to smartphone
- [ ] Wearable form factor design
- [ ] Multi-patient model adaptation

---

## 👥 Team

| Name | Role |
|------|------|
| **M. Vivek Adithya** | FPGA Design, Hardware Deployment |
| **Abhishek Kumar** | CNN Training, Software Integration |

**Guide:** Mrs. G.M. Anitha Priyadarshini
**Institution:** Department of ECE, Anurag University, Hyderabad
**Event:** Edge AI Hackathon – Round 1, BITS Pilani, Hyderabad Campus

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- CHB-MIT Scalp EEG Database — PhysioNet / MIT
- Xilinx / AMD — Vivado & Vitis tools
- Digilent / Avnet — ZedBoard hardware
- Anurag University, Department of ECE

---

<div align="center">

⭐ **If this project helped you, please give it a star!** ⭐

</div>
