"""FAQ routes"""
from fastapi import APIRouter, Depends

from auth_utils import get_current_user
from models import User
from schemas import FAQItem, FAQListResponse

router = APIRouter(prefix="/api/faq", tags=["faq"])

DEFAULT_FAQS = [
    FAQItem(
        question="What is the Magsaysay Academy FAQ Chatbot?",
        answer=(
            "It is an AI-powered assistant that helps cadets find answers about "
            "academy rules, procedures, handbooks, memoranda, and schedules."
        ),
    ),
    FAQItem(
        question="How do I ask a question?",
        answer=(
            "Log in, go to the Chat section, type your question, and press Send. "
            "The chatbot searches official documents and returns a sourced answer."
        ),
    ),
    FAQItem(
        question="Where do the answers come from?",
        answer=(
            "Answers are generated from official academy documents stored in the "
            "system, such as handbooks, guidelines, and memoranda."
        ),
    ),
    FAQItem(
        question="What if the chatbot cannot find an answer?",
        answer=(
            "If the information is not in the uploaded documents, the chatbot will "
            "let you know. Contact academy staff for topics not covered in the knowledge base."
        ),
    ),
    FAQItem(
        question="Can I browse academy documents directly?",
        answer=(
            "Yes. Use the Documents section in the sidebar to view and download "
            "available PDF files."
        ),
    ),
]


@router.get("/list", response_model=FAQListResponse)
def list_faqs(current_user: User = Depends(get_current_user)):
    return FAQListResponse(success=True, faqs=DEFAULT_FAQS)
