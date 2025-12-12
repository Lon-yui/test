"""
Analytics router for providing insights and reporting
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

from ..database import get_db
from ..models import (
    User, Attempt, Question, StudentProgress, HomeworkAssignment,
    Submission, TeachingAssignment, Subject, DifficultyLevel
)
from ..schemas import StudentAnalytics, TeacherAnalytics, ProgressAnalytics
from .auth import verify_token

router = APIRouter()

def get_current_user_id(credentials):
    """Extract user ID from token"""
    payload = verify_token(credentials)
    return int(payload["sub"])

@router.get("/student/me", response_model=StudentAnalytics)
async def get_my_analytics(
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get comprehensive analytics for current student"""
    
    user_id = current_user["user_id"]
    
    # Get overall statistics
    total_attempts = db.query(func.count(Attempt.id)).filter(Attempt.user_id == user_id).scalar()
    correct_attempts = db.query(func.count(Attempt.id)).filter(
        and_(Attempt.user_id == user_id, Attempt.is_correct == True)
    ).scalar()
    
    # Get recent activity (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_activity = db.query(Attempt).filter(
        Attempt.user_id == user_id,
        Attempt.created_at >= thirty_days_ago
    ).order_by(desc(Attempt.created_at)).limit(20).all()
    
    # Get subject-wise performance
    subject_performance = db.query(
        Question.subject,
        func.count(Attempt.id).label('total_attempts'),
        func.sum(func.case([(Attempt.is_correct == True, 1)], else_=0)).label('correct_attempts'),
        func.avg(Attempt.score).label('avg_score'),
        func.avg(Attempt.time_taken).label('avg_time')
    ).join(Question, Attempt.question_id == Question.id).filter(
        Attempt.user_id == user_id
    ).group_by(Question.subject).all()
    
    subject_wise_performance = []
    for subject, total, correct, avg_score, avg_time in subject_performance:
        accuracy = (correct / total * 100) if total > 0 else 0
        subject_wise_performance.append({
            "subject": subject,
            "total_questions": total,
            "correct_answers": correct,
            "accuracy_rate": round(accuracy, 2),
            "average_score": round(avg_score or 0, 2),
            "average_time": round(avg_time or 0, 2),
            "trend": "improving" if accuracy > 70 else "needs_attention"
        })
    
    # Get recent activity data
    recent_activity_data = []
    for attempt in recent_activity:
        question = db.query(Question).filter(Question.id == attempt.question_id).first()
        if question:
            recent_activity_data.append({
                "subject": question.subject,
                "topic": question.topic,
                "difficulty": question.difficulty_level,
                "score": attempt.score,
                "is_correct": attempt.is_correct,
                "time_spent": attempt.time_taken,
                "attempted_at": attempt.created_at.isoformat()
            })
    
    # Get AI recommendations (simplified)
    from ..models import AIRecommendation
    recommendations = db.query(AIRecommendation).filter(
        AIRecommendation.user_id == user_id,
        AIRecommendation.is_read == False
    ).limit(5).all()
    
    return {
        "user_id": user_id,
        "overall_stats": {
            "total_questions_attempted": total_attempts or 0,
            "correct_answers": correct_attempts or 0,
            "overall_accuracy": round((correct_attempts / total_attempts * 100) if total_attempts > 0 else 0, 2),
            "study_streak": 7,  # Would calculate from actual data
            "total_time_spent": 1200,  # Would sum from attempts
            "preferred_subjects": [subject.subject for subject in subject_performance[:3]]
        },
        "subject_wise_performance": subject_wise_performance,
        "recent_activity": recent_activity_data,
        "recommendations": [
            {
                "type": rec.recommendation_type,
                "text": rec.recommendation_text,
                "priority": rec.priority,
                "subject": rec.subject,
                "topic": rec.topic
            }
            for rec in recommendations
        ]
    }

