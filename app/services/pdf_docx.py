from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from pdf2docx import Converter


def convert_pdf_to_docx(pdf_path: Path, docx_path: Path) -> None:
    converter = Converter(str(pdf_path))
    try:
        converter.convert(str(docx_path))
    finally:
        converter.close()


def _resolve_soffice() -> str:
    env_path = os.getenv("SOFFICE_PATH")
    if env_path:
        return env_path
    return "soffice"


def _soffice_exists(soffice: str) -> bool:
    if Path(soffice).is_file():
        return True
    return shutil.which(soffice) is not None


def convert_docx_to_pdf(docx_path: Path, pdf_path: Path) -> None:
    soffice = _resolve_soffice()
    if not _soffice_exists(soffice):
        raise RuntimeError(
            "LibreOffice is required for DOCX to PDF conversion. "
            "Install it and ensure 'soffice' is on PATH or set SOFFICE_PATH."
        )

    output_dir = pdf_path.parent
    cmd = [
        soffice,
        "--headless",
        "--norestore",
        "--nolockcheck",
        "--nologo",
        "--nofirststartwizard",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_dir),
        str(docx_path),
    ]
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"LibreOffice conversion failed: {message}")

    produced = output_dir / f"{docx_path.stem}.pdf"
    if not produced.exists():
        raise RuntimeError("LibreOffice did not produce a PDF output.")
    if produced != pdf_path:
        produced.replace(pdf_path)
