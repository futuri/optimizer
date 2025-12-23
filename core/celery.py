import os
from celery import Celery
from celery.schedules import schedule

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
app = Celery('core')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks(['haixun', 'project'])

# Defino dos colas: default y monitor
app.conf.task_queues = {
    'default': {'exchange': 'default', 'routing_key': 'default'},
    #'monitor': {'exchange': 'monitor', 'routing_key': 'monitor'},
}

# Beat: dispara optimize cada segundo en la cola "monitor"
"""
app.conf.beat_schedule = {
    'optimize': {
        'task':     'haixun.baropt.optimize',
        'schedule': schedule(run_every=1.0),
        'options':  {'queue': 'monitor'},
    },
}
"""
app.conf.timezone = 'America/Lima'

#app.conf.task_queues = ()

#app.conf.task_routes = {'meta.tasks.*': {'queue': 'default'}}
#app.conf.task_routes = {'audience.tasks.*': {'queue': 'render'}}

#celery -A core worker -l info -E
#celery -A core worker -l info -E -Q render
#celery -A core worker -l info -E -Q default
#celery -A core worker -l info -E -Q render --concurrency=1
#celery -A core worker -l info -E -Q default --concurrency=2

# Load task modules from all registered Django apps.
#app.autodiscover_tasks()


#celery -A core beat  -l info
#celery -A core worker --loglevel=info --concurrency=1 --queues=monitor
#celery -A core worker --loglevel=info --pool=threads --concurrency=4
