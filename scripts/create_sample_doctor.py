import os
import sys
import uuid

# set up Django environment
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')

# make sure the project base dir is on sys.path so Django can import the project
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import django
django.setup()

from django.contrib.auth.models import User
from core.models import Doctor

# prepare unique test values
suffix = uuid.uuid4().hex[:6]
username = f'doc_test_{suffix}'
raw_password = 'TestPass123!'
doctor_id = f'DOC{suffix.upper()}'

# ensure uniqueness
if User.objects.filter(username=username).exists() or Doctor.objects.filter(doctor_id=doctor_id).exists():
    print('Sample doctor already exists; aborting to avoid duplicates.')
    sys.exit(0)

# create user
user = User.objects.create_user(username=username, password=raw_password, email=f'{username}@example.com', first_name='Test', last_name='Doctor')
user.save()

# create doctor profile
doc = Doctor.objects.create(user=user, doctor_id=doctor_id, specialization='CARDIOLOGY', contact_number='1234567890', address='123 Test St')

print('Created sample doctor account:')
print(f'  Username: {username}')
print(f'  Password: {raw_password}')
print(f'  Doctor ID: {doctor_id}')
print('You can log in at http://127.0.0.1:8000/ using these credentials (doctor dashboard will be available).')
