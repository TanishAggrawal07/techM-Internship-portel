"""
Onboarding views — Document upload, GID, induction tracking (Step 10)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator

from .models import OnboardingRecord
from candidates.models import CandidateApplication, ApplicationStatusLog, ApplicationDocument
from candidates.forms import DocumentUploadForm
from accounts.models import User
from notifications.utils import send_notification


@login_required
def upload_docs(request, pk):
    """Candidate uploads onboarding documents post offer acceptance."""
    app = get_object_or_404(
        CandidateApplication, pk=pk,
        candidate=request.user,
        status=CandidateApplication.Status.OFFER_ACCEPTED
    )
    doc_form = DocumentUploadForm(request.POST or None, request.FILES or None)

    if request.method == 'POST':
        if 'upload_doc' in request.POST and doc_form.is_valid():
            doc = doc_form.save(commit=False)
            doc.application = app
            doc.uploaded_by = request.user
            doc.original_filename = request.FILES['file'].name
            doc.save()
            messages.success(request, 'Document uploaded.')
            return redirect('onboarding:upload_docs', pk=pk)

        if 'confirm' in request.POST:
            app.status = CandidateApplication.Status.ONBOARDING
            app.save()
            ApplicationStatusLog.objects.create(
                application=app,
                from_status=CandidateApplication.Status.OFFER_ACCEPTED,
                to_status=CandidateApplication.Status.ONBOARDING,
                changed_by=request.user,
                remarks='Candidate confirmed onboarding document submission.'
            )
            messages.success(request, 'Documents submitted. Your onboarding is being processed.')
            return redirect('candidates:application_detail', pk=pk)

    return render(request, 'onboarding/upload_docs.html', {
        'app': app,
        'doc_form': doc_form,
        'documents': app.documents.all()
    })


@login_required
def onboarding_queue(request):
    """HRAS/HUB-TIM onboarding queue."""
    if request.user.role not in [User.Role.HRAS, User.Role.HUB_TIM, User.Role.RPA_TEAM]:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    apps = CandidateApplication.objects.filter(
        status=CandidateApplication.Status.ONBOARDING
    ).order_by('updated_at')
    paginator = Paginator(apps, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'onboarding/queue.html', {'page_obj': page})


@login_required
def onboarding_checklist(request, pk):
    """Process onboarding checklist for an application."""
    if request.user.role not in [User.Role.HRAS, User.Role.HUB_TIM, User.Role.RPA_TEAM]:
        messages.error(request, 'Access denied.')
        return redirect('dashboard:staff')

    app = get_object_or_404(
        CandidateApplication, pk=pk,
        status=CandidateApplication.Status.ONBOARDING
    )
    record, _ = OnboardingRecord.objects.get_or_create(application=app)

    if request.method == 'POST':
        # Update checklist fields
        record.docs_verified = bool(request.POST.get('docs_verified'))
        record.gid_requested = bool(request.POST.get('gid_requested'))
        record.gid_created = bool(request.POST.get('gid_created'))
        record.gid_value = request.POST.get('gid_value', '')
        record.manager_allocated = bool(request.POST.get('manager_allocated'))
        record.mentor_allocated = bool(request.POST.get('mentor_allocated'))
        record.project_assigned = bool(request.POST.get('project_assigned'))
        record.project_name = request.POST.get('project_name', '')
        record.asset_allocated = bool(request.POST.get('asset_allocated'))
        record.asset_details = request.POST.get('asset_details', '')
        record.access_provisioned = bool(request.POST.get('access_provisioned'))
        record.induction_completed = bool(request.POST.get('induction_completed'))
        record.induction_date = request.POST.get('induction_date') or None
        record.duration_validated = bool(request.POST.get('duration_validated'))
        record.remarks = request.POST.get('remarks', '')

        # Update manager and mentor if sent or checked
        manager_id = request.POST.get('reporting_manager')
        if manager_id:
            try:
                app.reporting_manager = User.objects.get(pk=manager_id)
            except User.DoesNotExist:
                pass
        elif record.manager_allocated and not app.reporting_manager:
            mgr = User.objects.filter(role=User.Role.REPORTING_MANAGER).first()
            if mgr:
                app.reporting_manager = mgr

        mentor_id = request.POST.get('mentor')
        if mentor_id:
            try:
                app.mentor = User.objects.get(pk=mentor_id)
            except User.DoesNotExist:
                pass
        elif record.mentor_allocated and not app.mentor:
            # Fall back to any staff user like a WFM SPOC
            mnt = User.objects.filter(role=User.Role.WFM_SPOC).first()
            if mnt:
                app.mentor = mnt

        app.save()

        if request.POST.get('action') == 'complete' and record.is_complete:
            record.status = OnboardingRecord.Status.COMPLETED
            record.save()

            # Update GID on application
            if record.gid_value:
                app.gid = record.gid_value

            with transaction.atomic():
                old_status = app.status
                app.status = CandidateApplication.Status.ACTIVE
                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks='Onboarding completed. Intern is now active.'
                )

            send_notification(
                recipient=app.candidate,
                title='Onboarding Complete',
                message=f'Welcome! Your onboarding for {app.requisition_id} is complete. GID: {record.gid_value}',
                link=f'/candidates/application/{app.pk}/'
            )
            messages.success(request, 'Onboarding completed successfully!')
            return redirect('onboarding:queue')
        else:
            record.status = OnboardingRecord.Status.IN_PROGRESS
            record.save()
            messages.info(request, 'Onboarding progress saved.')

    managers = User.objects.filter(role=User.Role.REPORTING_MANAGER)
    mentors = User.objects.exclude(role=User.Role.CANDIDATE)

    return render(request, 'onboarding/checklist.html', {
        'app': app, 'record': record,
        'documents': app.documents.all(),
        'managers': managers,
        'mentors': mentors,
    })
