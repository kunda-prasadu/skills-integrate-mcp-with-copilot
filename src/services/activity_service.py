"""
Activity Service Layer

Phase 2: Business logic isolation
- All activity-related operations
- Data validation and enforcement
- Service exceptions for error handling
"""

import logging
from typing import Dict, List
from fastapi import HTTPException

logger = logging.getLogger(__name__)


class ActivityNotFoundError(Exception):
    """Raised when an activity is not found"""
    pass


class ActivityAtCapacityError(Exception):
    """Raised when an activity has reached maximum capacity"""
    pass


class StudentAlreadySignedUpError(Exception):
    """Raised when a student is already signed up for an activity"""
    pass


class StudentNotSignedUpError(Exception):
    """Raised when a student is not signed up for an activity"""
    pass


class ActivityService:
    """
    Service class for managing activity operations.
    
    Encapsulates all business logic related to activities,
    including signup, unregister, and data retrieval.
    
    In Phase 3, this will connect to a database layer.
    Currently uses in-memory storage.
    """

    def __init__(self, activities_data: Dict):
        """
        Initialize service with activities data.
        
        Args:
            activities_data: Dictionary of activities (from memory/database)
        """
        self.activities = activities_data
        self.logger = logging.getLogger(__name__)

    def get_all_activities(self) -> Dict[str, Dict]:
        """
        Get all activities with available spots calculated.
        
        Returns:
            Dictionary with activity names as keys and activity details as values
        """
        self.logger.info("Retrieving all activities")
        result = {}
        
        for name, activity in self.activities.items():
            spots_available = activity["max_participants"] - len(activity["participants"])
            result[name] = {
                **activity,
                "spots_available": spots_available
            }
        
        return result

    def get_activity(self, activity_name: str) -> Dict:
        """
        Get a specific activity by name.
        
        Args:
            activity_name: Name of the activity to retrieve
            
        Returns:
            Activity details including available spots
            
        Raises:
            ActivityNotFoundError: If activity doesn't exist
        """
        self.logger.info(f"Retrieving activity: {activity_name}")
        
        if activity_name not in self.activities:
            self.logger.warning(f"Activity not found: {activity_name}")
            raise ActivityNotFoundError(f"Activity '{activity_name}' not found")

        activity = self.activities[activity_name]
        spots_available = activity["max_participants"] - len(activity["participants"])
        
        return {
            **activity,
            "spots_available": spots_available
        }

    def signup_student(self, activity_name: str, email: str) -> Dict:
        """
        Sign up a student for an activity.
        
        Args:
            activity_name: Name of the activity
            email: Student email address (already validated by Pydantic)
            
        Returns:
            Dictionary with signup confirmation details
            
        Raises:
            ActivityNotFoundError: If activity doesn't exist
            ActivityAtCapacityError: If activity is full
            StudentAlreadySignedUpError: If student already signed up
        """
        self.logger.info(f"Attempting signup: {email} for {activity_name}")
        
        # Validate activity exists
        if activity_name not in self.activities:
            self.logger.warning(f"Signup failed - Activity not found: {activity_name}")
            raise ActivityNotFoundError(f"Activity '{activity_name}' not found")

        activity = self.activities[activity_name]

        # Validate student not already signed up
        if email in activity["participants"]:
            self.logger.warning(f"Signup failed - Already signed up: {email} in {activity_name}")
            raise StudentAlreadySignedUpError(
                f"Email {email} is already signed up for {activity_name}"
            )

        # CRITICAL: Validate activity has capacity
        if len(activity["participants"]) >= activity["max_participants"]:
            self.logger.warning(f"Signup failed - Activity at capacity: {activity_name}")
            raise ActivityAtCapacityError(
                f"Activity '{activity_name}' is at maximum capacity "
                f"({activity['max_participants']} participants)"
            )

        # Add student to activity
        activity["participants"].append(email)
        self.logger.info(f"Signup successful: {email} for {activity_name}")
        
        return {
            "message": f"Successfully signed up {email} for {activity_name}",
            "activity_name": activity_name,
            "email": email
        }

    def unregister_student(self, activity_name: str, email: str) -> Dict:
        """
        Unregister a student from an activity.
        
        Args:
            activity_name: Name of the activity
            email: Student email address
            
        Returns:
            Dictionary with unregister confirmation details
            
        Raises:
            ActivityNotFoundError: If activity doesn't exist
            StudentNotSignedUpError: If student is not signed up
        """
        self.logger.info(f"Attempting unregister: {email} from {activity_name}")
        
        # Validate activity exists
        if activity_name not in self.activities:
            self.logger.warning(f"Unregister failed - Activity not found: {activity_name}")
            raise ActivityNotFoundError(f"Activity '{activity_name}' not found")

        activity = self.activities[activity_name]

        # Validate student is signed up
        if email not in activity["participants"]:
            self.logger.warning(f"Unregister failed - Not signed up: {email} in {activity_name}")
            raise StudentNotSignedUpError(
                f"Email {email} is not signed up for {activity_name}"
            )

        # Remove student
        activity["participants"].remove(email)
        self.logger.info(f"Unregister successful: {email} from {activity_name}")
        
        return {
            "message": f"Successfully unregistered {email} from {activity_name}",
            "activity_name": activity_name,
            "email": email
        }

    def get_student_activities(self, email: str) -> List[str]:
        """
        Get list of activities a student is signed up for.
        
        Args:
            email: Student email address
            
        Returns:
            List of activity names the student is enrolled in
        """
        self.logger.info(f"Retrieving activities for student: {email}")
        
        activities_list = []
        for name, activity in self.activities.items():
            if email in activity["participants"]:
                activities_list.append(name)
        
        self.logger.info(f"Found {len(activities_list)} activities for {email}")
        return activities_list

    def get_activity_participants_count(self, activity_name: str) -> int:
        """
        Get current participant count for an activity.
        
        Args:
            activity_name: Name of the activity
            
        Returns:
            Number of participants enrolled
            
        Raises:
            ActivityNotFoundError: If activity doesn't exist
        """
        if activity_name not in self.activities:
            raise ActivityNotFoundError(f"Activity '{activity_name}' not found")
        
        return len(self.activities[activity_name]["participants"])
