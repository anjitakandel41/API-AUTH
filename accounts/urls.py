from django.urls import path
from .views import GoogleLoginView

from .views import (
    RegisterView,
    VerifyEmailView,
    LoginView,
    LogoutView,
    TokenRefreshView,
    ForgotPasswordView,
    ResetPasswordView,
    ChangePasswordView,
    GoogleLoginView,
)

urlpatterns = [

    path(
        "signup/",
        RegisterView.as_view(),
        name="signup",
    ),

    path(
        "verify-email/<uid>/<token>/",
        VerifyEmailView.as_view(),
        name="verify-email",
    ),

    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),


    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

     path(
        "forgot-password/",
        ForgotPasswordView.as_view(),
        name="forgot-password",
    ),

    path(
        "reset-password/<uid>/<token>/",
        ResetPasswordView.as_view(),
        name="reset-password",
    ),

    path(
        "change-password/",
        ChangePasswordView.as_view(),
        name="change-password",
    ),

    path(
    "google/",
    GoogleLoginView.as_view(),
    name="google-login",
),
]