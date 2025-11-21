import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import settings

# Global variables to hold the model and index
model = None
index = None
documents = []

def load_rag_resources():
    global model, index, documents
    
    print("Loading embedding model...")
    model = SentenceTransformer(settings.EMBEDDING_MODEL)
    
    if os.path.exists(settings.FAISS_INDEX_PATH) and os.path.exists(settings.DOCS_PATH):
        print("Loading FAISS index and documents...")
        index = faiss.read_index(settings.FAISS_INDEX_PATH)
        with open(settings.DOCS_PATH, 'r') as f:
            documents = json.load(f)
    else:
        print("FAISS index or documents not found. Please run build_faiss_index.py first.")

def get_embedding(text: str):
    if model is None:
        load_rag_resources()
    return model.encode([text])[0]

def retrieve_documents(query: str, k: int = 3):
    if index is None or model is None:
        load_rag_resources()
        if index is None:
            return []
    
    query_vector = get_embedding(query)
    query_vector = np.array([query_vector]).astype("float32")
    
    distances, indices = index.search(query_vector, k)
    
    results = []
    for i, idx in enumerate(indices[0]):
        if idx != -1 and idx < len(documents):
            doc = documents[idx]
            results.append({
                "id": doc["id"],
                "title": doc["title"],
                "content": doc["content"],
                "score": float(distances[0][i])
            })
    return results
