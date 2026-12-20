#!/usr/bin/env python3
"""Generate a GitHub README stack card SVG from a JSON config and local icons."""

from __future__ import annotations

import argparse
import base64
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "assets" / "tech"
DEFAULT_CONFIG = ROOT / "tools" / "stack-card.json"
DEFAULT_OUTPUT = ROOT / "assets" / "tech-stack.svg"
FONT_FILE = ROOT / "assets" / "fonts" / "oswald-latin.woff2"
WIDTH = 900
PAD = 32
COLS = 6
CELL_WIDTH = 136
CELL_HEIGHT = 53


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def number_of_rows(tool_count: int) -> int:
    return (tool_count + COLS - 1) // COLS


def read_icon(icon_name: str) -> tuple[str, str, str]:
    if not re.fullmatch(r"[a-z0-9-]+", icon_name):
        raise ValueError(f"Invalid icon name: {icon_name!r}")
    path = ICON_DIR / f"{icon_name}.svg"
    if not path.is_file():
        raise ValueError(f"Missing icon file: {path.relative_to(ROOT)}")
    root = ET.parse(path).getroot()
    view_box = root.attrib.get("viewBox", "0 0 24 24")
    fill = root.attrib.get("fill", "")
    if fill.lower() in {"#000", "#000000", "black"}:
        fill = "#F4F1EA"
    contents = "".join(
        ET.tostring(child, encoding="unicode")
        for child in root
        if child.tag.rsplit("}", 1)[-1] != "title"
    )
    return view_box, fill, contents


def embedded_font_face() -> str:
    if not FONT_FILE.is_file():
        raise ValueError(f"Missing font file: {FONT_FILE.relative_to(ROOT)}")
    encoded = base64.b64encode(FONT_FILE.read_bytes()).decode("ascii")
    return (
        "<style>"
        "@font-face{font-family:'Oswald';font-style:normal;font-weight:400 700;"
        f"src:url(data:font/woff2;base64,{encoded}) format('woff2');}}"
        "</style>"
    )


def render(config: dict) -> str:
    categories = config.get("categories")
    if not isinstance(categories, list) or not categories:
        raise ValueError("Config must contain at least one category")

    title = str(config.get("title", "Technology stack"))
    subtitle = str(config.get("subtitle", ""))
    colors = {
        "accent": str(config.get("accent", "#FF6B3D")),
        "background": str(config.get("background", "#161616")),
        "surface": str(config.get("surface", "#202020")),
        "text": str(config.get("text", "#F4F1EA")),
        "muted": str(config.get("muted", "#9B9892")),
    }
    for key, value in colors.items():
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
            raise ValueError(f"{key} must be a six-digit hex color")

    total_tools = sum(len(category.get("tools", [])) for category in categories)
    height = 94 + sum(37 + number_of_rows(len(category.get("tools", []))) * CELL_HEIGHT for category in categories) + 22
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        f'<desc id="desc">{escape(subtitle)}. {total_tools} tools in {len(categories)} groups.</desc>',
        '<defs><clipPath id="card"><rect x="1" y="1" width="898" height="%d" rx="24"/></clipPath>%s</defs>' % (height - 2, embedded_font_face()),
        f'<rect x="1" y="1" width="898" height="{height - 2}" rx="24" fill="{colors["background"]}" stroke="#343434"/>',
        f'<g clip-path="url(#card)"><circle cx="895" cy="%d" r="150" fill="{colors["accent"]}" fill-opacity=".10"/><circle cx="895" cy="%d" r="126" fill="none" stroke="{colors["accent"]}" stroke-opacity=".25"/><circle cx="895" cy="%d" r="104" fill="none" stroke="{colors["accent"]}" stroke-opacity=".2"/></g>' % (height, height, height),
        f'<text x="{PAD}" y="47" fill="{colors["text"]}" font-family="Oswald, Arial, sans-serif" font-size="25" font-weight="700">{escape(title)}</text>',
        f'<text x="{PAD}" y="69" fill="{colors["muted"]}" font-family="Oswald, Arial, sans-serif" font-size="12">{escape(subtitle)}</text>',
        f'<text x="{WIDTH - PAD}" y="46" fill="{colors["muted"]}" font-family="monospace" font-size="11" text-anchor="end">{total_tools} TOOLS</text>',
    ]

    y = 94
    for category_index, category in enumerate(categories):
        label = str(category.get("label", "TOOLS")).upper()
        tools = category.get("tools", [])
        if not isinstance(tools, list):
            raise ValueError(f"Tools for {label} must be a list")
        out.append(f'<text x="{PAD}" y="{y}" fill="{colors["accent"]}" font-family="Oswald, Arial, sans-serif" font-size="10" font-weight="700" letter-spacing="1.1">{escape(label)}</text>')
        out.append(f'<line x1="{PAD}" y1="{y + 9}" x2="{WIDTH - PAD}" y2="{y + 9}" stroke="{colors["surface"]}"/>')
        grid_y = y + 18
        for index, tool in enumerate(tools):
            if not isinstance(tool, list) or len(tool) != 2:
                raise ValueError(f"Each tool in {label} must be [label, icon]")
            tool_label, icon = map(str, tool)
            view_box, fill, contents = read_icon(icon)
            col, row = index % COLS, index // COLS
            x = PAD + col * CELL_WIDTH
            iy = grid_y + row * CELL_HEIGHT
            fill_attr = f' fill="{escape(fill)}"' if fill else ""
            out.append(f'<svg x="{x}" y="{iy}" width="30" height="30" viewBox="{escape(view_box)}"{fill_attr} aria-hidden="true">{contents}</svg>')
            out.append(f'<text x="{x + 39}" y="{iy + 19}" fill="{colors["text"]}" font-family="Arial, sans-serif" font-size="12">{escape(tool_label)}</text>')
        y += 37 + number_of_rows(len(tools)) * CELL_HEIGHT

    out.append("</svg>")
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="JSON card configuration")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output SVG path")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        svg = render(config)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(svg, encoding="utf-8")
    except (OSError, json.JSONDecodeError, ET.ParseError, ValueError) as error:
        print(f"generate-stack-card: {error}", file=sys.stderr)
        return 1
    print(f"Generated {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
