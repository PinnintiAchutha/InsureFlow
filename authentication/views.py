"""Web and API views for authentication."""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from audit.models import AuditAction, UserActivity
from audit.services import log_audit_event, log_user_activity
from authentication.forms import (
    LocalPasswordResetConfirmForm,
    LocalPasswordResetRequestForm,
    UserLoginForm,
    UserProfileForm,
    UserRegistrationForm,
    UserUpdateForm,
)
from authentication.models import User, UserProfile
from authentication.serializers import (
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)
from authentication.services import (
    confirm_local_password_reset,
    register_user,
    request_local_password_reset,
)
from core.permissions import IsAdminOrStaff


def register_view(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = register_user(
                username=cd["username"],
                email=cd["email"],
                password=cd["password"],
                first_name=cd.get("first_name", ""),
                last_name=cd.get("last_name", ""),
                phone_number=cd.get("phone_number", ""),
                role=cd["role"],
                ip_address=getattr(request, "client_ip", None),
            )
            login(request, user)
            messages.success(request, "Welcome to InsureFlow! Your account has been created.")
            return redirect("core:dashboard")
    else:
        form = UserRegistrationForm()
    return render(request, "authentication/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    if request.method == "POST":
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            ip = getattr(request, "client_ip", None)
            log_audit_event(
                actor=user,
                action=AuditAction.LOGIN,
                model_name="User",
                object_id=user.pk,
                object_repr=user.username,
                ip_address=ip,
            )
            log_user_activity(user=user, activity_type="LOGIN", description="Logged into InsureFlow", ip_address=ip)
            messages.success(request, f"Signed in as {user.username}.")
            next_url = request.GET.get("next") or "core:dashboard"
            return redirect(next_url)
    else:
        form = UserLoginForm()
    return render(request, "authentication/login.html", {"form": form})


@login_required
def logout_view(request):
    if request.method == "POST":
        user = request.user
        ip = getattr(request, "client_ip", None)
        log_audit_event(
            actor=user,
            action=AuditAction.LOGOUT,
            model_name="User",
            object_id=user.pk,
            object_repr=user.username,
            ip_address=ip,
        )
        log_user_activity(user=user, activity_type="LOGOUT", description="Signed out of InsureFlow", ip_address=ip)
        logout(request)
        messages.info(request, "You have been logged out.")
    return redirect("core:landing")


def password_reset_request_view(request):
    generated_token = None
    if request.method == "POST":
        form = LocalPasswordResetRequestForm(request.POST)
        if form.is_valid():
            token_obj = request_local_password_reset(form.cleaned_data["email"])
            if token_obj:
                generated_token = token_obj.token
                messages.success(
                    request,
                    "Local password reset token generated. Use the token below on the confirmation form.",
                )
            else:
                messages.warning(request, "If that email exists in our local directory, a reset token was created.")
    else:
        form = LocalPasswordResetRequestForm()
    return render(
        request,
        "authentication/password_reset_request.html",
        {"form": form, "generated_token": generated_token},
    )


def password_reset_confirm_view(request):
    initial = {"token": request.GET.get("token", "")}
    if request.method == "POST":
        form = LocalPasswordResetConfirmForm(request.POST)
        if form.is_valid():
            ok = confirm_local_password_reset(
                token=form.cleaned_data["token"],
                new_password=form.cleaned_data["new_password"],
                ip_address=getattr(request, "client_ip", None),
            )
            if ok:
                messages.success(request, "Your password has been reset. You can now sign in.")
                return redirect("authentication:login")
            messages.error(request, "Invalid or expired reset token.")
    else:
        form = LocalPasswordResetConfirmForm(initial=initial)
    return render(request, "authentication/password_reset_confirm.html", {"form": form})


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            log_user_activity(
                user=request.user,
                activity_type="PROFILE_UPDATE",
                description="Updated profile settings",
                ip_address=getattr(request, "client_ip", None),
            )
            messages.success(request, "Profile settings updated successfully.")
            return redirect("authentication:profile")
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = UserProfileForm(instance=profile)

    activities = UserActivity.objects.filter(user=request.user)[:15]
    return render(
        request,
        "authentication/profile.html",
        {"u_form": u_form, "p_form": p_form, "activities": activities},
    )


# --- DRF API Views ---
class RegisterAPIView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        user = register_user(
            username=d["username"],
            email=d["email"],
            password=d["password"],
            first_name=d.get("first_name", ""),
            last_name=d.get("last_name", ""),
            phone_number=d.get("phone_number", ""),
            role=d.get("role", "CUSTOMER"),
            ip_address=getattr(request, "client_ip", None),
        )
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class MeAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class LocalPasswordResetRequestAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = request_local_password_reset(serializer.validated_data["email"])
        return Response(
            {
                "detail": "Local password reset processed.",
                "token": token_obj.token if token_obj else None,
            },
            status=status.HTTP_200_OK,
        )


class LocalPasswordResetConfirmAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ok = confirm_local_password_reset(
            token=serializer.validated_data["token"],
            new_password=serializer.validated_data["new_password"],
            ip_address=getattr(request, "client_ip", None),
        )
        if not ok:
            return Response({"detail": "Invalid or expired token."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Password reset successful."}, status=status.HTTP_200_OK)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("profile").all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrStaff]
    filterset_fields = ["role", "is_active", "is_verified"]
    search_fields = ["username", "email", "first_name", "last_name"]
