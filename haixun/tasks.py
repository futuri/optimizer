'''
from celery import shared_task
from celery import Task
from core.celery import app

#@shared_task(bind=True, name="haixun.task.baropt")
@app.task(name="haixun.task.baropt", bind=True, base=app.Task)
def baropt(self, message):
    print(f"Mensajde: {message}")
    print("HOLA desde la tarea")

'''