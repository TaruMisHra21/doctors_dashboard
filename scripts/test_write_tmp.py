import os
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
logdir = os.path.join(root, 'tmp')
print('root', root)
print('logdir', logdir)
try:
    os.makedirs(logdir, exist_ok=True)
    with open(os.path.join(logdir, 'test.txt'), 'w', encoding='utf-8') as f:
        f.write('hello')
    print('wrote test file')
    print('listing', os.listdir(logdir))
except Exception as e:
    print('error', e)
