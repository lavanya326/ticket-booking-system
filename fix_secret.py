import re

with open('app/auth.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    'from datetime import datetime, timedelta',
    'from datetime import datetime, timedelta\nimport os'
)

content = content.replace(
    '# NOTE: In a real project, load this from an environment variable / secrets manager.\nSECRET_KEY = "CHANGE_ME_super_secret_key_for_dev_only"',
    '# Reads from the SECRET_KEY environment variable in production.\n# Falls back to a dev-only default so the app runs out of the box locally.\nSECRET_KEY = os.getenv("SECRET_KEY", "dev-only-insecure-key-change-me")'
)

with open('app/auth.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Patched auth.py successfully')
