"""
Make models package importable
"""
from app.models.models import (
    User,
    UserRole,
    Course,
    Module,
    LearningUnit,
    LearnerProfile,
    Lesson,
    LessonType,
    Assessment,
    Feedback,
    AnalyticsResult,
    AdaptivePath,
    CognitiveLoadMetric,
    BloomLevel
)

from app.models.schemas import (
    UserCreate,
    UserResponse,
    CourseCreate,
    CourseResponse,
    ModuleCreate,
    ModuleResponse,
    LearningUnitCreate,
    LearningUnitResponse,
    LearnerProfileCreate,
    LearnerProfileResponse,
    LessonGenerateRequest,
    LessonResponse,
    AssessmentGenerateRequest,
    AssessmentResponse,
    LMSExportRequest,
    LMSExportResponse
)

__all__ = [
    # Models
    "User",
    "UserRole",
    "Course",
    "Module",
    "LearningUnit",
    "LearnerProfile",
    "Lesson",
    "LessonType",
    "Assessment",
    "Feedback",
    "AnalyticsResult",
    "AdaptivePath",
    "CognitiveLoadMetric",
    "BloomLevel",
    # Schemas
    "UserCreate",
    "UserResponse",
    "CourseCreate",
    "CourseResponse",
    "ModuleCreate",
    "ModuleResponse",
    "LearningUnitCreate",
    "LearningUnitResponse",
    "LearnerProfileCreate",
    "LearnerProfileResponse",
    "LessonGenerateRequest",
    "LessonResponse",
    "AssessmentGenerateRequest",
    "AssessmentResponse",
    "LMSExportRequest",
    "LMSExportResponse"
]
