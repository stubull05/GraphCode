import os
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import calls, trace, search, projects, graph

_DEFAULT_BASE = str(Path(__file__).parent.parent / "projects")
_stop_event = threading.Event()


def _base_path() -> str:
    return os.environ.get("CODEGRAPH_BASE_PATH", _DEFAULT_BASE)


def _start_watchers_background(base: str):
    """Run watcher setup in a daemon thread so startup doesn't block."""
    from indexing.codeindex.watcher import start_all_watchers
    obs = start_all_watchers(base)
    # Keep the observer alive until stop is requested
    _stop_event.wait()
    from indexing.codeindex.watcher import stop_all_watchers
    stop_all_watchers(obs)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from indexing.codeindex.run_indexer import auto_index

    base = _base_path()
    print(f"[Server] CODEGRAPH_BASE_PATH = {base}")

    auto_index(base)

    _stop_event.clear()
    watcher_thread = threading.Thread(
        target=_start_watchers_background,
        args=(base,),
        daemon=True,
        name="watcher-setup",
    )
    watcher_thread.start()

    yield

    _stop_event.set()
    watcher_thread.join(timeout=10)


app = FastAPI(title="Code Graph API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(calls.router)
app.include_router(trace.router)
app.include_router(search.router)
app.include_router(projects.router)
app.include_router(graph.router)


@app.get("/")
def health():
    return {"status": "running"}
