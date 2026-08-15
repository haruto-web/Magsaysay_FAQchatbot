"""Chat routes"""
import json
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import ChatHistory, Question, User
from rag_chatbot import RAGChatbot
from schemas import ChatRequest, ChatResponse, SuggestedQuestionsResponse

router = APIRouter(prefix="/api/chat", tags=["chat"])

SUGGESTED_QUESTIONS = [
    "What are the academy rules for leave?",
    "How do I request permission for off-campus activities?",
    "What is the dress code policy?",
    "Where can I find the student handbook?",
    "What are the training schedule guidelines?",
]

_chatbot: Optional[RAGChatbot] = None


def get_chatbot() -> RAGChatbot:
    global _chatbot
    if _chatbot is None:
        _chatbot = RAGChatbot()
    return _chatbot


@router.get("/suggested-questions", response_model=SuggestedQuestionsResponse)
def get_suggested_questions(
    current_user: User = Depends(get_current_user),
):
    return SuggestedQuestionsResponse(success=True, questions=SUGGESTED_QUESTIONS)


@router.post("/ask", response_model=ChatResponse)
def ask_question(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    question = payload.question.strip()
    if not question:
        return ChatResponse(success=False, error="Question cannot be empty")

    session_id = payload.session_id or f"session_{current_user.id}"

    try:
        chatbot = get_chatbot()
        result = chatbot.answer_question(question)
    except ValueError as exc:
        return ChatResponse(success=False, error=str(exc))
    except Exception as exc:
        return ChatResponse(success=False, error=f"Chatbot error: {exc}")

    if not result.get("success"):
        return ChatResponse(success=False, error=result.get("error", "Unknown error"))

    sources = result.get("sources") or []
    source_titles = ", ".join(
        s.get("title", "Unknown") for s in sources if isinstance(s, dict)
    )

    record = Question(
        user_id=current_user.id,
        question_text=question,
        ai_response=result["answer"],
        source_documents=source_titles,
    )
    db.add(record)
    db.flush()

    db.add(
        ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            role="user",
            message=question,
        )
    )
    db.add(
        ChatHistory(
            user_id=current_user.id,
            session_id=session_id,
            role="assistant",
            message=result["answer"],
        )
    )
    db.commit()
    db.refresh(record)

    return ChatResponse(
        success=True,
        answer=result["answer"],
        sources=sources,
        question_id=record.id,
    )
