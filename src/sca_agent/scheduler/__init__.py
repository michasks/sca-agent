from apscheduler.schedulers.asyncio import AsyncIOScheduler

def register_jobs(scheduler: AsyncIOScheduler) -> None:
    # Импорты внутри функции — чтобы избежать циклов при импорте
    from .jobs import clone_git_branch

    scheduler.add_job(clone_git_branch, 'interval', seconds=5)
