import argparse
import json
import re
import unicodedata
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


BACKGROUND_DECLARATION_PATTERN = re.compile(
    r"(?:^|;)\s*(background(?:-image)?)\s*:\s*([^;]+)",
    re.IGNORECASE,
)
CSS_URL_PATTERN = re.compile(
    r"url\((['\"]?)([^)'\"\s]+)\1\)",
    re.IGNORECASE,
)


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    slug = "".join(ch if ch.isalnum() else "-" for ch in ascii_only.lower())
    slug = "-".join(part for part in slug.split("-") if part)
    return slug or "asset"


def looks_like_image_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def extract_background_image_urls(style: str):
    urls = []

    for match in BACKGROUND_DECLARATION_PATTERN.finditer(style or ""):
        value = match.group(2)
        for url_match in CSS_URL_PATTERN.finditer(value):
            url = url_match.group(2).strip()
            if looks_like_image_url(url):
                urls.append(url)

    return urls


class StitchParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.assets = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        alt = attr_map.get("data-alt") or attr_map.get("alt") or ""

        if tag.lower() == "img":
            src = attr_map.get("src", "").strip()
            if looks_like_image_url(src):
                self.assets.append({"source_type": "img", "url": src, "alt": alt})

        style = attr_map.get("style", "")
        if not style:
            return

        for url in extract_background_image_urls(style):
            self.assets.append(
                {
                    "source_type": "background-image",
                    "url": url,
                    "alt": alt,
                }
            )


def parse_html(html_path: Path):
    parser = StitchParser()
    parser.feed(html_path.read_text(encoding="utf-8"))
    deduped = []
    seen = set()

    for asset in parser.assets:
        unique_key = (asset["source_type"], asset["url"], asset["alt"])
        if unique_key in seen:
            continue
        seen.add(unique_key)
        deduped.append(
            {
                "index": len(deduped) + 1,
                "source_type": asset["source_type"],
                "url": asset["url"],
                "alt": asset["alt"],
            }
        )

    return deduped


def download_assets(assets, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)

    for asset in assets:
        request = urllib.request.Request(
            asset["url"],
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(request) as response:
            content_type = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
            extension = ".png" if "png" in content_type else ".jpg"
            filename = f"{asset['index']:03d}_{asset['source_type']}_{slugify(asset['alt'])}{extension}"
            target = output_dir / filename
            target.write_bytes(response.read())
            asset["downloaded_file"] = str(target)


def main():
    parser = argparse.ArgumentParser(
        description="Extract direct image assets from a Stitch HTML export.",
    )
    parser.add_argument("html_file")
    parser.add_argument("--out")
    parser.add_argument("--download-dir")
    args = parser.parse_args()

    html_path = Path(args.html_file).resolve()
    assets = parse_html(html_path)

    if args.download_dir and assets:
        download_assets(assets, Path(args.download_dir).resolve())

    payload = {
        "html_file": str(html_path),
        "asset_count": len(assets),
        "assets": assets,
    }

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
