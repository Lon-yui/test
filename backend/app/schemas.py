"""
Pydantic schemas for request/response models
"""

from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    PARENT = "parent"
    ADMIN = "admin"

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class QuestionType(str, Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    SHORT_ANSWER = "short_answer"
    ESSAY = "essay"
    FILL_BLANK = "fill_blank"
    TRUE_FALSE = "true_false"

class Subject(str, Enum):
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

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role: UserRole = UserRole.STUDENT
    grade_level: Optional[int] = None
    school: Optional[str] = None

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    full_name: Optional[str] = None
    grade_level: Optional[int] = None
    school: Optional[str] = None
    avatar_url: Optional[str] = None

class User(UserBase):
    id: int
    is_active: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

# Question Schemas
class QuestionBase(BaseModel):
    subject: Subject
    topic: str
    subtopic: Optional[str] = None
    question_type: QuestionType
    difficulty_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    question_text: str
    options: Optional[Dict[str, str]] = None  # For multiple choice

class QuestionCreate(QuestionBase):
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None

class Question(QuestionBase):
    id: int
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    ai_generated: bool
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# AI Question Generation Schemas
class AIQuestionRequest(BaseModel):
    subject: Subject
    topic: str
    subtopic: Optional[str] = None
    question_type: QuestionType
    difficulty_level: DifficultyLevel
    question_count: int = 1
    additional_context: Optional[str] = None

class AIQuestionResponse(BaseModel):
    questions: List[QuestionCreate]

# Attempt Schemas
class AttemptBase(BaseModel):
    question_id: int
    user_answer: str
    time_taken: Optional[int] = None

class AttemptCreate(AttemptBase):
    pass

class Attempt(AttemptBase):
    id: int
    user_id: int
    is_correct: Optional[bool] = None
    score: Optional[float] = None
    feedback: Optional[str] = None
    ai_feedback: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class AttemptSubmit(BaseModel):
    question_id: int
    user_answer: str
    time_taken: Optional[int] = None

# Homework Assignment Schemas
class HomeworkAssignmentBase(BaseModel):
    title: str
    description: Optional[str] = None
    subject: Subject
    topic: str
    difficulty_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    question_count: int = 10
    time_limit: Optional[int] = None
    due_date: Optional[datetime] = None

class HomeworkAssignmentCreate(HomeworkAssignmentBase):
    teaching_assignment_id: int

class HomeworkAssignment(HomeworkAssignmentBase):
    id: int
    teaching_assignment_id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Student Progress Schemas
class StudentProgressBase(BaseModel):
    subject: Subject
    topic: str

class StudentProgress(StudentProgressBase):
    id: int
    user_id: int
    total_questions_attempted: int
    correct_answers: int
    average_score: float
    time_spent: int
    last_practice: Optional[datetime] = None
    strength_score: float
    weakness_score: float
    recommended_difficulty: DifficultyLevel
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ProgressAnalytics(BaseModel):
    subject: Subject
    topic: Optional[str] = None
    total_questions: int
    correct_answers: int
    accuracy_rate: float
    average_score: float
    time_spent: int
    strength_score: float
    weakness_score: float
    recommended_difficulty: DifficultyLevel
    improvement_trend: str  # improving, declining, stable

# AI Recommendation Schemas
class AIRecommendationBase(BaseModel):
    recommendation_type: str
    subject: Optional[Subject] = None
    topic: Optional[str] = None
    recommendation_text: str
    priority: str = "medium"

class AIRecommendationCreate(AIRecommendationBase):
    user_id: int

class AIRecommendation(AIRecommendationBase):
    id: int
    user_id: int
    is_read: bool
    created_at: datetime
    expires_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Study Session Schemas
class StudySessionStart(BaseModel):
    subject: Subject
    topic: str
    difficulty_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    question_count: int = 10

class StudySessionResponse(BaseModel):
    session_id: str
    questions: List[Question]
    started_at: datetime

class StudySessionEnd(BaseModel):
    session_id: str

# Analytics Schemas
class StudentAnalytics(BaseModel):
    user_id: int
    overall_stats: Dict[str, Any]
    subject_wise_performance: List[Dict[str, Any]]
    recent_activity: List[Dict[str, Any]]
    recommendations: List[AIRecommendation]

class TeacherAnalytics(BaseModel):
    teacher_id: int
    total_classes: int
    total_students: int
    assignment_stats: Dict[str, Any]
    class_performance: List[Dict[str, Any]]