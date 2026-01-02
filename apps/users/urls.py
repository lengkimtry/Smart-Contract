# apps/users/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

# Use modular views instead of main views (they're working better)
LoginView = None
LogoutView = None  
UserProfileView = None

# Import from modular structure - these are working perfectly
try:
    from .views.auth_views import LoginView, LogoutView
    print(f"Successfully imported auth views - LoginView: {LoginView}, LogoutView: {LogoutView}")
except ImportError as e:
    print(f"Could not import auth views: {e}")

try:
    from .views.profile_views import UserProfileView
    print(f"Successfully imported UserProfileView: {UserProfileView}")
except ImportError as e:
    print(f"Could not import UserProfileView: {e}")

# Import additional views from modular structure
PasswordChangeView = None
RequestAccessView = None  
ActivateInvitationView = None
AdminPasswordResetView = None
CheckInvitationView = None
UserAccessRequestAdminViewSet = None

try:
    from .views.auth_views import PasswordChangeView
    print("Successfully imported PasswordChangeView")
except ImportError as e:
    print(f"Could not import PasswordChangeView: {e}")

try:
    from .views.invitation_views import (
        RequestAccessView,
        ActivateInvitationView,
        AdminPasswordResetView,
        CheckInvitationView
    )
    print("Successfully imported invitation views")
except ImportError as e:
    print(f"Could not import invitation views: {e}")

try:
    from .views.admin_views import UserAccessRequestAdminViewSet  
    print("Successfully imported UserAccessRequestAdminViewSet")
except ImportError as e:
    print(f"Could not import UserAccessRequestAdminViewSet: {e}")

router = DefaultRouter()
if UserAccessRequestAdminViewSet:
    router.register(r'admin/access-requests', UserAccessRequestAdminViewSet, basename='admin-access-requests')

urlpatterns = [
    # Token refresh (always available)
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # Include router URLs
    path('', include(router.urls)),
]

# Add URLs only if views exist
if LoginView:
    urlpatterns.append(path('login/', LoginView.as_view(), name='user-login'))
    print("Added LoginView URL")
else:
    print("LoginView is None, not adding URL")

if LogoutView:
    urlpatterns.append(path('logout/', LogoutView.as_view(), name='user-logout'))
    print("Added LogoutView URL")
else:
    print("LogoutView is None, not adding URL")

if UserProfileView:
    urlpatterns.append(path('profile/', UserProfileView.as_view(), name='user-profile'))

if PasswordChangeView:
    urlpatterns.append(path('password/change/', PasswordChangeView.as_view(), name='password-change'))

if RequestAccessView:
    urlpatterns.append(path('request-access/', RequestAccessView.as_view(), name='request-access'))

if ActivateInvitationView:
    urlpatterns.append(path('activate-invitation/', ActivateInvitationView.as_view(), name='activate-invitation'))

if CheckInvitationView:
    urlpatterns.append(path('check-invitation/', CheckInvitationView.as_view(), name='check-invitation'))

if AdminPasswordResetView:
    urlpatterns.append(path('admin/reset-password/', AdminPasswordResetView.as_view(), name='admin-reset-password'))