import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def build_manifest(assets_payload, source_mode: str):
    assets = assets_payload.get("assets", [])
    return {
        "html_file": assets_payload.get("html_file"),
        "asset_count": assets_payload.get("asset_count", len(assets)),
        "source_mode": source_mode,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": [
            {
                "index": asset.get("index"),
                "title": "",
                "game_id": "",
                "source_mode": source_mode,
                "source_url": asset.get("url"),
                "downloaded_file": asset.get("downloaded_file"),
                "output_file": None,
                "cover_image": None,
                "status": "review",
                "notes": "",
            }
            for asset in assets
        ],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Build a reviewable cover manifest skeleton from extracted Stitch assets.",
    )
    parser.add_argument("--assets-json", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--source-mode", default="stitch_html_direct")
    args = parser.parse_args()

    assets_payload = json.loads(Path(args.assets_json).read_text(encoding="utf-8"))
    manifest = build_manifest(assets_payload, args.source_mode)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
