from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Fine, VehicleOwner


class UserLoginForm(forms.Form):
    vehicle_registration_number = forms.CharField(max_length=10)
    dob_password = forms.CharField(
        max_length=8,
        help_text='Enter DOB as DDMMYYYY (example: 23081995).',
        widget=forms.PasswordInput,
    )

    def clean_vehicle_registration_number(self):
        return self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class VehicleOwnerForm(forms.ModelForm):
    class Meta:
        model = VehicleOwner
        fields = ['owner_name', 'vehicle_registration_number', 'dob']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_vehicle_registration_number(self):
        return self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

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
    vehicle_registration_number = forms.CharField(max_length=10)

    class Meta:
        model = Fine
        fields = [
            'vehicle_registration_number',
            'violation_type',
            'description',
            'fine_amount',
            'violation_image',
            'violation_date',
            'is_paid',
        ]
        widgets = {
            'violation_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        if self.instance and self.instance.pk:
            self.fields['vehicle_registration_number'].initial = self.instance.owner.vehicle_registration_number
            self.fields['violation_date'].initial = timezone.localtime(self.instance.violation_date).strftime('%Y-%m-%dT%H:%M')

    def clean_vehicle_registration_number(self):
        value = self.cleaned_data['vehicle_registration_number'].upper().replace(' ', '')
        if not VehicleOwner.objects.filter(vehicle_registration_number=value).exists():
            raise ValidationError('Vehicle owner does not exist. Create owner first.')
        return value

    def save(self, commit=True):
        vehicle_number = self.cleaned_data['vehicle_registration_number']
        owner = VehicleOwner.objects.get(vehicle_registration_number=vehicle_number)
        instance = super().save(commit=False)
        instance.owner = owner
        if commit:
            instance.save()
        return instance
