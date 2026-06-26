"""
Dashboard views — role-specific dashboards with stats
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.utils import timezone

from accounts.models import User
from candidates.models import CandidateApplication, ApplicationWindow


@login_required
def index(request):
    """Route to correct dashboard based on role."""
    if request.user.role == User.Role.CANDIDATE:
        return redirect('dashboard:candidate')
    return redirect('dashboard:staff')


@login_required
def candidate_dashboard(request):
    """Candidate-facing dashboard."""
    if request.user.role != User.Role.CANDIDATE:
        return redirect('dashboard:staff')

    applications = CandidateApplication.objects.filter(
        candidate=request.user
    ).order_by('-created_at')

    window = ApplicationWindow.get_current_window()
    has_active_draft = applications.filter(
        status=CandidateApplication.Status.DRAFT
    ).exists()

    return render(request, 'dashboard/candidate.html', {
        'applications': applications,
        'window': window,
        'window_open': window.is_open() if window else False,
        'has_active_draft': has_active_draft,
        'total_applications': applications.count(),
        'active_internship': applications.filter(
            status=CandidateApplication.Status.ACTIVE
        ).first(),
    })


@login_required
def staff_dashboard(request):
    """Staff dashboard — tailored to role."""
    role = request.user.role
    if role == User.Role.CANDIDATE:
        return redirect('dashboard:candidate')

    context = {
        'role': role,
        'role_display': request.user.get_role_display(),
    }

    # Stats for WFM SPOC
    if role == User.Role.WFM_SPOC:
        context.update({
            'pending_review': CandidateApplication.objects.filter(
                assigned_wfm_spoc=request.user,
                status__in=[CandidateApplication.Status.ROUTED, CandidateApplication.Status.WFM_REVIEW]
            ).count(),
            'approved_this_month': CandidateApplication.objects.filter(
                assigned_wfm_spoc=request.user,
                status=CandidateApplication.Status.WFM_APPROVED,
                updated_at__month=timezone.now().month
            ).count(),
            'recent_apps': CandidateApplication.objects.filter(
                assigned_wfm_spoc=request.user
            ).order_by('-updated_at')[:5],
        })

    # Stats for approvers
    elif role in [User.Role.WFM_SL_HEAD, User.Role.CAMPUS_HEAD, User.Role.COO, User.Role.CPO]:
        from approvals.models import ApprovalRecord
        level_map = {
            User.Role.WFM_SL_HEAD: ApprovalRecord.Level.WFM_SL_HEAD,
            User.Role.CAMPUS_HEAD: ApprovalRecord.Level.CAMPUS_HEAD,
            User.Role.COO: ApprovalRecord.Level.COO,
            User.Role.CPO: ApprovalRecord.Level.CPO,
        }
        level = level_map.get(role)
        context.update({
            'pending_approvals': ApprovalRecord.objects.filter(
                level=level,
                decision=ApprovalRecord.Decision.PENDING
            ).count(),
            'recent_approvals': ApprovalRecord.objects.filter(
                level=level
            ).select_related('application').order_by('-created_at')[:5],
        })

    # Overall stats
    context['total_active'] = CandidateApplication.objects.filter(
        status=CandidateApplication.Status.ACTIVE
    ).count()

    context['total_submitted_window'] = CandidateApplication.objects.filter(
        status__in=[
            CandidateApplication.Status.SUBMITTED,
            CandidateApplication.Status.ROUTED,
            CandidateApplication.Status.WFM_REVIEW,
        ]
    ).count()

    context['status_breakdown'] = (
        CandidateApplication.objects
        .values('status')
        .annotate(count=Count('id'))
        .order_by('-count')[:8]
    )

    return render(request, 'dashboard/staff.html', context)
