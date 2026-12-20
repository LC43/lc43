#!/usr/bin/env python3
"""Fit the featured project artwork onto consistent 16:9 README panels."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUTPUT = ASSETS / "project-panels"
SIZE = (1200, 675)
PANEL_SPECS = [
    ("superstatica", "superstatica-wordmark.svg", "#0C3134", 0.88, 0.33, None),
    ("omensui", "omensui-emblem.webp", "#100D1C", 0.48, 0.72, "project-source/omensui-hero-bg.webp"),
    ("saltus", "project-saltus-card.svg", "#182033", 0.90, 0.80, None),
    ("zuhora", "project-zuhora-mark.svg", "#0D0A1A", 0.48, 0.78, None),
    ("alkimas", "project-alkimas-mark.svg", "#10142B", 0.48, 0.78, "project-source/alkimas-stars.png"),
    ("interactive-globes", "project-source/interactive-globes.webp", "#0D1025", 1.0, 1.0, None),
]


def open_artwork(path: Path, temp_dir: Path) -> Image.Image:
    if path.suffix.lower() != ".svg":
        return Image.open(path).convert("RGBA")
    convert = shutil.which("convert")
    if not convert:
        raise RuntimeError("ImageMagick 'convert' is required to rasterize the SVG artwork")
    rendered = temp_dir / f"{path.stem}.png"
    subprocess.run(
        [convert, "-background", "none", str(path), str(rendered)],
        check=True,
        capture_output=True,
        text=True,
    )
    return Image.open(rendered).convert("RGBA")


def make_panel(temp_dir: Path, spec: tuple) -> None:
    slug, artwork_name, color, max_width, max_height, background_name = spec
    artwork_path = ASSETS / artwork_name
    with Image.new("RGBA", SIZE, color) as panel:
        if background_name:
            background_path = ASSETS / background_name
            with Image.open(background_path).convert("RGB") as source_bg:
                background = ImageOps.fit(source_bg, SIZE, method=Image.Resampling.LANCZOS)
                panel.alpha_composite(background.convert("RGBA"))

        artwork = open_artwork(artwork_path, temp_dir)
        max_size = (round(SIZE[0] * max_width), round(SIZE[1] * max_height))
        artwork = ImageOps.contain(artwork, max_size, method=Image.Resampling.LANCZOS)
        x = (SIZE[0] - artwork.width) // 2
        y = (SIZE[1] - artwork.height) // 2
        panel.alpha_composite(artwork, (x, y))
        OUTPUT.mkdir(parents=True, exist_ok=True)
        panel.convert("RGB").save(OUTPUT / f"{slug}.webp", "WEBP", quality=90, method=6)
        print(f"Generated assets/project-panels/{slug}.webp (1200x675)")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="lc43-project-panels-") as temp:
        temp_dir = Path(temp)
        for spec in PANEL_SPECS:
            make_panel(temp_dir, spec)


if __name__ == "__main__":
    main()
