from typing import Any

from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.executors.pool import ThreadPoolExecutor

job_stores: dict[str, Any] = {
    "default": MemoryJobStore()
}

executors: dict[str, Any] = {
    "default": ThreadPoolExecutor(1)
}

job_defaults = {
    'coalesce': False,
    'max_instances': 3
}

def get_scheduler() -> AsyncIOScheduler:
    return AsyncIOScheduler()

