"""Adapted Mi Fitness cloud client (MIT, see NOTICE)."""

from .auth.session import Session, session_from_dict, session_to_dict
from .client import MiFitClient, QrLogin
from .errors import ApiError, AuthError, MiFitError, NotificationRequiredError, RegionError, RenewalError

__all__ = [
    "ApiError", "AuthError", "MiFitClient", "MiFitError",
    "NotificationRequiredError", "QrLogin", "RegionError", "RenewalError",
    "Session", "session_from_dict", "session_to_dict",
]
