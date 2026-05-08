import threading
import time
from pathlib import Path

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from indexing.codeindex.run_indexer import index_path, discover_projects
from indexing.codeindex.parsers import SUPPORTED_EXTENSIONS

_DEBOUNCE = 2.0  # seconds

# Single shared observer for all project file watchers
_observer: Observer | None = None
# project_id -> watchdog WatchHandle
_watch_handles: dict[str, object] = {}
# project_id -> threading.Timer
_debounce_timers: dict[str, threading.Timer] = {}
_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Per-project file event handler
# ---------------------------------------------------------------------------

class _ProjectFileHandler(FileSystemEventHandler):
    def __init__(self, project_id: str, project_path: str):
        self.project_id = project_id
        self.project_path = project_path

    def _schedule(self):
        with _lock:
            existing = _debounce_timers.get(self.project_id)
            if existing:
                existing.cancel()
            t = threading.Timer(_DEBOUNCE, self._reindex)
            _debounce_timers[self.project_id] = t
            t.start()

    def _reindex(self):
        print(f"[Watcher] Re-indexing project: {self.project_id}")
        index_path(self.project_path, self.project_id)

    def _is_supported(self, path: str) -> bool:
        from pathlib import Path
        return Path(path).suffix.lower() in SUPPORTED_EXTENSIONS

    def on_modified(self, event):
        if not event.is_directory and self._is_supported(event.src_path):
            self._schedule()

    def on_created(self, event):
        if not event.is_directory and self._is_supported(event.src_path):
            self._schedule()

    def on_deleted(self, event):
        if not event.is_directory and self._is_supported(event.src_path):
            self._schedule()


# ---------------------------------------------------------------------------
# Parent directory event handler (new/deleted repos)
# ---------------------------------------------------------------------------

class _ParentDirHandler(FileSystemEventHandler):
    def __init__(self, base_path: str):
        self._base = Path(base_path)

    def on_created(self, event):
        if not event.is_directory:
            return
        folder = Path(event.src_path)
        if folder.parent != self._base:
            return
        name = folder.name
        if name.startswith(".") or name.startswith("$"):
            return
        print(f"[Watcher] New project detected: {name}")
        index_path(str(folder), name)
        _add_project_watch(str(folder), name)

    def on_deleted(self, event):
        if not event.is_directory:
            return
        folder = Path(event.src_path)
        if folder.parent != self._base:
            return
        _remove_project_watch(folder.name)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _add_project_watch(project_path: str, project_id: str):
    """Schedule a watch on the shared observer. No-op if already watching."""
    global _observer
    with _lock:
        if project_id in _watch_handles or _observer is None:
            return
        handler = _ProjectFileHandler(project_id, project_path)
        handle = _observer.schedule(handler, project_path, recursive=True)
        _watch_handles[project_id] = handle
        print(f"[Watcher] Watching project: {project_id} @ {project_path}")


def _remove_project_watch(project_id: str):
    global _observer
    with _lock:
        handle = _watch_handles.pop(project_id, None)
        if handle and _observer:
            _observer.unschedule(handle)
            print(f"[Watcher] Stopped watcher for: {project_id}")
        timer = _debounce_timers.pop(project_id, None)
        if timer:
            timer.cancel()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def start_all_watchers(base_path: str) -> Observer:
    """Start a single shared Observer for all projects + parent dir.

    Returns the Observer so the caller can stop it on shutdown.
    """
    global _observer
    _observer = Observer()

    # Schedule parent dir watch (non-recursive — we only care about new folders)
    parent_handler = _ParentDirHandler(base_path)
    _observer.schedule(parent_handler, base_path, recursive=False)

    # Schedule per-project watches (all on the same observer)
    for project_path in discover_projects(base_path):
        project_id = Path(project_path).name
        handler = _ProjectFileHandler(project_id, project_path)
        handle = _observer.schedule(handler, project_path, recursive=True)
        with _lock:
            _watch_handles[project_id] = handle

    _observer.start()
    print(f"[Watcher] Started — watching {len(_watch_handles)} project(s) under {base_path}")
    return _observer


def stop_all_watchers(obs: Observer):
    global _observer
    obs.stop()
    obs.join()
    _observer = None
    with _lock:
        _watch_handles.clear()
        for t in _debounce_timers.values():
            t.cancel()
        _debounce_timers.clear()


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import os
    _base = os.environ.get(
        "CODEGRAPH_BASE_PATH",
        str(Path(__file__).parent.parent.parent / "projects"),
    )
    parent = start_all_watchers(_base)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        stop_all_watchers(parent)
