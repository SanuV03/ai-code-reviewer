from typing import List
from app.models.schemas import Issue

class ScoringService:
    def calculate_confidence(self, issues: List[Issue], has_rag_context: bool) -> List[Issue]:
        """
        Calculates a systemic confidence score for each issue based on multiple heuristics.
        """
        for issue in issues:
            base_score = 0.5  # Default neutral score
            
            # 1. Base signal from the detector (LLM or AST)
            if issue.confidence.lower() == "high":
                base_score = 0.8
            elif issue.confidence.lower() == "medium":
                base_score = 0.6
            elif issue.confidence.lower() == "low":
                base_score = 0.4
                
            # 2. Adjust based on severity (Critical issues are often vetted more strictly by static rules)
            if issue.severity.lower() == "high":
                base_score += 0.05
                
            # 3. Adjust based on RAG Agreement
            # If RAG context was successfully injected, the AI is referencing internal company policy,
            # which naturally increases the validity and confidence of the report.
            if has_rag_context:
                base_score += 0.10
                
            # 4. Cap the score strictly between 0.1 and 0.99 (Since 1.0 implies absolute mathematical certainty)
            final_score = max(0.1, min(0.99, base_score))
            
            # Assign it to the Pydantic model (rounded to 2 decimal places)
            issue.system_confidence = round(final_score, 2)
            
        return issues

# Singleton instance
scoring_service = ScoringService()