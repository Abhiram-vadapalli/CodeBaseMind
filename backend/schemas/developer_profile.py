
from enum import Enum

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator
)


# ==========================================
# Experience Levels
# ==========================================

class ExperienceLevel(str, Enum):

    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


# ==========================================
# Developer Roles
# ==========================================

class DeveloperRole(str, Enum):

    BACKEND = "backend_developer"
    FRONTEND = "frontend_developer"
    FULL_STACK = "full_stack_developer"
    AI_ML = "ai_ml_engineer"
    DATA_SCIENTIST = "data_scientist"
    DATA_ANALYST = "data_analyst"
    DEVOPS = "devops_engineer"
    QA = "qa_engineer"
    GENERAL = "general_developer"


# ==========================================
# Learning Preferences
# ==========================================

class LearningPreference(str, Enum):

    HANDS_ON = "hands_on"
    DOCUMENTATION = "documentation"
    BALANCED = "balanced"


# ==========================================
# Developer Profile Schema
# ==========================================

class DeveloperProfile(BaseModel):

    developer_name: str = Field(
        default="Developer",
        min_length=1,
        max_length=100
    )

    experience_level: ExperienceLevel = (
        ExperienceLevel.BEGINNER
    )

    target_role: DeveloperRole = (
        DeveloperRole.GENERAL
    )

    years_of_experience: float = Field(
        default=0,
        ge=0,
        le=50
    )

    known_technologies: list[str] = Field(
        default_factory=list,
        max_length=50
    )

    unfamiliar_technologies: list[str] = Field(
        default_factory=list,
        max_length=50
    )

    learning_objectives: list[str] = Field(
        default_factory=lambda: [
            "Understand the repository architecture"
        ],
        min_length=1,
        max_length=10
    )

    available_days: int = Field(
        default=7,
        ge=1,
        le=90
    )

    hours_per_day: float = Field(
        default=2,
        ge=0.5,
        le=12
    )

    learning_preference: LearningPreference = (
        LearningPreference.BALANCED
    )

    assigned_task: str | None = Field(
        default=None,
        max_length=2000
    )


    # ======================================
    # Validate Developer Name
    # ======================================

    @field_validator("developer_name")
    @classmethod
    def validate_name(cls, value: str):

        value = value.strip()

        if not value:

            raise ValueError(
                "Developer name cannot be empty."
            )

        return value


    # ======================================
    # Normalize Technology Lists
    # ======================================

    @field_validator(
        "known_technologies",
        "unfamiliar_technologies"
    )
    @classmethod
    def normalize_technologies(
        cls,
        values: list[str]
    ):

        cleaned = []
        seen = set()

        for technology in values:

            technology = technology.strip()

            if not technology:
                continue

            if len(technology) > 100:

                raise ValueError(
                    "Technology names cannot exceed "
                    "100 characters."
                )

            normalized = technology.casefold()

            if normalized not in seen:

                seen.add(normalized)
                cleaned.append(technology)

        return cleaned


    # ======================================
    # Validate Learning Objectives
    # ======================================

    @field_validator("learning_objectives")
    @classmethod
    def validate_objectives(
        cls,
        values: list[str]
    ):

        cleaned = []

        for objective in values:

            objective = objective.strip()

            if not objective:
                continue

            if len(objective) > 500:

                raise ValueError(
                    "Learning objectives cannot exceed "
                    "500 characters."
                )

            cleaned.append(objective)

        if not cleaned:

            raise ValueError(
                "At least one learning objective "
                "is required."
            )

        return cleaned


    # ======================================
    # Validate Assigned Task
    # ======================================

    @field_validator("assigned_task")
    @classmethod
    def validate_assigned_task(
        cls,
        value: str | None
    ):

        if value is None:
            return None

        return value.strip() or None


    # ======================================
    # Validate Technology Overlap
    # ======================================

    @model_validator(mode="after")
    def validate_technology_overlap(self):

        known = {
            technology.casefold()
            for technology in self.known_technologies
        }

        unfamiliar = {
            technology.casefold()
            for technology in self.unfamiliar_technologies
        }

        overlap = known.intersection(unfamiliar)

        if overlap:

            raise ValueError(
                "Technologies cannot be listed as both "
                "known and unfamiliar: "
                + ", ".join(sorted(overlap))
            )

        return self


    # ======================================
    # Calculate Total Learning Time
    # ======================================

    @property
    def total_learning_hours(self) -> float:

        return round(
            self.available_days * self.hours_per_day,
            2
        )

