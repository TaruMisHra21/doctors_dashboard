#$code = @'
# -*- coding: utf-8 -*-
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from core.models import Doctor, Patient
from core.forms import DoctorUserForm, DoctorProfileForm, DoctorUserEditForm

def is_admin(user):
    return user.is_superuser

def is_doctor(user):
    return hasattr(user, 'doctor')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'core/login.html')

@login_required
def dashboard(request):
    if request.user.is_superuser:
        return admin_dashboard(request)
    if is_doctor(request.user):
        return doctor_dashboard(request)
    doctors = Doctor.objects.all()
    return render(request, 'core/admin_dashboard.html', {'user': request.user, 'doctors': doctors})

@user_passes_test(is_admin)
def admin_dashboard(request):
    doctors = Doctor.objects.all()
    total_doctors = doctors.count()
    specialization_count = doctors.values_list('specialization', flat=True).distinct().count()
    recent_count = doctors.order_by('-created_at')[:5].count()
    contact_numbers_count = doctors.exclude(contact_number__isnull=True).exclude(contact_number='').count()
    return render(request, 'core/admin_dashboard.html', {
        'user': request.user,
        'doctors': doctors,
        'total_doctors': total_doctors,
        'specialization_count': specialization_count,
        'recent_count': recent_count,
        'contact_numbers_count': contact_numbers_count,
    })

@user_passes_test(is_doctor)
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    patients = getattr(doctor, 'patients', None)
    if patients is not None:
        patients = patients.select_related('user').all()
    else:
        patients = []
    return render(request, 'core/doctor_dashboard.html', {
        'doctor': doctor,
        'patients': patients,
    })

@login_required
def patient_list(request):
    if not is_doctor(request.user) and not request.user.is_superuser:
        messages.error(request, 'Only doctors or admins can view patients.')
        return redirect('dashboard')

    if is_doctor(request.user):
        doctor = get_object_or_404(Doctor, user=request.user)
        patients = doctor.patients.select_related('user').all()
    else:
        patients = Patient.objects.select_related('user', 'doctor').all()

    return render(request, 'core/patient_list.html', {'patients': patients})

@login_required
def add_patient(request):
    if not is_doctor(request.user) and not request.user.is_superuser:
        messages.error(request, 'Only doctors or admins can add patients.')
        return redirect('dashboard')

    if request.method == 'POST':
        # placeholder: in real app you'd validate form data and create Patient
        messages.success(request, 'Patient created (placeholder).')
        return redirect('patient_list')
    return render(request, 'core/add_patient.html')

@login_required
def patient_detail(request, pk):
    if not is_doctor(request.user) and not request.user.is_superuser:
        messages.error(request, 'Only doctors or admins can view patient details.')
        return redirect('dashboard')

    patient = get_object_or_404(Patient, pk=pk)
    return render(request, 'core/patient_detail.html', {'patient': patient})

@login_required
def edit_patient(request, pk):
    if not is_doctor(request.user) and not request.user.is_superuser:
        messages.error(request, 'Only doctors or admins can edit patients.')
        return redirect('dashboard')

    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        # placeholder: save edits
        messages.success(request, 'Patient updated (placeholder).')
        return redirect('patient_detail', pk=pk)
    return render(request, 'core/edit_patient.html', {'patient': patient})

@login_required
def create_prescription(request, patient_pk):
    if not is_doctor(request.user):
        messages.error(request, 'Only doctors can create prescriptions.')
        return redirect('dashboard')

    patient = get_object_or_404(Patient, pk=patient_pk)
    if request.method == 'POST':
        # placeholder: create prescription
        messages.success(request, 'Prescription created (placeholder).')
        return redirect('patient_detail', pk=patient_pk)
    return render(request, 'core/create_prescription.html', {'patient': patient})

@user_passes_test(is_admin)
def add_doctor(request):
    if request.method == 'POST':
        user_form = DoctorUserForm(request.POST)
        profile_form = DoctorProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            raw_password = user_form.cleaned_data.get('password1')
            user = user_form.save(commit=False)
            user.email = user_form.cleaned_data.get('email')
            user.first_name = user_form.cleaned_data.get('first_name')
            user.last_name = user_form.cleaned_data.get('last_name')
            user.set_password(raw_password)
            user.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            return render(request, 'core/doctor_created.html', {
                'username': user.username,
                'password': raw_password,
                'doctor': profile
            })
    else:
        user_form = DoctorUserForm()
        profile_form = DoctorProfileForm()
    return render(request, 'core/add_doctor.html', {
        'user_form': user_form,
        'profile_form': profile_form
    })

@login_required
def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    if not request.user.is_superuser and request.user != doctor.user:
        messages.error(request, 'You do not have permission to view this profile')
        return redirect('dashboard')
    return render(request, 'core/doctor_detail.html', {'doctor': doctor})

@user_passes_test(is_admin)
def edit_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    user = doctor.user
    if request.method == 'POST':
        user_form = DoctorUserEditForm(request.POST, instance=user)
        profile_form = DoctorProfileForm(request.POST, instance=doctor)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Doctor profile updated successfully.')
            return redirect('dashboard')
    else:
        user_form = DoctorUserEditForm(instance=user)
        profile_form = DoctorProfileForm(instance=doctor)
    return render(request, 'core/edit_doctor.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'doctor': doctor
    })

@user_passes_test(is_admin)
def delete_doctor(request, doctor_id):
    try:
        doctor = Doctor.objects.get(doctor_id=doctor_id)
    except Doctor.DoesNotExist:
        messages.warning(request, 'Doctor not found.')
        return redirect('dashboard')
    if request.method == 'POST':
        user = doctor.user
        user.delete()  # This will cascade and remove the Doctor too
        messages.success(request, 'Doctor account deleted successfully.')
        return redirect('dashboard')
    return render(request, 'core/delete_doctor_confirm.html', {'doctor': doctor})

def logout_view(request):
    logout(request)
    return redirect('login')
'@ | Out-File -Encoding utf8 core/views.py
