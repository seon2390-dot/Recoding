"""Small helpers for storage stats and time formatting."""
import shutil
from pathlib import Path


def format_duration(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def free_space_gb(path: Path) -> float:
    usage = shutil.disk_usage(path)
    return usage.free / (1024 ** 3)


def list_recordings(path: Path):
    if not path.exists():
        return []
    return sorted(path.glob("video_*.mp4"), reverse=True)
