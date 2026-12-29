from celery import Celery

from app.collectors import cisa_kev, nvd

celery = Celery("threatsentinel", broker="redis://127.0.0.1:6379/0")
celery.conf.beat_schedule = {
    "kev-every-6-hours": {"task": "collect_kev", "schedule": 6 * 60 * 60},
    "nvd-every-2-hours": {"task": "collect_nvd", "schedule": 2 * 60 * 60},
}


@celery.task(name="collect_kev")
def collect_kev():
    cisa_kev.collect()


@celery.task(name="collect_nvd")
def collect_nvd():
    nvd.collect()
