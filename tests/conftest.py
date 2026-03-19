"""
Pytest configuration and fixtures for API tests.

Provides:
- FastAPI TestClient instance for testing endpoints
- Fresh app state for each test (isolation)
- Common test data (emails, activities, etc.)
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path
import copy

# Add src to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.app import app, activities

# Store the original activities state for resetting
ORIGINAL_ACTIVITIES = copy.deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities_before_each_test():
    """
    Arrange: Reset activities to original state before each test.
    
    This fixture runs automatically before every test to ensure
    test isolation. Each test starts with the original activity data.
    """
    # Clear and restore original activities
    activities.clear()
    activities.update(copy.deepcopy(ORIGINAL_ACTIVITIES))
    yield
    # Optional: could clean up after test, but not necessary


@pytest.fixture
def client():
    """
    Arrange: Provide a fresh TestClient instance for each test.
    
    The TestClient uses the FastAPI app in test mode.
    Each test gets a new instance, ensuring test isolation.
    """
    return TestClient(app)


@pytest.fixture
def test_emails():
    """Fixture providing common test email addresses."""
    return {
        "existing": "michael@mergington.edu",
        "new": "john@example.com",
        "another": "jane@example.com",
    }


@pytest.fixture
def test_activities():
    """Fixture providing common test activity names."""
    return {
        "exists": "Chess Club",
        "full": "Programming Class",  # Will be filled in setup if needed
        "not_exists": "Non-Existent Activity",
    }


@pytest.fixture
def reset_app_state():
    """
    Arrange: Provide fresh app state before each test and reset after.
    
    Since the app uses in-memory data (a dict), we capture the original
    state before the test and can verify it hasn't been corrupted.
    
    Note: For integration tests, we typically want state changes to persist
    within a single test, but we don't want state to leak between tests.
    Since we import the app module which runs once, state changes in one
    test affect subsequent tests. This fixture documents that assumption.
    """
    return True
