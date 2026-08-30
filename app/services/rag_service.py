import os
import json
import faiss
import numpy as np
from typing import List, Dict
from app.services.embedding_service import embedding_service
from app.config import settings

class RAGService:
    def __init__(self):
        # find the paths relative to this file to ensure it works anywhere
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        self.db_dir = os.path.join(project_root, "data", "faiss_index")
        self.index_path = os.path.join(self.db_dir, "index.faiss")
        self.metadata_path = os.path.join(self.db_dir, "metadata.json")
        
        self.index = None
        self.metadata = []
        self.is_loaded = False
        
        self.load_database()

    def load_database(self):
        """Loads the FAISS index and metadata from disk into memory."""
        try:
            if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
                self.index = faiss.read_index(self.index_path)
                with open(self.metadata_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
                self.is_loaded = True
                print("FAISS Vector Database loaded successfully.")
            else:
                print("WARNING: FAISS database not found. Run ingest_data.py first.")
        except Exception as e:
            print(f"Error loading FAISS database: {str(e)}")

    def retrieve_relevant_rules(self, query: str, top_k: int = 2) -> List[Dict]:
        """
        Searches the vector database for rules mathematically similar to the query.
        """
        if not self.is_loaded or self.index is None:
            return []

        # 1. Convert the search query into a vector
        query_vector = embedding_service.model.encode([query])
        query_vector = np.array(query_vector).astype('float32')
        
        # 2. Search FAISS
        # distances is how far apart the vectors are (lower is better for L2 distance)
        # indices are the positions of the matching chunks in our metadata list
        distances, indices = self.index.search(query_vector, top_k)
        
        # 3. Retrieve the actual text and metadata for the matches
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx < len(self.metadata): # -1 means no match found
                result = self.metadata[idx]
                result["distance"] = float(distances[0][i]) # Add the score for debugging
                results.append(result)
                
        return results

# Singleton instance
rag_service = RAGService()