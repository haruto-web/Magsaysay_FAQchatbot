"""
Main FastAPI application for the FAQ Chatbot
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Magsaysay Academy FAQ Chatbot",
    description="AI-powered FAQ chatbot for academy information",
    version="1.0.0"
)

# CORS middleware configuration
origins = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Basic health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "FAQ Chatbot API is running"
    }

@app.get("/")
async def root():
    return {
        "message": "Welcome to Magsaysay Academy FAQ Chatbot API",
        "docs": "/docs"
    }

# Import routes (we'll add these later)
# from app.routes import auth, chat, documents, feedback

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
