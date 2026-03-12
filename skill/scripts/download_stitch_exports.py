import argparse
import hashlib
import json
import unicodedata
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    slug = "".join(ch if ch.isalnum() else "-" for ch in ascii_only.lower())
    slug = "-".join(part for part in slug.split("-") if part)
    return slug or "stitch-screen"


def stable_text_suffix(value: str | None) -> str:
    if not value:
        return ""
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:8]


def screen_id_suffix(screen_id: str | None) -> str:
    if not screen_id:
        return ""
    segment = screen_id.strip().rstrip("/").split("/")[-1]
    normalized = slugify(segment)
    if normalized != "stitch-screen":
        return normalized[:8]
    return stable_text_suffix(segment)


def guess_extension(url: str, content_type: str, default_extension: str) -> str:
    normalized = (content_type or "").split(";", 1)[0].strip().lower()
    if normalized == "text/html":
        return ".html"
    if normalized == "image/png":
        return ".png"
    if normalized in {"image/jpeg", "image/jpg"}:
        return ".jpg"
    if normalized == "image/webp":
        return ".webp"

    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix or default_extension


def download_file(url: str, base_target: Path, default_extension: str) -> Path:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request) as response:
        extension = guess_extension(url, response.headers.get("Content-Type", ""), default_extension)
        target = base_target.with_suffix(extension)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(response.read())
        return target


def build_base_name(title: str | None, screen_id: str | None) -> str:
    suffix = screen_id_suffix(screen_id)
    if title:
        title_slug = slugify(title)
        if suffix:
            return f"{title_slug}-{suffix}"
        if title_slug != "stitch-screen":
            return title_slug
        return f"screen-{stable_text_suffix(title)}"
    if suffix:
        return f"screen-{suffix}"
    return "stitch-screen"


def download_exports(
    out_dir: Path,
    html_url: str | None = None,
    screenshot_url: str | None = None,
    project_id: str | None = None,
    screen_id: str | None = None,
    title: str | None = None,
):
    if not html_url and not screenshot_url:
        raise ValueError("At least one of --html-url or --screenshot-url is required.")

    out_dir.mkdir(parents=True, exist_ok=True)
    base_name = build_base_name(title, screen_id)

    html_file = None
    screenshot_file = None

    if html_url:
        html_file = str(download_file(html_url, out_dir / base_name, ".html").resolve())
    if screenshot_url:
        screenshot_file = str(download_file(screenshot_url, out_dir / f"{base_name}-screenshot", ".png").resolve())

    metadata = {
        "project_id": project_id,
        "screen_id": screen_id,
        "title": title,
        "html_url": html_url,
        "screenshot_url": screenshot_url,
        "html_file": html_file,
        "screenshot_file": screenshot_file,
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
    }

    metadata_path = (out_dir / f"{base_name}-screen-metadata.json").resolve()
    metadata["metadata_file"] = str(metadata_path)
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(
        description="Download Stitch HTML and screenshot exports to a local batch directory.",
    )
    parser.add_argument("--html-url")
    parser.add_argument("--screenshot-url")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--project-id")
    parser.add_argument("--screen-id")
    parser.add_argument("--title")
    args = parser.parse_args()

    payload = download_exports(
        out_dir=Path(args.out_dir).resolve(),
        html_url=args.html_url,
        screenshot_url=args.screenshot_url,
        project_id=args.project_id,
        screen_id=args.screen_id,
        title=args.title,
    )
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
