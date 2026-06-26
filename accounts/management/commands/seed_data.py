from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from candidates.models import Country, ApplicationWindow
from django.utils import timezone
from datetime import date

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds Country Compliance Master and Test User Accounts'

    def handle(self, *args, **options):
        self.stdout.write("Seeding application windows...")
        # Create standard application windows for this year and next year
        current_year = date.today().year
        for year in [current_year, current_year + 1]:
            ApplicationWindow.objects.get_or_create(
                window_type=ApplicationWindow.WindowType.APRIL,
                year=year,
                defaults={
                    'start_date': date(year, 4, 1),
                    'end_date': date(year, 4, 30),
                    'is_active': True
                }
            )
            ApplicationWindow.objects.get_or_create(
                window_type=ApplicationWindow.WindowType.OCTOBER,
                year=year,
                defaults={
                    'start_date': date(year, 10, 1),
                    'end_date': date(year, 10, 31),
                    'is_active': True
                }
            )

        self.stdout.write("Seeding country compliance records...")
        countries = [
            {
                'name': 'India',
                'code': 'IND',
                'region': 'INDIA',
                'paid_allowed': True,
                'unpaid_allowed': True,
                'requires_visa': False,
                'requires_noc': True,
                'compliance_notes': 'Offshore internships are default unpaid. Paid requires COO/CPO exception approvals. Aadhaar Card and NOC from college are mandatory.'
            },
            {
                'name': 'United States',
                'code': 'USA',
                'region': 'AMERICAS',
                'paid_allowed': True,
                'unpaid_allowed': False,
                'requires_visa': True,
                'requires_noc': False,
                'compliance_notes': 'Americas region enforces PAID ONLY model due to local labor laws (FLSA regulations). Visa and citizenship details are mandatory for onshore interns.'
            },
            {
                'name': 'Singapore',
                'code': 'SGP',
                'region': 'APAC',
                'paid_allowed': False,
                'unpaid_allowed': True,
                'requires_visa': True,
                'requires_noc': True,
                'compliance_notes': 'APAC / Singapore complies with strict academic internship parameters. UNPAID ONLY permitted unless school-approved work-study program. Visa and NOC from college are required.'
            },
            {
                'name': 'United Kingdom',
                'code': 'GBR',
                'region': 'EMEA',
                'paid_allowed': True,
                'unpaid_allowed': True,
                'requires_visa': True,
                'requires_noc': True,
                'compliance_notes': 'EMEA region allows both Paid and Unpaid internships. National Insurance or visa work parameters must be checked. NOC is required for academic sandwich placements.'
            }
        ]

        for c_data in countries:
            Country.objects.update_or_create(
                code=c_data['code'],
                defaults=c_data
            )

        self.stdout.write("Seeding test users...")
        test_users = [
            {
                'username': 'candidate',
                'email': 'candidate@techmahindra.com',
                'first_name': 'Niharika',
                'last_name': 'Verma',
                'role': User.Role.CANDIDATE,
                'department': 'Engineering',
                'location': 'Pune'
            },
            {
                'username': 'wfm_spoc',
                'email': 'wfm_spoc@techmahindra.com',
                'first_name': 'Amit',
                'last_name': 'Sharma',
                'role': User.Role.WFM_SPOC,
                'department': 'Workforce Management',
                'location': 'Hyderabad',
                'employee_id': 'EMP1001'
            },
            {
                'username': 'wfm_sl_head',
                'email': 'sl_head@techmahindra.com',
                'first_name': 'Sanjay',
                'last_name': 'Joshi',
                'role': User.Role.WFM_SL_HEAD,
                'department': 'Cloud Services',
                'location': 'Bangalore',
                'employee_id': 'EMP1002'
            },
            {
                'username': 'campus_head',
                'email': 'campus_head@techmahindra.com',
                'first_name': 'Priya',
                'last_name': 'Nair',
                'role': User.Role.CAMPUS_HEAD,
                'department': 'Campus Relations',
                'location': 'Mumbai',
                'employee_id': 'EMP1003'
            },
            {
                'username': 'coo_approver',
                'email': 'coo@techmahindra.com',
                'first_name': 'CP',
                'last_name': 'Gurnani',
                'role': User.Role.COO,
                'department': 'Operations',
                'location': 'Noida',
                'employee_id': 'EMP1004'
            },
            {
                'username': 'cpo_approver',
                'email': 'cpo@techmahindra.com',
                'first_name': 'Harshvendra',
                'last_name': 'Soin',
                'role': User.Role.CPO,
                'department': 'Human Resources',
                'location': 'Pune',
                'employee_id': 'EMP1005'
            },
            {
                'username': 'campus_team',
                'email': 'campus_team@techmahindra.com',
                'first_name': 'Rahul',
                'last_name': 'Mehta',
                'role': User.Role.CAMPUS_TEAM,
                'department': 'Campus Recruiting',
                'location': 'Chennai',
                'employee_id': 'EMP1006'
            },
            {
                'username': 'offer_desk',
                'email': 'offer_desk@techmahindra.com',
                'first_name': 'Sneha',
                'last_name': 'Reddy',
                'role': User.Role.OFFER_DESK,
                'department': 'Recruiting Operations',
                'location': 'Hyderabad',
                'employee_id': 'EMP1007'
            },
            {
                'username': 'hras',
                'email': 'hras@techmahindra.com',
                'first_name': 'Vikram',
                'last_name': 'Singh',
                'role': User.Role.HRAS,
                'department': 'HR Associate Services',
                'location': 'Pune',
                'employee_id': 'EMP1008'
            },
            {
                'username': 'rpa_team',
                'email': 'rpa_team@techmahindra.com',
                'first_name': 'Bot',
                'last_name': 'Admin',
                'role': User.Role.RPA_TEAM,
                'department': 'Automation RPA',
                'location': 'Bangalore',
                'employee_id': 'EMP1009'
            },
            {
                'username': 'reporting_manager',
                'email': 'reporting_manager@techmahindra.com',
                'first_name': 'Ramesh',
                'last_name': 'Subramaniam',
                'role': User.Role.REPORTING_MANAGER,
                'department': 'Software Development',
                'location': 'Chennai',
                'employee_id': 'EMP1010'
            },
            {
                'username': 'hub_tim',
                'email': 'hub_tim@techmahindra.com',
                'first_name': 'Karan',
                'last_name': 'Malhotra',
                'role': User.Role.HUB_TIM,
                'department': 'Induction & Asset Hub',
                'location': 'Hyderabad',
                'employee_id': 'EMP1011'
            },
            {
                'username': 'admin',
                'email': 'admin@techmahindra.com',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': User.Role.WFM_SPOC,
                'is_staff': True,
                'is_superuser': True,
                'employee_id': 'EMP0001'
            }
        ]

        for u_data in test_users:
            is_staff = u_data.pop('is_staff', False)
            is_superuser = u_data.pop('is_superuser', False)
            username = u_data['username']
            
            user, created = User.objects.get_or_create(
                username=username,
                defaults=u_data
            )
            
            user.set_password('Pass@123')
            user.is_staff = is_staff or is_superuser
            user.is_superuser = is_superuser
            user.save()
            
            status_str = "created" if created else "updated"
            self.stdout.write(f"User {username} ({user.get_role_display()}) {status_str}")

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully! All accounts password: Pass@123"))
