from __future__ import annotations

import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory


def compress_pdf(source_path: Path, output_path: Path) -> None:
    try:
        import pypdf
    except ImportError:
        raise RuntimeError("pypdf is required for PDF compression. Install with: pip install pypdf")
    
    reader = pypdf.PdfReader(str(source_path))
    writer = pypdf.PdfWriter()
    
    # Add all pages
    for page in reader.pages:
        writer.add_page(page)
    
    # Compress content streams
    for page in writer.pages:
        page.compress_content_streams()
    
    # Remove duplication of page objects
    writer.add_metadata(reader.metadata)
    
    with open(output_path, "wb") as output_file:
        writer.write(output_file)


def compress_docx(source_path: Path, output_path: Path) -> None:
    with TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        extract_dir = tmpdir_path / "extracted"
        
        with zipfile.ZipFile(source_path, "r") as zip_ref:
            zip_ref.extractall(extract_dir)
        
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
            for file_path in extract_dir.rglob("*"):
                if file_path.is_file():
                    arcname = file_path.relative_to(extract_dir)
                    zipf.write(file_path, arcname, compress_type=zipfile.ZIP_DEFLATED)
