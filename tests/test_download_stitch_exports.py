import http.server
import threading
import unittest
from functools import partial
from pathlib import Path

from helpers import load_script_module, local_temp_dir


download_module = load_script_module(
    "skill/scripts/download_stitch_exports.py",
    "download_stitch_exports",
)


class DownloadStitchExportsTests(unittest.TestCase):
    def _start_server(self, directory: str):
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=directory)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        return server, thread

    def test_downloads_html_screenshot_and_metadata(self):
        with local_temp_dir("serve-") as serve_dir, local_temp_dir("out-") as out_dir:
            serve_path = serve_dir
            serve_path.joinpath("screen.html").write_text("<html><body>Hello</body></html>", encoding="utf-8")
            serve_path.joinpath("screen.png").write_bytes(b"\x89PNG\r\n\x1a\nstub")

            server, _ = self._start_server(str(serve_dir))
            try:
                base_url = f"http://127.0.0.1:{server.server_port}"
                payload = download_module.download_exports(
                    out_dir=out_dir,
                    html_url=f"{base_url}/screen.html",
                    screenshot_url=f"{base_url}/screen.png",
                    project_id="project-1",
                    screen_id="screen-12345678",
                    title="Game Cover Lab",
                )
            finally:
                server.shutdown()
                server.server_close()

            self.assertTrue(Path(payload["html_file"]).exists())
            self.assertTrue(Path(payload["screenshot_file"]).exists())
            self.assertTrue(Path(payload["metadata_file"]).exists())
            self.assertEqual("project-1", payload["project_id"])
            self.assertEqual("screen-12345678", payload["screen_id"])

    def test_downloads_html_only_when_screenshot_missing_by_choice(self):
        with local_temp_dir("serve-") as serve_dir, local_temp_dir("out-") as out_dir:
            serve_path = serve_dir
            serve_path.joinpath("screen.html").write_text("<html><body>Hello</body></html>", encoding="utf-8")

            server, _ = self._start_server(str(serve_dir))
            try:
                base_url = f"http://127.0.0.1:{server.server_port}"
                payload = download_module.download_exports(
                    out_dir=out_dir,
                    html_url=f"{base_url}/screen.html",
                    title="Only Html",
                )
            finally:
                server.shutdown()
                server.server_close()

            self.assertTrue(Path(payload["html_file"]).exists())
            self.assertIsNone(payload["screenshot_file"])

    def test_raises_when_download_fails(self):
        with local_temp_dir("serve-") as serve_dir, local_temp_dir("out-") as out_dir:
            server, _ = self._start_server(str(serve_dir))
            try:
                missing_url = f"http://127.0.0.1:{server.server_port}/missing.html"
                with self.assertRaises(Exception) as context:
                    download_module.download_exports(
                        out_dir=out_dir,
                        html_url=missing_url,
                        title="Missing Html",
                    )
                if hasattr(context.exception, "close"):
                    context.exception.close()
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
