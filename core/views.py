from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction

from core.models import Doctor, Patient, Prescription
from core.forms import (
    DoctorUserForm, DoctorProfileForm, DoctorUserEditForm,
    PatientForm, PatientEditForm, PrescriptionForm
)

# --- Helper Functions ---

def _is_doctor(user):
    return hasattr(user, 'doctor')

def _is_admin(user):
    return user.is_superuser

# --- Authentication Views ---

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        login_value = request.POST.get('login')
        password = request.POST.get('password')
        user = authenticate(request, login=login_value, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid email/username or password')

    return render(request, 'core/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

# --- Main Dashboard ---

@login_required
def dashboard(request):
    if request.user.is_superuser:
        return admin_dashboard(request)
    if _is_doctor(request.user):
        return doctor_dashboard(request)
    return render(request, 'core/admin_dashboard.html')

@user_passes_test(_is_admin)
def admin_dashboard(request):
    # Get all doctors with related user data in one query
    doctors = Doctor.objects.select_related('user').all()
    
    # Calculate statistics
    total_doctors = doctors.count()
    specializations = doctors.values('specialization').distinct().count()
    
    # Get doctors added in the last 30 days
    from django.utils import timezone
    from datetime import timedelta
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_doctors = doctors.filter(created_at__gte=thirty_days_ago).count()
    
    # Get count of unique contact numbers
    contact_numbers = doctors.values('contact_number').distinct().count()
    
    # Group doctors by specialization for the summary
    from django.db.models import Count
    specialization_summary = doctors.values('specialization') \
                                  .annotate(count=Count('id')) \
                                  .order_by('-count')

    # Get top doctors based on number of patients
    top_doctors = doctors.annotate(patient_count=Count('patients')) \
                        .order_by('-patient_count')[:5]
    
    context = {
        'doctors': doctors,
        'total_doctors': total_doctors,
        'specialization_count': specializations,
        'recent_count': recent_doctors,
        'contact_numbers_count': contact_numbers,
        'specialization_summary': specialization_summary,
        'top_doctors': top_doctors,
    }
    return render(request, 'core/admin_dashboard.html', context)

@user_passes_test(_is_doctor)
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    patients = doctor.patients.select_related('user').all()
    return render(request, 'core/doctor_dashboard.html', {
        'doctor': doctor,
        'patients': patients
    })

# --- Patient Views ---

@login_required
def patient_list(request):
    if _is_doctor(request.user):
        doctor = get_object_or_404(Doctor, user=request.user)
        patients = doctor.patients.select_related('user').all()
    else:
        # Admins see all patients
        patients = Patient.objects.select_related('user', 'doctor').all()
    return render(request, 'core/patient_list.html', {'patients': patients})

@login_required
def add_patient(request):
    if not (request.user.is_superuser or _is_doctor(request.user)):
        messages.error(request, 'Only doctors or admins can add patients.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = PatientForm(request.POST)
        if not form.is_valid():
            return render(request, 'core/add_patient.html', {'form': form})
        try:
            with transaction.atomic():
                doctor = None
                # If the adder is a doctor, automatically assign them
                if _is_doctor(request.user):
                    doctor = get_object_or_404(Doctor, user=request.user)
                # Save returns patient and generated password
                patient, password = form.save(doctor=doctor)
                
                return render(request, 'core/patient_created.html', {
                    'patient': patient,
                    'username': patient.user.username,
                    'email': patient.user.email,
                    'password': password,
                })
        except Exception as exc:
            messages.error(request, f'Error creating patient: {exc}')
            return render(request, 'core/add_patient.html', {'form': form})

    return render(request, 'core/add_patient.html', {'form': PatientForm()})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    prescriptions = Prescription.objects.filter(patient=patient).order_by('-id')
    return render(request, 'core/patient_detail.html', {
        'patient': patient,
        'prescriptions': prescriptions
    })

@login_required
def edit_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    
    # Security check: only assigned doctor or admin can edit
    if not (request.user.is_superuser or 
            (hasattr(request.user, 'doctor') and request.user.doctor == patient.doctor)):
        messages.error(request, 'You do not have permission to edit this patient.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = PatientEditForm(request.POST, instance=patient)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request, 'Patient information updated successfully.')
                return redirect('patient_detail', pk=pk)
            except Exception as exc:
                messages.error(request, f'Error updating patient: {exc}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PatientEditForm(instance=patient)
    
    return render(request, 'core/edit_patient.html', {
        'form': form,
        'patient': patient
    })

@login_required
def delete_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    
    # Security check: only the assigned doctor or admin can delete
    if not (request.user.is_superuser or 
            (hasattr(request.user, 'doctor') and request.user.doctor == patient.doctor)):
        messages.error(request, 'You do not have permission to delete this patient.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Patient record deleted successfully.')
        return redirect('patient_list')
    
    return render(request, 'core/delete_patient_confirm.html', {'patient': patient})

@login_required
def create_prescription(request, patient_pk):
    patient = get_object_or_404(Patient, pk=patient_pk)
    
    # Only doctors can create prescriptions
    if not _is_doctor(request.user):
        messages.error(request, 'Only doctors can create prescriptions.')
        return redirect('patient_detail', pk=patient_pk)
    
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    prescription = form.save(commit=False)
                    prescription.patient = patient
                    prescription.prescribed_by = request.user.doctor
                    form.save()  # This will set the valid_until date
                    messages.success(request, 'Prescription created successfully.')
                    return redirect('patient_detail', pk=patient_pk)
            except Exception as exc:
                messages.error(request, f'Error creating prescription: {exc}')
        else:
            messages.error(request, 'Please check the form for errors.')
    else:
        form = PrescriptionForm()
    
    return render(request, 'core/prescription_form.html', {
        'form': form,
        'patient': patient
    })

# --- Prescription Views ---

@login_required
def edit_prescription(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    
    # Security check: only the prescribing doctor can edit
    if not _is_doctor(request.user) or request.user.doctor != prescription.prescribed_by:
        messages.error(request, 'You do not have permission to edit this prescription.')
        return redirect('patient_detail', pk=prescription.patient.pk)
    
    if request.method == 'POST':
        form = PrescriptionForm(request.POST, instance=prescription)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request, 'Prescription updated successfully.')
                return redirect('patient_detail', pk=prescription.patient.pk)
            except Exception as exc:
                messages.error(request, f'Error updating prescription: {exc}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PrescriptionForm(instance=prescription)
    
    return render(request, 'core/prescription_form.html', {
        'form': form,
        'patient': prescription.patient,
        'is_edit': True,
        'prescription': prescription
    })

@login_required
def delete_prescription(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    
    # Security check: only the prescribing doctor can delete
    if not _is_doctor(request.user) or request.user.doctor != prescription.prescribed_by:
        messages.error(request, 'You do not have permission to delete this prescription.')
        return redirect('patient_detail', pk=prescription.patient.pk)
    
    if request.method == 'POST':
        patient_pk = prescription.patient.pk
        prescription.delete()
        messages.success(request, 'Prescription deleted successfully.')
        return redirect('patient_detail', pk=patient_pk)
    
    return render(request, 'core/delete_prescription_confirm.html', {
        'prescription': prescription
    })

# --- Doctor Views (Admin Only) ---

@user_passes_test(_is_admin)
def add_doctor(request):
    if request.method == 'POST':
        user_form = DoctorUserForm(request.POST)
        profile_form = DoctorProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            # Create User instance but don't save yet
            user = user_form.save(commit=False)
            # Set password correctly (hashing it)
            raw_password = user_form.cleaned_data.get('password1')
            user.set_password(raw_password)
            user.save()
            
            # Create Doctor profile and link to new user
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
    # Security check: only admins or the doctor themselves can view the profile
    if not request.user.is_superuser and getattr(request.user, 'doctor', None) != doctor:
         messages.error(request, 'You do not have permission to view this profile')
         return redirect('dashboard')
         
    return render(request, 'core/doctor_detail.html', {'doctor': doctor})

@user_passes_test(_is_admin)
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

@user_passes_test(_is_admin)
def delete_doctor(request, doctor_id):
    doctor = get_object_or_404(Doctor, doctor_id=doctor_id)
    if request.method == 'POST':
        # Deleting the user will typically cascade and delete the doctor profile too
        doctor.user.delete()
        messages.success(request, 'Doctor account deleted successfully.')
        return redirect('dashboard')
    return render(request, 'core/delete_doctor_confirm.html', {'doctor': doctor})