import json
from sentence_transformers import SentenceTransformer

CATALOG = []
MODEL = SentenceTransformer("all-MiniLM-L6-v2")
EMBEDDINGS = None


def load_catalog(path="data/shl_catalog.json"):
    global CATALOG, EMBEDDINGS

    with open(path, "r", encoding="utf-8") as f:
        CATALOG = json.load(f)

    texts = [
        item.get("name", "") + " " + item.get("description", "")
        for item in CATALOG
    ]

    EMBEDDINGS = MODEL.encode(texts, normalize_embeddings=True)


def get_catalog():
    return CATALOG


def get_embeddings():
    return EMBEDDINGS


def get_model():
    return MODEL