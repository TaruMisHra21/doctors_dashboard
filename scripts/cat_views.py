import hashlib,sys,os
p = os.path.abspath('core/views.py')
print('path', p)
with open(p,'rb') as f:
    data = f.read()
print('size', len(data))
print('sha1', hashlib.sha1(data).hexdigest())
try:
    print('\n=== start file ===\n')
    print(data.decode('utf-8'))
    print('\n=== end file ===\n')
except Exception as e:
    print('decode error', e)
