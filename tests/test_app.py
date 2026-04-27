"""
Backend API tests for the Mergington High School Activity Management System.
Tests cover activity retrieval, signup, and unregister endpoints.
"""

import pytest


class TestRootEndpoint:
    """Tests for the root endpoint."""

    def test_root_redirects_to_static_index(self, client):
        """Root endpoint should redirect to /static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestActivitiesEndpoint:
    """Tests for retrieving activities."""

    def test_get_activities_returns_all_activities(self, client):
        """GET /activities should return all available activities."""
        response = client.get("/activities")
        assert response.status_code == 200
        data = response.json()
        
        # Verify expected activities are present
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert "Soccer Team" in data
        
    def test_activity_contains_required_fields(self, client):
        """Each activity should have description, schedule, max_participants, and participants."""
        response = client.get("/activities")
        data = response.json()
        
        for activity_name, activity_info in data.items():
            assert "description" in activity_info
            assert "schedule" in activity_info
            assert "max_participants" in activity_info
            assert "participants" in activity_info
            assert isinstance(activity_info["participants"], list)


class TestSignupEndpoint:
    """Tests for signing up for activities."""

    def test_signup_for_activity_success(self, client):
        """Student should successfully sign up for an available activity."""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "Signed up" in data["message"]
        assert "newstudent@mergington.edu" in data["message"]

    def test_signup_adds_student_to_participants(self, client):
        """After signup, student email should appear in activity participants."""
        email = "test_student@mergington.edu"
        client.post(
            "/activities/Programming Class/signup",
            params={"email": email}
        )
        
        response = client.get("/activities")
        activities = response.json()
        assert email in activities["Programming Class"]["participants"]

    def test_signup_for_nonexistent_activity_returns_404(self, client):
        """Signing up for a non-existent activity should return 404."""
        response = client.post(
            "/activities/Nonexistent Club/signup",
            params={"email": "student@mergington.edu"}
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_duplicate_returns_400(self, client):
        """Signing up twice with the same email should return 400."""
        email = "michael@mergington.edu"  # Already in Chess Club
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]


class TestUnregisterEndpoint:
    """Tests for unregistering from activities."""

    def test_unregister_from_activity_success(self, client):
        """Student should successfully unregister from an activity."""
        email = "michael@mergington.edu"  # Already in Chess Club
        response = client.delete(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        data = response.json()
        assert "Unregistered" in data["message"]
        assert email in data["message"]

    def test_unregister_removes_student_from_participants(self, client):
        """After unregister, student email should not appear in participants."""
        email = "daniel@mergington.edu"  # Already in Chess Club
        client.delete(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        
        response = client.get("/activities")
        activities = response.json()
        assert email not in activities["Chess Club"]["participants"]

    def test_unregister_from_nonexistent_activity_returns_404(self, client):
        """Unregistering from a non-existent activity should return 404."""
        response = client.delete(
            "/activities/Nonexistent Club/signup",
            params={"email": "student@mergington.edu"}
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_not_signed_up_returns_400(self, client):
        """Unregistering when not signed up should return 400."""
        response = client.delete(
            "/activities/Chess Club/signup",
            params={"email": "notasignup@mergington.edu"}
        )
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]
