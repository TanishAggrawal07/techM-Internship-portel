from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from accounts.models import User
from candidates.models import Country, ApplicationWindow, CandidateApplication, ApplicationDocument, ApplicationStatusLog
from approvals.models import WFMReview, ApprovalRecord
from interviews.models import Interview
from campus_qc.models import CampusQCRecord
from offers.models import OfferLetter
from onboarding.models import OnboardingRecord
from feedback.models import PerformanceReview, InternshipExit
from datetime import date, timedelta


class InternshipPortalWorkflowTest(TestCase):
    def setUp(self):
        # 1. Setup countries and windows
        self.india = Country.objects.create(
            name='India',
            code='IND',
            region='INDIA',
            paid_allowed=True,
            unpaid_allowed=True,
            requires_visa=False,
            requires_noc=True,
            is_active=True
        )
        self.usa = Country.objects.create(
            name='United States',
            code='USA',
            region='AMERICAS',
            paid_allowed=True,
            unpaid_allowed=False,
            requires_visa=True,
            requires_noc=False,
            is_active=True
        )
        
        self.window = ApplicationWindow.objects.create(
            window_type=ApplicationWindow.WindowType.APRIL,
            year=timezone.now().date().year,
            start_date=date.today() - timedelta(days=5),
            end_date=date.today() + timedelta(days=25),
            is_active=True
        )

        # 2. Setup user accounts
        self.candidate = User.objects.create_user(
            username='candidate', email='cand@techm.com', password='Pass@123',
            role=User.Role.CANDIDATE, first_name='Niharika', last_name='Verma'
        )
        self.wfm_spoc = User.objects.create_user(
            username='wfm_spoc', email='spoc@techm.com', password='Pass@123',
            role=User.Role.WFM_SPOC, first_name='Amit', last_name='Sharma'
        )
        self.wfm_sl_head = User.objects.create_user(
            username='wfm_sl_head', email='sl@techm.com', password='Pass@123',
            role=User.Role.WFM_SL_HEAD, first_name='Sanjay', last_name='Joshi'
        )
        self.campus_head = User.objects.create_user(
            username='campus_head', email='ch@techm.com', password='Pass@123',
            role=User.Role.CAMPUS_HEAD, first_name='Priya', last_name='Nair'
        )
        self.coo = User.objects.create_user(
            username='coo', email='coo@techm.com', password='Pass@123',
            role=User.Role.COO, first_name='CP', last_name='Gurnani'
        )
        self.cpo = User.objects.create_user(
            username='cpo', email='cpo@techm.com', password='Pass@123',
            role=User.Role.CPO, first_name='Harsh', last_name='Soin'
        )
        self.campus_team = User.objects.create_user(
            username='campus_team', email='ct@techm.com', password='Pass@123',
            role=User.Role.CAMPUS_TEAM, first_name='Rahul', last_name='Mehta'
        )
        self.offer_desk = User.objects.create_user(
            username='offer_desk', email='od@techm.com', password='Pass@123',
            role=User.Role.OFFER_DESK, first_name='Sneha', last_name='Reddy'
        )
        self.hras = User.objects.create_user(
            username='hras', email='hras@techm.com', password='Pass@123',
            role=User.Role.HRAS, first_name='Vikram', last_name='Singh'
        )
        self.rep_manager = User.objects.create_user(
            username='rep_manager', email='rm@techm.com', password='Pass@123',
            role=User.Role.REPORTING_MANAGER, first_name='Ramesh', last_name='Subra'
        )
        self.hub_tim = User.objects.create_user(
            username='hub_tim', email='tim@techm.com', password='Pass@123',
            role=User.Role.HUB_TIM, first_name='Karan', last_name='Malhotra'
        )

        self.client = Client()

    def test_full_internship_lifecycle(self):
        # 1. Candidate Login
        login_success = self.client.login(username='candidate', password='Pass@123')
        self.assertTrue(login_success)

        # 2. Start new CAF (Step 1)
        step1_data = {
            'internship_type': 'TECHNICAL',
            'location_type': 'ONSHORE',
            'title': 'Mr.',
            'first_name': 'Niharika',
            'last_name': 'Verma',
            'email': 'cand@techm.com',
            'phone': '9934498461',
            'date_of_birth': '2003-04-12',
            'birth_location': 'Mumbai',
            'birth_country': 'India',
            'address': 'Flat 402, Mahindra Woods, Hinjewadi',
            'city': 'Pune',
            'state': 'Maharashtra',
            'pin_code': '411057',
            'education_pursuing': 'B.Tech Engineering',
            'college_name': 'Pune University',
            'college_location': 'Pune',
            'current_academic_status': 'ONGOING',
            'academic_year_of_passing': '2025',
            'specialization': 'Computer Science',
            'about': 'Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.',
            'skills': 'Python, Testing, Automation',
        }
        response = self.client.post(reverse('candidates:caf_create'), step1_data)
        self.assertEqual(response.status_code, 302)  # Should redirect to Step 2
        
        app = CandidateApplication.objects.get(candidate=self.candidate)
        self.assertEqual(app.status, CandidateApplication.Status.DRAFT)

        # 3. Save details for Step 2
        step2_data = {
            'region': 'INDIA',
            'country': self.india.pk,
            'preferred_location': 'Pune',
            'internship_duration_weeks': 12,
            'internship_model': 'PAID',  # Paid internship -> exception routing!
            'visa_status': 'Citizen',
            'relative_name': '',
            'relative_emp_id': '',
            'relative_designation': '',
            'relative_location': '',
        }
        response = self.client.post(reverse('candidates:caf_step2', kwargs={'pk': app.pk}), step2_data)
        self.assertEqual(response.status_code, 302)  # Should redirect to Review

        # 4. Review and Submit Step 3
        response = self.client.post(reverse('candidates:caf_review', kwargs={'pk': app.pk}))
        self.assertEqual(response.status_code, 302)  # Redirects to detail page
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.SUBMITTED)

        # Logout candidate
        self.client.logout()

        # 5. Routing verification & WFM SPOC Queue check
        # Since it was submitted, let's route it.
        # WFM SPOC can see submitted applications or route them.
        # In our project model, how does routing to WFM SPOC happen?
        # Let's assign WFM SPOC to it
        app.assigned_wfm_spoc = self.wfm_spoc
        app.status = CandidateApplication.Status.ROUTED
        app.save()

        # Log in WFM SPOC
        self.client.login(username='wfm_spoc', password='Pass@123')
        
        # Check WFM SPOC Queue
        response = self.client.get(reverse('approvals:wfm_queue'))
        self.assertEqual(response.status_code, 200)
        
        # Perform WFM Assessment Checklist & Approve
        review_data = {
            'demand_verified': 'on',
            'role_fit_verified': 'on',
            'timeline_verified': 'on',
            'capacity_available': 'on',
            'resume_reviewed': 'on',
            'review_comments': 'Capacity verified, profile looks like a strong fit.',
            'decision': 'APPROVED',
            'decision_remarks': 'Approved by WFM SPOC.',
        }
        response = self.client.post(reverse('approvals:wfm_review', kwargs={'pk': app.pk}), review_data)
        self.assertEqual(response.status_code, 302)

        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.WFM_APPROVED)
        self.client.logout()

        # 6. Multi-level Approvals (WFM SL Head -> Campus Head -> COO (since Paid Technical))
        # Approval chain should exist.
        records = ApprovalRecord.objects.filter(application=app)
        self.assertEqual(records.count(), 3)  # SL Head, Campus Head, COO

        levels = [
            (self.wfm_sl_head, 'wfm_sl_head'),
            (self.campus_head, 'campus_head'),
            (self.coo, 'coo')
        ]

        for user, username in levels:
            self.client.login(username=username, password='Pass@123')
            
            # Find approval record
            record = records.get(level=user.role)
            response = self.client.post(reverse('approvals:approval_action', kwargs={'pk': record.pk}), {
                'decision': 'APPROVED',
                'remarks': f'Approved at {user.get_role_display()} level.'
            })
            self.assertEqual(response.status_code, 302)
            self.client.logout()

        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.FULLY_APPROVED)

        # 7. SME Interview Scheduling
        self.client.login(username='wfm_spoc', password='Pass@123')
        
        response = self.client.post(reverse('interviews:schedule', kwargs={'pk': app.pk}), {
            'scheduled_date': '2026-07-01T10:00',
            'interview_mode': 'VIDEO',
            'meeting_link': 'https://teams.microsoft.com/testlink',
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.INTERVIEW_SCHEDULED)

        # Record SME Panel Feedback & Scores
        interview = Interview.objects.get(application=app)
        response = self.client.post(reverse('interviews:evaluate', kwargs={'pk': interview.pk}), {
            'technical_score': 8,
            'functional_score': 8,
            'problem_solving_score': 9,
            'learning_score': 8,
            'communication_score': 9,
            'professionalism_score': 8,
            'overall_feedback': 'Strong candidates with excellent Python background.',
            'result': 'SELECTED'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.INTERVIEW_SELECTED)
        self.client.logout()

        # 8. Campus QC Document Audit
        self.client.login(username='campus_team', password='Pass@123')
        response = self.client.post(reverse('campus_qc:screen', kwargs={'pk': app.pk}), {
            'resume_verified': 'on',
            'aadhaar_verified': 'on',
            'educational_docs_verified': 'on',
            'noc_verified': 'on',
            'visa_citizenship_verified': 'on',
            'eligibility_validated': 'on',
            'duration_validated': 'on',
            'compensation_validated': 'on',
            'policy_compliant': 'on',
            'remarks': 'All verified and policy compliant.',
            'result': 'CLEARED'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.QC_CLEARED)
        self.client.logout()

        # 9. Offer Letter Release
        self.client.login(username='offer_desk', password='Pass@123')
        response = self.client.post(reverse('offers:generate_offer', kwargs={'pk': app.pk}), {
            'offer_date': '2026-06-25',
            'joining_date': '2026-07-05',
            'end_date': '2026-10-05',
            'reporting_location': 'Pune Office',
            'stipend_amount': 15000,
            'stipend_currency': 'INR',
            'terms_and_conditions': 'Must complete induction.',
            'action': 'release'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.OFFER_RELEASED)
        self.client.logout()

        # 10. Candidate Offer Acceptance
        self.client.login(username='candidate', password='Pass@123')
        offer = OfferLetter.objects.get(application=app)
        response = self.client.post(reverse('offers:accept_offer', kwargs={'pk': offer.pk}), {
            'action': 'accept',
            'remarks': 'I accept the offer with pleasure.'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.OFFER_ACCEPTED)

        # Upload Onboarding Docs & Confirm
        response = self.client.post(reverse('onboarding:upload_docs', kwargs={'pk': app.pk}), {
            'confirm': '1'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.ONBOARDING)
        self.client.logout()

        # 11. Complete Onboarding Checklist (HRAS)
        self.client.login(username='hras', password='Pass@123')
        response = self.client.post(reverse('onboarding:checklist', kwargs={'pk': app.pk}), {
            'docs_verified': 'on',
            'gid_requested': 'on',
            'gid_created': 'on',
            'gid_value': 'TM123456',
            'manager_allocated': 'on',
            'mentor_allocated': 'on',
            'project_assigned': 'on',
            'project_name': 'AWS Integration',
            'asset_allocated': 'on',
            'asset_details': 'Laptop LP123',
            'access_provisioned': 'on',
            'induction_completed': 'on',
            'induction_date': '2026-07-06',
            'duration_validated': 'on',
            'remarks': 'Induction completed successfully.',
            'action': 'complete'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.ACTIVE)
        self.assertEqual(app.gid, 'TM123456')
        self.client.logout()

        # 12. Reporting Manager 30-Day Review
        self.client.login(username='rep_manager', password='Pass@123')
        response = self.client.post(reverse('feedback:add_review', kwargs={'pk': app.pk}), {
            'review_period': '30-Day',
            'performance_rating': 4,
            'learning_progress_rating': 4,
            'utilization_rating': 5,
            'engagement_rating': 4,
            'professional_behaviour_rating': 5,
            'overall_rating': 4,
            'learning_path_assigned': 'Python DevOps',
            'project_assignment': 'Sandbox Automation',
            'assessment_type': 'Weekly demo',
            'employment_recommendation': 'RECOMMENDED_FTE',
            'additional_remarks': 'Intern is learning fast.'
        })
        self.assertEqual(response.status_code, 302)
        
        reviews = PerformanceReview.objects.filter(application=app)
        self.assertEqual(reviews.count(), 1)

        # 13. Internship Separation & Exit Clearances
        response = self.client.post(reverse('feedback:exit_management', kwargs={'pk': app.pk}), {
            'exit_date': '2026-10-05',
            'exit_reason': 'COMPLETED',
            'final_evaluation_done': 'on',
            'assets_returned': 'on',
            'access_revoked': 'on',
            'certificate_issued': 'on',
            'exit_remarks': 'Cleared exit formalities.',
            'action': 'close'
        })
        self.assertEqual(response.status_code, 302)
        
        app.refresh_from_db()
        self.assertEqual(app.status, CandidateApplication.Status.COMPLETED)
        self.client.logout()
