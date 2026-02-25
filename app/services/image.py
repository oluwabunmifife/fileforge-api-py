from __future__ import annotations

from pathlib import Path

from PIL import Image


def convert_image_file(source_path: Path, output_path: Path, target_format: str) -> None:
    with Image.open(source_path) as img:
        if target_format in {"jpg", "jpeg"} and img.mode in {"RGBA", "LA", "P"}:
            img = img.convert("RGB")
        img.save(output_path, target_format.upper())
