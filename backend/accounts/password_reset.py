import logging

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)
User = get_user_model()


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = serializers.EmailField()
        email = serializer.run_validation(request.data.get("email", ""))
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            frontend_url = getattr(settings, "FRONTEND_URL", "").rstrip("/")
            if not frontend_url:
                logger.error("FRONTEND_URL is not configured; password reset email not sent.")
            else:
                reset_url = f"{frontend_url}/reset-password?uid={uid}&token={token}"
                try:
                    send_mail(
                        "Reset your XGetawaySX password",
                        f"Use this secure link to choose a new password. It expires when used or after the reset token expires.\n\n{reset_url}\n\nIf you did not request this, you can ignore this email.",
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        fail_silently=False,
                    )
                except Exception:
                    logger.exception("Unable to send XGetawaySX password reset email")
        return Response(
            {"detail": "If an account exists for that email address, password reset instructions will be sent."},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        uid = request.data.get("uid", "")
        token = request.data.get("token", "")
        password = request.data.get("password", "")
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"detail": "This password reset link is invalid or has expired."}, status=status.HTTP_400_BAD_REQUEST)
        if not default_token_generator.check_token(user, token):
            return Response({"detail": "This password reset link is invalid or has expired."}, status=status.HTTP_400_BAD_REQUEST)
        password_validator = serializers.CharField(write_only=True)
        try:
            from django.contrib.auth.password_validation import validate_password
            validate_password(password, user=user)
        except Exception as exc:
            from django.core.exceptions import ValidationError
            if isinstance(exc, ValidationError):
                return Response({"password": list(exc.messages)}, status=status.HTTP_400_BAD_REQUEST)
            raise
        user.set_password(password)
        user.save(update_fields=["password"])
        return Response({"detail": "Your password has been reset. You can now sign in."}, status=status.HTTP_200_OK)
