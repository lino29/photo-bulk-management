from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageOps


def open_image(path: Path) -> Image.Image:
    image = Image.open(path)
    image = ImageOps.exif_transpose(image)
    return image


def save_preview(source_path: Path, preview_path: Path, max_size: tuple[int, int] = (900, 1200)) -> None:
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    with open_image(source_path) as image:
        image.thumbnail(max_size)
        if image.mode in {"RGBA", "LA"}:
            canvas = Image.new("RGB", image.size, "white")
            canvas.paste(image, mask=image.getchannel("A"))
            canvas.save(preview_path, "JPEG", quality=88)
        else:
            image.convert("RGB").save(preview_path, "JPEG", quality=88)


def flatten_background(image: Image.Image, color: str = "#FFFFFF") -> Image.Image:
    if image.mode != "RGBA":
        return image.convert("RGB")
    background = Image.new("RGB", image.size, color)
    background.paste(image, mask=image.getchannel("A"))
    return background

