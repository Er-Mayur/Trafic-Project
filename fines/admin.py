from django.contrib import admin
from .models import Fine, VehicleOwner, ViolationRule


@admin.register(VehicleOwner)
class VehicleOwnerAdmin(admin.ModelAdmin):
	list_display = ('vehicle_registration_number', 'owner_name', 'dob')
	search_fields = ('vehicle_registration_number', 'owner_name')


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
	list_display = ('owner', 'violation_names', 'fine_amount', 'violation_date', 'is_paid')
	list_filter = ('violation_types', 'is_paid')
	search_fields = ('owner__vehicle_registration_number', 'owner__owner_name')

	def violation_names(self, obj):
		return obj.violation_summary()


@admin.register(ViolationRule)
class ViolationRuleAdmin(admin.ModelAdmin):
	list_display = ('name', 'category', 'fine_amount', 'legal_section', 'code')
	list_filter = ('category',)
	search_fields = ('name', 'code', 'legal_section')
