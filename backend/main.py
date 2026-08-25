import os
import uvicorn
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load env variables before importing services
load_dotenv()

from .schemas.review import ReviewRequest, ReviewResponse
from .analyzers import get_analyzer
from .services import AIReviewerService

# Initialize FastAPI app
app = FastAPI(
    title="AI Code Reviewer API",
    description="Backend API for static AST analysis and generative AI code reviews.",
    version="1.0.0"
)

# Add CORS Middleware to allow requests from the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production environments
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI Service
ai_reviewer_service = AIReviewerService()

@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    """
    Returns API operational status and if it's currently running in Mock Fallback Mode.
    """
    return {
        "status": "healthy",
        "mock_mode": ai_reviewer_service.is_mock,
        "environment": os.getenv("ENVIRONMENT", "development")
    }

@app.post("/api/review", response_model=ReviewResponse, status_code=status.HTTP_200_OK)
def review_code_endpoint(request: ReviewRequest):
    """
    Analyzes submitted code statically and generates an AI review response.
    """
    code = request.code.strip()
    language = request.language.lower().strip()
    
    if not code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Source code cannot be empty."
        )
        
    if language not in ("python", "cpp", "c++", "java"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Language '{request.language}' is not supported. Supported: python, cpp, java."
        )

    # 1. Run deterministic static analyzer
    try:
        analyzer = get_analyzer(code, language)
        static_analysis_results = analyzer.analyze()
    except Exception as e:
        # Fallback dictionary if static parsing itself crashes
        static_analysis_results = {
            "metrics": {
                "total_lines": len(code.splitlines()),
                "logical_lines": 0,
                "character_count": len(code),
                "estimated_tokens": len(code) // 4
            },
            "complexity": {
                "time": "Unknown",
                "space": "Unknown",
                "explanation": f"Static analyzer failed: {str(e)}"
            },
            "issues": []
        }

    # 2. Invoke structured LLM review (Gemini or Mock)
    try:
        review_response = ai_reviewer_service.review_code(
            code=code,
            language=language,
            rules=request.rules,
            static_results=static_analysis_results
        )
        return review_response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Review generation failed: {str(e)}"
        )

if __name__ == "__main__":
    # Retrieve configurations from env or defaults
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "backend.main:app",
        host=host,
        port=port,
        reload=True if os.getenv("ENVIRONMENT") == "development" else False
    )
