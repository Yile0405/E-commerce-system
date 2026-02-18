from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def data_path(filename: str) -> Path:
    ensure_data_dir()
    return DATA_DIR / filename


def load_json(filename: str, default: Any) -> Any:
    """
    Load JSON from data/<filename>. If file does not exist or is invalid,
    return `default` (and keep the program running).
    """
    path = data_path(filename)
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        # Corrupted file or read error -> fail gracefully
        return default


def save_json(filename: str, data: Any) -> None:
    """
    Atomic write: write to a temp file, then replace.
    This reduces the chance of corrupting JSON if the program stops mid-write.
    """
    path = data_path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    tmp_fd, tmp_path = tempfile.mkstemp(prefix=filename + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
