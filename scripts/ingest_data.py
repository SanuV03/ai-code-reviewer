import os
import sys
import re
import json
import numpy as np
import faiss

# Add the project root to the Python path so we can import our app services
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)

from app.services.embedding_service import embedding_service

KNOWLEDGE_BASE_DIR = os.path.join(PROJECT_ROOT, "data", "knowledge_base")
DB_DIR = os.path.join(PROJECT_ROOT, "data", "faiss_index")

def load_and_chunk_documents(directory: str):
    chunks = []
    if not os.path.exists(directory):
        print(f"Directory not found: {directory}")
        return chunks

    for filename in os.listdir(directory):
        if filename.endswith(".md"):
            filepath = os.path.join(directory, filename)
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
                
            sections = re.split(r'\n## ', content)
            
            for i, section in enumerate(sections):
                section = section.strip()
                if not section:
                    continue
                
                chunk_text = f"## {section}" if i > 0 else section
                
                chunk_data = {
                    "text": chunk_text,
                    "metadata": {
                        "source": filename,
                        "category": "security" if "security" in filename else "best_practice"
                    }
                }
                chunks.append(chunk_data)
    return chunks

def build_vector_database():
    print("--- Starting Document Ingestion & Embedding ---")
    chunks = load_and_chunk_documents(KNOWLEDGE_BASE_DIR)
    
    if not chunks:
        print("No documents found. Exiting.")
        return

    print(f"Generating embeddings for {len(chunks)} chunks... (This might take a moment)")
    
    # 1. Generate embeddings for all chunks
    texts = [chunk["text"] for chunk in chunks]
    # We can encode them all at once for speed
    embeddings_matrix = embedding_service.model.encode(texts)
    
    # 2. Convert to float32 numpy array (FAISS requirement)
    embeddings_matrix = np.array(embeddings_matrix).astype('float32')
    
    # 3. Initialize FAISS Index (L2 distance / Euclidean distance)
    dimension = embeddings_matrix.shape[1] # Should be 384 for our model
    index = faiss.IndexFlatL2(dimension)
    
    # 4. Add vectors to the index
    index.add(embeddings_matrix)
    
    # 5. Save the index and metadata to disk
    os.makedirs(DB_DIR, exist_ok=True)
    faiss.write_index(index, os.path.join(DB_DIR, "index.faiss"))
    
    with open(os.path.join(DB_DIR, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)
        
    print(f"Successfully saved {index.ntotal} vectors to {DB_DIR}")
    print("-" * 40)

if __name__ == "__main__":
    build_vector_database()