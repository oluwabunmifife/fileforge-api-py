from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

from fastapi import UploadFile


def ensure_filename(filename: str | None, fallback: str) -> str:
    if filename:
        return Path(filename).name
    return fallback


def temp_path(suffix: str) -> Path:
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return Path(path)


def write_upload_to_temp(upload: UploadFile, suffix: str) -> Path:
    temp_file = temp_path(suffix)
    with temp_file.open("wb") as f:
        shutil.copyfileobj(upload.file, f)
    return temp_file


def safe_unlink(path: Path) -> None:
    path.unlink(missing_ok=True)
