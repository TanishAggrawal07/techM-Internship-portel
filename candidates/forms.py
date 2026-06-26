"""
Candidate Application Forms — Multi-step CAF
"""
from django import forms
from .models import CandidateApplication, ApplicationDocument, Country


class CAFStep1Form(forms.ModelForm):
    """Step 1: Profile Building — Personal & Academic Details"""

    class Meta:
        model = CandidateApplication
        fields = [
            'internship_type', 'location_type', 'title',
            'first_name', 'last_name', 'email', 'phone',
            'date_of_birth', 'birth_location', 'birth_country',
            'address', 'city', 'state', 'pin_code',
            'education_pursuing', 'college_name', 'college_location',
            'current_academic_status', 'academic_year_of_passing', 'specialization',
            'about', 'skills',
        ]
        widgets = {
            'title': forms.Select(attrs={'class': 'form-select'}),
            'internship_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_internship_type'}),
            'location_type': forms.Select(attrs={'class': 'form-select', 'id': 'id_location_type'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 XXXXXXXXXX'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'birth_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City of Birth'}),
            'birth_country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country of Birth'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Full Address'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'pin_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'PIN Code'}),
            'education_pursuing': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. B.Tech Computer Science'}),
            'college_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'College / University Name'}),
            'college_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'College City'}),
            'current_academic_status': forms.Select(attrs={'class': 'form-select'}),
            'academic_year_of_passing': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2025'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Computer Science & Engineering'}),
            'about': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 6,
                'placeholder': 'Tell us about yourself (1500–2000 characters)',
                'minlength': '100'
            }),
            'skills': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Python, Java, Machine Learning'
            }),
        }

    def clean_about(self):
        about = self.cleaned_data.get('about', '')
        if len(about) < 100:
            raise forms.ValidationError('Please provide at least 100 characters.')
        return about


class CAFStep2Form(forms.ModelForm):
    """Step 2: Registration Form — Location, Duration, Compliance"""

    class Meta:
        model = CandidateApplication
        fields = [
            'region', 'country',
            'preferred_location', 'internship_duration_weeks',
            'internship_model', 'visa_status',
            'relative_emp_id', 'relative_name',
            'relative_designation', 'relative_location',
        ]
        widgets = {
            'region': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('', '-- Select Region --'),
                ('INDIA', 'India'),
                ('APAC', 'Asia Pacific'),
                ('EMEA', 'Europe, Middle East & Africa'),
                ('AMERICAS', 'Americas'),
            ]),
            'country': forms.Select(attrs={'class': 'form-select', 'id': 'id_country'}),
            'preferred_location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Pune, Hyderabad, Bangalore'
            }),
            'internship_duration_weeks': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 4, 'max': 26,
                'placeholder': 'Weeks (4–26)'
            }),
            'internship_model': forms.Select(attrs={'class': 'form-select', 'id': 'id_internship_model'}),
            'visa_status': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Visa type / Citizenship status (Onshore candidates)'
            }),
            'relative_emp_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Employee ID (optional)'}),
            'relative_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Relative Name (optional)'}),
            'relative_designation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Designation (optional)'}),
            'relative_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Location (optional)'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['country'].queryset = Country.objects.filter(is_active=True)
        self.fields['country'].empty_label = '-- Select Country --'

    def clean_internship_duration_weeks(self):
        weeks = self.cleaned_data.get('internship_duration_weeks')
        location_type = self.instance.location_type if self.instance else 'ONSHORE'
        if location_type == 'OFFSHORE':
            if weeks and (weeks < 4 or weeks > 26):
                raise forms.ValidationError('Offshore internship: 1–6 months (4–26 weeks).')
        else:
            if weeks and (weeks < 8 or weeks > 26):
                raise forms.ValidationError('Onshore internship: 2–6 months (8–26 weeks).')
        return weeks

    def clean_internship_model(self):
        model = self.cleaned_data.get('internship_model')
        country = self.cleaned_data.get('country')
        if country and model:
            if model == 'PAID' and not country.paid_allowed:
                raise forms.ValidationError(
                    f'Paid internships are not permitted in {country.name}.'
                )
            if model == 'UNPAID' and not country.unpaid_allowed:
                raise forms.ValidationError(
                    f'Unpaid internships are not permitted in {country.name}.'
                )
        return model


class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = ApplicationDocument
        fields = ['doc_type', 'file']
        widgets = {
            'doc_type': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx,.jpg,.jpeg,.png'}),
        }

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            import os
            ext = os.path.splitext(file.name)[1].lower()
            allowed = ['.pdf', '.doc', '.docx', '.jpg', '.jpeg', '.png']
            if ext not in allowed:
                raise forms.ValidationError(f'Unsupported file type. Allowed: {", ".join(allowed)}')
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError('File size must not exceed 5 MB.')
        return file
