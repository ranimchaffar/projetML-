import importlib, traceback

print('CWD:', __import__('os').getcwd())
try:
    m = importlib.import_module('web_app.medical_api')
    print('MODULE IMPORTED OK')
    names = sorted([name for name in dir(m) if not name.startswith('__')])
    print('NAMES:', names)
except Exception:
    traceback.print_exc()
