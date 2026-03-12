import unittest

from helpers import load_script_module, local_temp_dir


extract_module = load_script_module(
    "skill/scripts/extract_stitch_html_assets.py",
    "extract_stitch_html_assets",
)


class ExtractStitchHtmlAssetsTests(unittest.TestCase):
    def test_parse_html_extracts_and_dedupes_assets(self):
        html = """
        <html>
          <body>
            <img src="https://example.com/a.png" alt="Alpha">
            <div style="background-image: url('https://example.com/b.png')" data-alt="Beta"></div>
            <img src="https://example.com/a.png" alt="Alpha">
          </body>
        </html>
        """
        with local_temp_dir("extract-") as tmp_dir:
            html_path = tmp_dir / "screen.html"
            html_path.write_text(html, encoding="utf-8")

            assets = extract_module.parse_html(html_path)

        self.assertEqual(2, len(assets))
        self.assertEqual("img", assets[0]["source_type"])
        self.assertEqual("https://example.com/a.png", assets[0]["url"])
        self.assertEqual("Alpha", assets[0]["alt"])
        self.assertEqual("background-image", assets[1]["source_type"])
        self.assertEqual("https://example.com/b.png", assets[1]["url"])
        self.assertEqual("Beta", assets[1]["alt"])

    def test_parse_html_ignores_non_http_urls(self):
        html = """
        <html>
          <body>
            <img src="/relative.png" alt="Relative">
            <div style="background-image: url('data:image/png;base64,abc')" data-alt="Inline"></div>
          </body>
        </html>
        """
        with local_temp_dir("extract-") as tmp_dir:
            html_path = tmp_dir / "screen.html"
            html_path.write_text(html, encoding="utf-8")

            assets = extract_module.parse_html(html_path)

        self.assertEqual([], assets)

    def test_parse_html_extracts_url_from_layered_background_image(self):
        html = """
        <html>
          <body>
            <div
              data-alt="Layered Hero"
              style="background-image: linear-gradient(rgba(255,255,255,0.8), rgba(255,255,255,0.8)), url('https://example.com/layered.png');"
            ></div>
          </body>
        </html>
        """
        with local_temp_dir("extract-") as tmp_dir:
            html_path = tmp_dir / "screen.html"
            html_path.write_text(html, encoding="utf-8")

            assets = extract_module.parse_html(html_path)

        self.assertEqual(1, len(assets))
        self.assertEqual("background-image", assets[0]["source_type"])
        self.assertEqual("https://example.com/layered.png", assets[0]["url"])
        self.assertEqual("Layered Hero", assets[0]["alt"])

    def test_parse_html_extracts_url_from_background_property(self):
        html = """
        <html>
          <body>
            <div
              data-alt="Background Shorthand"
              style="background: linear-gradient(rgba(0,0,0,0.1), rgba(0,0,0,0.1)), url('https://example.com/shorthand.png') center / cover no-repeat;"
            ></div>
          </body>
        </html>
        """
        with local_temp_dir("extract-") as tmp_dir:
            html_path = tmp_dir / "screen.html"
            html_path.write_text(html, encoding="utf-8")

            assets = extract_module.parse_html(html_path)

        self.assertEqual(1, len(assets))
        self.assertEqual("https://example.com/shorthand.png", assets[0]["url"])
        self.assertEqual("Background Shorthand", assets[0]["alt"])


if __name__ == "__main__":
    unittest.main()
