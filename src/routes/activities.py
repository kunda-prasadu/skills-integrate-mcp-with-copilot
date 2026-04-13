"""
Activity Routes/Endpoints

Phase 2: Route separation
- All activity-related API endpoints
- Request validation using Pydantic models
- Response formatting and error handling
"""

import logging
from typing import Dict
from fastapi import APIRouter, HTTPException, Query
from pydantic import EmailStr

from models import ActivityResponse, SignupResponse
from services.activity_service import (
    ActivityService,
    ActivityNotFoundError,
    ActivityAtCapacityError,
    StudentAlreadySignedUpError,
    StudentNotSignedUpError,
)

logger = logging.getLogger(__name__)

# Create router for activity endpoints
router = APIRouter(
    prefix="/activities",
    tags=["activities"],
    responses={404: {"description": "Item not found"}},
)


def create_activity_routes(activity_service: ActivityService) -> APIRouter:
    """
    Factory function to create activity routes with injected service.
    
    Args:
        activity_service: ActivityService instance for business logic
        
    Returns:
        Configured APIRouter with activity endpoints
    """

    @router.get(
        "",
        response_model=Dict[str, ActivityResponse],
        summary="Get all activities",
        description="Retrieve all available activities with participant counts and available spots"
    )
    async def get_activities():
        """
        Get all activities.
        
        Returns:
            Dictionary mapping activity names to their details
        """
        try:
            logger.info("GET /activities - Fetching all activities")
            activities = activity_service.get_all_activities()
            
            # Convert to response models
            result = {}
            for name, activity in activities.items():
                result[name] = ActivityResponse(
                    description=activity["description"],
                    schedule=activity["schedule"],
                    max_participants=activity["max_participants"],
                    participants=activity["participants"],
                    spots_available=activity.get("spots_available", 
                        activity["max_participants"] - len(activity["participants"]))
                )
            
            return result
        except Exception as e:
            logger.error(f"Error fetching activities: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.get(
        "/{activity_name}",
        response_model=ActivityResponse,
        summary="Get activity details",
        description="Retrieve details for a specific activity"
    )
    async def get_activity(activity_name: str):
        """
        Get a specific activity by name.
        
        Args:
            activity_name: Name of the activity
            
        Returns:
            Activity details with available spots
            
        Raises:
            HTTPException: 404 if activity not found
        """
        try:
            logger.info(f"GET /activities/{activity_name}")
            activity = activity_service.get_activity(activity_name)
            
            return ActivityResponse(
                description=activity["description"],
                schedule=activity["schedule"],
                max_participants=activity["max_participants"],
                participants=activity["participants"],
                spots_available=activity.get("spots_available",
                    activity["max_participants"] - len(activity["participants"]))
            )
        except ActivityNotFoundError as e:
            logger.warning(f"Activity not found: {activity_name}")
            raise HTTPException(status_code=404, detail=str(e))
        except Exception as e:
            logger.error(f"Error fetching activity: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.post(
        "/{activity_name}/signup",
        response_model=SignupResponse,
        summary="Sign up for activity",
        description="Register a student for an extracurricular activity",
        responses={
            400: {"description": "Student already signed up or activity at capacity"},
            404: {"description": "Activity not found"}
        }
    )
    async def signup_for_activity(
        activity_name: str,
        email: EmailStr = Query(
            ...,
            description="Student email address",
            examples=["student@mergington.edu"]
        )
    ):
        """
        Sign up a student for an activity.
        
        Args:
            activity_name: Name of the activity to sign up for
            email: Student email address (validated by Pydantic)
            
        Returns:
            Signup confirmation with activity name and email
            
        Raises:
            HTTPException: 400 if student already signed up or activity full
            HTTPException: 404 if activity not found
        """
        try:
            logger.info(f"POST /activities/{activity_name}/signup - Email: {email}")
            result = activity_service.signup_student(activity_name, email)
            
            return SignupResponse(
                message=result["message"],
                activity_name=result["activity_name"],
                email=result["email"]
            )
        except ActivityNotFoundError as e:
            logger.warning(f"Activity not found during signup: {activity_name}")
            raise HTTPException(status_code=404, detail=str(e))
        except ActivityAtCapacityError as e:
            logger.warning(f"Activity at capacity: {activity_name}")
            raise HTTPException(status_code=400, detail=str(e))
        except StudentAlreadySignedUpError as e:
            logger.warning(f"Duplicate signup attempt: {email} for {activity_name}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error during signup: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    @router.delete(
        "/{activity_name}/unregister",
        response_model=SignupResponse,
        summary="Unregister from activity",
        description="Remove a student from an activity",
        responses={
            400: {"description": "Student not signed up for activity"},
            404: {"description": "Activity not found"}
        }
    )
    async def unregister_from_activity(
        activity_name: str,
        email: EmailStr = Query(
            ...,
            description="Student email address",
            examples=["student@mergington.edu"]
        )
    ):
        """
        Unregister a student from an activity.
        
        Args:
            activity_name: Name of the activity to unregister from
            email: Student email address
            
        Returns:
            Unregister confirmation with activity name and email
            
        Raises:
            HTTPException: 400 if student not signed up
            HTTPException: 404 if activity not found
        """
        try:
            logger.info(f"DELETE /activities/{activity_name}/unregister - Email: {email}")
            result = activity_service.unregister_student(activity_name, email)
            
            return SignupResponse(
                message=result["message"],
                activity_name=result["activity_name"],
                email=result["email"]
            )
        except ActivityNotFoundError as e:
            logger.warning(f"Activity not found during unregister: {activity_name}")
            raise HTTPException(status_code=404, detail=str(e))
        except StudentNotSignedUpError as e:
            logger.warning(f"Student not enrolled: {email} in {activity_name}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Unexpected error during unregister: {str(e)}")
            raise HTTPException(status_code=500, detail="Internal server error")

    return router
