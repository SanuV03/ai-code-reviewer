from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    HealthResponse, ReviewRequest, ReviewResponse, 
    EmbeddingRequest, EmbeddingResponse, SimilarityRequest, SimilarityResponse
)
from app.services.llm_service import llm_service
from app.services.code_analyzer import code_analyzer
from app.services.embedding_service import embedding_service
from app.services.rag_service import rag_service
from app.services.scoring_service import scoring_service

router = APIRouter()

@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    return HealthResponse(status="healthy", message="System is operational")

@router.post("/review", response_model=ReviewResponse, tags=["Review"])
async def review_code(request: ReviewRequest):
    try:
        # 1. Run deterministic static analysis and get metrics
        static_issues, metrics = code_analyzer.analyze(code=request.code, language=request.language)
        
        # 2. Retrieve relevant guidelines (RAG)
        rag_results = rag_service.retrieve_relevant_rules(query=request.code, top_k=2)
        rag_context = ""
        has_rag_context = False
        
        if rag_results:
            for res in rag_results:
                if res.get("distance", 1.0) < 1.0:
                    rag_context += f"- {res['text']}\n"
                    has_rag_context = True
        
        # 3. Run the LLM analysis
        final_review = await llm_service.review_code(
            code=request.code, 
            language=request.language,
            static_issues=static_issues,
            rag_context=rag_context,
            metrics=metrics
        )
        
        # 4. Apply Systemic Confidence Scoring
        final_review.issues = scoring_service.calculate_confidence(
            issues=final_review.issues,
            has_rag_context=has_rag_context
        )
        
        return final_review
        
    except ValueError as ve:
        raise HTTPException(status_code=500, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/embed", response_model=EmbeddingResponse, tags=["Transformers"])
async def test_embedding(request: EmbeddingRequest):
    try:
        vector = embedding_service.generate_embedding(request.text)
        return EmbeddingResponse(dimensions=len(vector), vector_preview=vector[:5])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/similarity", response_model=SimilarityResponse, tags=["Transformers"])
async def check_similarity(request: SimilarityRequest):
    try:
        score = embedding_service.calculate_similarity(request.text1, request.text2)
        return SimilarityResponse(similarity_score=score)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))