# CodeAlpha - Task 1: Language Translation Tool

A clean, responsive web-based **Language Translation Tool** built with Python and vanilla HTML/CSS/JavaScript.

## Features
- Enter text and select **Source** (including Auto Detect) and **Target** languages.
- Uses **Google Translate API** with automatic fallback to **MyMemory Translation API**.
- **Swap Languages** button for quick bidirectional translation.
- **Copy to Clipboard** button for translated output.
- **Text-to-Speech (TTS)** playback for both source and translated text using the Web Speech API.

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   python app.py
   ```
3. Open your browser at `http://127.0.0.1:5001`.
