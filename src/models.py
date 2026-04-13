"""
Data Models and Schemas for High School Activities API

Phase 2: Separation of concerns
- All Pydantic models for request/response validation
- Database models (when persistence is added in Phase 3)
"""

from pydantic import BaseModel, EmailStr, Field
from typing import List


# ============================================================================
# REQUEST SCHEMAS
# ============================================================================

class SignupRequest(BaseModel):
    """Schema for signup requests"""
    email: EmailStr = Field(
        ...,
        description="Student email address",
        example="student@mergington.edu"
    )

    class Config:
        json_schema_extra = {
            "example": {"email": "student@mergington.edu"}
        }


# ============================================================================
# RESPONSE SCHEMAS
# ============================================================================

class ActivityResponse(BaseModel):
    """Schema for activity response with computed fields"""
    description: str = Field(..., description="Activity description")
    schedule: str = Field(..., description="Activity meeting schedule")
    max_participants: int = Field(
        ...,
        ge=1,
        description="Maximum number of participants allowed",
        example=12
    )
    participants: List[str] = Field(
        default_factory=list,
        description="List of student emails currently signed up"
    )
    spots_available: int = Field(
        ...,
        ge=0,
        description="Number of available spots remaining"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
                "spots_available": 10
            }
        }


class SignupResponse(BaseModel):
    """Schema for signup/unregister response"""
    message: str = Field(..., description="Operation result message")
    activity_name: str = Field(..., description="Name of the activity")
    email: str = Field(..., description="Student email address")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Successfully signed up student@mergington.edu for Chess Club",
                "activity_name": "Chess Club",
                "email": "student@mergington.edu"
            }
        }


class ErrorResponse(BaseModel):
    """Schema for error responses"""
    detail: str = Field(..., description="Error message")
    status_code: int = Field(..., description="HTTP status code", example=400)

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Activity 'Chess Club' is at maximum capacity (12 participants)",
                "status_code": 400
            }
        }


class HealthResponse(BaseModel):
    """Schema for health check response"""
    status: str = Field(..., description="Health status", example="healthy")
    service: str = Field(..., description="Service name")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "service": "Mergington High School API"
            }
        }


# ============================================================================
# INTERNAL DATA MODELS (for Phase 3 database integration)
# ============================================================================

class Activity:
    """
    Internal Activity model class
    
    This will be replaced with SQLAlchemy ORM model in Phase 3
    when database persistence is added.
    """
    def __init__(self, name: str, description: str, schedule: str, max_participants: int):
        self.name = name
        self.description = description
        self.schedule = schedule
        self.max_participants = max_participants
        self.participants: List[str] = []

    def add_participant(self, email: str) -> None:
        """Add a participant to the activity"""
        if email not in self.participants:
            self.participants.append(email)

    def remove_participant(self, email: str) -> None:
        """Remove a participant from the activity"""
        if email in self.participants:
            self.participants.remove(email)

    def is_at_capacity(self) -> bool:
        """Check if activity is at maximum capacity"""
        return len(self.participants) >= self.max_participants

    def get_available_spots(self) -> int:
        """Get number of available spots"""
        return self.max_participants - len(self.participants)

    def to_response(self) -> ActivityResponse:
        """Convert to response model"""
        return ActivityResponse(
            description=self.description,
            schedule=self.schedule,
            max_participants=self.max_participants,
            participants=self.participants.copy(),
            spots_available=self.get_available_spots()
        )


class Student:
    """
    Internal Student model class
    
    This will be replaced with SQLAlchemy ORM model in Phase 3
    when database persistence is added.
    """
    def __init__(self, email: str):
        self.email = email
        self.activities: List[str] = []

    def signup_activity(self, activity_name: str) -> None:
        """Track that student signed up for activity"""
        if activity_name not in self.activities:
            self.activities.append(activity_name)

    def unregister_activity(self, activity_name: str) -> None:
        """Track that student unregistered from activity"""
        if activity_name in self.activities:
            self.activities.remove(activity_name)

    def is_enrolled_in(self, activity_name: str) -> bool:
        """Check if student is enrolled in activity"""
        return activity_name in self.activities
