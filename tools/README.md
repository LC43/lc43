# Profile artwork generators

Run these commands from the repository root:

```sh
python3 tools/generate-stack-card.py
python3 tools/build-project-panels.py
```

`generate-stack-card.py` reads `stack-card.json`, the SVG logos in `assets/tech/`, and the embedded Oswald font in `assets/fonts/`, then writes `assets/tech-stack.svg`. Add or edit a tool as `["Display name", "icon-file-stem"]`; the icon file must exist in `assets/tech/`. Most brand marks come from Simple Icons; the OpenAI and Dexie glyphs are simplified local marks.

`build-project-panels.py` fits the featured project artwork into six 1200 × 675 WebP panels. It needs Python with Pillow and ImageMagick's `convert` command for SVG input. It writes to `assets/project-panels/`.
