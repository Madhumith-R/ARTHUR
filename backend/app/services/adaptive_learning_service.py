"""Adaptive Learning Engine - Real-time difficulty adjustment and personalized learning paths."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from collections import defaultdict
import json

from app.models import (
    AdaptivePath, LearnerProfile, Assessment, Lesson, 
    LearningUnit, Feedback, AnalyticsResult
)
from app.llm.ollama_client import ollama_client, TaskType


class AdaptiveLearningEngine:
    """Service for adaptive learning and personalized path generation."""
    
    # Mastery thresholds
    MASTERY_THRESHOLD = 0.80  # 80% for mastery
    STRUGGLING_THRESHOLD = 0.50  # Below 50% indicates struggle
    
    # Spaced repetition intervals (in days)
    SPACED_REPETITION_INTERVALS = [1, 3, 7, 14, 30, 60]
    
    @staticmethod
    async def calculate_mastery_level(
        db: Session,
        learner_id: int,
        learning_unit_id: int
    ) -> float:
        """Calculate learner's mastery level for a learning unit."""
        # Get all assessment results for this unit
        analytics = db.query(AnalyticsResult).filter(
            AnalyticsResult.learner_id == learner_id,
            AnalyticsResult.learning_unit_id == learning_unit_id
        ).all()
        
        if not analytics:
            return 0.0
        
        # Weight recent attempts more heavily
        total_weight = 0
        weighted_score = 0
        
        for idx, result in enumerate(sorted(analytics, key=lambda x: x.completed_at or datetime.now())):
            weight = idx + 1  # More recent = higher weight
            score = result.score or 0
            weighted_score += score * weight
            total_weight += weight
        
        mastery = weighted_score / total_weight if total_weight > 0 else 0
        return min(mastery / 100.0, 1.0)  # Normalize to 0-1
    
    @staticmethod
    async def adjust_difficulty(
        db: Session,
        learner_id: int,
        current_unit_id: int,
        performance_score: float
    ) -> Dict[str, Any]:
        """Adjust next lesson difficulty based on performance."""
        # Get learner profile
        profile = db.query(LearnerProfile).filter(
            LearnerProfile.learner_id == learner_id
        ).first()
        
        if not profile:
            return {"recommendation": "continue", "difficulty": "intermediate"}
        
        # Calculate mastery
        mastery = await AdaptiveLearningEngine.calculate_mastery_level(
            db, learner_id, current_unit_id
        )
        
        # Determine recommendation
        if mastery >= AdaptiveLearningEngine.MASTERY_THRESHOLD:
            recommendation = "advance"
            new_difficulty = AdaptiveLearningEngine._increase_difficulty(profile.current_level)
        elif mastery < AdaptiveLearningEngine.STRUGGLING_THRESHOLD:
            recommendation = "remedial"
            new_difficulty = AdaptiveLearningEngine._decrease_difficulty(profile.current_level)
        else:
            recommendation = "continue"
            new_difficulty = profile.current_level
        
        # Update profile
        profile.current_level = new_difficulty
        if profile.performance_history:
            history = json.loads(profile.performance_history)
        else:
            history = []
        
        history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "unit_id": current_unit_id,
            "mastery": mastery,
            "recommendation": recommendation
        })
        profile.performance_history = json.dumps(history[-50:])  # Keep last 50
        
        db.commit()
        
        return {
            "recommendation": recommendation,
            "difficulty": new_difficulty,
            "mastery_level": mastery,
            "message": AdaptiveLearningEngine._get_feedback_message(recommendation, mastery)
        }
    
    @staticmethod
    def _increase_difficulty(current: str) -> str:
        """Increase difficulty level."""
        levels = ["beginner", "intermediate", "advanced", "expert"]
        try:
            idx = levels.index(current)
            return levels[min(idx + 1, len(levels) - 1)]
        except ValueError:
            return "intermediate"
    
    @staticmethod
    def _decrease_difficulty(current: str) -> str:
        """Decrease difficulty level."""
        levels = ["beginner", "intermediate", "advanced", "expert"]
        try:
            idx = levels.index(current)
            return levels[max(idx - 1, 0)]
        except ValueError:
            return "beginner"
    
    @staticmethod
    def _get_feedback_message(recommendation: str, mastery: float) -> str:
        """Generate encouraging feedback message."""
        if recommendation == "advance":
            return f"Excellent work! You've mastered this concept ({mastery*100:.0f}%). Ready for the next challenge!"
        elif recommendation == "remedial":
            return f"Let's review this topic together. Everyone learns at their own pace - you've got this!"
        else:
            return f"Good progress ({mastery*100:.0f}%)! Keep practicing to build confidence."
    
    @staticmethod
    async def generate_personalized_path(
        db: Session,
        learner_id: int,
        course_id: int,
        goals: List[str] = None
    ) -> AdaptivePath:
        """Generate personalized learning path based on profile and performance."""
        # Get learner profile
        profile = db.query(LearnerProfile).filter(
            LearnerProfile.learner_id == learner_id
        ).first()
        
        if not profile:
            raise ValueError("Learner profile not found")
        
        # Get all learning units in course
        from app.models import Module
        modules = db.query(Module).filter(Module.course_id == course_id).all()
        
        all_units = []
        for module in modules:
            units = db.query(LearningUnit).filter(
                LearningUnit.module_id == module.id
            ).order_by(LearningUnit.sequence_order).all()
            all_units.extend(units)
        
        # Calculate mastery for each unit
        unit_mastery = {}
        for unit in all_units:
            mastery = await AdaptiveLearningEngine.calculate_mastery_level(
                db, learner_id, unit.id
            )
            unit_mastery[unit.id] = mastery
        
        # Build personalized path
        path_sequence = []
        remedial_units = []
        
        for unit in all_units:
            mastery = unit_mastery.get(unit.id, 0)
            
            if mastery < AdaptiveLearningEngine.STRUGGLING_THRESHOLD:
                # Needs remedial work
                remedial_units.append(unit.id)
                path_sequence.append({
                    "unit_id": unit.id,
                    "unit_title": unit.title,
                    "recommended_approach": "remedial_review",
                    "mastery_level": mastery,
                    "estimated_time_minutes": unit.duration_minutes * 1.5
                })
            elif mastery < AdaptiveLearningEngine.MASTERY_THRESHOLD:
                # Continue practice
                path_sequence.append({
                    "unit_id": unit.id,
                    "unit_title": unit.title,
                    "recommended_approach": "practice",
                    "mastery_level": mastery,
                    "estimated_time_minutes": unit.duration_minutes
                })
            else:
                # Mastered - optional review
                path_sequence.append({
                    "unit_id": unit.id,
                    "unit_title": unit.title,
                    "recommended_approach": "optional_review",
                    "mastery_level": mastery,
                    "estimated_time_minutes": unit.duration_minutes * 0.5
                })
        
        # Generate LLM-powered recommendations
        prompt = f"""Generate personalized learning recommendations for a learner with the following profile:

Skill Level: {profile.skill_level}
Learning Preference: {profile.learning_preference}
Learning Pace: {profile.learning_pace}
Goals: {', '.join(goals) if goals else 'Complete the course'}

Performance Summary:
- Total Units: {len(all_units)}
- Needs Remedial Work: {len(remedial_units)}
- Average Mastery: {sum(unit_mastery.values()) / len(unit_mastery) * 100:.1f}%

Provide:
1. Specific study strategies for this learner
2. Time management recommendations
3. Focus areas based on learning gaps
4. Motivational tips aligned with their learning style

Format as actionable advice."""

        result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type="learning_recommendations",
            temperature=0.7,
            max_tokens=1000
        )
        
        # Create adaptive path record
        adaptive_path = AdaptivePath(
            learner_id=learner_id,
            course_id=course_id,
            path_sequence=json.dumps(path_sequence),
            predicted_completion_date=datetime.utcnow() + timedelta(
                minutes=sum(step["estimated_time_minutes"] for step in path_sequence)
            ),
            struggle_points=json.dumps(remedial_units),
            recommendations=result.get("response", "Continue with the personalized path"),
            metadata={
                "total_units": len(all_units),
                "remedial_count": len(remedial_units),
                "avg_mastery": sum(unit_mastery.values()) / len(unit_mastery) if unit_mastery else 0,
                "goals": goals
            }
        )
        
        db.add(adaptive_path)
        db.commit()
        db.refresh(adaptive_path)
        
        return adaptive_path
    
    @staticmethod
    async def schedule_spaced_repetition(
        db: Session,
        learner_id: int,
        learning_unit_id: int,
        current_interval_index: int = 0
    ) -> Dict[str, Any]:
        """Schedule spaced repetition for a learning unit."""
        # Get mastery level
        mastery = await AdaptiveLearningEngine.calculate_mastery_level(
            db, learner_id, learning_unit_id
        )
        
        # If mastery is low, reset interval
        if mastery < 0.7:
            current_interval_index = 0
        else:
            # Progress to next interval
            current_interval_index = min(
                current_interval_index + 1,
                len(AdaptiveLearningEngine.SPACED_REPETITION_INTERVALS) - 1
            )
        
        # Calculate next review date
        days_until_review = AdaptiveLearningEngine.SPACED_REPETITION_INTERVALS[current_interval_index]
        next_review_date = datetime.utcnow() + timedelta(days=days_until_review)
        
        return {
            "learning_unit_id": learning_unit_id,
            "current_mastery": mastery,
            "next_review_date": next_review_date.isoformat(),
            "days_until_review": days_until_review,
            "interval_index": current_interval_index,
            "message": f"Next review scheduled in {days_until_review} day(s)"
        }
    
    @staticmethod
    async def predict_struggle_points(
        db: Session,
        learner_id: int,
        upcoming_unit_id: int
    ) -> Dict[str, Any]:
        """Predict if learner will struggle with upcoming unit."""
        # Get learner profile
        profile = db.query(LearnerProfile).filter(
            LearnerProfile.learner_id == learner_id
        ).first()
        
        if not profile:
            return {"prediction": "unknown", "confidence": 0}
        
        # Get upcoming unit
        unit = db.query(LearningUnit).filter(
            LearningUnit.id == upcoming_unit_id
        ).first()
        
        if not unit:
            return {"prediction": "unknown", "confidence": 0}
        
        # Analyze performance history
        if profile.performance_history:
            history = json.loads(profile.performance_history)
            recent_performance = [h.get("mastery", 0) for h in history[-5:]]
            avg_recent_performance = sum(recent_performance) / len(recent_performance) if recent_performance else 0
        else:
            avg_recent_performance = 0.5
        
        # Factors for prediction
        difficulty_gap = AdaptiveLearningEngine._difficulty_to_numeric(unit.difficulty_level) - \
                        AdaptiveLearningEngine._difficulty_to_numeric(profile.current_level)
        
        # Predict struggle
        struggle_score = 0
        
        if difficulty_gap > 1:
            struggle_score += 0.4
        elif difficulty_gap > 0:
            struggle_score += 0.2
        
        if avg_recent_performance < 0.6:
            struggle_score += 0.3
        
        if profile.learning_pace == "slow" and unit.duration_minutes > 60:
            struggle_score += 0.2
        
        prediction = "likely_struggle" if struggle_score > 0.5 else "likely_success"
        
        return {
            "prediction": prediction,
            "confidence": min(struggle_score, 1.0),
            "factors": {
                "difficulty_gap": difficulty_gap,
                "recent_performance": avg_recent_performance,
                "unit_complexity": unit.difficulty_level
            },
            "recommendations": AdaptiveLearningEngine._get_struggle_recommendations(prediction, unit)
        }
    
    @staticmethod
    def _difficulty_to_numeric(difficulty: str) -> int:
        """Convert difficulty string to numeric value."""
        mapping = {"beginner": 1, "intermediate": 2, "advanced": 3, "expert": 4}
        return mapping.get(difficulty, 2)
    
    @staticmethod
    def _get_struggle_recommendations(prediction: str, unit: LearningUnit) -> List[str]:
        """Get recommendations based on struggle prediction."""
        if prediction == "likely_struggle":
            return [
                f"Review prerequisites before starting '{unit.title}'",
                "Consider breaking this unit into smaller study sessions",
                "Seek mentor support for this challenging topic",
                "Use additional practice resources",
                "Allow extra time for this unit"
            ]
        else:
            return [
                "You're well-prepared for this unit",
                "Maintain your current learning pace",
                "Challenge yourself with advanced exercises"
            ]
