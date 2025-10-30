import io, os
fp = r'c:\Users\Tarum\doctors_profile\core\views.py'
with open(fp, 'rb') as f:
    b = f.read()
if b.startswith(b'\xef\xbb\xbf'):
    print('BOM found — removing')
    b = b[3:]
    with open(fp, 'wb') as f:
        f.write(b)
    print('Wrote back without BOM')
else:
    print('No BOM present')
