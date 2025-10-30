from sentence_transformers import SentenceTransformer
import numpy as np
import json 

# Load model once
_model = None

def get_model(model_name: str = 'all-MiniLM-L6-v2'):
    global _model
    if _model is None:
        _model = SentenceTransformer(model_name)
    return _model

def embed_text(text: str):
    model = get_model()
    emb = model.encode([text], show_progress_bar=False)[0]
    return emb.tolist()  # convert to python list for JSON storage

def cosine_sim(a, b):
    a = np.array(a)
    b = np.array(b)
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
