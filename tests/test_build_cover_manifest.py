import unittest

from helpers import load_script_module


manifest_module = load_script_module(
    "skill/scripts/build_cover_manifest.py",
    "build_cover_manifest",
)


class BuildCoverManifestTests(unittest.TestCase):
    def test_build_manifest_creates_review_items(self):
        payload = {
            "html_file": "C:/tmp/screen.html",
            "asset_count": 2,
            "assets": [
                {
                    "index": 1,
                    "url": "https://example.com/a.png",
                    "downloaded_file": "C:/tmp/a.png",
                },
                {
                    "index": 2,
                    "url": "https://example.com/b.png",
                },
            ],
        }

        manifest = manifest_module.build_manifest(payload, "stitch_html_direct")

        self.assertEqual("C:/tmp/screen.html", manifest["html_file"])
        self.assertEqual(2, manifest["asset_count"])
        self.assertEqual(2, len(manifest["items"]))
        self.assertEqual("review", manifest["items"][0]["status"])
        self.assertEqual("", manifest["items"][0]["title"])
        self.assertEqual("", manifest["items"][0]["game_id"])
        self.assertEqual("https://example.com/a.png", manifest["items"][0]["source_url"])
        self.assertEqual("C:/tmp/a.png", manifest["items"][0]["downloaded_file"])
        self.assertIsNone(manifest["items"][1]["downloaded_file"])

    def test_build_manifest_handles_empty_assets(self):
        manifest = manifest_module.build_manifest(
            {"html_file": "C:/tmp/empty.html", "asset_count": 0, "assets": []},
            "stitch_html_direct",
        )

        self.assertEqual([], manifest["items"])
        self.assertEqual(0, manifest["asset_count"])


if __name__ == "__main__":
    unittest.main()
