"""
Attempt management router for handling question attempts and auto-marking
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Dict, Any
from datetime import datetime

from ..database import get_db
from ..models import Attempt, Question, User, StudentProgress, Subject, DifficultyLevel
from ..schemas import Attempt as AttemptSchema, AttemptCreate, AttemptSubmit, StudentProgress
from .auth import verify_token
from ..ai_service import ai_service

router = APIRouter()

def get_current_user_id(credentials):
    """Extract user ID from token"""
    payload = verify_token(credentials)
    return int(payload["sub"])

@router.post("/", response_model=AttemptSchema)
async def submit_attempt(
    attempt_data: AttemptSubmit,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Submit an attempt and get AI-powered auto-marking"""
    
    # Get the question
    question = db.query(Question).filter(Question.id == attempt_data.question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Get AI-powered marking
    try:
        marking_result = await ai_service.auto_mark_answer(
            question_text=question.question_text,
            correct_answer=question.correct_answer or "",
            user_answer=attempt_data.user_answer,
            question_type=question.question_type.value,
            subject=question.subject.value,
            topic=question.topic
        )
    except Exception as e:
        # Fallback to simple marking if AI fails
        marking_result = {
            "is_correct": False,
            "score": 0.0,
            "feedback": "Auto-marking failed. Please review manually.",
            "detailed_feedback": "The system could not automatically evaluate this answer.",
            "areas_for_improvement": ["Contact teacher for manual assessment"]
        }
    
    # Create attempt record
    db_attempt = Attempt(
        user_id=current_user["user_id"],
        question_id=attempt_data.question_id,
        user_answer=attempt_data.user_answer,
        is_correct=marking_result["is_correct"],
        score=marking_result["score"],
        time_taken=attempt_data.time_taken,
        feedback=marking_result["feedback"],
        ai_feedback=marking_result["detailed_feedback"]
    )
    
    db.add(db_attempt)
    db.commit()
    db.refresh(db_attempt)
    
    # Update student progress
    await update_student_progress(
        user_id=current_user["user_id"],
        subject=question.subject,
        topic=question.topic,
        is_correct=marking_result["is_correct"],
        score=marking_result["score"],
        time_taken=attempt_data.time_taken or 0,
        db=db
    )
    
    return db_attempt

async def update_student_progress(
    user_id: int,
    subject: Subject,
    topic: str,
    is_correct: bool,
    score: float,
    time_taken: int,
    db: Session
):
    """Update or create student progress record"""
    
    # Find or create progress record
    progress = db.query(StudentProgress).filter(
        StudentProgress.user_id == user_id,
        StudentProgress.subject == subject,
        StudentProgress.topic == topic
    ).first()
    
    if not progress:
        progress = StudentProgress(
            user_id=user_id,
            subject=subject,
            topic=topic,
            total_questions_attempted=0,
            correct_answers=0,
            average_score=0.0,
            time_spent=0,
            strength_score=0.0,
            weakness_score=0.0,
            recommended_difficulty=DifficultyLevel.INTERMEDIATE
        )
        db.add(progress)
    
    # Update progress statistics
    progress.total_questions_attempted += 1
    progress.time_spent += time_taken
    progress.last_practice = datetime.utcnow()
    
    if is_correct:
        progress.correct_answers += 1
    
    # Update averages
    total_questions = progress.total_questions_attempted
    progress.average_score = ((progress.average_score * (total_questions - 1)) + score) / total_questions
    
    # Calculate strength and weakness scores (0-100 scale)
    accuracy_rate = (progress.correct_answers / total_questions) * 100
    progress.strength_score = min(100, accuracy_rate * 1.2)  # Cap at 100
    progress.weakness_score = max(0, 100 - accuracy_rate)
    
    # Update recommended difficulty based on performance
    if accuracy_rate >= 80 and total_questions >= 10:
        progress.recommended_difficulty = DifficultyLevel.ADVANCED
    elif accuracy_rate >= 60 and total_questions >= 5:
        progress.recommended_difficulty = DifficultyLevel.INTERMEDIATE
    else:
        progress.recommended_difficulty = DifficultyLevel.BEGINNER
    
    db.commit()

@router.get("/me", response_model=List[AttemptSchema])
async def get_my_attempts(
    skip: int = 0,
    limit: int = 50,
    subject: Subject = None,
    topic: str = None,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get current user's attempts"""
    
    query = db.query(Attempt).filter(Attempt.user_id == current_user["user_id"])
    
    # Filter by subject/topic if provided
    if subject or topic:
        query = query.join(Question).filter(
            and_(
                Attempt.question_id == Question.id,
                *([Question.subject == subject] if subject else []),
                *([Question.topic.contains(topic)] if topic else [])
            )
        )
    
    attempts = query.order_by(Attempt.created_at.desc()).offset(skip).limit(limit).all()
    
    return attempts

@router.get("/{attempt_id}", response_model=AttemptSchema)
async def get_attempt(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get a specific attempt"""
    
    attempt = db.query(Attempt).filter(Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    
    # Check if user owns this attempt or has permission to view it
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if attempt.user_id != current_user["user_id"] and user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to view this attempt")
    
    return attempt

@router.get("/{attempt_id}/feedback")
async def get_attempt_feedback(
    attempt_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get detailed feedback for an attempt"""
    
    attempt = db.query(Attempt).filter(Attempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")
    
    # Check if user owns this attempt or has permission to view it
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if attempt.user_id != current_user["user_id"] and user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to view this attempt")
    
    question = db.query(Question).filter(Question.id == attempt.question_id).first()
    
    return {
        "attempt_id": attempt.id,
        "question": {
            "id": question.id,
            "question_text": question.question_text,
            "correct_answer": question.correct_answer,
            "explanation": question.explanation,
            "subject": question.subject,
            "topic": question.topic
        },
        "user_answer": attempt.user_answer,
        "is_correct": attempt.is_correct,
        "score": attempt.score,
        "feedback": attempt.feedback,
        "ai_feedback": attempt.ai_feedback,
        "areas_for_improvement": [
            f"Review {question.topic} concepts",
            "Practice similar questions",
            "Focus on understanding rather than memorization"
        ],
        "related_concepts": get_related_concepts(question.topic, db)
    }

def get_related_concepts(topic: str, db: Session) -> List[str]:
    """Get related concepts for a given topic"""
    # Simple implementation - in reality, you'd have a concept graph
    related_topics = db.query(Question.topic).filter(
        Question.topic != topic
    ).distinct().limit(5).all()
    
    return [topic[0] for topic in related_topics]

@router.get("/statistics/overall")
async def get_overall_statistics(
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get overall attempt statistics for current user"""
    
    user_id = current_user["user_id"]
    
    # Get basic statistics
    total_attempts = db.query(func.count(Attempt.id)).filter(Attempt.user_id == user_id).scalar()
    correct_attempts = db.query(func.count(Attempt.id)).filter(
        and_(Attempt.user_id == user_id, Attempt.is_correct == True)
    ).scalar()
    
    # Get average score
    avg_score = db.query(func.avg(Attempt.score)).filter(Attempt.user_id == user_id).scalar()
    
    # Get average time taken
    avg_time = db.query(func.avg(Attempt.time_taken)).filter(Attempt.user_id == user_id).scalar()
    
    # Get subject-wise statistics
    subject_stats = db.query(
        Question.subject,
        func.count(Attempt.id).label('total_attempts'),
        func.sum(func.case([(Attempt.is_correct == True, 1)], else_=0)).label('correct_attempts'),
        func.avg(Attempt.score).label('avg_score'),
        func.avg(Attempt.time_taken).label('avg_time')
    ).join(Question, Attempt.question_id == Question.id).filter(
        Attempt.user_id == user_id
    ).group_by(Question.subject).all()
    
    subject_wise_stats = []
    for subject, total, correct, avg_score, avg_time in subject_stats:
        accuracy = (correct / total * 100) if total > 0 else 0
        subject_wise_stats.append({
            "subject": subject,
            "total_attempts": total,
            "correct_attempts": correct,
            "accuracy_rate": round(accuracy, 2),
            "average_score": round(avg_score or 0, 2),
            "average_time": round(avg_time or 0, 2)
        })
    
    # Get recent performance trend (last 20 attempts)
    recent_attempts = db.query(Attempt).filter(
        Attempt.user_id == user_id
    ).order_by(Attempt.created_at.desc()).limit(20).all()
    
    recent_scores = [attempt.score for attempt in recent_attempts if attempt.score is not None]
    recent_trend = "stable"
    if len(recent_scores) >= 5:
        first_half = sum(recent_scores[:len(recent_scores)//2]) / (len(recent_scores)//2)
        second_half = sum(recent_scores[len(recent_scores)//2:]) / (len(recent_scores) - len(recent_scores)//2)
        if second_half > first_half * 1.1:
            recent_trend = "improving"
        elif second_half < first_half * 0.9:
            recent_trend = "declining"
    
    return {
        "overall_stats": {
            "total_attempts": total_attempts or 0,
            "correct_attempts": correct_attempts or 0,
            "accuracy_rate": round((correct_attempts / total_attempts * 100) if total_attempts > 0 else 0, 2),
            "average_score": round(avg_score or 0, 2),
            "average_time_taken": round(avg_time or 0, 2),
            "recent_trend": recent_trend
        },
        "subject_wise_performance": subject_wise_stats
    }

@router.get("/student/{student_id}/attempts")
async def get_student_attempts(
    student_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")})
):
    """Get attempts for a specific student (teachers/parents only)"""
    
    if current_user["role"] not in ["teacher", "parent", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to view student attempts")
    
    attempts = db.query(Attempt).filter(
        Attempt.user_id == student_id
    ).order_by(Attempt.created_at.desc()).offset(skip).limit(limit).all()
    
    return attempts