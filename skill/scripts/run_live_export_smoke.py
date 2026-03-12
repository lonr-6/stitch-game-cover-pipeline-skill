import argparse
import json
from pathlib import Path
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_cover_manifest import build_manifest
from download_stitch_exports import download_exports
from extract_stitch_html_assets import download_assets, parse_html


def write_json(target: Path, payload: dict) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target


def run_live_export_smoke(
    out_dir: Path,
    html_url: str,
    screenshot_url: str | None = None,
    project_id: str | None = None,
    screen_id: str | None = None,
    title: str | None = None,
    allow_zero_assets: bool = False,
):
    out_dir = out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    exports = download_exports(
        out_dir=out_dir,
        html_url=html_url,
        screenshot_url=screenshot_url,
        project_id=project_id,
        screen_id=screen_id,
        title=title,
    )

    html_file = Path(exports["html_file"])
    assets = parse_html(html_file)

    if assets:
        download_assets(assets, out_dir / "assets")

    assets_payload = {
        "html_file": str(html_file),
        "asset_count": len(assets),
        "assets": assets,
    }
    assets_file = write_json(out_dir / "assets.json", assets_payload)

    manifest = build_manifest(assets_payload, "stitch_html_direct")
    manifest_file = write_json(out_dir / "cover-manifest.json", manifest)

    summary = {
        "html_file": exports["html_file"],
        "screenshot_file": exports["screenshot_file"],
        "metadata_file": exports["metadata_file"],
        "assets_file": str(assets_file),
        "manifest_file": str(manifest_file),
        "asset_count": len(assets),
        "downloaded_asset_count": sum(1 for asset in assets if asset.get("downloaded_file")),
        "allow_zero_assets": allow_zero_assets,
    }
    summary_file = write_json(out_dir / "smoke-summary.json", summary)
    summary["summary_file"] = str(summary_file)

    if not allow_zero_assets and len(assets) == 0:
        raise RuntimeError(
            "Zero reusable assets were extracted from the live export. "
            "Regenerate the Stitch board or rerun with --allow-zero-assets for inspection-only validation."
        )

    return summary


def main():
    parser = argparse.ArgumentParser(
        description="Run a live Stitch export smoke check from export URLs to manifest output.",
    )
    parser.add_argument("--html-url", required=True)
    parser.add_argument("--screenshot-url")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--project-id")
    parser.add_argument("--screen-id")
    parser.add_argument("--title")
    parser.add_argument("--allow-zero-assets", action="store_true")
    args = parser.parse_args()

    summary = run_live_export_smoke(
        out_dir=Path(args.out_dir),
        html_url=args.html_url,
        screenshot_url=args.screenshot_url,
        project_id=args.project_id,
        screen_id=args.screen_id,
        title=args.title,
        allow_zero_assets=args.allow_zero_assets,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
