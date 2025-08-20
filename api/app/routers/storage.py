"""
Storage router for serving local files in lite mode
"""
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse, Response
from typing import Annotated

from app.core.config import get_settings
from app.core.auth import get_current_api_key
from app.services.storage import get_storage_service

router = APIRouter(prefix="/storage", tags=["storage"])
settings = get_settings()


@router.get("/local/{file_path:path}")
async def serve_local_file(file_path: str):
    """
    Serve files from local storage (lite mode only)

    This endpoint is only available when STORAGE_BACKEND=local
    """
    if settings.storage_backend != "local":
        raise HTTPException(
            status_code=404, detail="Local file serving is only available in lite mode"
        )

    # Security: Prevent directory traversal
    if ".." in file_path or file_path.startswith("/"):
        raise HTTPException(status_code=400, detail="Invalid file path")

    # Get the actual file path
    base_path = Path(settings.local_storage_path)
    full_path = base_path / file_path

    # Verify the file exists and is within the storage directory
    try:
        full_path = full_path.resolve()
        base_path = base_path.resolve()

        if not str(full_path).startswith(str(base_path)):
            raise HTTPException(status_code=400, detail="Invalid file path")

        if not full_path.exists() or not full_path.is_file():
            raise HTTPException(status_code=404, detail="File not found")

    except Exception:
        raise HTTPException(status_code=404, detail="File not found")

    # Determine content type based on file extension
    content_type = "application/octet-stream"
    if full_path.suffix.lower() == ".png":
        content_type = "image/png"
    elif full_path.suffix.lower() in [".jpg", ".jpeg"]:
        content_type = "image/jpeg"
    elif full_path.suffix.lower() == ".gif":
        content_type = "image/gif"
    elif full_path.suffix.lower() == ".webp":
        content_type = "image/webp"
    elif full_path.suffix.lower() == ".json":
        content_type = "application/json"
    elif full_path.suffix.lower() == ".zip":
        content_type = "application/zip"

    response = FileResponse(
        path=str(full_path), media_type=content_type, filename=full_path.name
    )

    # Add explicit CORS headers for cross-origin image requests
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    response.headers["Cache-Control"] = "public, max-age=3600"

    return response


@router.options("/local/{file_path:path}")
async def options_local_file(file_path: str):
    """
    Handle OPTIONS preflight requests for CORS
    """
    headers = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET, OPTIONS",
        "Access-Control-Allow-Headers": "Authorization, Content-Type, Accept",
        "Access-Control-Max-Age": "3600",
    }
    return Response(status_code=200, headers=headers)
