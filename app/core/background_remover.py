from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image

from app.core.image_utils import open_image

logger = logging.getLogger(__name__)


class BackgroundRemover:
    def __init__(self) -> None:
        self._remove = None
        try:
            from rembg import remove

            self._remove = remove
        except Exception as exc:  # noqa: BLE001
            logger.warning("rembg tidak tersedia, background removal memakai fallback copy: %s", exc)

    @property
    def available(self) -> bool:
        return self._remove is not None

    def remove_background(self, input_path: Path, output_path: Path) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if self._remove is None:
            with open_image(input_path) as image:
                image.convert("RGBA").save(output_path, "PNG")
            return output_path

        try:
            with open_image(input_path) as image:
                result = self._remove(image.convert("RGBA"))
                if isinstance(result, Image.Image):
                    result.save(output_path, "PNG")
                else:
                    with output_path.open("wb") as handle:
                        handle.write(result)
            return output_path
        except Exception:
            logger.exception("Background removal gagal: %s", input_path)
            raise

