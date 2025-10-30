from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path('add-doctor/', views.add_doctor, name='add_doctor'),
    path('patients/', views.patient_list, name='patient_list'),
    # Patient management views (using real view functions)
    path('patient/add/', views.add_patient, name='add_patient'),
    path('patient/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patient/<int:pk>/edit/', views.edit_patient, name='edit_patient'),
    path('patient/<int:pk>/delete/', views.delete_patient, name='delete_patient'),
    path('patient/<int:patient_pk>/prescribe/', views.create_prescription, name='create_prescription'),
    path('prescription/<int:pk>/edit/', views.edit_prescription, name='edit_prescription'),
    path('prescription/<int:pk>/delete/', views.delete_prescription, name='delete_prescription'),
    path('doctor/<str:doctor_id>/', views.doctor_detail, name='doctor_detail'),
    path('doctor/<str:doctor_id>/edit/', views.edit_doctor, name='edit_doctor'),
    path('doctor/<str:doctor_id>/delete/', views.delete_doctor, name='delete_doctor'),
]