#!/usr/bin/env python3
"""
use_optimized_images.py - point your Django templates and CSS at the optimized images.

For every <img ...> tag in your templates (and every url(../images/...) in your CSS)
that references images/<name>.(webp|jpg|jpeg|png), it swaps the path for
images/optimized/<name>.webp  - but ONLY if that optimized file really exists.

It never touches:
  - favicons / <link rel="icon"> / og:image / twitter:image / JSON-LD (only <img> tags and CSS url())
  - images that already point at images/optimized/
  - images with no optimized version (they are listed so you can see them)

Default is a DRY RUN (shows what would change). Add --apply to write the changes;
a timestamped backup of your templates and CSS is made first.

Run from the project folder (D:\\Nova_IT\\Nova):
  python use_optimized_images.py            # preview
  python use_optimized_images.py --apply    # do it
"""

import argparse
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

IMG_TAG = re.compile(r"<img\b[^>]*>", re.S | re.I)
TPL_PATH = re.compile(r"images/(?!optimized/)([^'\"/\s]+)\.(webp|jpg|jpeg|png)", re.I)
CSS_PATH = re.compile(r"(url\(\s*['\"]?\.\./images/)(?!optimized/)([^'\")/\s]+)\.(webp|jpg|jpeg|png)", re.I)


def slug(stem: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", stem).strip("-") or "image"


def find_optimized(opt_dir: Path, name: str, ext: str):
    """Return the optimized file name for a source image, or None."""
    s = slug(name)
    candidates = [f"{s}.webp"]
    if ext.lower() != "webp":
        candidates.append(f"{s}-{ext.lower()}.webp")
    for c in candidates:
        if (opt_dir / c).is_file():
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--templates", type=Path, default=Path("Sphere/templates/Sphere"))
    ap.add_argument("--css", type=Path, default=Path("Sphere/static/css"))
    ap.add_argument("--optimized", type=Path, default=Path("Sphere/static/images/optimized"))
    ap.add_argument("--apply", action="store_true", help="write changes (default is a dry run)")
    args = ap.parse_args()

    if not args.optimized.is_dir():
        sys.exit(f"Optimized folder not found: {args.optimized}. Run optimize_images.py first.")

    skipped = set()
    changes = []          # (file, old, new)
    new_contents = {}     # path -> new text

    def make_tpl_sub(path):
        def inner(m):
            found = find_optimized(args.optimized, m.group(1), m.group(2))
            if not found:
                skipped.add(m.group(0))
                return m.group(0)
            new = f"images/optimized/{found}"
            changes.append((path, m.group(0), new))
            return new
        return lambda tag: TPL_PATH.sub(inner, tag.group(0))

    def make_css_sub(path):
        def inner(m):
            found = find_optimized(args.optimized, m.group(2), m.group(3))
            if not found:
                skipped.add(f"{m.group(2)}.{m.group(3)}")
                return m.group(0)
            changes.append((path, f"{m.group(2)}.{m.group(3)}", f"optimized/{found}"))
            return f"{m.group(1)}optimized/{found}"
        return inner

    for f in sorted(args.templates.glob("*.html")):
        text = f.read_text(encoding="utf-8")
        new = IMG_TAG.sub(make_tpl_sub(f), text)
        if new != text:
            new_contents[f] = new

    for f in sorted(args.css.glob("*.css")):
        text = f.read_text(encoding="utf-8")
        new = CSS_PATH.sub(make_css_sub(f), text)
        if new != text:
            new_contents[f] = new

    for path, old, new in changes:
        print(f"{path.name:28} {old}  ->  {new}")
    print(f"\n{len(changes)} replacements in {len(new_contents)} files.")
    if skipped:
        print("\nNo optimized version found for (left unchanged):")
        for s in sorted(skipped):
            print("  ", s)

    if not args.apply:
        print("\nDRY RUN - nothing written. Re-run with --apply to make the changes.")
        return

    backup = Path(f"static_refs_backup_{datetime.now():%Y%m%d-%H%M%S}")
    for path in new_contents:
        dest = backup / path.parent.as_posix().replace("/", "_") / path.name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
    for path, text in new_contents.items():
        path.write_text(text, encoding="utf-8")
    print(f"\nDone. Backups saved in: {backup}")
    print("Next: python manage.py collectstatic --noinput")


if __name__ == "__main__":
    main()