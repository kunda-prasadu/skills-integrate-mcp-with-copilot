"""
Tests for Mergington High School API

Phase 2: Testing suite
- Unit tests for service layer
- Integration tests for API endpoints
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app import app
from services.activity_service import (
    ActivityService,
    ActivityNotFoundError,
    ActivityAtCapacityError,
    StudentAlreadySignedUpError,
    StudentNotSignedUpError,
)


# Initialize test client
client = TestClient(app)


# ============================================================================
# API ENDPOINT TESTS
# ============================================================================

class TestActivityEndpoints:
    """Test suite for activity endpoints"""

    def test_get_activities(self):
        """Test GET /activities endpoint"""
        response = client.get("/activities")
        assert response.status_code == 200
        activities = response.json()
        assert isinstance(activities, dict)
        assert len(activities) > 0
        assert "Chess Club" in activities
        
    def test_get_activities_response_format(self):
        """Test that activities have correct response format"""
        response = client.get("/activities")
        activities = response.json()
        
        for name, activity in activities.items():
            assert "description" in activity
            assert "schedule" in activity
            assert "max_participants" in activity
            assert "participants" in activity
            assert "spots_available" in activity
            assert isinstance(activity["participants"], list)
            assert isinstance(activity["spots_available"], int)

    def test_health_check(self):
        """Test GET /health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
        assert "service" in data

    def test_signup_success(self):
        """Test successful signup"""
        response = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "newstudent@mergington.edu"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["activity_name"] == "Chess Club"
        assert data["email"] == "newstudent@mergington.edu"

    def test_signup_invalid_email(self):
        """Test signup with invalid email format"""
        response = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "not-an-email"}
        )
        assert response.status_code == 422  # Validation error

    def test_signup_nonexistent_activity(self):
        """Test signup for non-existent activity"""
        response = client.post(
            "/activities/Nonexistent%20Club/signup",
            params={"email": "student@mergington.edu"}
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_signup_duplicate(self):
        """Test duplicate signup"""
        # First signup
        response1 = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "duplicate@mergington.edu"}
        )
        assert response1.status_code == 200
        
        # Attempt duplicate
        response2 = client.post(
            "/activities/Chess%20Club/signup",
            params={"email": "duplicate@mergington.edu"}
        )
        assert response2.status_code == 400
        assert "already signed up" in response2.json()["detail"].lower()

    def test_signup_full_activity(self):
        """Test signup for activity at capacity"""
        # Math Club has max 10 participants
        # Fill it up with different emails
        for i in range(10):
            response = client.post(
                "/activities/Math%20Club/signup",
                params={"email": f"filler{i}@mergington.edu"}
            )
            if i < 8:  # Less than 10 total
                assert response.status_code == 200
            elif i >= 8:  # At or over capacity
                assert response.status_code == 400
                assert "capacity" in response.json()["detail"].lower()

    def test_unregister_success(self):
        """Test successful unregister"""
        # First signup
        signup_resp = client.post(
            "/activities/Drama%20Club/signup",
            params={"email": "unreg@mergington.edu"}
        )
        assert signup_resp.status_code == 200
        
        # Then unregister
        unreg_resp = client.delete(
            "/activities/Drama%20Club/unregister",
            params={"email": "unreg@mergington.edu"}
        )
        assert unreg_resp.status_code == 200
        data = unreg_resp.json()
        assert "unregistered" in data["message"].lower()

    def test_unregister_not_signed_up(self):
        """Test unregister for activity not signed up"""
        response = client.delete(
            "/activities/Debate%20Team/unregister",
            params={"email": "notsignedup@mergington.edu"}
        )
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"].lower()

    def test_unregister_nonexistent_activity(self):
        """Test unregister from non-existent activity"""
        response = client.delete(
            "/activities/Nonexistent%20Club/unregister",
            params={"email": "student@mergington.edu"}
        )
        assert response.status_code == 404


# ============================================================================
# SERVICE LAYER TESTS
# ============================================================================

