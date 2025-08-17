
"""
core/models.py
----------------
Model loaders for:
- Text2Text generation (google/flan-t5-large by default)
- Sentence embeddings (paraphrase-multilingual-MiniLM-L12-v2)
The loaders auto-select GPU if available.
"""

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
from sentence_transformers import SentenceTransformer
import torch

GEN_MODEL = "google/flan-t5-large"
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

def load_generation_pipeline(max_length: int = 512):
    """Create a text2text-generation pipeline with sensible defaults."""
    device = 0 if torch.cuda.is_available() else -1
    tokenizer = AutoTokenizer.from_pretrained(GEN_MODEL)
    model = AutoModelForSeq2SeqLM.from_pretrained(GEN_MODEL).to("cuda" if device == 0 else "cpu")
    text2text_pipe = pipeline(
        "text2text-generation",
        model=model,
        tokenizer=tokenizer,
        device=device,
        max_length=max_length
    )
    return text2text_pipe, model

def load_embedder():
    """Load a SentenceTransformer embedder (GPU if available)."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    return SentenceTransformer(EMBED_MODEL, device=device)
