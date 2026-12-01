#!/usr/bin/env python3
"""Build self-contained HTML pages that show PR evidence in a T3 thread.

Usage: evidence-page.py <out.html> "<caption>=<file>[,<file>...]" ...

Several files after one caption sit side by side in one row, top aligned,
with no filler between them: use this for before and after instead of
gluing screenshots into one image. Images become JPEG data URIs (max 1400px
wide). .webm and .mp4 files become
<video> data URIs. Pages over the inline limit split into out-1.html,
out-2.html, and so on. Prints each page path with its size.
"""

import base64
import io
import sys
from pathlib import Path

from PIL import Image

LIMIT = 480_000
MAX_WIDTH = 1400
VIDEO_TYPES = {".webm": "video/webm", ".mp4": "video/mp4"}

STYLE = (
    "<style>figure{margin:0 0 20px}"
    "figcaption{font:600 13px var(--font-sans);color:var(--foreground);margin-bottom:6px}"
    "img,video{width:100%;height:auto;border-radius:var(--radius);"
    "border:1px solid var(--border);display:block}"
    "video{max-width:320px}"
    ".row{display:flex;gap:8px;align-items:flex-start}"
    ".row>*{flex:1 1 0;min-width:0}</style>"
)


def media(path: Path, caption: str) -> str:
    suffix = path.suffix.lower()
    if suffix in VIDEO_TYPES:
        data = base64.b64encode(path.read_bytes()).decode()
        return (
            f'<video controls muted loop playsinline '
            f'src="data:{VIDEO_TYPES[suffix]};base64,{data}"></video>'
        )
    image = Image.open(path).convert("RGB")
    if image.width > MAX_WIDTH:
        image = image.resize((MAX_WIDTH, round(image.height * MAX_WIDTH / image.width)))
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=72)
    data = base64.b64encode(buffer.getvalue()).decode()
    return f'<img alt="{caption}" src="data:image/jpeg;base64,{data}">'


def figure(caption: str, paths: list[Path]) -> str:
    items = "".join(media(path, caption) for path in paths)
    body = items if len(paths) == 1 else f'<div class="row">{items}</div>'
    return f"<figure><figcaption>{caption}</figcaption>{body}</figure>"


def page(figures: list[str]) -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        f"{STYLE}</head><body>{''.join(figures)}</body></html>"
    )


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    out = Path(sys.argv[1])
    figures = []
    for item in sys.argv[2:]:
        caption, _, files = item.rpartition("=")
        if not caption:
            sys.exit(f"expected <caption>=<file>[,<file>...], got {item!r}")
        figures.append(figure(caption, [Path(f) for f in files.split(",")]))

    pages: list[list[str]] = [[]]
    for fig in figures:
        if pages[-1] and len(page(pages[-1] + [fig])) > LIMIT:
            pages.append([])
        pages[-1].append(fig)

    for index, figs in enumerate(pages, start=1):
        target = out if len(pages) == 1 else out.with_name(f"{out.stem}-{index}{out.suffix}")
        html = page(figs)
        target.write_text(html)
        warning = "  (over the limit: shrink or split the media)" if len(html) > LIMIT else ""
        print(f"{target} {len(html)} bytes{warning}")


if __name__ == "__main__":
    main()
