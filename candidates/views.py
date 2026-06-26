"""
Candidates views — CAF submission, compliance, application tracking
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db import transaction
from django.conf import settings

from .models import CandidateApplication, ApplicationDocument, ApplicationStatusLog, ApplicationWindow, Country
from .forms import CAFStep1Form, CAFStep2Form, DocumentUploadForm
from accounts.models import User
from notifications.utils import send_notification


def _require_candidate(view_func):
    """Decorator: only candidates can access."""
    from functools import wraps

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:candidate_login')
        if request.user.role != User.Role.CANDIDATE:
            messages.error(request, 'Access restricted to candidates.')
            return redirect('dashboard:staff')
        return view_func(request, *args, **kwargs)
    return wrapper


@_require_candidate
def caf_create(request):
    """Step 1 of CAF — Profile Building."""
    # Check if window is open
    window = ApplicationWindow.get_current_window()

    # Get or create draft application
    draft = CandidateApplication.objects.filter(
        candidate=request.user,
        status=CandidateApplication.Status.DRAFT
    ).first()

    if request.method == 'POST':
        form = CAFStep1Form(request.POST, instance=draft)
        if form.is_valid():
            app = form.save(commit=False)
            app.candidate = request.user
            app.status = CandidateApplication.Status.DRAFT
            if window:
                app.application_window = window
            app.save()
            # Save draft message
            if 'save_draft' in request.POST:
                messages.info(request, 'Draft saved.')
                return redirect('candidates:caf_step1', pk=app.pk)
            return redirect('candidates:caf_step2', pk=app.pk)
    else:
        initial = {}
        if request.user.first_name:
            initial['first_name'] = request.user.first_name
            initial['last_name'] = request.user.last_name
            initial['email'] = request.user.email
            initial['phone'] = request.user.phone
        form = CAFStep1Form(instance=draft, initial=initial)

    return render(request, 'candidates/caf_step1.html', {
        'form': form,
        'step': 1,
        'window': window,
        'window_open': (window is not None) or settings.BYPASS_WINDOW_VALIDATION,
        'draft': draft,
    })


@_require_candidate
def caf_step1(request, pk):
    """Edit Step 1 of existing draft."""
    app = get_object_or_404(
        CandidateApplication, pk=pk, candidate=request.user,
        status=CandidateApplication.Status.DRAFT
    )
    form = CAFStep1Form(request.POST or None, instance=app)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if 'save_draft' in request.POST:
            messages.info(request, 'Draft saved.')
            return redirect('candidates:caf_step1', pk=pk)
        return redirect('candidates:caf_step2', pk=pk)

    return render(request, 'candidates/caf_step1.html', {
        'form': form, 'step': 1, 'app': app,
        'window': app.application_window,
        'window_open': (app.application_window.is_open() if app.application_window else False) or settings.BYPASS_WINDOW_VALIDATION,
    })


@_require_candidate
def caf_step2(request, pk):
    """Step 2 — Registration Form (location, compliance, documents)."""
    app = get_object_or_404(
        CandidateApplication, pk=pk, candidate=request.user,
        status=CandidateApplication.Status.DRAFT
    )
    form = CAFStep2Form(request.POST or None, instance=app)
    doc_form = DocumentUploadForm(request.POST or None, request.FILES or None)

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'upload_doc' and doc_form.is_valid():
            doc = doc_form.save(commit=False)
            doc.application = app
            doc.uploaded_by = request.user
            doc.original_filename = request.FILES['file'].name
            doc.save()
            messages.success(request, 'Document uploaded.')
            return redirect('candidates:caf_step2', pk=pk)

        if form.is_valid():
            form.save()
            if 'save_draft' in request.POST:
                messages.info(request, 'Draft saved.')
                return redirect('candidates:caf_step2', pk=pk)
            return redirect('candidates:caf_review', pk=pk)

    import json
    countries = Country.objects.filter(is_active=True).values('id', 'name', 'paid_allowed', 'unpaid_allowed')
    return render(request, 'candidates/caf_step2.html', {
        'form': form,
        'doc_form': doc_form,
        'app': app,
        'step': 2,
        'documents': app.documents.all(),
        'countries_json': json.dumps(list(countries)),
    })


@_require_candidate
def caf_review(request, pk):
    """Step 3 — Review & Submit."""
    app = get_object_or_404(
        CandidateApplication, pk=pk, candidate=request.user,
        status__in=[
            CandidateApplication.Status.DRAFT,
            CandidateApplication.Status.COMPLIANCE_PENDING
        ]
    )
    window = app.application_window or ApplicationWindow.get_current_window()

    if request.method == 'POST':
        if not settings.BYPASS_WINDOW_VALIDATION and (not window or not window.is_open()):
            messages.error(request, 'Applications cannot be submitted outside the April or October window.')
            return redirect('candidates:caf_review', pk=pk)

        with transaction.atomic():
            app.status = CandidateApplication.Status.SUBMITTED
            app.submitted_at = timezone.now()
            app.application_window = window
            app.save()

            ApplicationStatusLog.objects.create(
                application=app,
                from_status=CandidateApplication.Status.DRAFT,
                to_status=CandidateApplication.Status.SUBMITTED,
                changed_by=request.user,
                remarks='Candidate submitted application.'
            )

        send_notification(
            recipient=request.user,
            title='Application Submitted',
            message=f'Your application {app.requisition_id} has been submitted successfully.',
            link=f'/candidates/application/{pk}/'
        )
        messages.success(request, f'Application {app.requisition_id} submitted successfully!')
        return redirect('candidates:application_detail', pk=pk)

    return render(request, 'candidates/caf_review.html', {
        'app': app,
        'documents': app.documents.all(),
        'step': 3,
        'window': window,
        'window_open': (window.is_open() if window else False) or settings.BYPASS_WINDOW_VALIDATION,
    })


@_require_candidate
def application_detail(request, pk):
    """Candidate's application detail & status tracker."""
    app = get_object_or_404(CandidateApplication, pk=pk, candidate=request.user)
    return render(request, 'candidates/application_detail.html', {
        'app': app,
        'documents': app.documents.all(),
        'status_logs': app.status_logs.select_related('changed_by').all()[:20],
    })


@_require_candidate
def my_applications(request):
    """List all applications for this candidate."""
    apps = CandidateApplication.objects.filter(
        candidate=request.user
    ).order_by('-created_at')
    return render(request, 'candidates/my_applications.html', {'applications': apps})


@login_required
def country_compliance_api(request, country_id):
    """AJAX endpoint — return country compliance info."""
    try:
        c = Country.objects.get(pk=country_id, is_active=True)
        return JsonResponse({
            'paid_allowed': c.paid_allowed,
            'unpaid_allowed': c.unpaid_allowed,
            'requires_visa': c.requires_visa,
            'requires_noc': c.requires_noc,
            'compliance_notes': c.compliance_notes,
            'internship_model': c.get_internship_model(),
        })
    except Country.DoesNotExist:
        return JsonResponse({'error': 'Country not found'}, status=404)
