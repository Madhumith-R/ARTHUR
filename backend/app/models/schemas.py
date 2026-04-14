"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    """User role enumeration"""
    INSTRUCTOR = "instructor"
    MENTOR = "mentor"
    LEARNER = "learner"


class LessonType(str, Enum):
    """Lesson type enumeration"""
    SELF_LEARNING = "self_learning"
    MENTOR_LED = "mentor_led"
    CODE_ALONG = "code_along"
    ACTIVITY_BASED = "activity_based"


class BloomLevel(str, Enum):
    """Bloom's Taxonomy levels"""
    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"


# User Schemas
class UserCreate(BaseModel):
    """Schema for creating a user"""
    email: EmailStr
    username: str
    password: str
    role: UserRole


class UserResponse(BaseModel):
    """Schema for user response"""
    id: int
    email: str
    username: str
    role: UserRole
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Course Schemas
class CourseCreate(BaseModel):
    """Schema for creating a course"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    target_audience: Optional[str] = None
    skill_level: Optional[str] = None
    goals: Optional[List[str]] = []


class CourseResponse(BaseModel):
    """Schema for course response"""
    id: int
    title: str
    description: Optional[str]
    target_audience: Optional[str]
    skill_level: Optional[str]
    goals: Optional[List[str]]
    instructor_id: int
    is_published: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Module Schemas
class ModuleCreate(BaseModel):
    """Schema for creating a module"""
    course_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    mastery_level: Optional[str] = None
    estimated_duration: Optional[int] = None
    order_index: int = 0


class ModuleResponse(BaseModel):
    """Schema for module response"""
    id: int
    course_id: int
    title: str
    description: Optional[str]
    mastery_level: Optional[str]
    estimated_duration: Optional[int]
    order_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Learning Unit Schemas
class LearningUnitCreate(BaseModel):
    """Schema for creating a learning unit"""
    module_id: int
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    learning_outcomes: Optional[List[str]] = []
    learner_objectives: Optional[List[str]] = []
    learner_journey: Optional[List[str]] = []
    prerequisites: Optional[List[str]] = []
    complexity_level: float = Field(default=0.5, ge=0.0, le=1.0)
    bloom_level: Optional[BloomLevel] = None
    order_index: int = 0


class LearningUnitResponse(BaseModel):
    """Schema for learning unit response"""
    id: int
    module_id: int
    title: str
    description: Optional[str]
    learning_outcomes: Optional[List[str]]
    learner_objectives: Optional[List[str]]
    learner_journey: Optional[List[str]]
    prerequisites: Optional[List[str]]
    complexity_level: float
    bloom_level: Optional[BloomLevel]
    order_index: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Learner Profile Schemas
class LearnerProfileCreate(BaseModel):
    """Schema for creating learner profile"""
    user_id: int
    skill_level: Optional[str] = "beginner"
    learning_preference: Optional[str] = "conceptual"
    context: Optional[str] = "student"
    learning_pace: Optional[str] = "moderate"
    goal_orientation: Optional[str] = "mastery"
    locale: str = "en-US"
    cultural_context: Optional[str] = None


class LearnerProfileResponse(BaseModel):
    """Schema for learner profile response"""
    id: int
    user_id: int
    skill_level: Optional[str]
    learning_preference: Optional[str]
    context: Optional[str]
    learning_pace: Optional[str]
    goal_orientation: Optional[str]
    locale: str
    cultural_context: Optional[str]
    performance_history: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


# Lesson Generation Request
class LessonGenerateRequest(BaseModel):
    """Schema for lesson generation request"""
    learning_unit_id: int
    lesson_type: LessonType
    learner_profile_id: Optional[int] = None
    language: str = "en"


class LessonResponse(BaseModel):
    """Schema for lesson response"""
    id: int
    learning_unit_id: int
    lesson_type: LessonType
    title: str
    content: Optional[str]
    concept_explanation: Optional[str]
    examples: Optional[List[Any]]
    engagement_hooks: Optional[List[Any]]
    reflection_prompts: Optional[List[str]]
    mindmap_data: Optional[Dict[str, Any]]
    slides_data: Optional[Dict[str, Any]]
    mentor_script: Optional[str]
    estimated_time: Optional[int]
    generated_at: datetime
    regeneration_count: int
    
    class Config:
        from_attributes = True


# Assessment Schemas
class AssessmentGenerateRequest(BaseModel):
    """Schema for assessment generation request"""
    learning_unit_id: int
    assessment_type: str = "mcq"  # mcq, subjective, conceptual, scenario-based
    num_questions: int = Field(default=10, ge=1, le=50)
    target_bloom_levels: Optional[List[BloomLevel]] = None


class AssessmentResponse(BaseModel):
    """Schema for assessment response"""
    id: int
    learning_unit_id: Optional[int]
    title: str
    assessment_type: str
    questions: List[Dict[str, Any]]
    bloom_levels: Optional[Dict[str, int]]
    difficulty_score: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# LMS Export Request
class LMSExportRequest(BaseModel):
    """Schema for LMS export request"""
    course_id: int
    include_assessments: bool = True
    target_language: str = "en"
    validate_jsx: bool = True


class LMSExportResponse(BaseModel):
    """Schema for LMS export response"""
    export_id: str
    course_id: int
    file_path: str
    validation_passed: bool
    validation_errors: Optional[List[str]] = []
    created_at: datetime
