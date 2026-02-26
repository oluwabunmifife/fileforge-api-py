from __future__ import annotations

from fastapi import FastAPI
from pillow_heif import register_heif_opener

from .routers.convert import router as convert_router
from .routers.compress import router as compress_router

app = FastAPI(title="FileForge API", version="0.1.0")

register_heif_opener()

app.include_router(convert_router)
app.include_router(compress_router)
