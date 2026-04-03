from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone


vehicle_number_validator = RegexValidator(
	regex=r'^[A-Za-z]{2}[0-9]{2}[A-Za-z]{2}[0-9]{4}$',
	message='Vehicle number must be 10 characters in format: 2 letters, 2 numbers, 2 letters, 4 numbers (example: MH19EP9877).',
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

	owner = models.ForeignKey(VehicleOwner, on_delete=models.CASCADE, related_name='fines')
	violation_types = models.ManyToManyField('ViolationRule', related_name='fines')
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
		return f'{self.owner.vehicle_registration_number} - {self.violation_summary()}'

	def violation_summary(self):
		labels = self.violation_types.values_list('name', flat=True)
		return ', '.join(labels) or 'No violation selected'

	def default_description(self):
		rules = self.violation_types.all()
		parts = [rule.default_description for rule in rules]
		return ' ; '.join(parts)

	def auto_fine_amount(self):
		total = self.violation_types.aggregate(total=models.Sum('fine_amount'))['total']
		return total or 0


class ViolationRule(models.Model):
	code = models.CharField(max_length=40, unique=True)
	name = models.CharField(max_length=120)
	default_description = models.CharField(max_length=255)
	fine_amount = models.DecimalField(max_digits=10, decimal_places=2)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return f'{self.name} (Rs. {self.fine_amount})'
