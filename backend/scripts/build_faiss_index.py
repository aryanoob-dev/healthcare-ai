import json
import os
import sys
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Add the parent directory to sys.path to import settings
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.core.config import settings

def build_index():
    print(f"Loading documents from {settings.DOCS_PATH}...")
    if not os.path.exists(settings.DOCS_PATH):
        print(f"Error: {settings.DOCS_PATH} not found.")
        return

    with open(settings.DOCS_PATH, 'r') as f:
        documents = json.load(f)
    
    texts = [doc["content"] for doc in documents]
    
    print(f"Loading embedding model {settings.EMBEDDING_MODEL}...")
    model = SentenceTransformer(settings.EMBEDDING_MODEL)
    
    print("Encoding documents...")
    embeddings = model.encode(texts)
    
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    
    print("Adding embeddings to FAISS index...")
    index.add(np.array(embeddings).astype("float32"))
    
    print(f"Saving index to {settings.FAISS_INDEX_PATH}...")
    faiss.write_index(index, settings.FAISS_INDEX_PATH)
    print("Done.")

if __name__ == "__main__":
    build_index()
