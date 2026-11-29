import threading

_registry_lock = threading.Lock()
_locks: dict[str, threading.Lock] = {}

def get_lock(playlist_id: str) -> bool:
    lock = _lock_for(playlist_id)         # get-or-create, don't setdefault(Lock())
    return lock.acquire(blocking=False)

def release_lock(playlist_id: str) -> None:
    lock = _lock_for(playlist_id)
    try:
        lock.release()
    except RuntimeError:
        pass
