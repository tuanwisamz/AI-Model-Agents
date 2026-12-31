"""Makes sure only one copy of the program runs, so alerts are not sent twice."""
import os
from pathlib import Path

LOCK_PATH = Path(__file__).resolve().parents[2] / "data" / "running.lock"


def take_lock(path=LOCK_PATH):
    """Return the open lock file, or None if another copy is running. The system frees it when the program ends."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    file = open(path, "w")
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        file.close()
        return None
    return file
