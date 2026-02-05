from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.hr_routes import router as hr_router
from app.core.config import settings

# Create FastAPI application - follows Open/Closed Principle
app = FastAPI(
    title="HR Buddy Backend",
    description="AI-powered HR chatbot and automation agent",
    version="1.0.0",
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(hr_router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to HR Buddy Backend",
        "version": "1.0.0",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )