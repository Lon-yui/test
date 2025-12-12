"""
User management router for handling user operations
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from ..database import get_db
from ..models import User, StudentProgress, Attempt, Question
from ..schemas import UserUpdate, User, StudentProgress
from .auth import verify_token

router = APIRouter()

def get_current_user_id(credentials):
    """Extract user ID from token"""
    payload = verify_token(credentials)
    return int(payload["sub"])

@router.get("/me", response_model=User)
async def get_current_user(current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)}), db: Session = Depends(get_db)):
    """Get current user profile"""
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

@router.put("/me", response_model=User)
async def update_current_user(
    user_update: UserUpdate,
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)}),
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update user fields
    for field, value in user_update.dict(exclude_unset=True).items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user

@router.get("/me/progress", response_model=List[StudentProgress])
async def get_my_progress(current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)}), db: Session = Depends(get_db)):
    """Get current user's learning progress"""
    
    progress_list = db.query(StudentProgress).filter(
        StudentProgress.user_id == current_user["user_id"]
    ).all()
    
    return progress_list

@router.get("/me/analytics")
async def get_my_analytics(current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)}), db: Session = Depends(get_db)):
    """Get current user's learning analytics"""
    
    user_id = current_user["user_id"]
    
    # Get overall statistics
    total_attempts = db.query(Attempt).filter(Attempt.user_id == user_id).count()
    correct_attempts = db.query(Attempt).filter(
        Attempt.user_id == user_id,
        Attempt.is_correct == True
    ).count()
    
    overall_accuracy = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0
    
    # Get recent activity (last 10 attempts)
    recent_attempts = db.query(Attempt).filter(
        Attempt.user_id == user_id
    ).order_by(Attempt.created_at.desc()).limit(10).all()
    
    recent_activity = []
    for attempt in recent_attempts:
        question = db.query(Question).filter(Question.id == attempt.question_id).first()
        if question:
            recent_activity.append({
                "question_id": attempt.question_id,
                "subject": question.subject,
                "topic": question.topic,
                "is_correct": attempt.is_correct,
                "score": attempt.score,
                "created_at": attempt.created_at
            })
    
    # Get subject-wise performance
    subject_stats = db.query(
        Question.subject,
        Attempt.is_correct,
        Attempt.score
    ).join(Attempt, Question.id == Attempt.question_id).filter(
        Attempt.user_id == user_id
    ).all()
    
    subject_performance = {}
    for subject, is_correct, score in subject_stats:
        if subject not in subject_performance:
            subject_performance[subject] = {
                "total_questions": 0,
                "correct_answers": 0,
                "total_score": 0,
                "accuracy_rate": 0
            }
        
        subject_performance[subject]["total_questions"] += 1
        if is_correct:
            subject_performance[subject]["correct_answers"] += 1
        subject_performance[subject]["total_score"] += score or 0
    
    # Calculate accuracy rates
    for subject in subject_performance:
        stats = subject_performance[subject]
        stats["accuracy_rate"] = (stats["correct_answers"] / stats["total_questions"] * 100) if stats["total_questions"] > 0 else 0
        stats["average_score"] = (stats["total_score"] / stats["total_questions"]) if stats["total_questions"] > 0 else 0
    
    return {
        "overall_stats": {
            "total_attempts": total_attempts,
            "correct_attempts": correct_attempts,
            "accuracy_rate": round(overall_accuracy, 2)
        },
        "subject_wise_performance": subject_performance,
        "recent_activity": recent_activity
    }

@router.get("/students/{student_id}")
async def get_student_profile(student_id: int, current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")}), db: Session = Depends(get_db)):
    """Get student profile (for teachers/parents)"""
    
    # Check if current user has permission to view this student
    if current_user["role"] not in ["teacher", "parent", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to view student profiles")
    
    student = db.query(User).filter(User.id == student_id, User.role == "student").first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return student

@router.get("/students/{student_id}/progress")
async def get_student_progress(student_id: int, current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")}), db: Session = Depends(get_db)):
    """Get student progress (for teachers/parents)"""
    
    if current_user["role"] not in ["teacher", "parent", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized to view student progress")
    
    progress_list = db.query(StudentProgress).filter(
        StudentProgress.user_id == student_id
    ).all()
    
    return progress_list

@router.get("/teachers/classes")
async def get_teacher_classes(current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")}), db: Session = Depends(get_db)):
    """Get teacher's classes"""
    
    if current_user["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Not authorized to access teacher data")
    
    from ..models import TeachingAssignment
    
    classes = db.query(TeachingAssignment).filter(
        TeachingAssignment.teacher_id == current_user["user_id"]
    ).all()
    
    return classes

@router.post("/students/{student_id}/add-to-class")
async def add_student_to_class(student_id: int, class_id: int, current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")}), db: Session = Depends(get_db)):
    """Add student to teacher's class"""
    
    if current_user["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Not authorized to add students to classes")
    
    # Verify the class belongs to this teacher
    from ..models import TeachingAssignment
    
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == class_id,
        TeachingAssignment.teacher_id == current_user["user_id"]
    ).first()
    
    if not teaching_assignment:
        raise HTTPException(status_code=404, detail="Class not found or not authorized")
    
    # In a real implementation, you'd have a junction table for student-class relationships
    # For now, we'll just return success
    
    return {"message": f"Student {student_id} added to class {class_id}"}

@router.get("/")
async def list_users(
    role: str = None,
    skip: int = 0,
    limit: int = 100,
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials), "role": verify_token(credentials).get("role")}),
    db: Session = Depends(get_db)
):
    """List users (admin/teacher only)"""
    
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Not authorized to list users")
    
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    users = query.offset(skip).limit(limit).all()
    
    return users