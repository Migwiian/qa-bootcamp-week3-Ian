def is_notified(user: dict) -> bool:
    settings = user.get("settings")
    if not isinstance(settings, dict):
        return False
    return bool(settings.get("notifications", False))