class TestActivityService:
    """Test suite for ActivityService business logic"""

    @pytest.fixture
    def service(self):
        """Create service instance with test data"""
        test_activities = {
            "Test Club": {
                "description": "Test activity",
                "schedule": "Monday 3 PM",
                "max_participants": 3,
                "participants": ["alice@test.edu", "bob@test.edu"]
            }
        }
        return ActivityService(test_activities)

    def test_get_all_activities(self, service):
        """Test retrieving all activities"""
        activities = service.get_all_activities()
        assert len(activities) == 1
        assert "Test Club" in activities
        assert activities["Test Club"]["spots_available"] == 1

    def test_signup_student_success(self, service):
        """Test successful student signup"""
        result = service.signup_student("Test Club", "charlie@test.edu")
        assert "Successfully signed up" in result["message"]
        assert result["activity_name"] == "Test Club"
        assert result["email"] == "charlie@test.edu"

    def test_signup_at_capacity(self, service):
        """Test signup when at capacity"""
        # Add first student (should work)
        service.signup_student("Test Club", "charlie@test.edu")
        
        # Add second student (should fail)
        with pytest.raises(ActivityAtCapacityError):
            service.signup_student("Test Club", "dave@test.edu")

    def test_signup_duplicate(self, service):
        """Test duplicate signup"""
        with pytest.raises(StudentAlreadySignedUpError):
            service.signup_student("Test Club", "alice@test.edu")

    def test_signup_nonexistent_activity(self, service):
        """Test signup for non-existent activity"""
        with pytest.raises(ActivityNotFoundError):
            service.signup_student("Nonexistent", "student@test.edu")

    def test_unregister_success(self, service):
        """Test successful unregister"""
        result = service.unregister_student("Test Club", "alice@test.edu")
        assert "unregistered" in result["message"].lower()
        
        # Verify participant was removed
        activities = service.get_all_activities()
        assert "alice@test.edu" not in activities["Test Club"]["participants"]

    def test_unregister_not_signed_up(self, service):
        """Test unregister for student not signed up"""
        with pytest.raises(StudentNotSignedUpError):
            service.unregister_student("Test Club", "nothere@test.edu")

    def test_unregister_nonexistent_activity(self, service):
        """Test unregister from non-existent activity"""
        with pytest.raises(ActivityNotFoundError):
            service.unregister_student("Nonexistent", "alice@test.edu")

    def test_get_student_activities(self, service):
        """Test retrieving activities for a student"""
        activities = service.get_student_activities("alice@test.edu")
        assert "Test Club" in activities

    def test_get_activity_participants_count(self, service):
        """Test getting participant count"""
        count = service.get_activity_participants_count("Test Club")
        assert count == 2


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestIntegration:
    """Integration tests combining multiple components"""

    def test_full_signup_workflow(self):
        """Test complete signup workflow"""
        # Get initial state
        response1 = client.get("/activities")
        activities1 = response1.json()
        initial_spots = activities1["Soccer Team"]["spots_available"]
        
        # Signup
        response2 = client.post(
            "/activities/Soccer%20Team/signup",
            params={"email": "newmember@mergington.edu"}
        )
        assert response2.status_code == 200
        
        # Verify state changed
        response3 = client.get("/activities")
        activities3 = response3.json()
        new_spots = activities3["Soccer Team"]["spots_available"]
        assert new_spots == initial_spots - 1

    def test_signup_unregister_workflow(self):
        """Test signup followed by unregister"""
        email = "workflow@mergington.edu"
        
        # Signup
        signup_resp = client.post(
            "/activities/Basketball%20Team/signup",
            params={"email": email}
        )
        assert signup_resp.status_code == 200
        
        # Unregister
        unreg_resp = client.delete(
            "/activities/Basketball%20Team/unregister",
            params={"email": email}
        )
        assert unreg_resp.status_code == 200
        
        # Try to signup again (should work)
        signup_resp2 = client.post(
            "/activities/Basketball%20Team/signup",
            params={"email": email}
        )
        assert signup_resp2.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
