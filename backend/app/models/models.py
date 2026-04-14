"""
SQLAlchemy Data Models
"""
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.database import Base


class UserRole(str, enum.Enum):
    """User role enumeration"""
    INSTRUCTOR = "instructor"
    MENTOR = "mentor"
    LEARNER = "learner"


class LessonType(str, enum.Enum):
    """Lesson type enumeration"""
    SELF_LEARNING = "self_learning"
    MENTOR_LED = "mentor_led"
    CODE_ALONG = "code_along"
    ACTIVITY_BASED = "activity_based"


class BloomLevel(str, enum.Enum):
    """Bloom's Taxonomy levels"""
    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"


class User(Base):
    """User model for instructors, mentors, and learners"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    courses = relationship("Course", back_populates="instructor")
    learner_profiles = relationship("LearnerProfile", back_populates="user")


class Course(Base):
    """Course model"""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    target_audience = Column(String)
    skill_level = Column(String)
    goals = Column(JSON)  # List of course goals
    instructor_id = Column(Integer, ForeignKey("users.id"))
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    instructor = relationship("User", back_populates="courses")
    modules = relationship("Module", back_populates="course", cascade="all, delete-orphan")


class Module(Base):
    """Module model"""
    __tablename__ = "modules"
    
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    mastery_level = Column(String)
    estimated_duration = Column(Integer)  # in minutes
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    course = relationship("Course", back_populates="modules")
    learning_units = relationship("LearningUnit", back_populates="module", cascade="all, delete-orphan")


class LearningUnit(Base):
    """Learning Unit model"""
    __tablename__ = "learning_units"
    
    id = Column(Integer, primary_key=True, index=True)
    module_id = Column(Integer, ForeignKey("modules.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    learning_outcomes = Column(JSON)  # List of measurable outcomes
    learner_objectives = Column(JSON)  # List of objectives
    learner_journey = Column(JSON)  # Ordered list of topics
    prerequisites = Column(JSON)  # List of prerequisite concepts
    complexity_level = Column(Float, default=0.5)  # 0.0 to 1.0
    bloom_level = Column(Enum(BloomLevel))
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    module = relationship("Module", back_populates="learning_units")
    lessons = relationship("Lesson", back_populates="learning_unit", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="learning_unit", cascade="all, delete-orphan")
    cognitive_metrics = relationship("CognitiveLoadMetric", back_populates="learning_unit")


class LearnerProfile(Base):
    """Learner profile for personalization"""
    __tablename__ = "learner_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skill_level = Column(String)  # beginner, intermediate, advanced
    learning_preference = Column(String)  # visual, conceptual, hands-on
    context = Column(String)  # student, professional, switcher
    learning_pace = Column(String)  # slow, moderate, fast
    goal_orientation = Column(String)  # exam, job, mastery
    locale = Column(String, default="en-US")
    cultural_context = Column(String)
    performance_history = Column(JSON)  # Track mastery levels
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="learner_profiles")
    adaptive_paths = relationship("AdaptivePath", back_populates="learner_profile")


class Lesson(Base):
    """Lesson model (multi-modal)"""
    __tablename__ = "lessons"
    
    id = Column(Integer, primary_key=True, index=True)
    learning_unit_id = Column(Integer, ForeignKey("learning_units.id"), nullable=False)
    lesson_type = Column(Enum(LessonType), nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text)  # Generated lesson content
    concept_explanation = Column(Text)
    examples = Column(JSON)  # List of examples
    engagement_hooks = Column(JSON)  # Curiosity hooks, challenges
    reflection_prompts = Column(JSON)
    mindmap_data = Column(JSON)  # Structured mindmap
    slides_data = Column(JSON)  # Slide deck structure
    mentor_script = Column(Text)  # Cinematic script
    estimated_time = Column(Integer)  # in minutes
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    regeneration_count = Column(Integer, default=0)
    
    # Relationships
    learning_unit = relationship("LearningUnit", back_populates="lessons")
    feedbacks = relationship("Feedback", back_populates="lesson", cascade="all, delete-orphan")


class Assessment(Base):
    """Assessment model"""
    __tablename__ = "assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    learning_unit_id = Column(Integer, ForeignKey("learning_units.id"))
    title = Column(String, nullable=False)
    assessment_type = Column(String)  # mcq, subjective, conceptual, scenario-based
    questions = Column(JSON)  # List of questions with metadata
    bloom_levels = Column(JSON)  # Distribution across Bloom's levels
    difficulty_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    learning_unit = relationship("LearningUnit", back_populates="assessments")
    analytics = relationship("AnalyticsResult", back_populates="assessment", cascade="all, delete-orphan")


class Feedback(Base):
    """Feedback model for lessons"""
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    rating = Column(Integer)  # 1-5
    confusion_points = Column(JSON)  # Specific confusion areas
    clarity_rating = Column(Integer)
    depth_preference = Column(String)  # increase, decrease, maintain
    comments = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    lesson = relationship("Lesson", back_populates="feedbacks")


class AnalyticsResult(Base):
    """Analytics results for assessments"""
    __tablename__ = "analytics_results"
    
    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    weak_areas = Column(JSON)  # Identified weak concepts
    misunderstood_concepts = Column(JSON)
    remedial_content = Column(JSON)  # Generated remedial materials
    performance_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    assessment = relationship("Assessment", back_populates="analytics")


class AdaptivePath(Base):
    """Adaptive learning path for personalized progression"""
    __tablename__ = "adaptive_paths"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_profile_id = Column(Integer, ForeignKey("learner_profiles.id"), nullable=False)
    current_mastery = Column(JSON)  # Concept -> mastery level mapping
    recommended_next = Column(JSON)  # Next recommended learning units
    difficulty_adjustments = Column(JSON)  # Track difficulty changes
    spaced_repetition_schedule = Column(JSON)  # Review schedule
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    learner_profile = relationship("LearnerProfile", back_populates="adaptive_paths")


class CognitiveLoadMetric(Base):
    """Cognitive load metrics for learning units"""
    __tablename__ = "cognitive_load_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    learning_unit_id = Column(Integer, ForeignKey("learning_units.id"), nullable=False)
    complexity_score = Column(Float)  # 0.0 to 1.0
    abstraction_jumps = Column(Integer)
    recommended_split = Column(Boolean, default=False)
    mentor_led_recommended = Column(Boolean, default=False)
    pacing_suggestions = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    learning_unit = relationship("LearningUnit", back_populates="cognitive_metrics")
