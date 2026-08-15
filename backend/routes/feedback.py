"""Feedback routes"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth_utils import get_current_user
from database import get_db
from models import Feedback, Question, User
from schemas import FeedbackRequest, FeedbackResponse

router = APIRouter(prefix="/api/feedback", tags=["feedback"])


@router.post("/submit", response_model=FeedbackResponse)
def submit_feedback(
    payload: FeedbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.question_id:
        question = (
            db.query(Question)
            .filter(Question.id == payload.question_id, Question.user_id == current_user.id)
            .first()
        )
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found",
            )

    feedback = Feedback(
        user_id=current_user.id,
        question_id=payload.question_id,
        rating=payload.rating,
        comment=payload.comment.strip(),
    )
    db.add(feedback)
    db.commit()

    return FeedbackResponse(success=True, message="Feedback submitted successfully")
