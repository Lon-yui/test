"""
Homework assignment management router for teachers and students
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from ..database import get_db
from ..models import (
    HomeworkAssignment, TeachingAssignment, Submission, User, 
    Question, Attempt, Subject, DifficultyLevel
)
from ..schemas import (
    HomeworkAssignment as HomeworkSchema, HomeworkAssignmentCreate,
    StudentAnalytics, TeacherAnalytics
)
from .auth import verify_token

router = APIRouter()

def get_current_user_id(credentials):
    """Extract user ID from token"""
    payload = verify_token(credentials)
    return int(payload["sub"])

@router.post("/", response_model=HomeworkSchema)
async def create_homework_assignment(
    assignment_data: HomeworkAssignmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Create a new homework assignment (teachers only)"""
    
    # Check if user is a teacher
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can create homework assignments")
    
    # Verify the teaching assignment exists and belongs to this teacher
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment_data.teaching_assignment_id,
        TeachingAssignment.teacher_id == current_user["user_id"]
    ).first()
    
    if not teaching_assignment:
        raise HTTPException(status_code=404, detail="Teaching assignment not found or not authorized")
    
    # Create homework assignment
    db_assignment = HomeworkAssignment(
        teaching_assignment_id=assignment_data.teaching_assignment_id,
        title=assignment_data.title,
        description=assignment_data.description,
        subject=assignment_data.subject,
        topic=assignment_data.topic,
        difficulty_level=assignment_data.difficulty_level,
        question_count=assignment_data.question_count,
        time_limit=assignment_data.time_limit,
        due_date=assignment_data.due_date
    )
    
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    
    return db_assignment

