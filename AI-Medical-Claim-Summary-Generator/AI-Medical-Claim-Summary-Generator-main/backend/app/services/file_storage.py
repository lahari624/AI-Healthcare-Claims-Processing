from __future__ import annotations

import os
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import settings
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError


def ensure_storage_dirs() -> None:
    Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.REPORT_OUTPUT_DIR).mkdir(parents=True, exist_ok=True)


def validate_upload(filename: str, size_bytes: int) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        raise UnsupportedFileTypeError(
            f"'{ext}' is not supported. Allowed: {', '.join(settings.ALLOWED_UPLOAD_EXTENSIONS)}"
        )
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise FileTooLargeError(f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB}MB limit")
    return ext


async def save_upload(claim_id: str, upload: UploadFile) -> tuple[str, str, int]:
    """Persists an UploadFile to disk under UPLOAD_DIR/<claim_id>/. Returns (stored_filename, path, size)."""
    ensure_storage_dirs()
    claim_dir = Path(settings.UPLOAD_DIR) / claim_id
    claim_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(upload.filename or "file").suffix.lower()
    stored_filename = f"{uuid.uuid4().hex}{ext}"
    dest_path = claim_dir / stored_filename

    size = 0
    with open(dest_path, "wb") as f:
        while chunk := await upload.read(1024 * 1024):
            f.write(chunk)
            size += len(chunk)
    await upload.seek(0)

    validate_upload(upload.filename or stored_filename, size)
    return stored_filename, str(dest_path), size


def delete_file(path: str) -> None:
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
