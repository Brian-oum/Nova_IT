#!/usr/bin/env python3
"""
optimize_images.py - audit and optimize website images.

What it does
  1. Scans a folder for JPG/PNG/WebP images and prints a report
     (pixel dimensions, file size, and a flag if it looks oversized).
  2. Unless --report-only is given, writes optimized copies to an output folder:
       <name>.webp          full-size version (original pixels, or capped by --max-width)
       <name>-400.webp      smaller variants for srcset (only if smaller than
       <name>-800.webp      the full-size image - images are NEVER upscaled)
       <name>-1200.webp
       <name>-1600.webp
  3. Prints a ready-to-paste <img srcset> snippet for each image.

Safety / behaviour
  - Your original files are never modified or deleted.
  - Output file names are cleaned (spaces and brackets become "-") so they are
    safe inside srcset and URLs:  "logo (1).jpg" -> "logo-1.webp"
  - If two sources share a name (logo.png + logo.webp), the non-WebP one gets a
    suffix (logo-png.webp) so nothing is overwritten.
  - Icons (favicon*, android-chrome*, apple-touch*) are skipped: they must stay PNG/ICO.
  - If a source is already WebP and re-encoding would not make it smaller,
    the original file is copied instead (no double-compression quality loss).

Usage (run from the project folder)
  pip install Pillow
  python optimize_images.py Sphere\\static\\images --report-only
  python optimize_images.py Sphere\\static\\images --max-width 1920 --quality 82
  python optimize_images.py Sphere\\static\\images --avif   # also write .avif (needs Pillow>=11.3 or pillow-avif-plugin)
"""

import argparse
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageOps

EXTS = {".jpg", ".jpeg", ".png", ".webp"}
ICON_PREFIXES = ("favicon", "android-chrome", "apple-touch")
OVERSIZE_WIDTH = 1920      # flag images wider than this
OVERSIZE_KB = 200          # flag files bigger than this (KB)


def kb(n_bytes: int) -> float:
    return n_bytes / 1024


def slug(stem: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", stem).strip("-") or "image"


def find_images(root: Path, skip_dir: Path):
    for p in sorted(root.rglob("*")):
        if p.suffix.lower() in EXTS and skip_dir not in p.parents:
            yield p


def save_variant(img: Image.Image, path: Path, fmt: str, quality: int):
    path.parent.mkdir(parents=True, exist_ok=True)
    params = {"quality": quality}
    if fmt == "WEBP":
        params["method"] = 6          # slower, smaller files
    img.save(path, fmt, **params)
    return path.stat().st_size


def process(src, root, out_root, out_stem, widths, quality, avif, report_only, max_width):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)       # respect camera rotation
        w, h = im.size
        orig_size = src.stat().st_size
        is_icon = src.stem.lower().startswith(ICON_PREFIXES)

        flags = []
        if is_icon:
            flags.append("icon - skipped")
        else:
            if w > OVERSIZE_WIDTH:
                flags.append(f"wider than {OVERSIZE_WIDTH}px")
            if kb(orig_size) > OVERSIZE_KB:
                flags.append(f">{OVERSIZE_KB}KB")
        print(f"{str(src.relative_to(root)):50} {w:>5}x{h:<5} {kb(orig_size):>8.1f} KB  "
              f"{'; '.join(flags)}")

        if report_only or is_icon:
            return orig_size, None, None

        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA" if "A" in im.getbands() or im.mode == "P" else "RGB")

        # Optional cap on the biggest version (never upscales)
        capped = False
        if max_width and w > max_width:
            h = round(h * max_width / w)
            w = max_width
            im = im.resize((w, h), Image.LANCZOS)
            capped = True

        rel_dir = src.parent.relative_to(root)
        written = []

        # 1) full-size WebP
        full_path = out_root / rel_dir / f"{out_stem}.webp"
        full_bytes = save_variant(im, full_path, "WEBP", quality)
        if src.suffix.lower() == ".webp" and not capped and full_bytes >= orig_size:
            shutil.copy2(src, full_path)        # already well compressed: keep original
            full_bytes = orig_size
        written.append((w, full_path.name, full_bytes))
        if avif:
            try:
                save_variant(im, out_root / rel_dir / f"{out_stem}.avif", "AVIF", quality - 10)
            except Exception as e:
                print(f"   (AVIF skipped: {e})")
                avif = False

        # 2) responsive variants, only where smaller than the full-size image
        for tw in sorted(widths):
            if tw >= w:
                continue
            th = round(h * tw / w)             # keeps exact aspect ratio
            resized = im.resize((tw, th), Image.LANCZOS)
            p = out_root / rel_dir / f"{out_stem}-{tw}.webp"
            written.append((tw, p.name, save_variant(resized, p, "WEBP", quality)))
            if avif:
                save_variant(resized, out_root / rel_dir / f"{out_stem}-{tw}.avif", "AVIF", quality - 10)

        return orig_size, full_bytes, (w, h, written)


