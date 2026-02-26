from __future__ import annotations

from pathlib import Path
from typing import Literal
from urllib.parse import quote

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from ..services.image import convert_image_file
from ..services.pdf_docx import convert_docx_to_pdf, convert_pdf_to_docx
from ..utils.files import ensure_filename, safe_unlink, temp_path, write_upload_to_temp

router = APIRouter()

ImageFormat = Literal["png", "jpg", "jpeg", "webp", "heic"]


@router.post("/convert/pdf-to-docx")
async def pdf_to_docx(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Expected a .pdf file")

    pdf_path = write_upload_to_temp(file, ".pdf")
    docx_path = temp_path(".docx")

    try:
        convert_pdf_to_docx(pdf_path, docx_path)
    except Exception as exc:  # pragma: no cover - library errors
        safe_unlink(pdf_path)
        safe_unlink(docx_path)
        raise HTTPException(status_code=500, detail=f"Conversion failed: {exc}") from exc
    finally:
        safe_unlink(pdf_path)

    filename = Path(ensure_filename(file.filename, "converted.pdf")).stem + ".docx"
    return FileResponse(
        path=str(docx_path),
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"},
    )


@router.post("/convert/docx-to-pdf")
async def docx_to_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".docx"):
        raise HTTPException(status_code=400, detail="Expected a .docx file")

    docx_path = write_upload_to_temp(file, ".docx")
    pdf_path = temp_path(".pdf")

    try:
        convert_docx_to_pdf(docx_path, pdf_path)
    except Exception as exc:  # pragma: no cover - library errors
        safe_unlink(docx_path)
        safe_unlink(pdf_path)
        raise HTTPException(status_code=500, detail=f"Conversion failed: {exc}") from exc
    finally:
        safe_unlink(docx_path)

    filename = Path(ensure_filename(file.filename, "converted.docx")).stem + ".pdf"
    return FileResponse(
        path=str(pdf_path),
        filename=filename,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"},
    )


@router.post("/convert/image")
async def convert_image(
    file: UploadFile = File(...),
    target_format: ImageFormat = "png",
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    source_path = write_upload_to_temp(file, Path(file.filename).suffix or ".img")
    output_suffix = f".{target_format}"
    output_path = temp_path(output_suffix)

    try:
        convert_image_file(source_path, output_path, target_format)
    except Exception as exc:  # pragma: no cover - library errors
        safe_unlink(source_path)
        safe_unlink(output_path)
        raise HTTPException(status_code=500, detail=f"Conversion failed: {exc}") from exc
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
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(download_name)}"},
    )