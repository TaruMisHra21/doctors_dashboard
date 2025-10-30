import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.test.client import RequestFactory
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.models import User
from core import views

rf = RequestFactory()
post_data = {'username':'patient_rf1','first_name':'RF','last_name':'One','age':'40','place':'Town','gender':'M'}
req = rf.post('/patient/add/', data=post_data)
# attach user
req.user = User.objects.get(username='dr_test')
print('has doctor attr?', hasattr(req.user, 'doctor'))
print('doctor exists?', getattr(req.user, 'doctor', None))
# add session
# SessionMiddleware requires a get_response; use a simple lambda
from django.utils.functional import SimpleLazyObject
def _get_response(r):
	return None
middleware = SessionMiddleware(_get_response)
middleware.process_request(req)
req.session.save()
# add messages
req._messages = FallbackStorage(req)

resp = views.add_patient(req)
print('response type', type(resp))
print('status_code=', getattr(resp, 'status_code', None))
print('location=', resp.get('Location') if hasattr(resp, 'get') else None)
# check DB
from core.models import Patient
print('created?', Patient.objects.filter(user__username='patient_rf1').exists())
