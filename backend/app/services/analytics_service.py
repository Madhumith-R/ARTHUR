"""Analytics Service - Weakness mapping and remedial content generation."""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from collections import defaultdict
import json

from app.models import (
    AnalyticsResult, Assessment, LearningUnit, Lesson,
    Feedback, LearnerProfile, Module, Course
)
from app.llm.ollama_client import ollama_client, TaskType


class AnalyticsService:
    """Service for learning analytics, weakness detection, and remedial content."""
    
    @staticmethod
    async def analyze_assessment_results(
        db: Session,
        learner_id: int,
        assessment_id: int
    ) -> Dict[str, Any]:
        """Analyze assessment results to identify weak areas."""
        
        # Get assessment results
        results = db.query(AnalyticsResult).filter(
            AnalyticsResult.learner_id == learner_id,
            AnalyticsResult.assessment_id == assessment_id
        ).first()
        
        if not results:
            return {"success": False, "error": "No results found"}
        
        # Get assessment details
        assessment = db.query(Assessment).filter(
            Assessment.id == assessment_id
        ).first()
        
        if not assessment:
            return {"success": False, "error": "Assessment not found"}
        
        # Parse questions data
        try:
            questions_data = json.loads(assessment.questions_data) if isinstance(
                assessment.questions_data, str
            ) else assessment.questions_data
        except:
            questions_data = {}
        
        # Identify weak areas
        weak_areas = []
        strong_areas = []
        
        if results.weakness_areas:
            weak_areas = json.loads(results.weakness_areas) if isinstance(
                results.weakness_areas, str
            ) else results.weakness_areas
        
        score = results.score or 0
        
        # Categorize performance
        if score >= 80:
            performance_level = "excellent"
        elif score >= 70:
            performance_level = "good"
        elif score >= 50:
            performance_level = "needs_improvement"
        else:
            performance_level = "struggling"
        
        return {
            "success": True,
            "learner_id": learner_id,
            "assessment_id": assessment_id,
            "score": score,
            "performance_level": performance_level,
            "weak_areas": weak_areas,
            "strong_areas": strong_areas,
            "recommendations": AnalyticsService._get_recommendations(
                performance_level, weak_areas
            )
        }
    
    @staticmethod
    def _get_recommendations(
        performance_level: str,
        weak_areas: List[str]
    ) -> List[str]:
        """Generate recommendations based on performance."""
        
        recommendations = []
        
        if performance_level == "struggling":
            recommendations.append("Consider reviewing foundational concepts")
            recommendations.append("Seek one-on-one mentoring support")
            recommendations.append("Break down complex topics into smaller chunks")
        elif performance_level == "needs_improvement":
            recommendations.append("Focus on weak areas identified")
            recommendations.append("Complete additional practice exercises")
        elif performance_level == "good":
            recommendations.append("Review weak areas to strengthen understanding")
            recommendations.append("Challenge yourself with advanced problems")
        else:
            recommendations.append("Excellent work! Consider helping peers")
            recommendations.append("Explore advanced topics in this area")
        
        if weak_areas:
            recommendations.append(f"Focus specifically on: {', '.join(weak_areas[:3])}")
        
        return recommendations
    
    @staticmethod
    async def generate_remedial_content(
        db: Session,
        learner_id: int,
        weak_concepts: List[str],
        difficulty_level: str = "beginner"
    ) -> Dict[str, Any]:
        """Generate remedial learning content for weak areas."""
        
        remedial_content = []
        
        for concept in weak_concepts:
            prompt = f"""Create remedial learning content for the concept: "{concept}"

Target Audience: Learners who struggled with this concept
Difficulty Level: {difficulty_level}

Provide:
1. **Simplified Explanation**: Break down the concept into simpler terms
2. **Visual Analogy**: Provide a real-world analogy or metaphor
3. **Step-by-Step Example**: Walk through a simple example
4. **Common Mistakes**: Highlight typical errors and how to avoid them
5. **Practice Exercise**: One simple exercise with solution
6. **Encouragement**: Motivational tip for learners

Make it encouraging, clear, and accessible."""

            result = await ollama_client.generate(
                prompt=prompt,
                task_type=TaskType.CONCEPTUAL,
                content_type=concept,
                temperature=0.7,
                max_tokens=2000
            )
            
            if result["success"]:
                remedial_content.append({
                    "concept": concept,
                    "content": result["response"],
                    "generated_at": datetime.utcnow().isoformat()
                })
        
        # Store remedial content
        profile = db.query(LearnerProfile).filter(
            LearnerProfile.learner_id == learner_id
        ).first()
        
        if profile:
            if profile.metadata:
                metadata = json.loads(profile.metadata) if isinstance(
                    profile.metadata, str
                ) else profile.metadata
            else:
                metadata = {}
            
            if "remedial_content" not in metadata:
                metadata["remedial_content"] = []
            
            metadata["remedial_content"].extend(remedial_content)
            profile.metadata = json.dumps(metadata)
            db.commit()
        
        return {
            "success": True,
            "learner_id": learner_id,
            "concepts_covered": len(remedial_content),
            "remedial_content": remedial_content
        }
    
    @staticmethod
    async def create_progress_report(
        db: Session,
        learner_id: int,
        course_id: int,
        time_period_days: int = 30
    ) -> Dict[str, Any]:
        """Generate comprehensive progress report for a learner."""
        
        # Get time range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=time_period_days)
        
        # Get all analytics results in time period
        results = db.query(AnalyticsResult).filter(
            AnalyticsResult.learner_id == learner_id,
            AnalyticsResult.completed_at >= start_date,
            AnalyticsResult.completed_at <= end_date
        ).all()
        
        if not results:
            return {
                "success": True,
                "message": "No activity in selected time period",
                "learner_id": learner_id,
                "time_period_days": time_period_days
            }
        
        # Calculate statistics
        total_assessments = len(results)
        avg_score = sum(r.score or 0 for r in results) / total_assessments
        avg_time = sum(r.time_spent_minutes or 0 for r in results) / total_assessments
        
        # Track weak areas
        all_weak_areas = defaultdict(int)
        for result in results:
            if result.weakness_areas:
                areas = json.loads(result.weakness_areas) if isinstance(
                    result.weakness_areas, str
                ) else result.weakness_areas
                for area in areas:
                    all_weak_areas[area] += 1
        
        # Sort weak areas by frequency
        top_weak_areas = sorted(
            all_weak_areas.items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        # Calculate trend
        if len(results) >= 3:
            recent_scores = [r.score or 0 for r in sorted(
                results, key=lambda x: x.completed_at or datetime.now()
            )[-3:]]
            trend = "improving" if recent_scores[-1] > recent_scores[0] else \
                   "declining" if recent_scores[-1] < recent_scores[0] else "stable"
        else:
            trend = "insufficient_data"
        
        # Generate insights using LLM
        prompt = f"""Analyze the following learner performance data and provide insights:

Time Period: {time_period_days} days
Total Assessments: {total_assessments}
Average Score: {avg_score:.1f}%
Average Time per Assessment: {avg_time:.0f} minutes
Performance Trend: {trend}
Top Weak Areas: {', '.join([area for area, count in top_weak_areas])}

Provide:
1. Performance Summary (2-3 sentences)
2. Key Strengths (2-3 points)
3. Areas for Improvement (2-3 points)
4. Actionable Recommendations (3-4 specific steps)
5. Motivational Message

Be encouraging and constructive."""

        insights_result = await ollama_client.generate(
            prompt=prompt,
            task_type=TaskType.CONCEPTUAL,
            content_type="progress_analysis",
            temperature=0.6,
            max_tokens=1000
        )
        
        return {
            "success": True,
            "learner_id": learner_id,
            "course_id": course_id,
            "time_period_days": time_period_days,
            "statistics": {
                "total_assessments": total_assessments,
                "average_score": round(avg_score, 2),
                "average_time_minutes": round(avg_time, 2),
                "trend": trend
            },
            "weak_areas": [{"concept": area, "frequency": count} for area, count in top_weak_areas],
            "insights": insights_result.get("response", ""),
            "generated_at": datetime.utcnow().isoformat()
        }
    
    @staticmethod
    async def compare_learner_performance(
        db: Session,
        learner_id: int,
        course_id: int
    ) -> Dict[str, Any]:
        """Compare learner performance against course averages."""
        
        # Get learner's results
        learner_results = db.query(AnalyticsResult).filter(
            AnalyticsResult.learner_id == learner_id
        ).all()
        
        if not learner_results:
            return {"success": False, "error": "No results found for learner"}
        
        learner_avg = sum(r.score or 0 for r in learner_results) / len(learner_results)
        
        # Get all results for course
        from app.models import User
        all_results = db.query(AnalyticsResult).join(
            Assessment
        ).join(
            LearningUnit
        ).join(
            Module
        ).filter(
            Module.course_id == course_id
        ).all()
        
        if not all_results:
            return {
                "success": True,
                "learner_score": learner_avg,
                "comparison": "insufficient_data"
            }
        
        course_avg = sum(r.score or 0 for r in all_results) / len(all_results)
        
        # Calculate percentile
        all_scores = [r.score or 0 for r in all_results]
        learner_percentile = sum(1 for score in all_scores if score <= learner_avg) / len(all_scores) * 100
        
        # Determine standing
        if learner_percentile >= 90:
            standing = "top_performer"
        elif learner_percentile >= 70:
            standing = "above_average"
        elif learner_percentile >= 30:
            standing = "average"
        else:
            standing = "needs_support"
        
        return {
            "success": True,
            "learner_id": learner_id,
            "course_id": course_id,
            "learner_average": round(learner_avg, 2),
            "course_average": round(course_avg, 2),
            "percentile": round(learner_percentile, 2),
            "standing": standing,
            "total_learners": len(set(r.learner_id for r in all_results))
        }
    
    @staticmethod
    async def identify_at_risk_learners(
        db: Session,
        course_id: int,
        threshold_score: float = 50.0
    ) -> List[Dict[str, Any]]:
        """Identify learners at risk of falling behind."""
        
        # Get all learning units for course
        modules = db.query(Module).filter(Module.course_id == course_id).all()
        
        at_risk_learners = []
        
        for module in modules:
            units = db.query(LearningUnit).filter(
                LearningUnit.module_id == module.id
            ).all()
            
            for unit in units:
                # Get all assessments for unit
                assessments = db.query(Assessment).filter(
                    Assessment.learning_unit_id == unit.id
                ).all()
                
                for assessment in assessments:
                    # Get results
                    results = db.query(AnalyticsResult).filter(
                        AnalyticsResult.assessment_id == assessment.id,
                        AnalyticsResult.score < threshold_score
                    ).all()
                    
                    for result in results:
                        at_risk_learners.append({
                            "learner_id": result.learner_id,
                            "unit_title": unit.title,
                            "score": result.score,
                            "weak_areas": json.loads(result.weakness_areas) if result.weakness_areas else [],
                            "time_spent": result.time_spent_minutes
                        })
        
        # Group by learner
        from itertools import groupby
        grouped = {}
        for item in sorted(at_risk_learners, key=lambda x: x["learner_id"]):
            learner_id = item["learner_id"]
            if learner_id not in grouped:
                grouped[learner_id] = []
            grouped[learner_id].append(item)
        
        summary = [
            {
                "learner_id": learner_id,
                "struggling_units": len(items),
                "average_score": sum(i["score"] for i in items) / len(items),
                "details": items
            }
            for learner_id, items in grouped.items()
        ]
        
        return sorted(summary, key=lambda x: x["average_score"])
