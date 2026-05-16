import numpy as np
import faiss
from app.data_loader import get_catalog, get_embeddings, get_model


def build_index():
    embeddings = get_embeddings()
    dim = embeddings.shape[1]

    index = faiss.IndexFlatIP(dim)
    index.add(np.array(embeddings))

    return index


def retrieve(query, top_k=10):
    catalog = get_catalog()
    model = get_model()

    query_vec = model.encode([query], normalize_embeddings=True)

    index = build_index()

    scores, indices = index.search(np.array(query_vec), top_k)

    return [catalog[i] for i in indices[0] if i < len(catalog)]