"""
NLP Engine for CodeAlpha Task 2: Chatbot for FAQs.
Uses NLTK (when available with corpora) or a built-in NLP preprocessor fallback,
combined with scikit-learn TF-IDF vectorization and cosine similarity.
"""

import json
from pathlib import Path
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "our", "should", "that", "the", "their", "there", "these", "this",
    "to", "us", "was", "we", "what", "when", "where", "which", "who", "will",
    "with", "you", "your",
}


def _try_init_nltk():
    """Attempt to initialize NLTK tokenizer, stopwords, and lemmatizer."""
    try:
        import nltk
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer
        from nltk.tokenize import word_tokenize

        nltk_stopwords = set(stopwords.words("english"))
        lemmatizer = WordNetLemmatizer()
        # Quick smoke test to verify punkt + wordnet corpora exist locally
        _ = word_tokenize("test sentence")
        _ = lemmatizer.lemmatize("running")
        return word_tokenize, nltk_stopwords, lemmatizer.lemmatize, "NLTK"
    except Exception:
        return None, DEFAULT_STOPWORDS, None, "Built-in NLP"


class FAQChatbotEngine:
    """Matches user queries to FAQs using NLP preprocessing and cosine similarity."""

    def __init__(self, faqs_path: Path) -> None:
        self.faqs = json.loads(faqs_path.read_text(encoding="utf-8"))
        self.tokenizer, self.stopwords, self.lemmatizer, self.nlp_backend = _try_init_nltk()

        self.corpus = [
            self.preprocess(f"{item['question']} {item['category']}")
            for item in self.faqs
        ]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.faq_matrix = self.vectorizer.fit_transform(self.corpus)

    def preprocess_tokens(self, text: str) -> list[str]:
        """Clean, tokenize, remove stopwords, and normalize/lemmatize text."""
        cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower()).strip()
        if not cleaned:
            return []

        if self.tokenizer is not None:
            raw_tokens = self.tokenizer(cleaned)
        else:
            raw_tokens = cleaned.split()

        tokens = []
        for token in raw_tokens:
            if token in self.stopwords or len(token) < 2:
                continue
            if self.lemmatizer is not None:
                token = self.lemmatizer(token)
            else:
                # Lightweight suffix normalization fallback
                for suffix in ("ing", "ies", "es", "ed", "s"):
                    if len(token) > 4 and token.endswith(suffix):
                        token = token[: -len(suffix)]
                        break
            tokens.append(token)
        return tokens

    def preprocess(self, text: str) -> str:
        """Return preprocessed text joined as a space-separated string."""
        return " ".join(self.preprocess_tokens(text))

    def get_response(self, user_query: str, threshold: float = 0.14) -> dict:
        """Find the best matching FAQ answer for the user's question."""
        tokens = self.preprocess_tokens(user_query)
        processed_query = " ".join(tokens)

        if not processed_query:
            return {
                "answer": "Please ask a question with a few keywords (e.g., 'How do I submit my task?' or 'What is Task 1?').",
                "matched_question": None,
                "category": None,
                "confidence": 0.0,
                "nlp_tokens": [],
                "nlp_backend": self.nlp_backend,
                "suggestions": [faq["question"] for faq in self.faqs[:3]],
            }

        query_vec = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vec, self.faq_matrix).flatten()

        ranked_indices = similarities.argsort()[::-1]
        best_idx = int(ranked_indices[0])
        best_score = float(similarities[best_idx])

        suggestions = [
            self.faqs[int(idx)]["question"]
            for idx in ranked_indices[1:4]
            if similarities[int(idx)] > 0.05
        ]

        if best_score < threshold:
            fallback_suggestions = suggestions or [faq["question"] for faq in self.faqs[:3]]
            return {
                "answer": (
                    "I couldn't find an exact match for that question. "
                    "Try rephrasing or pick one of the related questions below."
                ),
                "matched_question": None,
                "category": None,
                "confidence": round(best_score, 4),
                "nlp_tokens": tokens,
                "nlp_backend": self.nlp_backend,
                "suggestions": fallback_suggestions,
            }

        best_faq = self.faqs[best_idx]
        return {
            "answer": best_faq["answer"],
            "matched_question": best_faq["question"],
            "category": best_faq["category"],
            "confidence": round(best_score, 4),
            "nlp_tokens": tokens,
            "nlp_backend": self.nlp_backend,
            "suggestions": suggestions,
        }
