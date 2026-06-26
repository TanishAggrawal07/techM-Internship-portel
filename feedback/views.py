"""
Feedback views — Performance reviews & exit management (Steps 11–12)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator
from django.utils import timezone

from .models import PerformanceReview, InternshipExit
from candidates.models import CandidateApplication, ApplicationStatusLog
from accounts.models import User
from notifications.utils import send_notification


@login_required
def performance_queue(request):
    """Reporting manager — active interns for review."""
    if request.user.role != User.Role.REPORTING_MANAGER:
        messages.error(request, 'Access restricted to Reporting Managers.')
        return redirect('dashboard:staff')

    interns = CandidateApplication.objects.filter(
        reporting_manager=request.user,
        status=CandidateApplication.Status.ACTIVE
    ).order_by('onboarding_date')

    paginator = Paginator(interns, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'feedback/queue.html', {'page_obj': page})


@login_required
def add_review(request, pk):
    """Add performance review for an intern."""
    if request.user.role != User.Role.REPORTING_MANAGER:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    app = get_object_or_404(
        CandidateApplication, pk=pk,
        reporting_manager=request.user
    )

    if request.method == 'POST':
        review = PerformanceReview(
            application=app,
            reviewed_by=request.user,
            review_period=request.POST.get('review_period', '30-Day'),
            performance_rating=request.POST.get('performance_rating') or None,
            learning_progress_rating=request.POST.get('learning_progress_rating') or None,
            utilization_rating=request.POST.get('utilization_rating') or None,
            engagement_rating=request.POST.get('engagement_rating') or None,
            professional_behaviour_rating=request.POST.get('professional_behaviour_rating') or None,
            overall_rating=request.POST.get('overall_rating') or None,
            learning_path_assigned=request.POST.get('learning_path_assigned', ''),
            project_assignment=request.POST.get('project_assignment', ''),
            assessment_type=request.POST.get('assessment_type', ''),
            employment_recommendation=request.POST.get('employment_recommendation', ''),
            additional_remarks=request.POST.get('additional_remarks', ''),
        )
        review.save()
        messages.success(request, f'Performance review submitted for {app.full_name}.')
        return redirect('feedback:queue')

    reviews = app.performance_reviews.all()
    return render(request, 'feedback/review_form.html', {'app': app, 'reviews': reviews})


@login_required
def exit_management(request, pk):
    """Initiate internship exit/completion."""
    if request.user.role not in [
        User.Role.REPORTING_MANAGER, User.Role.HRAS, User.Role.CAMPUS_TEAM
    ]:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    app = get_object_or_404(
        CandidateApplication, pk=pk,
        status=CandidateApplication.Status.ACTIVE
    )

    exit_record, _ = InternshipExit.objects.get_or_create(
        application=app,
        defaults={'exit_date': app.completion_date or timezone.now().date()}
    )

    if request.method == 'POST':
        exit_record.exit_date = request.POST.get('exit_date')
        exit_record.exit_reason = request.POST.get('exit_reason', 'COMPLETED')
        exit_record.final_evaluation_done = bool(request.POST.get('final_evaluation_done'))
        exit_record.assets_returned = bool(request.POST.get('assets_returned'))
        exit_record.access_revoked = bool(request.POST.get('access_revoked'))
        exit_record.certificate_issued = bool(request.POST.get('certificate_issued'))
        exit_record.exit_remarks = request.POST.get('exit_remarks', '')
        exit_record.processed_by = request.user

        if 'certificate_file' in request.FILES:
            exit_record.certificate_file = request.FILES['certificate_file']

        all_done = (
            exit_record.final_evaluation_done and
            exit_record.assets_returned and
            exit_record.access_revoked
        )

        if request.POST.get('action') == 'close' and all_done:
            exit_record.save()
            with transaction.atomic():
                old_status = app.status
                app.status = CandidateApplication.Status.COMPLETED
                app.completion_date = exit_record.exit_date
                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks=f'Internship closed: {exit_record.exit_reason}'
                )

            send_notification(
                recipient=app.candidate,
                title='Internship Completed',
                message=f'Your internship {app.requisition_id} has been completed. Thank you for your contribution!',
                link=f'/candidates/application/{app.pk}/'
            )
            messages.success(request, 'Internship closed successfully.')
            return redirect('dashboard:staff')
        else:
            exit_record.save()
            messages.info(request, 'Exit record saved.')

    return render(request, 'feedback/exit_form.html', {
        'app': app, 'exit_record': exit_record
    })