@router.get("/", response_model=List[HomeworkSchema])
async def get_assignments(
    subject: Optional[Subject] = None,
    topic: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get homework assignments"""
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    
    query = db.query(HomeworkAssignment).join(TeachingAssignment)
    
    # Students see assignments for their classes
    if user.role == "student":
        # In a real implementation, you'd filter by student's classes
        # For now, return all active assignments
        query = query.filter(HomeworkAssignment.is_active == True)
    
    # Teachers see their own assignments
    elif user.role == "teacher":
        query = query.filter(TeachingAssignment.teacher_id == current_user["user_id"])
    
    # Parents and admins see all assignments
    if subject:
        query = query.filter(HomeworkAssignment.subject == subject)
    if topic:
        query = query.filter(HomeworkAssignment.topic.contains(topic))
    
    assignments = query.order_by(HomeworkAssignment.created_at.desc()).offset(skip).limit(limit).all()
    
    return assignments

@router.get("/{assignment_id}", response_model=HomeworkSchema)
async def get_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get a specific homework assignment"""
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    
    # Check permissions
    if user.role == "student":
        # Students can only see active assignments
        if not assignment.is_active:
            raise HTTPException(status_code=404, detail="Assignment not found")
    elif user.role == "teacher":
        # Teachers can only see their own assignments
        teaching_assignment = db.query(TeachingAssignment).filter(
            TeachingAssignment.id == assignment.teaching_assignment_id
        ).first()
        if teaching_assignment.teacher_id != current_user["user_id"]:
            raise HTTPException(status_code=403, detail="Not authorized to view this assignment")
    
    return assignment

@router.put("/{assignment_id}", response_model=HomeworkSchema)
async def update_assignment(
    assignment_id: int,
    assignment_update: HomeworkAssignmentCreate,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Update a homework assignment (teachers only)"""
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check if user is the teacher who created this assignment
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment.teaching_assignment_id
    ).first()
    
    if teaching_assignment.teacher_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to update this assignment")
    
    # Update fields
    for field, value in assignment_update.dict(exclude_unset=True).items():
        setattr(assignment, field, value)
    
    db.commit()
    db.refresh(assignment)
    
    return assignment

@router.delete("/{assignment_id}")
async def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Delete a homework assignment (teachers only)"""
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check if user is the teacher who created this assignment
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment.teaching_assignment_id
    ).first()
    
    if teaching_assignment.teacher_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this assignment")
    
    # Check if assignment has submissions
    submissions_count = db.query(Submission).filter(Submission.assignment_id == assignment_id).count()
    if submissions_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete assignment with existing submissions")
    
    db.delete(assignment)
    db.commit()
    
    return {"message": "Assignment deleted successfully"}

@router.post("/{assignment_id}/submit")
async def submit_assignment(
    assignment_id: int,
    submission_data: Dict[str, Any],  # Contains answers, time_taken, etc.
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Submit a homework assignment (students only)"""
    
    # Check if user is a student
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role != "student":
        raise HTTPException(status_code=403, detail="Only students can submit assignments")
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment or not assignment.is_active:
        raise HTTPException(status_code=404, detail="Assignment not found or inactive")
    
    # Check if due date has passed
    if assignment.due_date and assignment.due_date < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Assignment due date has passed")
    
    # Check for existing submission
    existing_submission = db.query(Submission).filter(
        Submission.assignment_id == assignment_id,
        Submission.student_id == current_user["user_id"]
    ).first()
    
    if existing_submission:
        raise HTTPException(status_code=400, detail="Assignment already submitted")
    
    # Get answers and calculate score
    answers = submission_data.get("answers", [])
    time_taken = submission_data.get("time_taken", 0)
    
    # Simple scoring logic - in reality, you'd process all answers
    correct_answers = 0
    total_questions = len(answers)
    
    # For demonstration, assume all answers are correct if they exist
    if answers:
        correct_answers = len(answers)  # This would be actual auto-marking
    
    score = (correct_answers / total_questions * 100) if total_questions > 0 else 0
    
    # Create submission
    submission = Submission(
        assignment_id=assignment_id,
        student_id=current_user["user_id"],
        score=score,
        total_questions=total_questions,
        correct_answers=correct_answers,
        time_taken=time_taken,
        status="submitted",
        submitted_at=datetime.utcnow(),
        graded_at=datetime.utcnow() if score > 0 else None
    )
    
    db.add(submission)
    db.commit()
    db.refresh(submission)
    
    return {
        "message": "Assignment submitted successfully",
        "score": score,
        "total_questions": total_questions,
        "correct_answers": correct_answers
    }

@router.get("/{assignment_id}/submissions")
async def get_assignment_submissions(
    assignment_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get submissions for an assignment (teachers only)"""
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check if user is the teacher who created this assignment
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment.teaching_assignment_id
    ).first()
    
    if teaching_assignment.teacher_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to view submissions")
    
    submissions = db.query(Submission).filter(
        Submission.assignment_id == assignment_id
    ).offset(skip).limit(limit).all()
    
    return submissions

@router.get("/student/{student_id}")
async def get_student_assignments(
    student_id: int,
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get assignments for a specific student (teachers/parents only)"""
    
    if current_user["user_id"] != student_id:
        user = db.query(User).filter(User.id == current_user["user_id"]).first()
        if user.role not in ["teacher", "parent", "admin"]:
            raise HTTPException(status_code=403, detail="Not authorized to view student assignments")
    
    # Get assignments with submission status
    query = db.query(HomeworkAssignment).filter(HomeworkAssignment.is_active == True)
    
    assignments = query.all()
    
    # Get submission status for each assignment
    result = []
    for assignment in assignments:
        submission = db.query(Submission).filter(
            Submission.assignment_id == assignment.id,
            Submission.student_id == student_id
        ).first()
        
        assignment_data = {
            "assignment": assignment,
            "submission_status": "not_submitted" if not submission else submission.status,
            "score": submission.score if submission else None,
            "submitted_at": submission.submitted_at if submission else None,
            "is_overdue": (
                assignment.due_date and 
                assignment.due_date < datetime.utcnow() and 
                not submission
            )
        }
        
        # Filter by status if specified
        if status_filter and assignment_data["submission_status"] != status_filter:
            continue
            
        result.append(assignment_data)
    
    return result

@router.get("/{assignment_id}/analytics")
async def get_assignment_analytics(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get analytics for an assignment (teachers only)"""
    
    assignment = db.query(HomeworkAssignment).filter(HomeworkAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Check if user is the teacher who created this assignment
    teaching_assignment = db.query(TeachingAssignment).filter(
        TeachingAssignment.id == assignment.teaching_assignment_id
    ).first()
    
    if teaching_assignment.teacher_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized to view assignment analytics")
    
    # Get submission statistics
    total_submissions = db.query(func.count(Submission.id)).filter(
        Submission.assignment_id == assignment_id
    ).scalar()
    
    graded_submissions = db.query(func.count(Submission.id)).filter(
        and_(Submission.assignment_id == assignment_id, Submission.status == "graded")
    ).scalar()
    
    average_score = db.query(func.avg(Submission.score)).filter(
        Submission.assignment_id == assignment_id
    ).scalar()
    
    # Get score distribution
    submissions = db.query(Submission).filter(Submission.assignment_id == assignment_id).all()
    score_ranges = {
        "90-100": 0, "80-89": 0, "70-79": 0, "60-69": 0, "0-59": 0
    }
    
    for submission in submissions:
        if submission.score:
            if submission.score >= 90:
                score_ranges["90-100"] += 1
            elif submission.score >= 80:
                score_ranges["80-89"] += 1
            elif submission.score >= 70:
                score_ranges["70-79"] += 1
            elif submission.score >= 60:
                score_ranges["60-69"] += 1
            else:
                score_ranges["0-59"] += 1
    
    return {
        "assignment_id": assignment_id,
        "total_submissions": total_submissions,
        "graded_submissions": graded_submissions,
        "average_score": round(average_score or 0, 2),
        "completion_rate": 0,  # Would calculate based on enrolled students
        "score_distribution": score_ranges,
        "submission_trend": []  # Would track submissions over time
    }