user_with_notifications = {
    "id": 1,
    "username": "ian_migwi",
    "settings": {
        "notifications": True,
    },
}

user_without_settings = {
    "id": 2,
    "username": "tasha_weke",
}

user_without_notifications = {
    "id": 3,
    "username": "edward_wanjohi",
    "settings": {},
}


def is_notified(user: dict) -> bool:
    settings = user.get("settings")
    if not isinstance(settings, dict):
        return False
    return bool(settings.get("notifications", False))


print("User 1 (notifications set):", is_notified(user_with_notifications))
print("User 2 (no settings):", is_notified(user_without_settings))
print("User 3 (settings, no notifications):", is_notified(user_without_notifications))
