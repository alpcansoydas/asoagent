from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from asoagent.api.deps import init_graph
from asoagent.api.routes import router
from asoagent.tools.itunes.client import aclose as aclose_itunes_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_graph()
    yield
    await aclose_itunes_client()


def create_app() -> FastAPI:
    app = FastAPI(title="asoagent", description="ASO research agent API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()


def run() -> None:
    import uvicorn

    uvicorn.run("asoagent.api.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    run()