@router.get("/teacher/me", response_model=TeacherAnalytics)
async def get_teacher_analytics(
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get analytics for current teacher"""
    
    user_id = current_user["user_id"]
    
    # Check if user is a teacher
    user = db.query(User).filter(User.id == user_id).first()
    if user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can access teacher analytics")
    
    # Get teacher's classes
    classes = db.query(TeachingAssignment).filter(
        TeachingAssignment.teacher_id == user_id
    ).all()
    
    total_classes = len(classes)
    total_students = sum(cls.student_count for cls in classes)
    
    # Get homework assignment statistics
    assignment_stats = db.query(
        func.count(HomeworkAssignment.id).label('total_assignments'),
        func.count(Submission.id).label('total_submissions'),
        func.avg(Submission.score).label('avg_score')
    ).join(
        TeachingAssignment, HomeworkAssignment.teaching_assignment_id == TeachingAssignment.id
    ).join(
        Submission, HomeworkAssignment.id == Submission.assignment_id
    ).filter(
        TeachingAssignment.teacher_id == user_id
    ).first()
    
    # Get class performance data
    class_performance = []
    for cls in classes:
        # Get average score for this class
        class_scores = db.query(Submission.score).join(
            HomeworkAssignment, Submission.assignment_id == HomeworkAssignment.id
        ).filter(
            HomeworkAssignment.teaching_assignment_id == cls.id
        ).all()
        
        avg_score = sum(score[0] for score in class_scores if score[0] is not None) / len(class_scores) if class_scores else 0
        
        class_performance.append({
            "class_id": cls.id,
            "class_name": cls.class_name,
            "subject": cls.subject,
            "student_count": cls.student_count,
            "average_score": round(avg_score, 2),
            "assignment_count": db.query(HomeworkAssignment).filter(
                HomeworkAssignment.teaching_assignment_id == cls.id
            ).count()
        })
    
    return {
        "teacher_id": user_id,
        "total_classes": total_classes,
        "total_students": total_students,
        "assignment_stats": {
            "total_assignments": assignment_stats.total_assignments or 0,
            "total_submissions": assignment_stats.total_submissions or 0,
            "average_score": round(assignment_stats.avg_score or 0, 2),
            "completion_rate": 85.5  # Would calculate based on submissions vs enrollments
        },
        "class_performance": class_performance,
        "recent_activity": [
            {
                "action": "assignment_created",
                "details": "Mathematics Practice Set 1",
                "timestamp": (datetime.utcnow() - timedelta(days=1)).isoformat()
            }
        ]
    }

@router.get("/progress/{user_id}")
async def get_student_progress_analytics(
    user_id: int,
    subject: Optional[Subject] = None,
    topic: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get detailed progress analytics for a student"""
    
    # Check permissions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "parent", "admin"] and current_user["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this student's progress")
    
    # Get progress data
    query = db.query(StudentProgress).filter(StudentProgress.user_id == user_id)
    
    if subject:
        query = query.filter(StudentProgress.subject == subject)
    if topic:
        query = query.filter(StudentProgress.topic.contains(topic))
    
    progress_data = query.all()
    
    analytics = []
    for progress in progress_data:
        # Calculate improvement trend
        accuracy_rate = (progress.correct_answers / progress.total_questions_attempted * 100) if progress.total_questions_attempted > 0 else 0
        
        # Get recent performance for trend analysis
        recent_attempts = db.query(Attempt).join(Question).filter(
            Attempt.user_id == user_id,
            Question.subject == progress.subject,
            Question.topic == progress.topic,
            Attempt.created_at >= datetime.utcnow() - timedelta(days=7)
        ).all()
        
        recent_accuracy = 0
        if recent_attempts:
            recent_correct = sum(1 for a in recent_attempts if a.is_correct)
            recent_accuracy = (recent_correct / len(recent_attempts)) * 100
        
        # Determine trend
        if recent_accuracy > accuracy_rate + 10:
            trend = "improving"
        elif recent_accuracy < accuracy_rate - 10:
            trend = "declining"
        else:
            trend = "stable"
        
        analytics.append({
            "subject": progress.subject,
            "topic": progress.topic,
            "total_questions": progress.total_questions_attempted,
            "correct_answers": progress.correct_answers,
            "accuracy_rate": round(accuracy_rate, 2),
            "average_score": round(progress.average_score, 2),
            "time_spent": progress.time_spent,
            "strength_score": round(progress.strength_score, 2),
            "weakness_score": round(progress.weakness_score, 2),
            "recommended_difficulty": progress.recommended_difficulty,
            "improvement_trend": trend,
            "last_practice": progress.last_practice.isoformat() if progress.last_practice else None
        })
    
    return analytics

@router.get("/comparison")
async def get_class_comparison(
    class_id: Optional[int] = None,
    subject: Optional[Subject] = None,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get class comparison analytics (teachers only)"""
    
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role != "teacher":
        raise HTTPException(status_code=403, detail="Only teachers can access comparison analytics")
    
    # Get class data
    if class_id:
        classes = db.query(TeachingAssignment).filter(
            TeachingAssignment.id == class_id,
            TeachingAssignment.teacher_id == current_user["user_id"]
        ).all()
    else:
        classes = db.query(TeachingAssignment).filter(
            TeachingAssignment.teacher_id == current_user["user_id"]
        ).all()
    
    comparison_data = []
    
    for cls in classes:
        # Get student performance for this class
        class_attempts = db.query(Attempt).join(Question).join(Submission).filter(
            Submission.assignment_id == HomeworkAssignment.id,
            HomeworkAssignment.teaching_assignment_id == cls.id
        ).all()
        
        if subject:
            class_attempts = [a for a in class_attempts if a.question.subject == subject]
        
        if class_attempts:
            total_attempts = len(class_attempts)
            correct_attempts = sum(1 for a in class_attempts if a.is_correct)
            avg_score = sum(a.score or 0 for a in class_attempts) / total_attempts
            
            comparison_data.append({
                "class_id": cls.id,
                "class_name": cls.class_name,
                "subject": cls.subject,
                "student_count": cls.student_count,
                "total_attempts": total_attempts,
                "accuracy_rate": round((correct_attempts / total_attempts * 100), 2),
                "average_score": round(avg_score, 2),
                "performance_level": "excellent" if avg_score > 85 else "good" if avg_score > 70 else "needs_improvement"
            })
    
    return comparison_data

@router.get("/weakness-analysis")
async def get_weakness_analysis(
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get weakness analysis for a student"""
    
    target_user_id = user_id or current_user["user_id"]
    
    # Check permissions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "parent", "admin"] and current_user["user_id"] != target_user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view weakness analysis")
    
    # Get topics where the student needs improvement (low accuracy)
    weakness_analysis = db.query(
        Question.subject,
        Question.topic,
        func.count(Attempt.id).label('total_attempts'),
        func.sum(func.case([(Attempt.is_correct == True, 1)], else_=0)).label('correct_attempts'),
        func.avg(Attempt.score).label('avg_score')
    ).join(Attempt, Question.id == Attempt.question_id).filter(
        Attempt.user_id == target_user_id
    ).group_by(Question.subject, Question.topic).having(
        func.sum(func.case([(Attempt.is_correct == True, 1)], else_=0)) / func.count(Attempt.id) < 0.6
    ).order_by(desc('avg_score')).all()
    
    analysis_results = []
    for subject, topic, total, correct, avg_score in weakness_analysis:
        accuracy = (correct / total * 100) if total > 0 else 0
        analysis_results.append({
            "subject": subject,
            "topic": topic,
            "accuracy_rate": round(accuracy, 2),
            "total_attempts": total,
            "avg_score": round(avg_score or 0, 2),
            "severity": "high" if accuracy < 40 else "medium" if accuracy < 60 else "low",
            "recommendations": [
                f"Focus on fundamental concepts in {topic}",
                "Practice basic exercises before advanced problems",
                "Review related topics for better understanding"
            ]
        })
    
    return analysis_results

@router.get("/performance-trend")
async def get_performance_trend(
    user_id: Optional[int] = None,
    days: int = 30,
    db: Session = Depends(get_db),
    current_user=Depends(lambda credentials: {"user_id": get_current_user_id(credentials)})
):
    """Get performance trend over time"""
    
    target_user_id = user_id or current_user["user_id"]
    
    # Check permissions
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if user.role not in ["teacher", "parent", "admin"] and current_user["user_id"] != target_user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view performance trend")
    
    # Get attempts from the specified time period
    start_date = datetime.utcnow() - timedelta(days=days)
    attempts = db.query(Attempt).filter(
        Attempt.user_id == target_user_id,
        Attempt.created_at >= start_date
    ).order_by(Attempt.created_at).all()
    
    # Group attempts by day
    trend_data = {}
    for attempt in attempts:
        date_key = attempt.created_at.date().isoformat()
        if date_key not in trend_data:
            trend_data[date_key] = {"total": 0, "correct": 0, "total_score": 0}
        
        trend_data[date_key]["total"] += 1
        if attempt.is_correct:
            trend_data[date_key]["correct"] += 1
        trend_data[date_key]["total_score"] += attempt.score or 0
    
    # Convert to list format
    trend_list = []
    for date, data in sorted(trend_data.items()):
        accuracy = (data["correct"] / data["total"] * 100) if data["total"] > 0 else 0
        avg_score = (data["total_score"] / data["total"]) if data["total"] > 0 else 0
        
        trend_list.append({
            "date": date,
            "accuracy_rate": round(accuracy, 2),
            "average_score": round(avg_score, 2),
            "questions_attempted": data["total"],
            "correct_answers": data["correct"]
        })
    
    return {
        "user_id": target_user_id,
        "period_days": days,
        "trend_data": trend_list,
        "overall_improvement": trend_list[-1]["accuracy_rate"] - trend_list[0]["accuracy_rate"] if len(trend_list) >= 2 else 0
    }