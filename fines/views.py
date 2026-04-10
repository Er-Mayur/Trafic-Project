from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import FineForm, UserLoginForm, VehicleOwnerForm
from .models import Fine, VehicleOwner


def is_admin(user):
	return user.is_authenticated and user.is_staff


def is_owner(user):
	return user.is_authenticated and hasattr(user, 'owner_profile')


def home(request):
	if request.user.is_authenticated:
		if request.user.is_staff:
			return redirect('admin_dashboard')
		if hasattr(request.user, 'owner_profile'):
			return redirect('user_dashboard')
	return render(request, 'fines/home.html')


def user_login(request):
	if request.user.is_authenticated:
		return redirect('home')

	form = UserLoginForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		username = form.cleaned_data['vehicle_registration_number']
		password = form.cleaned_data['dob_password']
		user = authenticate(request, username=username, password=password)

		if user and hasattr(user, 'owner_profile'):
			login(request, user)
			messages.success(request, 'Login successful.')
			return redirect('user_dashboard')

		messages.error(request, 'Invalid vehicle number or DOB password.')

	return render(request, 'fines/user_login.html', {'form': form})


def admin_login(request):
	if request.user.is_authenticated and request.user.is_staff:
		return redirect('admin_dashboard')

	form = AuthenticationForm(request, data=request.POST or None)
	form.fields['username'].widget.attrs['class'] = 'form-control'
	form.fields['password'].widget.attrs['class'] = 'form-control'
	if request.method == 'POST' and form.is_valid():
		user = form.get_user()
		if user.is_staff:
			login(request, user)
			messages.success(request, 'Admin login successful.')
			return redirect('admin_dashboard')
		messages.error(request, 'This account is not an admin account.')

	return render(request, 'fines/admin_login.html', {'form': form})


def logout_view(request):
	logout(request)
	messages.info(request, 'Logged out successfully.')
	return redirect('home')


@login_required
@user_passes_test(is_owner)
def user_dashboard(request):
	owner = request.user.owner_profile
	fines = owner.fines.prefetch_related('violation_types')
	total_fine = fines.aggregate(total=Sum('fine_amount'))['total'] or 0
	unpaid_total = fines.filter(is_paid=False).aggregate(total=Sum('fine_amount'))['total'] or 0
	return render(
		request,
		'fines/user_dashboard.html',
		{
			'owner': owner,
			'fines': fines,
			'total_fine': total_fine,
			'unpaid_total': unpaid_total,
		},
	)


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
	total_owners = VehicleOwner.objects.count()
	total_fines = Fine.objects.count()
	total_amount = Fine.objects.aggregate(total=Sum('fine_amount'))['total'] or 0
	unpaid_amount = Fine.objects.filter(is_paid=False).aggregate(total=Sum('fine_amount'))['total'] or 0
	recent_fines = Fine.objects.select_related('owner').prefetch_related('violation_types')[:8]

	return render(
		request,
		'fines/admin_dashboard.html',
		{
			'total_owners': total_owners,
			'total_fines': total_fines,
			'total_amount': total_amount,
			'unpaid_amount': unpaid_amount,
			'recent_fines': recent_fines,
		},
	)


@login_required
@user_passes_test(is_admin)
def owner_list(request):
	owners = VehicleOwner.objects.all()
	return render(request, 'fines/owner_list.html', {'owners': owners})


@login_required
@user_passes_test(is_admin)
def owner_create(request):
	form = VehicleOwnerForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, 'Vehicle owner created successfully.')
		return redirect('owner_list')
	return render(request, 'fines/owner_form.html', {'form': form, 'title': 'Add Vehicle Owner'})


@login_required
@user_passes_test(is_admin)
def owner_edit(request, owner_id):
	owner = get_object_or_404(VehicleOwner, id=owner_id)
	form = VehicleOwnerForm(request.POST or None, instance=owner)
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, 'Vehicle owner updated successfully.')
		return redirect('owner_list')
	return render(request, 'fines/owner_form.html', {'form': form, 'title': 'Edit Vehicle Owner'})


@login_required
@user_passes_test(is_admin)
def fine_list(request):
	fines = Fine.objects.select_related('owner').prefetch_related('violation_types')
	return render(request, 'fines/fine_list.html', {'fines': fines})


@login_required
@user_passes_test(is_admin)
def fine_create(request):
	form = FineForm(request.POST or None, request.FILES or None)
	if request.method == 'POST' and form.is_valid():
		fine = form.save(commit=False)
		fine.created_by = request.user
		fine.save()
		form.save_m2m()
		messages.success(request, 'Fine added successfully.')
		return redirect('fine_list')
	return render(request, 'fines/fine_form.html', {'form': form, 'title': 'Add Fine'})


@login_required
@user_passes_test(is_admin)
def fine_edit(request, fine_id):
	fine = get_object_or_404(Fine, id=fine_id)
	form = FineForm(request.POST or None, request.FILES or None, instance=fine)
	if request.method == 'POST' and form.is_valid():
		form.save()
		messages.success(request, 'Fine updated successfully.')
		return redirect('fine_list')
	return render(request, 'fines/fine_form.html', {'form': form, 'title': 'Edit Fine'})


@login_required
@user_passes_test(is_admin)
def fine_delete(request, fine_id):
	fine = get_object_or_404(Fine, id=fine_id)
	if request.method == 'POST':
		fine.delete()
		messages.success(request, 'Fine deleted successfully.')
		return redirect('fine_list')
	return render(request, 'fines/fine_delete_confirm.html', {'fine': fine})
