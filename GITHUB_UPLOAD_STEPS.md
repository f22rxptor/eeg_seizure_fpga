## ============================================================
## GITHUB UPLOAD INSTRUCTIONS
## EEG Seizure Detection — FPGA Edge AI Project
## M. Vivek Adithya & Abhishek Kumar
## ============================================================
##
## Run these commands ONE BY ONE in Git Bash or Command Prompt
## on your Windows PC inside the project folder.
##
## STEP 0 — Install Git if not already installed:
##   https://git-scm.com/download/win
##
## ============================================================

## STEP 1 — Go to GitHub.com and create a new repository:
##   • Click the "+" icon → "New repository"
##   • Name it:  eeg_seizure_fpga
##   • Description: FPGA-Based Edge AI for Epileptic Seizure Detection using CNN on ZedBoard
##   • Set to: Public
##   • Do NOT tick "Add README" (we already have one)
##   • Click "Create repository"
##   • Copy your repository URL — looks like:
##     https://github.com/YOUR_USERNAME/eeg_seizure_fpga.git

## ============================================================
## STEP 2 — Open Git Bash inside your project folder
##   Right-click inside the eeg_seizure_fpga folder
##   Click "Open Git Bash here"
## ============================================================

## STEP 3 — Run these 3 commands:

git init
git add .
git commit -m "Initial commit: EEG Seizure Detection FPGA Edge AI System"

## STEP 4 — Connect to GitHub and push:
## (Replace YOUR_USERNAME with your actual GitHub username)

git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/eeg_seizure_fpga.git
git push -u origin main

## ============================================================
## DONE! Your project is now live at:
## https://github.com/YOUR_USERNAME/eeg_seizure_fpga
## ============================================================

## ── FUTURE UPDATES ──────────────────────────────────────────
## Whenever you make changes, run:

git add .
git commit -m "Add: describe what you changed here"
git push

## ── ADD YOUR IMAGES ─────────────────────────────────────────
## Copy your ZedBoard photos, Vivado screenshots to results/ folder
## then run:

git add results/
git commit -m "Add: result images and ZedBoard demo photos"
git push

## ── ADD YOUR DEMO VIDEO ──────────────────────────────────────
## Videos are too large for GitHub. Upload to YouTube instead.
## Then add the YouTube link to your README.md like this:
##
## [![Demo Video](https://img.youtube.com/vi/YOUR_VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=YOUR_VIDEO_ID)
