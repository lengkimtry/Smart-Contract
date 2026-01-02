# apps/users/views/__init__.py
# For now, just import from the main views.py file to avoid dependency issues
try:
    from ..views import (
        LoginView,
        LogoutView,
        UserProfileView
    )
except ImportError:
    # Create placeholder views
    LoginView = None
    LogoutView = None
    UserProfileView = None

# These views are not implemented yet
RequestAccessView = None
ActivateInvitationView = None
AdminPasswordResetView = None
CheckInvitationView = None
UserAccessRequestAdminViewSet = None
PasswordChangeView = None

__all__ = [
    'LoginView',
    'LogoutView',
    'PasswordChangeView',
    'UserProfileView',
    'RequestAccessView',
    'ActivateInvitationView',
    'AdminPasswordResetView',
    'CheckInvitationView',
    'UserAccessRequestAdminViewSet',
]