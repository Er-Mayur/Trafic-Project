from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone


vehicle_number_validator = RegexValidator(
	regex=r'^[A-Z]{2}[0-9]{2}[A-Z]{2}[0-9]{4}$',
	message='Vehicle number must be in format like MH19EP9877.',
)


class VehicleOwner(models.Model):
	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owner_profile')
	owner_name = models.CharField(max_length=120)
	vehicle_registration_number = models.CharField(
		max_length=10,
		unique=True,
		validators=[vehicle_number_validator],
	)
	dob = models.DateField(help_text='Used as user password in DDMMYYYY format.')
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['vehicle_registration_number']

	def __str__(self):
		return f'{self.vehicle_registration_number} - {self.owner_name}'

	def save(self, *args, **kwargs):
		self.vehicle_registration_number = self.vehicle_registration_number.upper().replace(' ', '')
		self.user.username = self.vehicle_registration_number
		self.user.first_name = self.owner_name
		self.user.set_password(self.dob.strftime('%d%m%Y'))
		self.user.save()
		super().save(*args, **kwargs)


class Fine(models.Model):
	VIOLATION_CHOICES = [
		('LINE_BREAKING', 'Lane/Line Breaking'),
		('RED_LIGHT', 'Red Light Jump'),
		('OVER_SPEEDING', 'Over Speeding'),
		('WITHOUT_HELMET', 'Without Helmet'),
		('NO_SEATBELT', 'No Seatbelt'),
		('WRONG_PARKING', 'Wrong Parking'),
		('MOBILE_DRIVING', 'Using Mobile While Driving'),
		('DRUNK_DRIVING', 'Drunk Driving'),
		('NO_DOCUMENTS', 'Driving Without Required Documents'),
	]

	owner = models.ForeignKey(VehicleOwner, on_delete=models.CASCADE, related_name='fines')
	violation_type = models.CharField(max_length=30, choices=VIOLATION_CHOICES)
	description = models.TextField(blank=True)
	fine_amount = models.DecimalField(max_digits=10, decimal_places=2)
	violation_image = models.ImageField(upload_to='violation_images/')
	violation_date = models.DateTimeField(default=timezone.now)
	is_paid = models.BooleanField(default=False)
	created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-violation_date']

	def __str__(self):
		return f'{self.owner.vehicle_registration_number} - {self.get_violation_type_display()}'

# Create your models here.
