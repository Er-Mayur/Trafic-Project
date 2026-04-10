from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import date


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
	license_issue_date = models.DateField(null=True, blank=True)
	rc_book_issue_date = models.DateField(null=True, blank=True)
	license_expiry_date = models.DateField(editable=False, null=True, blank=True)
	rc_book_expiry_date = models.DateField(editable=False, null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['vehicle_registration_number']

	def __str__(self):
		return f'{self.vehicle_registration_number} - {self.owner_name}'

	def save(self, *args, **kwargs):
		self.vehicle_registration_number = self.vehicle_registration_number.upper().replace(' ', '')
		if self.license_issue_date:
			self.license_expiry_date = self.calculate_license_expiry_date()
		if self.rc_book_issue_date:
			self.rc_book_expiry_date = self.calculate_rc_book_expiry_date()
		self.user.username = self.vehicle_registration_number
		self.user.first_name = self.owner_name
		self.user.set_password(self.dob.strftime('%d%m%Y'))
		self.user.save()
		super().save(*args, **kwargs)

	def _add_years(self, value, years):
		try:
			return value.replace(year=value.year + years)
		except ValueError:
			# Handles 29 Feb for non-leap years.
			return value.replace(month=2, day=28, year=value.year + years)

	def _age_on_date(self, value):
		return value.year - self.dob.year - ((value.month, value.day) < (self.dob.month, self.dob.day))

	def calculate_rc_book_expiry_date(self):
		# RC Book validity: 15 years from issue date.
		return self._add_years(self.rc_book_issue_date, 15)

	def calculate_license_expiry_date(self):
		age_at_issue = self._age_on_date(self.license_issue_date)

		if age_at_issue > 50:
			return self._add_years(self.license_issue_date, 5)

		if 30 <= age_at_issue <= 50:
			fifty_birthday = self._add_years(self.dob, 50)
			if fifty_birthday <= self.license_issue_date:
				return self._add_years(self.license_issue_date, 5)
			return fifty_birthday

		# Private vehicle under 40: 20 years from issue.
		return self._add_years(self.license_issue_date, 20)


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
		if labels:
			return ', '.join(labels)

		if self.description:
			first_line = self.description.strip().splitlines()[0].lstrip('-* ').strip()
			return first_line or 'No violation selected'

		return 'No violation selected'

	def default_description(self):
		rules = self.violation_types.all()
		parts = [rule.default_description for rule in rules]
		return ' ; '.join(parts)

	def auto_fine_amount(self):
		total = self.violation_types.aggregate(total=models.Sum('fine_amount'))['total']
		return total or 0


class ViolationRule(models.Model):
	CATEGORY_2W = 'TWO_WHEELER'
	CATEGORY_4W = 'FOUR_WHEELER'
	CATEGORY_DOCUMENT = 'DOCUMENT'
	CATEGORY_SIGNAL_ROAD = 'SIGNAL_ROAD'
	CATEGORY_SAFETY = 'SAFETY'

	CATEGORY_CHOICES = [
		(CATEGORY_2W, 'Two-Wheelers (2W)'),
		(CATEGORY_4W, 'Four-Wheelers (4W)'),
		(CATEGORY_DOCUMENT, 'Document-related Violations'),
		(CATEGORY_SIGNAL_ROAD, 'Signal & Road Rule Violations'),
		(CATEGORY_SAFETY, 'Safety-related Violations'),
	]

	code = models.CharField(max_length=40, unique=True)
	category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_SIGNAL_ROAD)
	name = models.CharField(max_length=120)
	default_description = models.CharField(max_length=255)
	fine_amount = models.DecimalField(max_digits=10, decimal_places=2)
	legal_section = models.CharField(max_length=50, blank=True)
	penalty_note = models.CharField(max_length=255, blank=True)

	class Meta:
		ordering = ['category', 'name']

	def __str__(self):
		return f'{self.name} (Rs. {self.fine_amount})'
