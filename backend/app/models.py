"""
Database models for the AI-powered learning platform
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from datetime import datetime

Base = declarative_base()

class UserRole(str, enum.Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    PARENT = "parent"
    ADMIN = "admin"

class DifficultyLevel(str, enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class QuestionType(str, enum.Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    FILL_BLANK = "fill_blank"
    TRUE_FALSE = "true_false"

class Subject(str, enum.Enum):
    CHINESE = "chinese"
    ENGLISH = "english"
    MATHEMATICS = "mathematics"
    PHYSICS = "physics"
    CHEMISTRY = "chemistry"
    BIOLOGY = "biology"
    HISTORY = "history"
    GEOGRAPHY = "geography"
    ECONOMICS = "economics"
    BUSINESS = "business"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    is_active = Column(Boolean, default=True)
    grade_level = Column(Integer)  # For students
    school = Column(String)
    avatar_url = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    attempts = relationship("Attempt", back_populates="user")
    teaching_assignments = relationship("TeachingAssignment", back_populates="teacher")
    student_progress = relationship("StudentProgress", back_populates="user")

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    subject = Column(Enum(Subject), nullable=False)
    topic = Column(String, nullable=False)
    subtopic = Column(String)
    question_type = Column(Enum(QuestionType), nullable=False)
    difficulty_level = Column(Enum(DifficultyLevel), default=DifficultyLevel.INTERMEDIATE)
    question_text = Column(Text, nullable=False)
    correct_answer = Column(Text)
    explanation = Column(Text)
    options = Column(Text)  # JSON string for multiple choice options
    ai_generated = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    attempts = relationship("Attempt", back_populates="question")

class Attempt(Base):
    __tablename__ = "attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    user_answer = Column(Text)
    is_correct = Column(Boolean)
    score = Column(Float)
    time_taken = Column(Integer)  # in seconds
    feedback = Column(Text)
    ai_feedback = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="attempts")
    question = relationship("Question", back_populates="attempts")

class TeachingAssignment(Base):
    __tablename__ = "teaching_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    class_name = Column(String, nullable=False)
    subject = Column(Enum(Subject), nullable=False)
    grade_level = Column(Integer)
    student_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    teacher = relationship("User", back_populates="teaching_assignments")
    assignments = relationship("HomeworkAssignment", back_populates="teaching_assignment")

class HomeworkAssignment(Base):
    __tablename__ = "homework_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    teaching_assignment_id = Column(Integer, ForeignKey("teaching_assignments.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    subject = Column(Enum(Subject), nullable=False)
    topic = Column(String, nullable=False)
    difficulty_level = Column(Enum(DifficultyLevel), default=DifficultyLevel.INTERMEDIATE)
    question_count = Column(Integer, default=10)
    time_limit = Column(Integer)  # in minutes
    due_date = Column(DateTime(timezone=True))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    teaching_assignment = relationship("TeachingAssignment", back_populates="assignments")
    submissions = relationship("Submission", back_populates="assignment")

class Submission(Base):
    __tablename__ = "submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    assignment_id = Column(Integer, ForeignKey("homework_assignments.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Float)
    total_questions = Column(Integer)
    correct_answers = Column(Integer)
    time_taken = Column(Integer)  # in minutes
    status = Column(String, default="submitted")  # draft, submitted, graded
    submitted_at = Column(DateTime(timezone=True))
    graded_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    assignment = relationship("HomeworkAssignment", back_populates="submissions")
    student = relationship("User")

class StudentProgress(Base):
    __tablename__ = "student_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subject = Column(Enum(Subject), nullable=False)
    topic = Column(String, nullable=False)
    total_questions_attempted = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    average_score = Column(Float, default=0.0)
    time_spent = Column(Integer, default=0)  # in minutes
    last_practice = Column(DateTime(timezone=True))
    strength_score = Column(Float, default=0.0)  # 0-100 scale
    weakness_score = Column(Float, default=0.0)  # 0-100 scale
    recommended_difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.INTERMEDIATE)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="student_progress")

class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recommendation_type = Column(String)  # study_plan, question_types, difficulty_adjustment
    subject = Column(Enum(Subject))
    topic = Column(String)
    recommendation_text = Column(Text)
    priority = Column(String, default="medium")  # low, medium, high, urgent
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))