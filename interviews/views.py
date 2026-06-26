"""
Interviews views — Schedule, evaluate, record results
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.core.paginator import Paginator

from .models import Interview
from candidates.models import CandidateApplication, ApplicationStatusLog
from accounts.models import User
from notifications.utils import send_notification


@login_required
def interview_queue(request):
    """Interviews to be scheduled/conducted."""
    apps = CandidateApplication.objects.filter(
        status=CandidateApplication.Status.FULLY_APPROVED
    ).order_by('submitted_at')
    if request.user.role == User.Role.WFM_SPOC:
        apps = apps.filter(assigned_wfm_spoc=request.user)

    paginator = Paginator(apps, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'interviews/queue.html', {'page_obj': page})


@login_required
def schedule_interview(request, pk):
    """Schedule interview for an application."""
    app = get_object_or_404(
        CandidateApplication, pk=pk,
        status=CandidateApplication.Status.FULLY_APPROVED
    )
    interview, _ = Interview.objects.get_or_create(application=app)

    if request.method == 'POST':
        interview.scheduled_date = request.POST.get('scheduled_date')
        interview.interview_mode = request.POST.get('interview_mode', 'VIDEO')
        interview.meeting_link = request.POST.get('meeting_link', '')
        interview.meeting_location = request.POST.get('meeting_location', '')
        interview.scheduled_by = request.user
        interview.save()

        app.status = CandidateApplication.Status.INTERVIEW_SCHEDULED
        app.save()
        ApplicationStatusLog.objects.create(
            application=app,
            from_status=CandidateApplication.Status.FULLY_APPROVED,
            to_status=CandidateApplication.Status.INTERVIEW_SCHEDULED,
            changed_by=request.user,
            remarks='Interview scheduled.'
        )
        send_notification(
            recipient=app.candidate,
            title='Interview Scheduled',
            message=f'Your interview for {app.requisition_id} has been scheduled.',
            link=f'/candidates/application/{app.pk}/'
        )
        messages.success(request, 'Interview scheduled.')
        return redirect('interviews:queue')

    return render(request, 'interviews/schedule.html', {'app': app, 'interview': interview})


@login_required
def record_evaluation(request, pk):
    """Record interview results/scores."""
    interview = get_object_or_404(Interview, pk=pk)
    app = interview.application

    if request.method == 'POST':
        interview.technical_score = request.POST.get('technical_score') or None
        interview.functional_score = request.POST.get('functional_score') or None
        interview.problem_solving_score = request.POST.get('problem_solving_score') or None
        interview.learning_score = request.POST.get('learning_score') or None
        interview.communication_score = request.POST.get('communication_score') or None
        interview.professionalism_score = request.POST.get('professionalism_score') or None
        interview.overall_feedback = request.POST.get('overall_feedback', '')
        result = request.POST.get('result', '')
        interview.conducted_by = request.user
        interview.conducted_at = timezone.now()

        if result in ['SELECTED', 'NOT_SELECTED']:
            interview.result = result
            interview.save()

            with transaction.atomic():
                old_status = app.status
                if result == 'SELECTED':
                    app.status = CandidateApplication.Status.INTERVIEW_SELECTED
                else:
                    app.status = CandidateApplication.Status.INTERVIEW_REJECTED

                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks=f'Interview result: {result}. {interview.overall_feedback[:100]}'
                )

            send_notification(
                recipient=app.candidate,
                title='Interview Result',
                message=f'Your interview result for {app.requisition_id}: {result}.',
                link=f'/candidates/application/{app.pk}/'
            )
            messages.success(request, f'Evaluation recorded: {result}.')
            return redirect('interviews:queue')
        else:
            interview.save()
            messages.info(request, 'Evaluation saved.')

    return render(request, 'interviews/evaluation.html', {
        'interview': interview, 'app': app
    })
