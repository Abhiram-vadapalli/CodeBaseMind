
from pydantic import BaseModel, Field, ConfigDict

from backend.schemas.developer_profile import DeveloperProfile


class OnboardingRequestBase(BaseModel):

    model_config = ConfigDict(extra="forbid")


# ==========================================
# Architecture Analysis Request
# ==========================================

class ArchitectureAnalysisRequest(OnboardingRequestBase):

    refresh_technology: bool = False


# ==========================================
# Important File Analysis Request
# ==========================================

class ImportantFileAnalysisRequest(OnboardingRequestBase):

    refresh_architecture: bool = False


# ==========================================
# Dependency Learning Order Request
# ==========================================

class LearningOrderRequest(OnboardingRequestBase):

    refresh_profiles: bool = False

    max_stage_minutes: int = Field(
        default=120,
        ge=30,
        le=720
    )


# ==========================================
# Skill Gap Analysis Request
# ==========================================

class SkillGapAnalysisRequest(OnboardingRequestBase):

    developer_profile: DeveloperProfile

    refresh_profiles: bool = False


# ==========================================
# Personalized Learning Path Request
# ==========================================

class PersonalizedLearningPathRequest(
    SkillGapAnalysisRequest
):

    max_stage_minutes: int = Field(
        default=120,
        ge=30,
        le=720
    )


# ==========================================
# AI Onboarding Report Request
# ==========================================

class AIOnboardingReportRequest(
    SkillGapAnalysisRequest
):

    memory_top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )