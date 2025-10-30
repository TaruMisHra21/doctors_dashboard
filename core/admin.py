from django.contrib import admin
from .models import Doctor, Patient, Prescription


class PatientInline(admin.TabularInline):
	model = Patient
	extra = 0
	fields = ('user', 'age', 'gender', 'place')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
	list_display = ('__str__', 'doctor_id', 'specialization', 'contact_number')
	search_fields = ('user__username', 'user__first_name', 'user__last_name', 'doctor_id')
	inlines = [PatientInline]


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
	list_display = ('user', 'doctor', 'age', 'gender', 'created_at')
	list_filter = ('gender', 'doctor')
	search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
	list_display = ('patient', 'prescribed_by', 'created_at')
	search_fields = ('patient__user__username', 'prescribed_by__user__username')
