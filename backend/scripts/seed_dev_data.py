"""Seed development data for local testing and UI demos.

Run from backend directory:
    python scripts/seed_dev_data.py
"""
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base, engine, SessionLocal
from app.models import (
    AdaptivePath,
    AnalyticsResult,
    Assessment,
    BloomLevel,
    CognitiveLoadMetric,
    Course,
    LearnerProfile,
    LearningUnit,
    Lesson,
    LessonType,
    Module,
    User,
    UserRole,
)


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Instructor
        instructor = db.query(User).filter(User.email == "instructor@demo.local").first()
        if not instructor:
            instructor = User(
                email="instructor@demo.local",
                username="instructor_demo",
                hashed_password="dev-only-password",
                role=UserRole.INSTRUCTOR,
                is_active=True,
            )
            db.add(instructor)
            db.flush()

        # Learner
        learner = db.query(User).filter(User.email == "learner@demo.local").first()
        if not learner:
            learner = User(
                email="learner@demo.local",
                username="learner_demo",
                hashed_password="dev-only-password",
                role=UserRole.LEARNER,
                is_active=True,
            )
            db.add(learner)
            db.flush()

        # Course
        course = db.query(Course).filter(Course.title == "Python Foundations (Demo)").first()
        if not course:
            course = Course(
                title="Python Foundations (Demo)",
                description="Hands-on introduction to Python programming fundamentals.",
                target_audience="Beginners",
                skill_level="beginner",
                goals=["Write basic Python code", "Understand functions", "Work with data structures"],
                instructor_id=instructor.id,
                is_published=True,
            )
            db.add(course)
            db.flush()

        # Module
        module = (
            db.query(Module)
            .filter(Module.course_id == course.id, Module.title == "Core Concepts")
            .first()
        )
        if not module:
            module = Module(
                course_id=course.id,
                title="Core Concepts",
                description="Essential syntax and control flow.",
                mastery_level="beginner",
                estimated_duration=120,
                order_index=1,
            )
            db.add(module)
            db.flush()

        # Learning Unit
        unit = (
            db.query(LearningUnit)
            .filter(LearningUnit.module_id == module.id, LearningUnit.title == "Functions and Conditions")
            .first()
        )
        if not unit:
            unit = LearningUnit(
                module_id=module.id,
                title="Functions and Conditions",
                description="Use conditional logic and reusable functions.",
                learning_outcomes=[
                    "Write functions with parameters",
                    "Use if/elif/else logic",
                    "Return values from functions",
                ],
                learner_objectives=["Create reusable blocks", "Debug conditional branches"],
                learner_journey=["Understand syntax", "Apply in examples", "Build mini exercises"],
                prerequisites=["Variables", "Basic Python syntax"],
                complexity_level=0.4,
                bloom_level=BloomLevel.APPLY,
                order_index=1,
            )
            db.add(unit)
            db.flush()

        # Lesson
        lesson = db.query(Lesson).filter(Lesson.learning_unit_id == unit.id).first()
        if not lesson:
            lesson = Lesson(
                learning_unit_id=unit.id,
                lesson_type=LessonType.SELF_LEARNING,
                title="Functions and Conditions - Guided Lesson",
                content="## Functions and Conditions\n\nThis is sample seeded lesson content.",
                concept_explanation="Functions encapsulate reusable behavior; conditions branch logic.",
                examples=[{"code": "def add(a, b): return a + b"}, {"code": "if x > 0: print('positive')"}],
                engagement_hooks=["What happens if this input changes?"],
                reflection_prompts=["Where can you refactor repetition into a function?"],
                estimated_time=30,
                regeneration_count=0,
            )
            db.add(lesson)
            db.flush()

        # Assessment
        assessment = db.query(Assessment).filter(Assessment.learning_unit_id == unit.id).first()
        if not assessment:
            assessment = Assessment(
                learning_unit_id=unit.id,
                title="Functions and Conditions Quiz",
                assessment_type="quiz",
                questions=[
                    {"question": "What does a function return by default?", "answer": "None"},
                    {"question": "Which keyword creates a branch?", "answer": "if"},
                ],
                bloom_levels=["remember", "apply"],
                difficulty_score=0.45,
            )
            db.add(assessment)
            db.flush()

        # Learner profile
        profile = db.query(LearnerProfile).filter(LearnerProfile.user_id == learner.id).first()
        if not profile:
            profile = LearnerProfile(
                user_id=learner.id,
                skill_level="beginner",
                learning_preference="hands-on",
                context="student",
                learning_pace="moderate",
                goal_orientation="mastery",
                locale="en-US",
                cultural_context="global",
                performance_history=[{"unit": unit.id, "score": 62, "ts": datetime.utcnow().isoformat()}],
            )
            db.add(profile)
            db.flush()

        # Analytics result
        analytics = (
            db.query(AnalyticsResult)
            .filter(AnalyticsResult.assessment_id == assessment.id, AnalyticsResult.user_id == learner.id)
            .first()
        )
        if not analytics:
            analytics = AnalyticsResult(
                assessment_id=assessment.id,
                user_id=learner.id,
                weak_areas=["Function parameters", "Nested conditionals"],
                misunderstood_concepts=["Return flow"],
                remedial_content=["Review function anatomy", "Practice branch tracing"],
                performance_score=62.0,
            )
            db.add(analytics)

        # Adaptive path
        adaptive_path = db.query(AdaptivePath).filter(AdaptivePath.learner_profile_id == profile.id).first()
        if not adaptive_path:
            adaptive_path = AdaptivePath(
                learner_profile_id=profile.id,
                current_mastery={"overall": 0.62},
                recommended_next=[unit.id],
                difficulty_adjustments=[{"from": "beginner", "to": "beginner"}],
                spaced_repetition_schedule=[{"unit": unit.id, "next_review_days": 3}],
            )
            db.add(adaptive_path)

        # Cognitive metric
        metric = db.query(CognitiveLoadMetric).filter(CognitiveLoadMetric.learning_unit_id == unit.id).first()
        if not metric:
            metric = CognitiveLoadMetric(
                learning_unit_id=unit.id,
                complexity_score=0.45,
                abstraction_jumps=2,
                recommended_split=False,
                mentor_led_recommended=False,
                pacing_suggestions={"tip": "Pause after each branch example."},
            )
            db.add(metric)

        db.commit()
        print("Seed complete: demo instructor, learner, course, unit, lesson, assessment, analytics, and adaptive path created.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
