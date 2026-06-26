"""
Accounts views — Registration, Login, Logout, Profile
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import CandidateRegistrationForm, CandidateLoginForm, StaffLoginForm, ProfileUpdateForm
from .models import User


def candidate_register(request):
    """Candidate self-registration."""
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    form = CandidateRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
        return redirect('candidates:caf_create')

    return render(request, 'accounts/register.html', {'form': form})


def candidate_login(request):
    """Candidate login."""
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    form = CandidateLoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.role != User.Role.CANDIDATE:
            messages.error(request, 'Please use the Staff Login portal.')
            return redirect('accounts:staff_login')
        login(request, user)
        next_url = request.GET.get('next', 'dashboard:candidate')
        return redirect(next_url)

    return render(request, 'accounts/candidate_login.html', {'form': form})


def staff_login(request):
    """Staff/internal login."""
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    form = StaffLoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.role == User.Role.CANDIDATE:
            messages.error(request, 'Please use the Candidate Login portal.')
            return redirect('accounts:candidate_login')
        login(request, user)
        next_url = request.GET.get('next', 'dashboard:staff')
        return redirect(next_url)

    return render(request, 'accounts/staff_login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:candidate_login')


@login_required
def profile(request):
    """User profile view/update."""
    form = ProfileUpdateForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {'form': form})
