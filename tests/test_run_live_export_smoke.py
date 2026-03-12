import http.server
import json
import threading
import unittest
from functools import partial
from pathlib import Path

from helpers import load_script_module, local_temp_dir


smoke_module = load_script_module(
    "skill/scripts/run_live_export_smoke.py",
    "run_live_export_smoke",
)


class RunLiveExportSmokeTests(unittest.TestCase):
    def _start_server(self, directory: str):
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=directory)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, thread

    def test_run_live_export_smoke_creates_summary_manifest_and_assets(self):
        with local_temp_dir("serve-") as serve_dir, local_temp_dir("out-") as out_dir:
            serve_dir.joinpath("asset.png").write_bytes(b"\x89PNG\r\n\x1a\nasset")
            serve_dir.joinpath("screen.html").write_text(
                """
                <html>
                  <body>
                    <div
                      data-alt="Layered Hero"
                      style="background-image: linear-gradient(rgba(255,255,255,0.8), rgba(255,255,255,0.8)), url('http://127.0.0.1:0/asset.png');"
                    ></div>
                  </body>
                </html>
                """.strip(),
                encoding="utf-8",
            )
            serve_dir.joinpath("screen.png").write_bytes(b"\x89PNG\r\n\x1a\nscreen")

            server, _ = self._start_server(str(serve_dir))
            try:
                base_url = f"http://127.0.0.1:{server.server_port}"
                html = serve_dir.joinpath("screen.html").read_text(encoding="utf-8").replace(
                    "http://127.0.0.1:0/asset.png",
                    f"{base_url}/asset.png",
                )
                serve_dir.joinpath("screen.html").write_text(html, encoding="utf-8")

                summary = smoke_module.run_live_export_smoke(
                    out_dir=out_dir,
                    html_url=f"{base_url}/screen.html",
                    screenshot_url=f"{base_url}/screen.png",
                    project_id="project-1",
                    screen_id="screen-123",
                    title="Smoke Board",
                )
            finally:
                server.shutdown()
                server.server_close()

            self.assertEqual(1, summary["asset_count"])
            self.assertEqual(1, summary["downloaded_asset_count"])
            self.assertTrue(Path(summary["summary_file"]).exists())
            self.assertTrue(Path(summary["manifest_file"]).exists())
            self.assertTrue(Path(summary["assets_file"]).exists())

            manifest = json.loads(Path(summary["manifest_file"]).read_text(encoding="utf-8"))
            self.assertEqual(1, manifest["asset_count"])
            self.assertEqual("review", manifest["items"][0]["status"])

    def test_run_live_export_smoke_raises_on_zero_assets_by_default(self):
        with local_temp_dir("serve-") as serve_dir, local_temp_dir("out-") as out_dir:
            serve_dir.joinpath("screen.html").write_text("<html><body>No assets</body></html>", encoding="utf-8")

            server, _ = self._start_server(str(serve_dir))
            try:
                base_url = f"http://127.0.0.1:{server.server_port}"
                with self.assertRaises(RuntimeError):
                    smoke_module.run_live_export_smoke(
                        out_dir=out_dir,
                        html_url=f"{base_url}/screen.html",
                    )
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
