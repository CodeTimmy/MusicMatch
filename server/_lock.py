import threading

_registry_lock = threading.Lock()
_locks: dict[str, threading.Lock] = {}

def _lock_for(playlist_id: str) -> threading.Lock:      # ← this was missing
    with _registry_lock:
        lock = _locks.get(playlist_id)
        if lock is None:
            lock = _locks[playlist_id] = threading.Lock()
        return lock

def get_lock(playlist_id: str) -> bool:
    lock = _lock_for(playlist_id)
    return lock.acquire(blocking=False)

def release_lock(playlist_id: str) -> None:
    with _registry_lock:
        lock = _locks.get(playlist_id)
    if lock is not None:
        try:
            lock.release()
        except RuntimeError:
            pass
