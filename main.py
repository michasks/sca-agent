
from setup import setup_logging
import uvicorn

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from sca_agent.controller import repository_controller, branch_controller
from sca_agent.scheduler.scheduler import get_scheduler

setup_logging()



@asynccontextmanager
async def lifespan(app: FastAPI):
    from sca_agent.scheduler import register_jobs

    scheduler = get_scheduler()
    scheduler.start()

    register_jobs(scheduler)
    app.state.scheduler = scheduler
    yield
    scheduler.shutdown(wait=False)


app: FastAPI = FastAPI(root_path="/sca-agent/v1/api", lifespan=lifespan)


@app.middleware("http")
async def enforce_context_path(request: Request, call_next):
    if (
            not request.url.path.startswith("/sca-agent/v1/api")
            and not request.url.path.startswith("/docs")
            and not request.url.path.startswith("/openapi.json")
    ):
        return JSONResponse(
            status_code=404, content={"detail": "Not Found", "path": request.url.path}
        )
    response = await call_next(request)
    return response


app.include_router(repository_controller.router)
app.include_router(branch_controller.router)


if __name__ == "__main__":
    # Ключевой момент: запуск напрямую через uvicorn.run, а не через CLI
    uvicorn.run(app, host="127.0.0.1", port=8000, log_config=None)