import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.test import Client

c = Client()
if not c.login(username='dr_test', password='testpass123'):
    print('login failed; trying without password (session may exist)')
resp = c.get('/dashboard/')
print('STATUS', resp.status_code)
body = resp.content.decode('utf-8')
print(body.find('patient_for_dr_test'))
print(body[:1000])
