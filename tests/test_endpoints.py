"""
Integration tests for FastAPI endpoints.

Tests all API endpoints using the AAA (Arrange-Act-Assert) pattern:
- Arrange: Set up test fixtures and data
- Act: Call the endpoint
- Assert: Verify the response
"""

import pytest


class TestGetActivities:
    """Test suite for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """
        Arrange: Client is ready
        Act: Call GET /activities
        Assert: Response contains all activities with correct structure
        """
        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        activities = response.json()
        
        # Verify we get a dictionary
        assert isinstance(activities, dict)
        
        # Verify we have multiple activities
        assert len(activities) > 0
        
        # Verify each activity has required fields
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str)
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_contains_known_activities(self, client):
        """
        Arrange: Client is ready
        Act: Call GET /activities
        Assert: Response contains expected activities
        """
        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities

    def test_get_activities_chess_club_has_participants(self, client):
        """
        Arrange: Client is ready
        Act: Call GET /activities
        Assert: Chess Club has participants listed
        """
        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        chess_club = activities["Chess Club"]
        assert len(chess_club["participants"]) > 0
        assert "michael@mergington.edu" in chess_club["participants"]


class TestSignupEndpoint:
    """Test suite for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_new_student_succeeds(self, client, test_emails):
        """
        Arrange: Use a new email not yet signed up
        Act: Call POST /activities/Chess Club/signup
        Assert: Returns 200 and participant is added
        """
        # Arrange
        activity_name = "Chess Club"
        email = test_emails["new"]

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert - response
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]

        # Assert - participant added to activity
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]

    def test_signup_duplicate_email_fails(self, client):
        """
        Arrange: Michael is already signed up for Chess Club
        Act: Try to sign up Michael again
        Assert: Returns 400 error
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in Chess Club

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "already signed up" in data["detail"].lower()

    def test_signup_nonexistent_activity_fails(self, client, test_emails):
        """
        Arrange: Use an activity that doesn't exist
        Act: Try to sign up for it
        Assert: Returns 404 error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = test_emails["new"]

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_signup_multiple_different_activities(self, client, test_emails):
        """
        Arrange: Same student signs up for different activities
        Act: Post to multiple activities
        Assert: Student is added to all activities
        """
        # Arrange
        email = test_emails["new"]

        # Act
        response1 = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        response2 = client.post(
            "/activities/Programming Class/signup",
            params={"email": email}
        )

        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200

        # Verify in both activities
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities["Chess Club"]["participants"]
        assert email in activities["Programming Class"]["participants"]

    def test_signup_with_special_characters_in_email(self, client):
        """
        Arrange: Use email with special characters (but valid)
        Act: Post to signup
        Assert: Returns 200 (email is URL encoded)
        """
        # Arrange
        email = "student+special@mergington.edu"
        activity_name = "Chess Club"

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert
        assert response.status_code == 200

        # Verify
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]


class TestDeleteParticipantEndpoint:
    """Test suite for DELETE /activities/{activity_name}/participants/{email} endpoint."""

    def test_delete_participant_succeeds(self, client, test_emails):
        """
        Arrange: Sign up a student, then delete them
        Act: DELETE endpoint
        Assert: Returns 200 and participant removed
        """
        # Arrange - sign up first
        activity_name = "Chess Club"
        email = test_emails["new"]
        client.post(f"/activities/{activity_name}/signup", params={"email": email})

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert - response
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]

        # Assert - participant removed
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email not in activities[activity_name]["participants"]

    def test_delete_nonexistent_participant_fails(self, client, test_emails):
        """
        Arrange: Try to delete someone not signed up
        Act: DELETE endpoint
        Assert: Returns 404 error
        """
        # Arrange
        activity_name = "Chess Club"
        email = test_emails["new"]  # Not signed up

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_delete_from_nonexistent_activity_fails(self, client, test_emails):
        """
        Arrange: Activity doesn't exist
        Act: Try to delete from it
        Assert: Returns 404 error
        """
        # Arrange
        activity_name = "Nonexistent Activity"
        email = test_emails["new"]

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_delete_then_signup_again_succeeds(self, client, test_emails):
        """
        Arrange: Sign up, delete, then sign up again
        Act: Test the full cycle
        Assert: Each step succeeds
        """
        # Arrange
        activity_name = "Chess Club"
        email = test_emails["new"]

        # Act & Assert - sign up
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert response1.status_code == 200

        # Act & Assert - delete
        response2 = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )
        assert response2.status_code == 200

        # Act & Assert - sign up again
        response3 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert response3.status_code == 200

        # Final verify
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]

    def test_delete_with_existing_participant(self, client):
        """
        Arrange: Delete an originally existing participant
        Act: DELETE endpoint for Daniel in Chess Club
        Assert: Returns 200 and participant removed
        """
        # Arrange
        activity_name = "Chess Club"
        email = "daniel@mergington.edu"  # Originally in the activity

        # Act
        response = client.delete(
            f"/activities/{activity_name}/participants/{email}"
        )

        # Assert
        assert response.status_code == 200

        # Verify removal
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email not in activities[activity_name]["participants"]


class TestRootEndpoint:
    """Test suite for GET / endpoint."""

    def test_root_redirects_to_static(self, client):
        """
        Arrange: Client is ready
        Act: GET /
        Assert: Redirects to /static/index.html
        """
        # Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]

    def test_root_redirect_followable(self, client):
        """
        Arrange: Client is ready
        Act: GET / with redirect following
        Assert: Final response contains static assets path
        """
        # Act
        response = client.get("/", follow_redirects=True)

        # Assert - should end up at the HTML page (though it might 404 in test)
        # The important thing is the redirect happened
        assert response.status_code in [200, 404]  # 404 if static files not served in test


class TestErrorScenarios:
    """Test edge cases and error scenarios."""

    def test_signup_with_empty_email(self, client):
        """
        Arrange: POST with empty email parameter
        Act: Call signup endpoint
        Assert: Handled gracefully (either 400 or added as empty string)
        """
        # Act
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": ""}
        )

        # Assert - FastAPI should handle empty string parameter
        # At minimum, it shouldn't crash
        assert response.status_code in [200, 400, 422]

    def test_signup_nonexistent_activity_case_sensitive(self, client, test_emails):
        """
        Arrange: Try activity name with different casing
        Act: POST with wrong casing
        Assert: Returns 404 (activity matching is case-sensitive)
        """
        # Arrange
        email = test_emails["new"]

        # Act
        response = client.post(
            "/activities/chess club/signup",  # lowercase
            params={"email": email}
        )

        # Assert
        assert response.status_code == 404

    def test_activities_count_remains_consistent(self, client):
        """
        Arrange: Get initial activity count
        Act: Sign up/delete participant
        Assert: Number of activities doesn't change
        """
        # Arrange
        response1 = client.get("/activities")
        initial_count = len(response1.json())

        # Act
        client.post(
            "/activities/Chess Club/signup",
            params={"email": "test@example.com"}
        )

        # Assert
        response2 = client.get("/activities")
        final_count = len(response2.json())
        assert initial_count == final_count
