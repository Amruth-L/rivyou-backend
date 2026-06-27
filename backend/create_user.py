import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rivyou_search.settings')
django.setup()
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_user(username='admin', password='password123', email='admin@example.com')
    print("Created test user: admin / password123")
else:
    print("Test user already exists.")
