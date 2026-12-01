from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from .forms import UserRegistrationForm, AdminRegistrationForm, UserLoginForm, AdminLoginForm, UserProfileUpdateForm
from user_portal.models import Notification
from admin_portal.models import AdminActivityLog


def register_view(request):
    """User / Scholar registration view."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_portal:dashboard')
        return redirect('user_portal:dashboard')

    mode = request.GET.get('mode', 'user')

    if request.method == 'POST':
        action_type = request.POST.get('action_type', 'user')
        if action_type == 'admin':
            admin_form = AdminRegistrationForm(request.POST)
            user_form = UserRegistrationForm()
            if admin_form.is_valid():
                user = admin_form.save()
                Notification.objects.create(
                    user=user,
                    title="Mission Control Access Granted",
                    message=f"Administrator credentials activated for {user.display_name}. You now possess full staff management access.",
                    icon="bi-shield-check"
                )
                AdminActivityLog.objects.create(
                    admin_user=user,
                    action="Admin Account Registered",
                    target_model="User",
                    target_id=str(user.id),
                    details=f"New administrator registered: {user.username} ({user.email})"
                )
                login(request, user)
                messages.success(request, f"Administrator account created! Welcome to Mission Control, {user.display_name}.")
                return redirect('admin_portal:dashboard')
            else:
                mode = 'admin'
                messages.error(request, "Please correct the administrative registration errors below.")
        else:
            user_form = UserRegistrationForm(request.POST)
            admin_form = AdminRegistrationForm()
            if user_form.is_valid():
                user = user_form.save()
                Notification.objects.create(
                    user=user,
                    title="Welcome to the Polar Science Portal!",
                    message=f"Greetings, {user.first_name or user.username}. Your scientific account is active. Explore research publications, bookmark datasets, and register for global polar webinars.",
                    icon="bi-stars"
                )
                login(request, user)
                messages.success(request, f"Welcome to the Polar Science Portal, {user.display_name}! Your account has been registered successfully.")
                return redirect('user_portal:dashboard')
            else:
                mode = 'user'
                messages.error(request, "Please review the errors below and try again.")
    else:
        user_form = UserRegistrationForm()
        admin_form = AdminRegistrationForm()

    context = {
        'user_form': user_form,
        'admin_form': admin_form,
        'mode': mode,
        'title': 'Register Account | Polar Science Portal'
    }
    return render(request, 'accounts/register.html', context)


def admin_register_view(request):
    """Direct alias/shortcut for Admin registration."""
    if request.user.is_authenticated:
        return redirect('admin_portal:dashboard')

    if request.method == 'POST':
        form = AdminRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Notification.objects.create(
                user=user,
                title="Mission Control Access Granted",
                message=f"Administrator credentials activated for {user.display_name}. Full staff privileges granted.",
                icon="bi-shield-check"
            )
            AdminActivityLog.objects.create(
                admin_user=user,
                action="Admin Account Registered",
                target_model="User",
                target_id=str(user.id),
                details=f"New administrator registered: {user.username} ({user.email})"
            )
            login(request, user)
            messages.success(request, f"Administrator account created! Welcome to Mission Control, {user.display_name}.")
            return redirect('admin_portal:dashboard')
        else:
            messages.error(request, "Please review the administrative registration errors.")
    else:
        form = AdminRegistrationForm()

    return render(request, 'accounts/register.html', {
        'admin_form': form,
        'user_form': UserRegistrationForm(),
        'mode': 'admin',
        'title': 'Administrator Registration | Mission Control'
    })


def login_view(request):
    """Unified login view supporting both Scholar Login and Admin Login with clear tabs."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_portal:dashboard')
        return redirect('user_portal:dashboard')

    mode = request.GET.get('mode', 'user')

    if request.method == 'POST':
        action_type = request.POST.get('action_type', 'user')
        if action_type == 'admin':
            form = AdminLoginForm(request, data=request.POST)
            user_form = UserLoginForm()
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    if user.is_staff or user.is_superuser:
                        login(request, user)
                        messages.success(request, f"Welcome to Mission Control, Administrator {user.display_name}!")
                        next_url = request.GET.get('next')
                        return redirect(next_url if next_url else 'admin_portal:dashboard')
                    else:
                        messages.error(request, "Access Denied: This account is registered as a standard Scholar/User and does not possess Staff Administrator credentials. Please switch to 'Scholar Login' above.")
                        mode = 'admin'
                else:
                    messages.error(request, "Invalid administrator credentials.")
                    mode = 'admin'
            else:
                messages.error(request, "Invalid administrator username or password.")
                mode = 'admin'
            admin_form = form
        else:
            form = UserLoginForm(request, data=request.POST)
            admin_form = AdminLoginForm()
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    login(request, user)
                    messages.success(request, f"Welcome back, {user.display_name}!")
                    next_url = request.GET.get('next')
                    if next_url:
                        return redirect(next_url)
                    if user.is_staff or user.is_superuser:
                        return redirect('admin_portal:dashboard')
                    return redirect('user_portal:dashboard')
            messages.error(request, "Invalid username or password. Please verify your credentials.")
            mode = 'user'
            user_form = form
    else:
        user_form = UserLoginForm()
        admin_form = AdminLoginForm()

    return render(request, 'accounts/login.html', {
        'user_form': user_form,
        'admin_form': admin_form,
        'mode': mode,
        'title': 'Sign In | Polar Science Portal'
    })


def admin_login_view(request):
    """Direct alias/shortcut for Administrator Login."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_portal:dashboard')
        return redirect('user_portal:dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None and (user.is_staff or user.is_superuser):
                login(request, user)
                messages.success(request, f"Welcome to Mission Control, Administrator {user.display_name}!")
                next_url = request.GET.get('next')
                return redirect(next_url if next_url else 'admin_portal:dashboard')
            elif user is not None:
                messages.error(request, "Access Restricted: This account does not possess staff privileges. Please use Scholar Login.")
            else:
                messages.error(request, "Invalid administrator username or password.")
        else:
            messages.error(request, "Invalid administrator credentials.")
    else:
        form = AdminLoginForm()

    return render(request, 'accounts/login.html', {
        'admin_form': form,
        'user_form': UserLoginForm(),
        'mode': 'admin',
        'title': 'Administrator Sign In | Mission Control'
    })


def logout_view(request):
    logout(request)
    messages.info(request, "You have been securely signed out. Thank you for contributing to polar science outreach.")
    return redirect('home')


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your scientific profile has been updated successfully.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors in the profile form.")
    else:
        form = UserProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form, 'title': 'My Profile | Polar Science Portal'})


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password was changed successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the error below.")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/password_change.html', {'form': form, 'title': 'Change Password | Polar Science Portal'})
