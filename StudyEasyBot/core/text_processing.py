
"""
core/text_processing.py
------------------------
Utility functions for cleaning text and preparing it for NLP.
"""
import re
import emoji
import nltk
from nltk.corpus import stopwords
from typing import Tuple

# Ensure stopwords available (safe in runtime, no output)
try:
    nltk.download('stopwords', quiet=True)
except Exception:
    pass

STOPWORDS = set(stopwords.words('english'))

def clean_text(text: str, remove_stopwords: bool = True) -> Tuple[str, int]:
    """Remove emojis, non-alphanumerics, shrink whitespace and (optionally) remove stopwords.
    Returns (clean_text, emoji_count).
    """
    emoji_count = sum(1 for c in text if c in emoji.EMOJI_DATA)
    text = emoji.replace_emoji(text, replace=' ')
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    lines = [line.strip() for line in text.splitlines() if len(line.strip()) > 5]
    text = ' '.join(lines)

    if remove_stopwords:
        text = ' '.join(w for w in text.split() if w.lower() not in STOPWORDS)

    return re.sub(r'\s+', ' ', text).strip(), emoji_count
