"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    success: bool
    token: Optional[str] = None
    user: Optional[UserResponse] = None
    message: Optional[str] = None


class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    success: bool
    answer: Optional[str] = None
    sources: Optional[List[Any]] = None
    question_id: Optional[int] = None
    error: Optional[str] = None


class SuggestedQuestionsResponse(BaseModel):
    success: bool
    questions: List[str] = Field(default_factory=list)


class FAQItem(BaseModel):
    question: str
    answer: str


class FAQListResponse(BaseModel):
    success: bool
    faqs: List[FAQItem] = Field(default_factory=list)


class DocumentItem(BaseModel):
    id: int
    title: str
    filename: str
    uploaded_at: datetime
    file_size: int = 0

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    success: bool
    documents: List[DocumentItem] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    question_id: Optional[int] = None
    rating: int = Field(ge=1, le=5)
    comment: str


class FeedbackResponse(BaseModel):
    success: bool
    message: Optional[str] = None
