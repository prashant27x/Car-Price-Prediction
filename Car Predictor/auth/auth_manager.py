"""
=============================================================================
CAR AI — Session & Authentication State Manager
Module: auth/auth_manager.py
=============================================================================
Maintains global session state for current logged-in user and callbacks.
=============================================================================
"""

class AuthManager:
    """Singleton session controller for managing authenticated user state."""
    _current_user = None
    _session_listeners = []

    @classmethod
    def set_user(cls, user_dict: dict):
        """Sets the active logged-in user session."""
        cls._current_user = user_dict
        cls._notify_listeners()

    @classmethod
    def get_user(cls) -> dict:
        """Returns the current user dictionary or None."""
        return cls._current_user

    @classmethod
    def get_user_id(cls) -> int:
        """Returns the active user ID or 1 as fallback."""
        if cls._current_user and "id" in cls._current_user:
            return cls._current_user["id"]
        return 1

    @classmethod
    def get_user_name(cls) -> str:
        """Returns the full name or username of current user."""
        if cls._current_user:
            return cls._current_user.get("full_name") or cls._current_user.get("username") or "User"
        return "Prashant"

    @classmethod
    def is_authenticated(cls) -> bool:
        """Checks if a user is currently logged in."""
        return cls._current_user is not None

    @classmethod
    def logout(cls):
        """Clears the active session."""
        cls._current_user = None
        cls._notify_listeners()

    @classmethod
    def register_listener(cls, callback):
        """Subscribes a callback to session change events."""
        if callback not in cls._session_listeners:
            cls._session_listeners.append(callback)

    @classmethod
    def _notify_listeners(cls):
        """Notifies all registered listeners on session change."""
        for cb in cls._session_listeners:
            try:
                cb(cls._current_user)
            except Exception:
                pass
