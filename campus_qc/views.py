"""
Campus QC views — Compliance screening (Step 7)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator

from .models import CampusQCRecord
from candidates.models import CandidateApplication, ApplicationStatusLog
from accounts.models import User
from notifications.utils import send_notification


def campus_role_required(view_func):
    from functools import wraps

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:staff_login')
        if request.user.role not in [User.Role.CAMPUS_TEAM, User.Role.CAMPUS_HEAD]:
            messages.error(request, 'Access restricted to Campus Team.')
            return redirect('dashboard:staff')
        return view_func(request, *args, **kwargs)
    return wrapper


@campus_role_required
def qc_queue(request):
    apps = CandidateApplication.objects.filter(
        status=CandidateApplication.Status.INTERVIEW_SELECTED
    ).order_by('submitted_at')

    paginator = Paginator(apps, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'campus_qc/queue.html', {'page_obj': page})


@campus_role_required
def qc_screen(request, pk):
    app = get_object_or_404(
        CandidateApplication, pk=pk,
        status=CandidateApplication.Status.INTERVIEW_SELECTED
    )
    record, _ = CampusQCRecord.objects.get_or_create(application=app)

    if request.method == 'POST':
        record.resume_verified = bool(request.POST.get('resume_verified'))
        record.aadhaar_verified = bool(request.POST.get('aadhaar_verified'))
        record.educational_docs_verified = bool(request.POST.get('educational_docs_verified'))
        record.noc_verified = bool(request.POST.get('noc_verified'))
        record.visa_citizenship_verified = bool(request.POST.get('visa_citizenship_verified'))
        record.eligibility_validated = bool(request.POST.get('eligibility_validated'))
        record.duration_validated = bool(request.POST.get('duration_validated'))
        record.compensation_validated = bool(request.POST.get('compensation_validated'))
        record.policy_compliant = bool(request.POST.get('policy_compliant'))
        record.remarks = request.POST.get('remarks', '')
        record.screened_by = request.user

        result = request.POST.get('result', '')
        if result in ['CLEARED', 'NOT_CLEARED']:
            record.result = result
            record.save()

            with transaction.atomic():
                old_status = app.status
                app.status = (
                    CandidateApplication.Status.QC_CLEARED
                    if result == 'CLEARED'
                    else CandidateApplication.Status.QC_FAILED
                )
                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks=f'Campus QC {result}. {record.remarks[:100]}'
                )

            send_notification(
                recipient=app.candidate,
                title='Campus QC Update',
                message=f'Campus QC {result} for application {app.requisition_id}.',
                link=f'/candidates/application/{app.pk}/'
            )
            messages.success(request, f'QC Result: {result}')
            return redirect('campus_qc:queue')
        else:
            record.save()
            messages.info(request, 'QC progress saved.')

    return render(request, 'campus_qc/screen.html', {
        'app': app, 'record': record,
        'documents': app.documents.all()
    })
