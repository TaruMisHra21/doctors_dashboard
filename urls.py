from django.contrib import admin
from django.urls import path
from core import views  # 👈 import your app views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login_view, name='login'),  # 👈 root URL shows login page
    path('dashboard/', views.dashboard, name='dashboard'),

]
