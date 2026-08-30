from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np

class EmbeddingService:
    def __init__(self):
        print("Loading Transformer Model... (This may take a moment the first time)")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Transformer Model Loaded Successfully.")

    def generate_embedding(self, text: str) -> List[float]:
        """
        Converts a string of text into a dense vector list.
        """
        vector = self.model.encode(text)
        return vector.tolist()

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculates the semantic similarity between two strings using Cosine Similarity.
        """
        # 1. Convert both strings to vectors
        vec1 = self.model.encode(text1)
        vec2 = self.model.encode(text2)
        
        # 2. Compute Cosine Similarity using numpy
        # Formula: Dot Product of vectors divided by the product of their magnitudes
        dot_product = np.dot(vec1, vec2)
        norm_vec1 = np.linalg.norm(vec1)
        norm_vec2 = np.linalg.norm(vec2)
        
        similarity = dot_product / (norm_vec1 * norm_vec2)
        
        # 3. Return as a standard Python float
        return float(similarity)

# Singleton to ensure the model is loaded into RAM only once
embedding_service = EmbeddingService()