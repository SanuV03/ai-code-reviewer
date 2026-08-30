from pydantic import BaseModel, Field
from typing import List, Optional

class HealthResponse(BaseModel):
    status: str
    message: str

class ReviewRequest(BaseModel):
    code: str = Field(..., description="The source code to be reviewed")
    language: str = Field(default="python", description="The programming language of the code")

class Issue(BaseModel):
    issue_title: str = Field(..., description="Short title of the issue")
    category: str = Field(..., description="Category: Bug, Security, Code Smell, Performance, etc.")
    severity: str = Field(..., description="Severity: High, Medium, Low")
    explanation: str = Field(..., description="Detailed explanation of the issue")
    why_it_matters: str = Field(..., description="Why this issue should be fixed")
    suggested_fix: str = Field(..., description="Explanation of how to fix it")
    improved_code: Optional[str] = Field(None, description="Code snippet showing the fix")
    confidence: str = Field(..., description="Original confidence level: High, Medium, Low")
    
    # NEW: Systemic Confidence Score
    system_confidence: float = Field(
        default=0.0, 
        description="System-calculated confidence score (0.0 to 1.0). NOTE: This is a system-designed heuristic score, not a calibrated probability unless mathematically calibrated against a dataset."
    )

class CodeMetrics(BaseModel):
    cyclomatic_complexity: int = Field(default=1, description="Number of independent paths through the code")
    num_functions: int = Field(default=0, description="Total number of functions in the code")
    max_function_length: int = Field(default=0, description="Length of the longest function in lines")

class ReviewResponse(BaseModel):
    issues: List[Issue] = Field(default_factory=list, description="List of issues found in the code")
    metrics: Optional[CodeMetrics] = Field(None, description="Calculated code complexity metrics")

class EmbeddingRequest(BaseModel):
    text: str = Field(..., description="The text or code snippet to embed")

class EmbeddingResponse(BaseModel):
    dimensions: int = Field(..., description="The size of the vector space")
    vector_preview: List[float] = Field(..., description="The first 5 values of the embedding vector")

class SimilarityRequest(BaseModel):
    text1: str = Field(..., description="First text (e.g., a coding rule)")
    text2: str = Field(..., description="Second text (e.g., a code snippet)")

class SimilarityResponse(BaseModel):
    similarity_score: float = Field(..., description="Cosine similarity score (0.0 to 1.0). Higher means more semantically similar.")