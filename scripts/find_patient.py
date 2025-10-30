fp = r'c:\Users\Tarum\doctors_profile\core\views.py'
with open(fp, 'r', encoding='utf-8') as f:
    s = f.read()
print('contains def patient_list:', 'def patient_list' in s)
print('count:', s.count('def patient_list'))
print(s[s.find('def patient_list')-80:s.find('def patient_list')+160])
