from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from .forms import RegisterForm, LoginForm, ProfileUpdateForm, CustomPasswordChangeForm


def register_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('surveys:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to FormPulse, {user.username}! Your account has been created.')
            return redirect('surveys:dashboard')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('surveys:dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')

            # Redirect to next page if specified
            next_url = request.GET.get('next', 'surveys:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('surveys:landing')


@login_required
def profile_view(request):
    """Display and update user profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    # Get user statistics
    total_surveys = request.user.surveys.count()
    total_responses = sum(survey.responses.count() for survey in request.user.surveys.all())

    context = {
        'form': form,
        'total_surveys': total_surveys,
        'total_responses': total_responses,
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def change_password_view(request):
    """Handle password change."""
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed successfully!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomPasswordChangeForm(request.user)

    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
def settings_view(request):
    """User settings page."""
    return render(request, 'accounts/settings.html')


@login_required
@require_http_methods(["POST"])
def delete_account_view(request):
    """Delete user account."""
    user = request.user
    logout(request)
    user.delete()
    messages.info(request, 'Your account has been deleted.')
    return redirect('surveys:landing')
