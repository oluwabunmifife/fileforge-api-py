from __future__ import annotations

from pathlib import Path

from PIL import Image


def compress_image(
    source_path: Path,
    output_path: Path,
    target_format: str,
    quality: int = 80,
) -> None:
    with Image.open(source_path) as img:
        if target_format in {"jpg", "jpeg"} and img.mode in {"RGBA", "LA", "P"}:
            img = img.convert("RGB")
        
        if target_format in {"jpg", "jpeg", "webp"}:
            img.save(output_path, target_format.upper(), quality=quality, optimize=True)
        else:
            img.save(output_path, target_format.upper(), optimize=True)
