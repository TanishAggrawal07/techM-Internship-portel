"""
Approvals views — WFM review, hierarchical approvals
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.core.paginator import Paginator

from .models import WFMReview, ApprovalRecord
from candidates.models import CandidateApplication, ApplicationStatusLog
from accounts.models import User
from notifications.utils import send_notification


def role_required(*roles):
    from functools import wraps

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:staff_login')
            if request.user.role not in roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('dashboard:staff')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@role_required(User.Role.WFM_SPOC)
def wfm_queue(request):
    """WFM SPOC — applications assigned to them."""
    apps = CandidateApplication.objects.filter(
        assigned_wfm_spoc=request.user,
        status__in=[
            CandidateApplication.Status.ROUTED,
            CandidateApplication.Status.WFM_REVIEW,
        ]
    ).order_by('submitted_at')

    paginator = Paginator(apps, 15)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'approvals/wfm_queue.html', {
        'page_obj': page,
        'title': 'Applications Pending Review',
    })


@role_required(User.Role.WFM_SPOC)
def wfm_review(request, pk):
    """WFM SPOC reviews an application."""
    app = get_object_or_404(
        CandidateApplication, pk=pk,
        assigned_wfm_spoc=request.user,
        status__in=[
            CandidateApplication.Status.ROUTED,
            CandidateApplication.Status.WFM_REVIEW,
        ]
    )
    review, _ = WFMReview.objects.get_or_create(application=app, reviewed_by=request.user)

    if request.method == 'POST':
        # Update checklist
        review.demand_verified = bool(request.POST.get('demand_verified'))
        review.role_fit_verified = bool(request.POST.get('role_fit_verified'))
        review.timeline_verified = bool(request.POST.get('timeline_verified'))
        review.capacity_available = bool(request.POST.get('capacity_available'))
        review.resume_reviewed = bool(request.POST.get('resume_reviewed'))
        review.review_comments = request.POST.get('review_comments', '')
        decision = request.POST.get('decision', '')
        review.decision_remarks = request.POST.get('decision_remarks', '')

        if decision in ['APPROVED', 'HELD', 'REJECTED']:
            review.decision = decision
            review.save()

            with transaction.atomic():
                old_status = app.status
                if decision == 'APPROVED':
                    app.status = CandidateApplication.Status.WFM_APPROVED
                    # Trigger approval workflow creation
                    _create_approval_chain(app)
                elif decision == 'HELD':
                    app.status = CandidateApplication.Status.WFM_HELD
                else:
                    app.status = CandidateApplication.Status.WFM_REJECTED

                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks=review.decision_remarks
                )

            send_notification(
                recipient=app.candidate,
                title=f'Application Update — {app.requisition_id}',
                message=f'Your application has been {decision.lower()} by WFM SPOC.',
                link=f'/candidates/application/{app.pk}/'
            )
            messages.success(request, f'Application {app.requisition_id} marked as {decision}.')
            return redirect('approvals:wfm_queue')
        else:
            review.save()
            messages.info(request, 'Review progress saved.')

    return render(request, 'approvals/wfm_review_detail.html', {
        'app': app,
        'review': review,
        'documents': app.documents.all(),
    })


def _create_approval_chain(app):
    """Create required approval records based on internship type/model."""
    levels = [ApprovalRecord.Level.WFM_SL_HEAD, ApprovalRecord.Level.CAMPUS_HEAD]
    if app.requires_coo_approval():
        levels.append(ApprovalRecord.Level.COO)
    elif app.requires_cpo_approval():
        levels.append(ApprovalRecord.Level.CPO)

    for level in levels:
        ApprovalRecord.objects.get_or_create(
            application=app,
            level=level,
            defaults={'decision': ApprovalRecord.Decision.PENDING}
        )


@login_required
def approval_queue(request):
    """Generic approval queue for SL Head, Campus Head, COO, CPO."""
    role = request.user.role
    level_map = {
        User.Role.WFM_SL_HEAD: ApprovalRecord.Level.WFM_SL_HEAD,
        User.Role.CAMPUS_HEAD: ApprovalRecord.Level.CAMPUS_HEAD,
        User.Role.COO: ApprovalRecord.Level.COO,
        User.Role.CPO: ApprovalRecord.Level.CPO,
    }
    if role not in level_map:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    level = level_map[role]
    pending_records = ApprovalRecord.objects.filter(
        level=level,
        decision=ApprovalRecord.Decision.PENDING
    ).select_related('application', 'application__candidate').order_by('created_at')

    paginator = Paginator(pending_records, 15)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'approvals/approval_queue.html', {
        'page_obj': page,
        'level_display': dict(ApprovalRecord.Level.choices)[level],
    })


@login_required
def approval_action(request, pk):
    """Approve or reject at current approver's level."""
    role = request.user.role
    level_map = {
        User.Role.WFM_SL_HEAD: ApprovalRecord.Level.WFM_SL_HEAD,
        User.Role.CAMPUS_HEAD: ApprovalRecord.Level.CAMPUS_HEAD,
        User.Role.COO: ApprovalRecord.Level.COO,
        User.Role.CPO: ApprovalRecord.Level.CPO,
    }
    if role not in level_map:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    record = get_object_or_404(
        ApprovalRecord, pk=pk,
        level=level_map[role],
        decision=ApprovalRecord.Decision.PENDING
    )
    app = record.application

    if request.method == 'POST':
        decision = request.POST.get('decision')
        remarks = request.POST.get('remarks', '')

        if decision not in ['APPROVED', 'REJECTED']:
            messages.error(request, 'Invalid decision.')
            return redirect('approvals:approval_queue')

        with transaction.atomic():
            record.decision = decision
            record.approver = request.user
            record.remarks = remarks
            record.decided_at = timezone.now()
            record.save()

            old_status = app.status
            if decision == 'APPROVED':
                new_status = _next_status_after_approval(app, record.level)
            else:
                new_status = _rejected_status(record.level)

            app.status = new_status
            app.save()

            ApplicationStatusLog.objects.create(
                application=app,
                from_status=old_status,
                to_status=new_status,
                changed_by=request.user,
                remarks=remarks
            )

        send_notification(
            recipient=app.candidate,
            title=f'Approval Update — {app.requisition_id}',
            message=f'Your application has been {decision.lower()} at {record.get_level_display()} level.',
            link=f'/candidates/application/{app.pk}/'
        )
        messages.success(request, f'Decision recorded: {decision}.')
        return redirect('approvals:approval_queue')

    return render(request, 'approvals/approval_action.html', {
        'record': record,
        'app': app,
        'documents': app.documents.all(),
    })


