from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import quote

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from ..services.compress import compress_image
from ..services.file_compress import compress_docx, compress_pdf
from ..utils.files import ensure_filename, safe_unlink, temp_path, write_upload_to_temp

router = APIRouter()

ImageFormat = Literal["png", "jpg", "jpeg", "webp", "heic"]


@router.post("/compress/image")
async def compress_image_endpoint(
    file: UploadFile = File(...),
    target_format: ImageFormat = "jpg",
    quality: int = 80,
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    
    if quality < 1 or quality > 100:
        raise HTTPException(status_code=400, detail="Quality must be between 1 and 100")

    source_path = write_upload_to_temp(file, Path(file.filename).suffix or ".img")
    output_suffix = f".{target_format}"
    output_path = temp_path(output_suffix)

    try:
        compress_image(source_path, output_path, target_format, quality=quality)
    except Exception as exc:
        safe_unlink(source_path)
        safe_unlink(output_path)
        raise HTTPException(status_code=500, detail=f"Compression failed: {exc}") from exc
    finally:
        safe_unlink(source_path)

    download_name = Path(file.filename).stem + output_suffix
    media_type = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "webp": "image/webp",
        "heic": "image/heic",
    }[target_format]

    return FileResponse(
        path=str(output_path),
        filename=download_name,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(download_name)}" if " " in download_name else f"attachment; filename={download_name}"},
    )


@router.post("/compress/pdf")
async def compress_pdf_endpoint(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Expected a .pdf file")

    pdf_path = write_upload_to_temp(file, ".pdf")
    compressed_path = temp_path(".pdf")

    try:
        compress_pdf(pdf_path, compressed_path)
    except Exception as exc:
        safe_unlink(pdf_path)
        safe_unlink(compressed_path)
        raise HTTPException(status_code=500, detail=f"Compression failed: {exc}") from exc
    finally:
        safe_unlink(pdf_path)

    download_name = Path(ensure_filename(file.filename, "compressed.pdf")).stem + "_compressed.pdf"
    return FileResponse(
        path=str(compressed_path),
        filename=download_name,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(download_name)}" if " " in download_name else f"attachment; filename={download_name}"},
    )


@router.post("/compress/docx")
async def compress_docx_endpoint(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(status_code=400, detail="Expected a .docx file")

    docx_path = write_upload_to_temp(file, ".docx")
    compressed_path = temp_path(".docx")

    try:
        compress_docx(docx_path, compressed_path)
    except Exception as exc:
        safe_unlink(docx_path)
        safe_unlink(compressed_path)
        raise HTTPException(status_code=500, detail=f"Compression failed: {exc}") from exc
    finally:
        safe_unlink(docx_path)

    download_name = Path(ensure_filename(file.filename, "compressed.docx")).stem + "_compressed.docx"
    return FileResponse(
        path=str(compressed_path),
        filename=download_name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(download_name)}" if " " in download_name else f"attachment; filename={download_name}"},
    )
