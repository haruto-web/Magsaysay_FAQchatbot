"""
SQLAlchemy ORM models for the FAQ Chatbot
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    email = Column(String(255), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(String(50), default="cadet")  # cadet or admin
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    questions = relationship("Question", back_populates="user")
    feedback_items = relationship("Feedback", back_populates="user")
    chat_history = relationship("ChatHistory", back_populates="user")


class Document(Base):
    """Document model for academy documents"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), index=True)
    filename = Column(String(255))
    content = Column(Text)  # Extracted text from PDF
    file_path = Column(String(500))
    uploaded_by = Column(Integer, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class Question(Base):
    """Model for storing asked questions"""
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    question_text = Column(Text, index=True)
    ai_response = Column(Text)
    source_documents = Column(String(500))  # Reference to documents used
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="questions")
    feedback = relationship("Feedback", back_populates="question")


class ChatHistory(Base):
    """Model for storing chat history"""
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(String(255), index=True)  # Conversation session ID
    role = Column(String(50))  # "user" or "assistant"
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="chat_history")


class Feedback(Base):
    """Model for storing user feedback"""
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    rating = Column(Integer)  # 1-5 star rating
    comment = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="feedback_items")
    question = relationship("Question", back_populates="feedback")
