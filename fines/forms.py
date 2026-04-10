from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.core.validators import MinValueValidator
from django.utils import timezone

from .models import Fine, VehicleOwner, ViolationRule


vehicle_number_validator = RegexValidator(
    regex=r'^[A-Za-z]{2}[0-9]{2}[A-Za-z]{2}[0-9]{4}$',
    message='Vehicle number must be in format: 2 letters + 2 numbers + 2 letters + 4 numbers (example: MH19EP9877).',
)


class UserLoginForm(forms.Form):
    vehicle_registration_number = forms.CharField(
        max_length=10,
        min_length=10,
        validators=[vehicle_number_validator],
        error_messages={
            'required': 'Vehicle registration number is required.',
            'min_length': 'Vehicle registration number must be exactly 10 characters.',
            'max_length': 'Vehicle registration number must be exactly 10 characters.',
        },
    )
    dob_password = forms.CharField(
        max_length=8,
        help_text='Enter DOB as DDMMYYYY (example: 23081995).',
        widget=forms.PasswordInput,
        error_messages={
            'required': 'DOB password is required.',
            'max_length': 'DOB password must be exactly 8 digits in DDMMYYYY format.',
        },
    )

    def clean_vehicle_registration_number(self):
        return self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')

    def clean_dob_password(self):
        value = self.cleaned_data['dob_password'].strip()
        if len(value) != 8 or not value.isdigit():
            raise ValidationError('DOB password must be 8 digits in DDMMYYYY format (example: 23081995).')
        return value

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

        self.fields['vehicle_registration_number'].widget.attrs.update({
            'oninput': "this.value=this.value.toUpperCase().replace(/\\s/g,'')",
            'style': 'text-transform: uppercase;',
            'autocomplete': 'off',
        })


class VehicleOwnerForm(forms.ModelForm):
    class Meta:
        model = VehicleOwner
        fields = [
            'owner_name',
            'vehicle_registration_number',
            'dob',
            'license_issue_date',
            'rc_book_issue_date',
        ]
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'license_issue_date': forms.DateInput(attrs={'type': 'date'}),
            'rc_book_issue_date': forms.DateInput(attrs={'type': 'date'}),
        }
        error_messages = {
            'owner_name': {
                'required': 'Owner name is required.',
            },
            'vehicle_registration_number': {
                'required': 'Vehicle registration number is required.',
                'unique': 'This vehicle registration number is already registered.',
                'max_length': 'Vehicle registration number must be exactly 10 characters.',
            },
            'dob': {
                'required': 'Date of birth is required.',
                'invalid': 'Enter a valid date of birth.',
            },
            'license_issue_date': {
                'required': 'License issue date is required.',
                'invalid': 'Enter a valid license issue date.',
            },
            'rc_book_issue_date': {
                'required': 'RC book issue date is required.',
                'invalid': 'Enter a valid RC book issue date.',
            },
        }

    def clean_owner_name(self):
        name = self.cleaned_data['owner_name'].strip()
        if not name:
            raise ValidationError('Owner name cannot be blank.')
        return name

    def clean_vehicle_registration_number(self):
        value = self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')
        if len(value) != 10:
            raise ValidationError('Vehicle registration number must be exactly 10 characters.')
        vehicle_number_validator(value)
        return value

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

        self.fields['license_issue_date'].required = True
        self.fields['rc_book_issue_date'].required = True

        self.fields['vehicle_registration_number'].widget.attrs.update({
            'oninput': "this.value=this.value.toUpperCase().replace(/\\s/g,'')",
            'style': 'text-transform: uppercase;',
            'autocomplete': 'off',
        })

    def save(self, commit=True):
        vehicle_number = self.cleaned_data['vehicle_registration_number']
        owner_name = self.cleaned_data['owner_name']

        user, _ = User.objects.get_or_create(username=vehicle_number)
        user.first_name = owner_name

        instance = super().save(commit=False)
        instance.user = user

        if commit:
            instance.save()
        return instance


