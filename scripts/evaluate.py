import os
import sys
import json


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)

from fastapi.testclient import TestClient
from app.main import app

# TestClient allows us to simulate API requests without needing uvicorn running
client = TestClient(app)

DATASET_PATH = os.path.join(PROJECT_ROOT, "data", "eval_dataset.json")

def evaluate_system():
    print("--- Starting System Evaluation ---")
    
    if not os.path.exists(DATASET_PATH):
        print(f"Dataset not found at {DATASET_PATH}")
        return

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    total_tp = 0  # True Positives: Found an issue that was expected
    total_fp = 0  # False Positives: Found an issue that was NOT expected
    total_fn = 0  # False Negatives: Missed an issue that WAS expected

    for idx, sample in enumerate(dataset):
        print(f"Evaluating sample {idx + 1}/{len(dataset)}: {sample['id']}...")
        
        payload = {
            "code": sample["code"],
            "language": sample["language"]
        }
        
        # Simulate a POST request to our API
        response = client.post("/api/v1/review", json=payload)
        
        if response.status_code != 200:
            print(f"  [Error] API returned {response.status_code}")
            continue
            
        result = response.json()
        
        # We extract the categories the AI found and convert to lowercase for easy matching
        predicted_categories = [issue["category"].lower() for issue in result.get("issues", [])]
        expected_categories = [cat.lower() for cat in sample["expected_categories"]]
        
        # Calculate intersections and differences using Python Sets
        tp = len(set(expected_categories).intersection(set(predicted_categories)))
        fp = len(set(predicted_categories) - set(expected_categories))
        fn = len(set(expected_categories) - set(predicted_categories))
        
        total_tp += tp
        total_fp += fp
        total_fn += fn

    # Calculate final mathematical metrics
    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    print("\n--- Evaluation Results ---")
    print(f"True Positives (TP): {total_tp}")
    print(f"False Positives (FP): {total_fp}")
    print(f"False Negatives (FN): {total_fn}")
    print("-" * 25)
    # Using LaTeX-style variable representation implicitly via standard formatting, but avoiding $ as per constraints for plain text
    print(f"Precision: {precision:.2f} (How many of the reported issues were actually correct?)")
    print(f"Recall:    {recall:.2f} (How many of the real issues did the system find?)")
    print(f"F1 Score:  {f1:.2f} (Harmonic mean of Precision and Recall)")

if __name__ == "__main__":
    evaluate_system()