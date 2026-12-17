# CodeAlpha - Task 2: Chatbot for FAQs

An NLP-powered **FAQ Chatbot** built with Python, `scikit-learn` (TF-IDF + Cosine Similarity), `nltk` (with a built-in pure-Python NLP fallback), and an interactive web chat UI.

## Features
- Curated FAQ dataset (`faqs.json`) covering CodeAlpha AI Internship rules, tasks, certificates, and NLP concepts.
- NLP preprocessing pipeline: lowercasing, punctuation cleaning, tokenization, stopword removal, and lemmatization/normalization.
- **TF-IDF + Cosine Similarity** matching to find the most relevant FAQ answer.
- Displays match confidence score, matched FAQ topic, preprocessed NLP tokens, and clickable follow-up suggestions.

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   python app.py
   ```
3. Open your browser at `http://127.0.0.1:5002`.