class FineForm(forms.ModelForm):
    vehicle_registration_number = forms.CharField(
        max_length=10,
        min_length=10,
        validators=[vehicle_number_validator],
        error_messages={
            'required': 'Vehicle registration number is required.',
            'min_length': 'Vehicle registration number must be exactly 10 characters.',
            'max_length': 'Vehicle registration number must be exactly 10 characters.',
        },
    )
    violation_types = forms.ModelMultipleChoiceField(
        queryset=ViolationRule.objects.all(),
        widget=forms.SelectMultiple,
        required=True,
        error_messages={
            'required': 'Select at least one rule violation.',
            'invalid_list': 'Invalid rule selection.',
        },
    )
    fine_amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=True,
        validators=[MinValueValidator(0)],
        error_messages={
            'required': 'Fine amount is required.',
            'invalid': 'Enter a valid fine amount.',
            'max_digits': 'Fine amount is too large.',
            'max_decimal_places': 'Fine amount can have at most 2 decimal places.',
        },
    )

    class Meta:
        model = Fine
        fields = [
            'vehicle_registration_number',
            'violation_types',
            'description',
            'fine_amount',
            'violation_image',
            'violation_date',
            'is_paid',
        ]
        widgets = {
            'violation_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
        error_messages = {
            'description': {
                'required': 'Description is required.',
            },
            'violation_image': {
                'required': 'Violation image is required.',
                'invalid': 'Upload a valid image file.',
            },
            'violation_date': {
                'required': 'Violation date and time is required.',
                'invalid': 'Enter a valid violation date and time.',
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        grouped_choices = []
        grouped_map = {}
        rules_qs = ViolationRule.objects.all().order_by('category', 'name')
        for rule in rules_qs:
            group_label = rule.get_category_display()
            option_label = f"{rule.name} - Rs. {rule.fine_amount}"
            if rule.legal_section:
                option_label += f" ({rule.legal_section})"
            grouped_map.setdefault(group_label, []).append((str(rule.id), option_label))
        for group_label, options in grouped_map.items():
            grouped_choices.append((group_label, options))
        self.fields['violation_types'].choices = grouped_choices

        for name, field in self.fields.items():
            if name == 'violation_types':
                field.widget.attrs['class'] = 'd-none'
            elif name == 'is_paid':
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'

        self.fields['vehicle_registration_number'].widget.attrs.update({
            'oninput': "this.value=this.value.toUpperCase().replace(/\\s/g,'')",
            'style': 'text-transform: uppercase;',
            'autocomplete': 'off',
        })

        self.fields['description'].required = True
        self.fields['description'].help_text = 'Enter each violation detail as a bullet point.'
        self.fields['description'].widget.attrs['rows'] = 5
        self.fields['description'].error_messages = {
            'required': 'Description is required.',
        }

        self.fields['violation_date'].required = True
        self.fields['violation_date'].error_messages = {
            'required': 'Violation date and time is required.',
            'invalid': 'Enter a valid violation date and time.',
        }

        if self.instance and self.instance.pk:
            self.fields['violation_image'].required = False
        else:
            self.fields['violation_image'].required = True
        self.fields['violation_image'].error_messages = {
            'required': 'Violation image is required.',
            'invalid': 'Upload a valid image file.',
        }

        self.rule_metadata = {
            str(rule.id): {
                'name': rule.name,
                'description': rule.default_description,
                'amount': float(rule.fine_amount),
                'legal_section': rule.legal_section,
                'penalty_note': rule.penalty_note,
            }
            for rule in rules_qs
        }

        if self.instance and self.instance.pk:
            self.fields['vehicle_registration_number'].initial = self.instance.owner.vehicle_registration_number
            self.fields['violation_date'].initial = timezone.localtime(self.instance.violation_date).strftime('%Y-%m-%dT%H:%M')
            selected_rule_ids = list(self.instance.violation_types.values_list('pk', flat=True))

            # Legacy fallback: older fines may have description/amount but no linked m2m rules.
            if not selected_rule_ids and self.instance.description:
                desc = self.instance.description.lower()
                inferred_ids = []
                for rule in rules_qs:
                    if rule.name.lower() in desc or rule.default_description.lower() in desc:
                        inferred_ids.append(rule.pk)
                selected_rule_ids = inferred_ids

            self.fields['violation_types'].initial = selected_rule_ids
            self.fields['description'].initial = self.instance.description
            self.fields['fine_amount'].initial = self.instance.fine_amount

    def clean_description(self):
        value = (self.cleaned_data.get('description') or '').strip()
        if not value:
            raise ValidationError('Description is required.')

        # Normalize multi-line content into bullet points.
        lines = [line.strip() for line in value.splitlines() if line.strip()]
        if not lines:
            raise ValidationError('Description must contain at least one bullet point.')

        normalized = []
        for line in lines:
            if line.startswith('- '):
                normalized.append(line)
            elif line.startswith('* '):
                normalized.append('- ' + line[2:].strip())
            else:
                normalized.append('- ' + line.lstrip('-* ').strip())

        return '\n'.join(normalized)

    def clean_vehicle_registration_number(self):
        value = self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')
        if len(value) != 10:
            raise ValidationError('Vehicle registration number must be exactly 10 characters.')
        if not VehicleOwner.objects.filter(vehicle_registration_number=value).exists():
            raise ValidationError('This vehicle is not registered. Please add owner first.')
        return value

    def clean_fine_amount(self):
        amount = self.cleaned_data.get('fine_amount')
        if amount is not None and amount < 0:
            raise ValidationError('Fine amount cannot be negative.')
        return amount

    def clean(self):
        cleaned_data = super().clean()
        selected_rules = cleaned_data.get('violation_types')
        description_edited = self.data.get('description_edited') == '1'
        fine_amount_edited = self.data.get('fine_amount_edited') == '1'

        if selected_rules:
            auto_amount = sum(rule.fine_amount for rule in selected_rules)
            if not fine_amount_edited:
                cleaned_data['fine_amount'] = auto_amount

            if not description_edited:
                cleaned_data['description'] = '\n'.join(
                    f"- {rule.default_description} (Fine: Rs. {rule.fine_amount}{f', {rule.legal_section}' if rule.legal_section else ''})"
                    for rule in selected_rules
                )

        if not self.instance.pk and cleaned_data.get('violation_image') is None:
            self.add_error('violation_image', 'Violation image is required.')

        return cleaned_data

    def save(self, commit=True):
        vehicle_number = self.cleaned_data['vehicle_registration_number']
        owner = VehicleOwner.objects.get(vehicle_registration_number=vehicle_number)
        instance = super().save(commit=False)
        instance.owner = owner
        if commit:
            instance.save()
            self.save_m2m()
        return instance
