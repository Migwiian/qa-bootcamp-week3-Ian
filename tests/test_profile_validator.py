import pytest
from profile_validator import is_notified


def test_user_with_notifications():
    user = {"id": 1, "username": "ian_migwi", "settings": {"notifications": True}}
    assert is_notified(user) is True


def test_user_without_settings():
    user = {"id": 2, "username": "tasha_weke"}
    assert is_notified(user) is False


def test_user_without_notifications():
    user = {"id": 3, "username": "edward_wanjohi", "settings": {}}
    assert is_notified(user) is False


def test_user_with_none_settings():
    user = {"id": 4, "username": "null_user", "settings": None}
    assert is_notified(user) is False
