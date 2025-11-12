from celery import Celery

def make_celery(app_name=__name__):
    return Celery(
        app_name,
        broker="redis://redis:6379/0",
        backend="redis://redis:6379/1",
        include=['tasks']
    )

celery = make_celery()
