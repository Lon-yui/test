"""
Question management router for handling questions and AI generation
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional
import json

from ..database import get_db
from ..models import Question, Subject, QuestionType, DifficultyLevel, Attempt, User
from ..schemas import Question as QuestionSchema, QuestionCreate, AIQuestionRequest, AIQuestionResponse
from .auth import verify_token
from ..ai_service import ai_service

router = APIRouter()

def get_current_user_id(credentials):
    """Extract user ID from token"""
    payload = verify_token(credentials)
    return int(payload["sub"])

@router.get("/", response_model=List[QuestionSchema])
async def get_questions(
    subject: Optional[Subject] = None,
    topic: Optional[str] = None,
    question_type: Optional[QuestionType] = None,
    difficulty_level: Optional[DifficultyLevel] = None,
    ai_generated: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get filtered list of questions"""
    
    query = db.query(Question)
    
    # Apply filters
    if subject:
        query = query.filter(Question.subject == subject)
    if topic:
        query = query.filter(Question.topic.contains(topic))
    if question_type:
        query = query.filter(Question.question_type == question_type)
    if difficulty_level:
        query = query.filter(Question.difficulty_level == difficulty_level)
    if ai_generated is not None:
        query = query.filter(Question.ai_generated == ai_generated)
    
    questions = query.offset(skip).limit(limit).all()
    
    return questions

@router.get("/{question_id}", response_model=QuestionSchema)
async def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get a specific question"""
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    return question

@router.post("/", response_model=QuestionSchema)
async def create_question(
    question_data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Create a new question (teacher/admin only)"""
    
    # Check if user has permission to create questions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to create questions")
    
    # Create question
    db_question = Question(
        subject=question_data.subject,
        topic=question_data.topic,
        subtopic=question_data.subtopic,
        question_type=question_data.question_type,
        difficulty_level=question_data.difficulty_level,
        question_text=question_data.question_text,
        correct_answer=question_data.correct_answer,
        explanation=question_data.explanation,
        options=json.dumps(question_data.options) if question_data.options else None,
        created_by=current_user["user_id"]
    )
    
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    
    return db_question

@router.put("/{question_id}", response_model=QuestionSchema)
async def update_question(
    question_id: int,
    question_update: QuestionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Update a question (teacher/admin only)"""
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Check permissions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to update questions")
    
    # Check if user created the question or is admin
    if question.created_by != current_user["user_id"] and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to update this question")
    
    # Update fields
    for field, value in question_update.dict(exclude_unset=True).items():
        if field == "options" and value:
            setattr(question, field, json.dumps(value))
        else:
            setattr(question, field, value)
    
    db.commit()
    db.refresh(question)
    
    return question

@router.delete("/{question_id}")
async def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Delete a question (teacher/admin only)"""
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Check permissions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete questions")
    
    # Check if user created the question or is admin
    if question.created_by != current_user["user_id"] and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this question")
    
    # Check if question has been used in attempts
    attempts_count = db.query(Attempt).filter(Attempt.question_id == question_id).count()
    if attempts_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete question with existing attempts")
    
    db.delete(question)
    db.commit()
    
    return {"message": "Question deleted successfully"}

@router.post("/generate", response_model=AIQuestionResponse)
async def generate_ai_questions(
    request: AIQuestionRequest,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Generate AI-powered questions"""
    
    # Check if user has permission to generate questions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to generate questions")
    
    try:
        # Generate questions using AI service
        generated_questions = await ai_service.generate_questions(
            subject=request.subject.value,
            topic=request.topic,
            question_type=request.question_type.value,
            difficulty_level=request.difficulty_level.value,
            question_count=request.question_count,
            additional_context=request.additional_context,
            grade_level=user.grade_level
        )
        
        # Save generated questions to database
        saved_questions = []
        for question_data in generated_questions:
            db_question = Question(
                subject=request.subject,
                topic=request.topic,
                subtopic=request.subtopic,
                question_type=request.question_type,
                difficulty_level=request.difficulty_level,
                question_text=question_data["question_text"],
                correct_answer=question_data.get("correct_answer"),
                explanation=question_data.get("explanation"),
                options=json.dumps(question_data.get("options")) if question_data.get("options") else None,
                ai_generated=True,
                created_by=current_user["user_id"]
            )
            
            db.add(db_question)
            db.commit()
            db.refresh(db_question)
            saved_questions.append(QuestionCreate(**question_data))
        
        return {"questions": saved_questions}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate questions: {str(e)}")

@router.get("/subjects/topics")
async def get_subjects_and_topics(db: Session = Depends(get_db)):
    """Get all available subjects and topics"""
    
    # Get distinct subjects and topics from database
    subjects_and_topics = db.query(
        Question.subject,
        Question.topic,
        func.count(Question.id).label('question_count')
    ).group_by(Question.subject, Question.topic).all()
    
    result = {}
    for subject, topic, count in subjects_and_topics:
        if subject not in result:
            result[subject] = {}
        result[subject][topic] = count
    
    return result

@router.get("/{question_id}/analytics")
async def get_question_analytics(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get analytics for a specific question"""
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Get attempt statistics
    total_attempts = db.query(Attempt).filter(Attempt.question_id == question_id).count()
    correct_attempts = db.query(Attempt).filter(
        and_(Attempt.question_id == question_id, Attempt.is_correct == True)
    ).count()
    
    # Get average time taken
    avg_time = db.query(func.avg(Attempt.time_taken)).filter(
        Attempt.question_id == question_id
    ).scalar()
    
    # Get recent attempts
    recent_attempts = db.query(Attempt).filter(
        Attempt.question_id == question_id
    ).order_by(Attempt.created_at.desc()).limit(10).all()
    
    return {
        "question_id": question_id,
        "total_attempts": total_attempts,
        "correct_attempts": correct_attempts,
        "accuracy_rate": (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0,
        "average_time_taken": round(avg_time or 0, 2),
        "recent_attempts": [
            {
                "user_id": attempt.user_id,
                "is_correct": attempt.is_correct,
                "score": attempt.score,
                "time_taken": attempt.time_taken,
                "created_at": attempt.created_at
            }
            for attempt in recent_attempts
        ]
    }