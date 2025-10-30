import sys
fp = r'c:\Users\Tarum\doctors_profile\core\views.py'
with open(fp, 'rb') as f:
    b = f.read()
print('len:', len(b))
print('start bytes:', b[:4])
print('starts with BOM:', b.startswith(b'\xef\xbb\xbf'))
# show first 120 chars as repr
try:
    s = b.decode('utf-8')
    print('first 400 chars:\n', repr(s[:400]))
except Exception as e:
    print('decode error', e)
    print('raw repr first 40:', repr(b[:40]))
