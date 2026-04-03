from django.contrib import admin
from .models import Fine, VehicleOwner


@admin.register(VehicleOwner)
class VehicleOwnerAdmin(admin.ModelAdmin):
	list_display = ('vehicle_registration_number', 'owner_name', 'dob')
	search_fields = ('vehicle_registration_number', 'owner_name')


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
	list_display = ('owner', 'violation_type', 'fine_amount', 'violation_date', 'is_paid')
	list_filter = ('violation_type', 'is_paid')
	search_fields = ('owner__vehicle_registration_number', 'owner__owner_name')
