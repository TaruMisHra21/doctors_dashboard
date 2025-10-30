import os,sys
sys.path.insert(0, os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','mysite.settings')
import django
django.setup()
from django.test import Client

c = Client()
ok = c.login(username='dr_test', password='testpass123')
print('login ok', ok)
post_data = {'username':'patient_ui1','first_name':'UI','last_name':'One','age':'28','place':'Town','gender':'F'}
resp = c.post('/patient/add/', post_data, follow=True)
print('status', resp.status_code)
print('templates:', [t.name for t in getattr(resp, 'templates', [])])
ctx = getattr(resp, 'context', None)
if ctx:
    # find form in context
    form = None
    if isinstance(ctx, list):
        # django TestResponse.context is a list-like sometimes
        for cobj in ctx:
            if hasattr(cobj, 'get') and 'form' in cobj:
                form = cobj['form']
                break
    else:
        form = ctx.get('form')
    print('form found?', bool(form))
    if form:
        print('form errors:', form.errors)
else:
    print('no context')
print('response body snippet:')
print(resp.content.decode('utf-8')[:2000])
