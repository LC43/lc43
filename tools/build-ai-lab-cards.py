#!/usr/bin/env python3
"""Build the visual project cards used by the profile README's AI Lab."""

from __future__ import annotations

from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "ai-lab-cards"

CARDS = [
    {
        "slug": "caro5",
        "title": ["Caro5"],
        "initial": "C",
        "color": "#E9D8B3",
        "description": [
            "Board game AI trained through self play,",
            "with ONNX inference and search.",
        ],
        "meta": "★  AI   ·   ONNX   ·   SEARCH",
    },
    {
        "slug": "highway",
        "title": ["Highway"],
        "initial": "H",
        "color": "#F0E2C0",
        "description": [
            "Local semantic search and fact checking",
            "evaluated against human labelled claims.",
        ],
        "meta": "★  SEARCH   ·   EVALUATION   ·   LOCAL",
    },
    {
        "slug": "commentary-studio",
        "title": ["Commentary", "Studio"],
        "initial": "C",
        "color": "#F6ECD0",
        "description": [
            "Video analysis grounded in what happened",
            "on screen, using transcripts and vision.",
        ],
        "meta": "★  VISION   ·   TRANSCRIPTS   ·   EVALUATION",
    },
    {
        "slug": "dragon-den",
        "title": ["Dragon Den"],
        "initial": "D",
        "color": "#E8B98D",
        "description": [
            "AI powered video commentary with dragon",
            "personas, live chat, and LoRA fine tuning.",
        ],
        "meta": "★  VIDEO   ·   LORA   ·   LIVE CHAT",
    },
    {
        "slug": "wp-teams",
        "title": ["WP Teams"],
        "initial": "W",
        "color": "#BFD8D2",
        "description": [
            "AI assisted contributor team finder for",
            "people looking to contribute to WordPress.",
        ],
        "meta": "★  WORDPRESS   ·   MATCHING   ·   OPEN SOURCE",
    },
    {
        "slug": "kampyr",
        "title": ["Kampyr"],
        "initial": "K",
        "color": "#D5D0E6",
        "description": [
            "Experimental local console for coding agent",
            "sessions, project context, and handoffs.",
        ],
        "meta": "★  EXPERIMENTAL   ·   AGENTS   ·   LOCAL",
    },
]


def build_card(card: dict[str, object]) -> str:
    title = [str(line) for line in card["title"]]
    description = [str(line) for line in card["description"]]
    color = str(card["color"])
    initial = escape(str(card["initial"]))
    title_svg = "".join(
        f'<text x="86" y="{610 + index * 48}" class="title">{escape(line)}</text>'
        for index, line in enumerate(title)
    )
    description_y = 706 + max(0, len(title) - 1) * 22
    description_svg = "".join(
        f'<text x="86" y="{description_y + index * 32}" class="description">{escape(line)}</text>'
        for index, line in enumerate(description)
    )
    meta_y = description_y + len(description) * 32 + 58

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900" viewBox="0 0 1200 900" role="img" aria-labelledby="title desc">
  <title id="title">{escape(" ".join(title))} AI Lab project card</title>
  <desc id="desc">{escape(" ".join(description))}</desc>
  <rect width="1200" height="900" fill="#0C3134"/>
  <rect x="28" y="22" width="1144" height="856" rx="54" fill="#16494C" stroke="#2E6665" stroke-width="3"/>
  <rect x="54" y="48" width="1092" height="326" rx="43" fill="{color}"/>
  <circle cx="1033" cy="92" r="116" fill="#FFFFFF" opacity=".12"/>
  <text x="88" y="290" class="initial">{initial}</text>
  <circle cx="1042" cy="105" r="48" fill="#0C3134"/>
  <path d="M1020 127L1065 82M1037 82H1065V110" fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
  {title_svg}
  {description_svg}
  <text x="86" y="{meta_y}" class="meta">{escape(str(card["meta"]))}</text>
  <style>
    .initial {{ font: 700 252px Arial, Helvetica, sans-serif; fill: #101010; letter-spacing: -18px; }}
    .title {{ font: 700 44px Arial, Helvetica, sans-serif; fill: #F6ECD0; }}
    .description {{ font: 400 28px Arial, Helvetica, sans-serif; fill: #D7D1BF; }}
    .meta {{ font: 700 18px Arial, Helvetica, sans-serif; fill: #E08A3C; letter-spacing: 1px; }}
  </style>
</svg>
'''


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for card in CARDS:
        path = OUTPUT / f'{card["slug"]}.svg'
        path.write_text(build_card(card), encoding="utf-8")
        print(f"Generated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
