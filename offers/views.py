"""
Offers views — Generate, release, accept/decline (Steps 8–9)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.core.paginator import Paginator

from .models import OfferLetter
from candidates.models import CandidateApplication, ApplicationStatusLog
from accounts.models import User
from notifications.utils import send_notification


def offer_desk_required(view_func):
    from functools import wraps

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:staff_login')
        if request.user.role not in [User.Role.OFFER_DESK, User.Role.WFM_SPOC]:
            messages.error(request, 'Access restricted to Offer Desk Team.')
            return redirect('dashboard:staff')
        return view_func(request, *args, **kwargs)
    return wrapper


@offer_desk_required
def offer_queue(request):
    """Applications cleared for offer generation."""
    apps = CandidateApplication.objects.filter(
        status=CandidateApplication.Status.QC_CLEARED
    ).order_by('submitted_at')
    paginator = Paginator(apps, 15)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'offers/queue.html', {'page_obj': page})


@offer_desk_required
def generate_offer(request, pk):
    """Generate offer letter for an application."""
    app = get_object_or_404(
        CandidateApplication, pk=pk,
        status=CandidateApplication.Status.QC_CLEARED
    )
    offer, _ = OfferLetter.objects.get_or_create(application=app)

    if request.method == 'POST':
        offer.offer_date = request.POST.get('offer_date')
        offer.joining_date = request.POST.get('joining_date')
        offer.end_date = request.POST.get('end_date')
        offer.reporting_location = request.POST.get('reporting_location', '')
        offer.terms_and_conditions = request.POST.get('terms_and_conditions', '')
        if app.is_paid_internship():
            offer.stipend_amount = request.POST.get('stipend_amount') or None
            offer.stipend_currency = request.POST.get('stipend_currency', 'INR')

        action = request.POST.get('action', 'save')
        if action == 'release':
            offer.status = OfferLetter.OfferStatus.RELEASED
            offer.released_at = timezone.now()
            offer.generated_by = request.user
            offer.save()

            with transaction.atomic():
                old_status = app.status
                app.status = CandidateApplication.Status.OFFER_RELEASED
                app.save()
                ApplicationStatusLog.objects.create(
                    application=app,
                    from_status=old_status,
                    to_status=app.status,
                    changed_by=request.user,
                    remarks='Offer released.'
                )

            send_notification(
                recipient=app.candidate,
                title='Offer Letter Released',
                message=f'Your offer letter for {app.requisition_id} is ready. Please review and respond.',
                link=f'/offers/view/{offer.pk}/'
            )
            messages.success(request, 'Offer released to candidate.')
            return redirect('offers:queue')
        else:
            offer.status = OfferLetter.OfferStatus.GENERATED
            offer.generated_by = request.user
            offer.save()
            messages.info(request, 'Offer saved as draft.')

    return render(request, 'offers/generate.html', {'app': app, 'offer': offer})


@login_required
def view_offer(request, pk):
    """Candidate/staff view offer letter."""
    offer = get_object_or_404(OfferLetter, pk=pk)
    app = offer.application

    # Only candidate or staff can view
    if request.user.role == User.Role.CANDIDATE and app.candidate != request.user:
        messages.error(request, 'Access denied.')
        return redirect('candidates:my_applications')

    return render(request, 'offers/view_offer.html', {'offer': offer, 'app': app})


@login_required
def accept_offer(request, pk):
    """Candidate accepts/declines the offer."""
    offer = get_object_or_404(
        OfferLetter, pk=pk,
        status=OfferLetter.OfferStatus.RELEASED
    )
    app = offer.application

    if app.candidate != request.user:
        messages.error(request, 'Access denied.')
        return redirect('candidates:my_applications')

    if request.method == 'POST':
        action = request.POST.get('action', '')
        remarks = request.POST.get('remarks', '')

        if action == 'accept':
            offer.status = OfferLetter.OfferStatus.ACCEPTED
            offer.accepted_at = timezone.now()
            offer.acceptance_remarks = remarks
            offer.save()
            app.status = CandidateApplication.Status.OFFER_ACCEPTED
            app.save()
            ApplicationStatusLog.objects.create(
                application=app,
                from_status=CandidateApplication.Status.OFFER_RELEASED,
                to_status=app.status,
                changed_by=request.user,
                remarks='Candidate accepted offer.'
            )
            messages.success(request, 'Offer accepted. Please upload your onboarding documents.')
            return redirect('onboarding:upload_docs', pk=app.pk)

        elif action == 'decline':
            offer.status = OfferLetter.OfferStatus.DECLINED
            offer.declined_at = timezone.now()
            offer.acceptance_remarks = remarks
            offer.save()
            app.status = CandidateApplication.Status.OFFER_DECLINED
            app.save()
            ApplicationStatusLog.objects.create(
                application=app,
                from_status=CandidateApplication.Status.OFFER_RELEASED,
                to_status=app.status,
                changed_by=request.user,
                remarks=f'Candidate declined offer. Reason: {remarks[:100]}'
            )
            messages.info(request, 'Offer declined.')
            return redirect('candidates:my_applications')

    return render(request, 'offers/accept_offer.html', {'offer': offer, 'app': app})
