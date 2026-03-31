## =============================================================
## zedboard.xdc
## ZedBoard Pin Constraints — EEG Seizure Detection
## Project: FPGA-Based Epileptic Seizure Detection
## Team:    M. Vivek Adithya, Abhishek Kumar
## =============================================================

## ── System Clock (100 MHz) ───────────────────────────────────
set_property PACKAGE_PIN Y9   [get_ports clk]
set_property IOSTANDARD LVCMOS33 [get_ports clk]
create_clock -period 10.000 -name sys_clk_pin -waveform {0.000 5.000} [get_ports clk]

## ── Reset Button (BTNC) ──────────────────────────────────────
set_property PACKAGE_PIN P16  [get_ports rst]
set_property IOSTANDARD LVCMOS33 [get_ports rst]

## ── LED Outputs (LD0–LD3) — Seizure Alert ───────────────────
## LD0 = result[0] — Normal indicator (green)
set_property PACKAGE_PIN T22  [get_ports {result[0]}]
set_property IOSTANDARD LVCMOS33 [get_ports {result[0]}]

## LD1 = result[1] — Warning
set_property PACKAGE_PIN T21  [get_ports {result[1]}]
set_property IOSTANDARD LVCMOS33 [get_ports {result[1]}]

## LD2 = result[2] — High risk
set_property PACKAGE_PIN U22  [get_ports {result[2]}]
set_property IOSTANDARD LVCMOS33 [get_ports {result[2]}]

## LD3 = result[3] — Seizure alert (MSB)
set_property PACKAGE_PIN U21  [get_ports {result[3]}]
set_property IOSTANDARD LVCMOS33 [get_ports {result[3]}]

## ── Push Buttons ─────────────────────────────────────────────
set_property PACKAGE_PIN R18  [get_ports btn_up]
set_property IOSTANDARD LVCMOS33 [get_ports btn_up]

## ── PMOD JA (SPI to ADS1299 EEG Amplifier) ──────────────────
## MOSI
set_property PACKAGE_PIN Y11  [get_ports spi_mosi]
set_property IOSTANDARD LVCMOS33 [get_ports spi_mosi]
## MISO
set_property PACKAGE_PIN AA11 [get_ports spi_miso]
set_property IOSTANDARD LVCMOS33 [get_ports spi_miso]
## CLK
set_property PACKAGE_PIN Y10  [get_ports spi_clk]
set_property IOSTANDARD LVCMOS33 [get_ports spi_clk]
## CS
set_property PACKAGE_PIN AA9  [get_ports spi_cs]
set_property IOSTANDARD LVCMOS33 [get_ports spi_cs]
