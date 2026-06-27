import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rivyou_search.settings')

app = Celery('rivyou_search')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