def srcset_snippet(out_stem, rel_dir, w, h, written, url_prefix):
    base = f"{url_prefix}/{rel_dir.as_posix()}/".replace("//", "/") if str(rel_dir) != "." else f"{url_prefix}/"
    parts = [f"{base}{name} {width}w" for width, name, _ in sorted(written)]
    return (
        f'<img src="{base}{out_stem}.webp"\n'
        f'     srcset="{",\n             ".join(parts)}"\n'
        f'     sizes="(max-width: 640px) 100vw, 800px"\n'
        f'     width="{w}" height="{h}" alt="DESCRIBE THIS IMAGE" loading="lazy">'
    )


def main():
    ap = argparse.ArgumentParser(description="Audit and optimize website images.")
    ap.add_argument("folder", type=Path, nargs="?", default=Path("static/images"),
                    help="folder containing your images (default: static/images)")
    ap.add_argument("--out", type=Path, default=None, help="output folder (default: <folder>/optimized)")
    ap.add_argument("--widths", type=int, nargs="+", default=[400, 800, 1200, 1600],
                    help="responsive widths to generate (default: 400 800 1200 1600)")
    ap.add_argument("--quality", type=int, default=82, help="WebP quality 1-100 (default 82)")
    ap.add_argument("--max-width", type=int, default=0,
                    help="cap the largest version at this width, e.g. 1920 (default: 0 = keep original pixels)")
    ap.add_argument("--avif", action="store_true", help="also write AVIF versions")
    ap.add_argument("--report-only", action="store_true", help="only print the audit, write nothing")
    ap.add_argument("--url-prefix", default="/static/images", help="URL prefix used in the srcset snippets")
    args = ap.parse_args()

    root = args.folder.resolve()
    if not root.is_dir():
        sys.exit(f"Folder not found: {root}")
    out_root = (args.out or root / "optimized").resolve()
    if out_root == root:
        sys.exit("--out must be a different folder from the source folder (it would overwrite your originals).")

    images = list(find_images(root, out_root))
    counts = Counter((p.parent, slug(p.stem).lower()) for p in images)

    print(f"{'FILE':50} {'SIZE':>11} {'WEIGHT':>11}  FLAGS")
    print("-" * 95)

    total_before = total_after = count = 0
    snippets = []
    for src in images:
        out_stem = slug(src.stem)
        if counts[(src.parent, out_stem.lower())] > 1 and src.suffix.lower() != ".webp":
            out_stem += "-" + src.suffix.lower().lstrip(".")      # avoid name collisions
        try:
            before, after, info = process(src, root, out_root, out_stem, args.widths, args.quality,
                                          args.avif, args.report_only, args.max_width)
        except Exception as e:
            print(f"{src.name}: skipped ({e})")
            continue
        count += 1
        total_before += before
        if not args.report_only:
            total_after += after if after is not None else before
        if info:
            w, h, written = info
            snippets.append(srcset_snippet(out_stem, src.parent.relative_to(root), w, h, written,
                                           args.url_prefix + "/optimized"))

    print("-" * 95)
    print(f"{count} images, {kb(total_before)/1024:.2f} MB total")
    if not args.report_only and count:
        saved = 100 * (1 - total_after / total_before) if total_before else 0
        print(f"Optimized full-size set: {kb(total_after)/1024:.2f} MB ({saved:.0f}% smaller)")
        print(f"Output written to: {out_root}\n")
        print("Paste-ready srcset snippets (edit `sizes` to match each image's real displayed width, and fill in alt):\n")
        print("\n\n".join(snippets))


if __name__ == "__main__":
    main()