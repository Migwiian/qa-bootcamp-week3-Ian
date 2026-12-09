import pytest
from profile_validator import is_notified


@pytest.mark.parametrize(
    "user, expected",
    [
        ({"id": 1, "username": "ian_migwi", "settings": {"notifications": True}}, True),
        ({"id": 2, "username": "tasha_weke"}, False),
        ({"id": 3, "username": "edward_wanjohi", "settings": {}}, False),
        ({"id": 4, "username": "null_user", "settings": None}, False),
    ],
    ids=[
        "notifications_enabled",
        "no_settings_key",
        "empty_settings_dict",
        "settings_is_none",
    ],
)
def test_is_notified_parametrized(user, expected):
    assert is_notified(user) is expected
