from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import (
    urlsafe_base64_encode,
    urlsafe_base64_decode,
)
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework.views import APIView
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from django.utils.encoding import (
    force_bytes,
    force_str,
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenRefreshSerializer

from .models import User

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    ForgotPasswordSerializer,
    ResetPasswordSerializer,
    ChangePasswordSerializer,
    GoogleLoginSerializer,
)

def get_tokens(user):
    refresh = RefreshToken.for_user(user)

    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def send_verification_email(user):

    uid = urlsafe_base64_encode(
        force_bytes(user.pk)
    )

    token = PasswordResetTokenGenerator().make_token(user)

    verify_url = (
        f"http://127.0.0.1:8000/api/auth/verify-email/"
        f"{uid}/{token}/"
    )

    send_mail(
        subject="Verify your email",
        message=f"""
Hi {user.first_name or user.username},

Welcome!

Please verify your email.

{verify_url}

Thank you.
""",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
@extend_schema(
    request=RegisterSerializer,
    responses=RegisterSerializer,
)
class RegisterView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = RegisterSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        user = serializer.save()

        send_verification_email(user)

        return Response(
            {
                "message":
                "Registration successful. Please check your email to verify your account."
            },
            status=status.HTTP_201_CREATED,
        )
@extend_schema(
    request=RegisterSerializer,
    responses=RegisterSerializer,
)
class VerifyEmailView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, uid, token):

        try:

            user_id = force_str(
                urlsafe_base64_decode(uid)
            )

            user = User.objects.get(
                pk=user_id
            )

        except Exception:

            return Response(
                {
                    "message":
                    "Invalid verification link."
                },
                status=400,
            )

        if PasswordResetTokenGenerator().check_token(
            user,
            token,
        ):

            user.is_active = True
            user.is_email_verified = True
            user.save()

            return Response(
                {
                    "message":
                    "Email verified successfully."
                }
            )

        return Response(
            {
                "message":
                "Verification link expired."
            },
            status=400,
        )
@extend_schema(
    request=LoginSerializer,
)
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Login successful",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "is_email_verified": user.is_email_verified,
                },
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            },
            status=status.HTTP_200_OK,
        )
@extend_schema(
    request=TokenRefreshSerializer,
)
class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {
                    "message": "Refresh token is required."
                },
                status=400,
            )

        try:

            token = RefreshToken(refresh_token)

            token.blacklist()

            return Response(
                {
                    "message": "Logout successful."
                }
            )

        except TokenError:

            return Response(
                {
                    "message": "Invalid token."
                },
                status=400,
            )
@extend_schema(
    request=TokenRefreshSerializer,
)       
class TokenRefreshView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = TokenRefreshSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        return Response(serializer.validated_data)
    

@extend_schema(
        request=ForgotPasswordSerializer,
        
    )
class ForgotPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ForgotPasswordSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        email = serializer.validated_data["email"]

        try:
            user = User.objects.get(email=email)

        except User.DoesNotExist:

            return Response(
                {
                    "message": "User not found."
                },
                status=404,
            )

        uid = urlsafe_base64_encode(
            force_bytes(user.pk)
        )

        token = PasswordResetTokenGenerator().make_token(user)

        reset_link = (
            f"http://127.0.0.1:8000/api/auth/reset-password/"
            f"{uid}/{token}/"
        )

        send_mail(
            subject="Reset Password",
            message=f"""
Hello {user.username},

Click the link below to reset your password.

{reset_link}

If you didn't request this, ignore this email.
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {
                "message":
                "Password reset link sent successfully."
            }
        )
    

@extend_schema(
    request=ResetPasswordSerializer,
)    
class ResetPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request, uid, token):

        serializer = ResetPasswordSerializer(
            data={
                "uid": uid,
                "token": token,
                **request.data,
            }
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:

            user_id = force_str(
                urlsafe_base64_decode(uid)
            )

            user = User.objects.get(
                pk=user_id
            )

        except Exception:

            return Response(
                {
                    "message":
                    "Invalid user."
                },
                status=400,
            )

        if not PasswordResetTokenGenerator().check_token(
            user,
            token,
        ):

            return Response(
                {
                    "message":
                    "Invalid or expired token."
                },
                status=400,
            )

        user.set_password(
            serializer.validated_data["password"]
        )

        user.save()

        return Response(
            {
                "message":
                "Password reset successful."
            }
        )
@extend_schema(
        request=ChangePasswordSerializer,
)
class ChangePasswordView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = ChangePasswordSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        if not request.user.check_password(
            serializer.validated_data["old_password"]
        ):

            return Response(
                {
                    "message":
                    "Old password is incorrect."
                },
                status=400,
            )

        request.user.set_password(
            serializer.validated_data["new_password"]
        )

        request.user.save()

        return Response(
            {
                "message":
                "Password changed successfully."
            }
        )
@extend_schema(
        request=GoogleLoginSerializer,
  )
class GoogleLoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = GoogleLoginSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        token = serializer.validated_data["token"]

        try:

            info = id_token.verify_oauth2_token(
                token,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID,
            )

            email = info["email"]

            first_name = info.get("given_name", "")

            last_name = info.get("family_name", "")

            google_id = info["sub"]

        except Exception:

            return Response(
                {
                    "message": "Invalid Google token."
                },
                status=400,
            )

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": email.split("@")[0],
                "first_name": first_name,
                "last_name": last_name,
                "google_id": google_id,
                "is_email_verified": True,
                "is_active": True,
            },
        )

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                "message": "Google login successful.",
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "username": user.username,
                },
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            }
        )