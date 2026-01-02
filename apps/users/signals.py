# apps/users/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import User, UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Create user profile when user is created
    """
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    """
    Send welcome email when user is created via invitation
    """
    if created and instance.registered_via == 'invitation':
        subject = f"Welcome to {settings.SITE_NAME}!"
        
        message = f"""
        Dear {instance.first_name} {instance.last_name},
        
        Welcome to {settings.SITE_NAME}!
        
        Your account has been successfully activated and is ready to use.
        
        You can log in at: {settings.FRONTEND_URL}/auth/login/
        
        If you have any questions, please contact support.
        
        Best regards,
        {settings.SITE_NAME} Team
        """
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [instance.email],
            fail_silently=True,
        )