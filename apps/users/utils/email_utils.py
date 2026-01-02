# apps/users/utils/email_utils.py
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_access_request_email(access_request):
    """
    Send email to admins about new access request
    """
    subject = f"New Access Request - {access_request.email}"
    
    # Admin notification
    admin_message = f"""
    New access request received:
    
    Name: {access_request.first_name} {access_request.last_name}
    Email: {access_request.email}
    Company: {access_request.company_name}
    Phone: {access_request.phone_number}
    Reason: {access_request.reason_for_access}
    
    Submitted: {access_request.requested_at.strftime('%Y-%m-%d %H:%M')}
    
    Please review at: {settings.ADMIN_URL}
    """
    
    # Send to admins
    if settings.ADMIN_EMAILS:
        send_mail(
            subject,
            admin_message,
            settings.DEFAULT_FROM_EMAIL,
            settings.ADMIN_EMAILS,
            fail_silently=True,
        )
    
    # Confirmation to requester
    user_subject = f"Access Request Received - {settings.SITE_NAME}"
    user_message = f"""
    Dear {access_request.first_name} {access_request.last_name},
    
    Thank you for your interest in {settings.SITE_NAME}.
    
    Your access request has been received and is pending admin approval.
    You will receive another email once your request has been reviewed.
    
    Request Details:
    - Email: {access_request.email}
    - Company: {access_request.company_name}
    - Submitted: {access_request.requested_at.strftime('%Y-%m-%d %H:%M')}
    
    Best regards,
    {settings.SITE_NAME} Team
    """
    
    send_mail(
        user_subject,
        user_message,
        settings.DEFAULT_FROM_EMAIL,
        [access_request.email],
        fail_silently=True,
    )

def send_invitation_email(access_request):
    """
    Send invitation email to approved user
    """
    subject = f"Your Account Has Been Approved - {settings.SITE_NAME}"
    
    message = f"""
    Dear {access_request.first_name} {access_request.last_name},
    
    Your request to access {settings.SITE_NAME} has been approved.
    
    Please use the following temporary credentials to log in:
    
    Email: {access_request.email}
    Temporary Password: {access_request.temporary_password}
    
    IMPORTANT: You must reset your password on first login.
    
    Activation URL: {settings.FRONTEND_URL}/auth/activate/{access_request.invitation_token}/
    
    This invitation will expire on {access_request.invitation_expires_at.strftime('%Y-%m-%d %H:%M')}.
    
    Best regards,
    {settings.SITE_NAME} Team
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [access_request.email],
        fail_silently=True,
    )

def send_rejection_email(access_request):
    """
    Send rejection email to user
    """
    subject = f"Access Request Update - {settings.SITE_NAME}"
    
    message = f"""
    Dear {access_request.first_name} {access_request.last_name},
    
    Thank you for your interest in {settings.SITE_NAME}.
    
    Unfortunately, your access request has not been approved at this time.
    
    Reason: {access_request.admin_notes or 'Not provided'}
    
    If you believe this was a mistake, please contact support.
    
    Best regards,
    {settings.SITE_NAME} Team
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [access_request.email],
        fail_silently=True,
    )

def send_password_reset_email(user, reset_token):
    """
    Send password reset email
    """
    subject = f"Password Reset Request - {settings.SITE_NAME}"
    reset_url = f"{settings.FRONTEND_URL}/auth/reset-password/{reset_token}/"
    
    message = f"""
    Dear {user.first_name} {user.last_name},
    
    An administrator has requested a password reset for your account.
    
    Please click the link below to reset your password:
    {reset_url}
    
    This link will expire in 24 hours.
    
    If you did not request this, please contact your administrator immediately.
    
    Best regards,
    {settings.SITE_NAME} Team
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=True,
    )