import secrets

from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import redirect, render

from .models import Customer


RESET_SESSION_SECONDS = 10 * 60


def forgot_password(request):
    if request.method == "POST":
        email = (request.POST.get("email") or "").strip().lower()
        if not email:
            messages.error(request, "Please enter your email address.")
            return render(request, "forgotPassword.html", status=400)

        user = Customer.objects.filter(email__iexact=email).first()
        if user is None:
            messages.error(request, "Email not registered.")
            return render(request, "forgotPassword.html", status=400)

        otp = str(secrets.randbelow(900000) + 100000)
        user.otp = otp
        user.save(update_fields=["otp"])

        try:
            send_mail(
                subject="Password Reset OTP",
                message=f"Your password reset code is {otp}. It expires in 10 minutes.",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:
            user.otp = ""
            user.save(update_fields=["otp"])
            messages.error(request, "The reset email could not be sent. Please try again later.")
            return render(request, "forgotPassword.html", status=503)

        request.session["password_reset_email"] = user.email
        request.session.pop("otp", None)
        request.session.set_expiry(RESET_SESSION_SECONDS)
        messages.success(request, "A password reset code has been sent to your email.")
        return redirect("/verifyOtp")

    return render(request, "forgotPassword.html")


def verify_otp(request):
    email = request.session.get("password_reset_email")
    if not email:
        messages.error(request, "Please request a new password reset code.")
        return redirect("/forgotPassword")

    if request.method == "POST":
        otp = (request.POST.get("otp") or "").strip()
        user = Customer.objects.filter(email=email, otp=otp).first() if otp else None
        if user is None:
            messages.error(request, "Enter a valid reset code.")
            return render(request, "verifyOtp.html", status=400)

        request.session["otp"] = otp
        request.session.set_expiry(RESET_SESSION_SECONDS)
        messages.success(request, "Code verified.")
        return redirect("/updatePassword")

    return render(request, "verifyOtp.html")


def update_password(request):
    email = request.session.get("password_reset_email")
    otp = request.session.get("otp")
    if not email or not otp:
        messages.error(request, "Please verify your reset code first.")
        return redirect("/verifyOtp")

    user = Customer.objects.filter(email=email, otp=otp).first()
    if user is None:
        request.session.pop("otp", None)
        request.session.pop("password_reset_email", None)
        messages.error(request, "Your reset code is invalid or expired. Please request a new one.")
        return redirect("/forgotPassword")

    if request.method == "POST":
        password = request.POST.get("pwd") or ""
        confirm = request.POST.get("cpwd") or ""
        if len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")
            return render(request, "updatePassword.html", status=400)
        if password != confirm:
            messages.error(request, "Passwords do not match.")
            return render(request, "updatePassword.html", status=400)
        try:
            validate_password(password, user=user)
        except ValidationError as exc:
            for error in exc.messages:
                messages.error(request, error)
            return render(request, "updatePassword.html", status=400)

        user.pwd = make_password(password)
        user.otp = ""
        user.save(update_fields=["pwd", "otp"])
        request.session.pop("otp", None)
        request.session.pop("password_reset_email", None)
        messages.success(request, "Password has been changed.")
        return redirect("/login")

    return render(request, "updatePassword.html")