def _next_status_after_approval(app, level):
    """Determine next status after an approval at given level."""
    from candidates.models import CandidateApplication as CA
    next_map = {
        ApprovalRecord.Level.WFM_SL_HEAD: CA.Status.SL_HEAD_APPROVED,
        ApprovalRecord.Level.CAMPUS_HEAD: CA.Status.CAMPUS_HEAD_APPROVED,
        ApprovalRecord.Level.COO: CA.Status.COO_APPROVED,
        ApprovalRecord.Level.CPO: CA.Status.CPO_APPROVED,
    }
    status = next_map.get(level, CA.Status.FULLY_APPROVED)

    # If no further approvals needed, mark fully approved
    remaining = ApprovalRecord.objects.filter(
        application=app,
        decision=ApprovalRecord.Decision.PENDING
    ).exclude(level=level).count()

    if remaining == 0:
        return CA.Status.FULLY_APPROVED
    return status


def _rejected_status(level):
    from candidates.models import CandidateApplication as CA
    rejected_map = {
        ApprovalRecord.Level.WFM_SL_HEAD: CA.Status.SL_HEAD_REJECTED,
        ApprovalRecord.Level.CAMPUS_HEAD: CA.Status.CAMPUS_HEAD_REJECTED,
        ApprovalRecord.Level.COO: CA.Status.COO_REJECTED,
        ApprovalRecord.Level.CPO: CA.Status.CPO_REJECTED,
    }
    return rejected_map.get(level, CA.Status.WFM_REJECTED)
