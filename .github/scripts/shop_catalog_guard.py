"""Validate candidate public catalog before replacing shop-data/catalog.json."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

SLUG = re.compile(r"[A-Za-z0-9_-]+\Z")
IMAGE_HOST = "imgproxy.fourthwall.dev"
NO_PREVIOUS = object()


def validate(items):
    if not isinstance(items, list) or not items:
        raise ValueError("Catalog is empty or is not a list")
    slugs = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid catalog item")
        slug, name, image = (item.get(k) for k in ("slug", "name", "image"))
        if not isinstance(slug, str) or not SLUG.fullmatch(slug) or slug in slugs:
            raise ValueError(f"Invalid or duplicate slug: {slug!r}")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Missing name: {slug}")
        if not isinstance(image, str) or not image:
            raise ValueError(f"Missing image URL: {slug}")
        parsed = urlsplit(image)
        if (not image.startswith(f"https://{IMAGE_HOST}/") or any(c.isspace() for c in image)
                or parsed.netloc != IMAGE_HOST or not parsed.path.strip("/")
                or "{" in image or "%7b" in image.lower()):
            raise ValueError(f"Invalid image URL: {slug}")
        slugs.add(slug)
    return slugs


def check_candidate(candidate, previous=NO_PREVIOUS, approved_removals=()):
    current = validate(candidate)
    if previous is NO_PREVIOUS:
        if approved_removals:
            raise ValueError("Cannot approve removals without a previous catalog")
        return current
    old = validate(previous)
    removed = old - current
    approved = set(approved_removals)
    if removed != approved:
        raise ValueError(
            f"Catalog replacement blocked; missing previous slugs={sorted(removed)}; "
            f"approved removals={sorted(approved)}. Keep the last known-good feed."
        )
    print(f"Catalog check: {len(current)} products, additions={sorted(current-old)}, removals={sorted(removed)}")
    return current


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--approved-removals", default="", help="Exact comma-separated slugs; owner dispatch only")
    args = parser.parse_args()
    approved = [s.strip() for s in args.approved_removals.split(",") if s.strip()]
    try:
        previous = json.loads(args.previous.read_text()) if args.previous else NO_PREVIOUS
        count = len(check_candidate(json.loads(args.candidate.read_text()), previous, approved))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"CATALOG_GUARD: {exc}\n")
    print(f"CATALOG_GUARD: accepted {count} unique products")


if __name__ == "__main__":
    main()
