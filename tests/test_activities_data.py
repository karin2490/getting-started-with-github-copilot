"""
Unit tests for activities data structure and validation.

Tests data integrity, structure, and constraints without making HTTP requests.
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.app import activities


class TestActivitiesDataStructure:
    """Test the structure and format of the activities data."""

    def test_activities_is_dict(self):
        """
        Arrange & Act: Check activities object
        Assert: Activities is a dictionary
        """
        assert isinstance(activities, dict)

    def test_activities_not_empty(self):
        """
        Arrange & Act: Check activities object
        Assert: At least one activity exists
        """
        assert len(activities) > 0

    def test_all_activities_have_required_fields(self):
        """
        Arrange & Act: Iterate through all activities
        Assert: Each has required fields
        """
        required_fields = {"description", "schedule", "max_participants", "participants"}

        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str), f"Activity name {activity_name} is not a string"
            assert isinstance(activity_data, dict), f"Activity {activity_name} data is not a dict"

            for field in required_fields:
                assert field in activity_data, f"Activity {activity_name} missing field: {field}"

    def test_all_activity_descriptions_are_strings(self):
        """
        Arrange & Act: Check all descriptions
        Assert: All are non-empty strings
        """
        for activity_name, activity_data in activities.items():
            desc = activity_data["description"]
            assert isinstance(desc, str), f"{activity_name} description is not a string"
            assert len(desc) > 0, f"{activity_name} description is empty"

    def test_all_activity_schedules_are_strings(self):
        """
        Arrange & Act: Check all schedules
        Assert: All are non-empty strings
        """
        for activity_name, activity_data in activities.items():
            schedule = activity_data["schedule"]
            assert isinstance(schedule, str), f"{activity_name} schedule is not a string"
            assert len(schedule) > 0, f"{activity_name} schedule is empty"

    def test_all_max_participants_are_positive_integers(self):
        """
        Arrange & Act: Check all max_participants values
        Assert: All are positive integers
        """
        for activity_name, activity_data in activities.items():
            max_p = activity_data["max_participants"]
            assert isinstance(max_p, int), f"{activity_name} max_participants is not an int"
            assert max_p > 0, f"{activity_name} max_participants is not positive"

    def test_all_participants_lists_are_lists(self):
        """
        Arrange & Act: Check all participants fields
        Assert: All are lists
        """
        for activity_name, activity_data in activities.items():
            participants = activity_data["participants"]
            assert isinstance(participants, list), f"{activity_name} participants is not a list"

    def test_all_participants_are_strings(self):
        """
        Arrange & Act: Check all participant entries
        Assert: All are email strings
        """
        for activity_name, activity_data in activities.items():
            for participant in activity_data["participants"]:
                assert isinstance(participant, str), f"{activity_name} has non-string participant"
                assert "@" in participant, f"{activity_name} has participant without @ sign: {participant}"

    def test_no_duplicate_participants_in_activity(self):
        """
        Arrange & Act: Check for duplicate participants per activity
        Assert: No activity has duplicate emails
        """
        for activity_name, activity_data in activities.items():
            participants = activity_data["participants"]
            assert len(participants) == len(set(participants)), \
                f"{activity_name} has duplicate participants: {participants}"

    def test_participants_within_capacity(self):
        """
        Arrange & Act: Check participant counts vs max_participants
        Assert: No activity exceeds its capacity (at initial state)
        """
        for activity_name, activity_data in activities.items():
            participant_count = len(activity_data["participants"])
            max_p = activity_data["max_participants"]
            assert participant_count <= max_p, \
                f"{activity_name} has {participant_count} participants but max is {max_p}"

    def test_known_activities_exist(self):
        """
        Arrange & Act: Check for known activities
        Assert: Expected activities are in the data
        """
        expected_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Tennis Club",
            "Art Studio",
            "Music Band",
            "Debate Team",
            "Science Club",
        ]

        for activity in expected_activities:
            assert activity in activities, f"Expected activity '{activity}' not found"

    def test_known_participants_exist(self):
        """
        Arrange & Act: Check for known participants
        Assert: Expected participants are in the data
        """
        # Michael is in Chess Club initially
        assert "michael@mergington.edu" in activities["Chess Club"]["participants"]

        # Emma is in Programming Class initially
        assert "emma@mergington.edu" in activities["Programming Class"]["participants"]


class TestActivitiesDataConsistency:
    """Test data consistency and logical constraints."""

    def test_activity_names_are_keys_in_dict(self):
        """
        Arrange & Act: Check all activity names
        Assert: Keys match expected format
        """
        for activity_name in activities.keys():
            assert isinstance(activity_name, str)
            assert len(activity_name) > 0
            # Activity names should have reasonable length
            assert len(activity_name) < 100

    def test_each_activity_is_unique(self):
        """
        Arrange & Act: Check for unique activities
        Assert: No duplicate activity names (dict already ensures this)
        """
        activity_list = list(activities.keys())
        assert len(activity_list) == len(set(activity_list))

    def test_participants_email_format_consistency(self):
        """
        Arrange & Act: Check email format consistency
        Assert: All participant emails follow similar format
        """
        for activity_name, activity_data in activities.items():
            for participant in activity_data["participants"]:
                # Basic email validation
                assert "@" in participant
                # Most should be @mergington.edu (institutional emails)
                # This is a soft check as tests may add other emails
                parts = participant.split("@")
                assert len(parts) == 2
                assert len(parts[0]) > 0
                assert len(parts[1]) > 0

    def test_reasonable_activity_capacity_values(self):
        """
        Arrange & Act: Check max_participants values are reasonable
        Assert: Capacity is between 1 and 500
        """
        for activity_name, activity_data in activities.items():
            max_p = activity_data["max_participants"]
            assert 1 <= max_p <= 500, \
                f"{activity_name} has unreasonable capacity: {max_p}"

    def test_schedule_field_contains_time_keywords(self):
        """
        Arrange & Act: Check schedule fields
        Assert: Schedules contain day or time information
        """
        time_keywords = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                        "Saturday", "Sunday", "AM", "PM", "am", "pm",
                        "Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays"}

        for activity_name, activity_data in activities.items():
            schedule = activity_data["schedule"]
            has_time_info = any(keyword in schedule for keyword in time_keywords)
            assert has_time_info, f"{activity_name} schedule lacks time info: {schedule}"


class TestActivityInitialState:
    """Test specific initial state assumptions."""

    def test_chess_club_has_michael_and_daniel(self):
        """
        Arrange & Act: Check Chess Club participants
        Assert: Michael and Daniel are present
        """
        chess_club = activities["Chess Club"]["participants"]
        assert "michael@mergington.edu" in chess_club
        assert "daniel@mergington.edu" in chess_club

    def test_programming_class_has_emma_and_sophia(self):
        """
        Arrange & Act: Check Programming Class participants
        Assert: Emma and Sophia are present
        """
        prog_class = activities["Programming Class"]["participants"]
        assert "emma@mergington.edu" in prog_class
        assert "sophia@mergington.edu" in prog_class

    def test_gym_class_capacity_is_30(self):
        """
        Arrange & Act: Check Gym Class capacity
        Assert: Max is 30 participants
        """
        gym_class = activities["Gym Class"]
        assert gym_class["max_participants"] == 30

    def test_chess_club_capacity_is_12(self):
        """
        Arrange & Act: Check Chess Club capacity
        Assert: Max is 12 participants
        """
        chess_club = activities["Chess Club"]
        assert chess_club["max_participants"] == 12
