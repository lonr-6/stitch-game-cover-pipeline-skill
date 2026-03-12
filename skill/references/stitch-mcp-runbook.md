# Stitch MCP Runbook

Use this runbook when Stitch MCP is available and the user wants the full pipeline instead of HTML-only fallback.

## Execution Order

1. Create or choose a Stitch project for the current batch.
2. Generate one light mobile cover experiment board.
3. Keep the board at `6-8` cards.
4. Call `get_screen` on the generated screen.
5. Read:
   - `htmlCode.downloadUrl`
   - `screenshot.downloadUrl`
   - screen title
   - `project_id`
   - `screen_id`
6. Run `scripts/download_stitch_exports.py` with those URLs.
7. Run `scripts/extract_stitch_html_assets.py` on the downloaded HTML.
8. If extracted asset count is `0`, regenerate a lower-density board.
9. If extracted asset count is non-zero, download the assets locally.
10. Run `scripts/build_cover_manifest.py` to create a reviewable manifest.
11. Summarize the batch with:
    - project id
    - screen id
    - local HTML path
    - local screenshot path
    - extracted asset count
    - manifest path

## Failure Handling

### If `htmlCode.downloadUrl` is missing

- Stop the full pipeline.
- Regenerate the board.
- Do not silently switch to screenshot cropping.

### If the HTML contains `0` reusable assets

- Treat it as a board-quality failure first.
- Reduce density or tighten the prompt.
- Regenerate before doing manual cleanup.

### If the screenshot URL is missing but HTML exists

- Continue with HTML extraction.
- Report that visual review is unavailable for this batch.

### If Stitch MCP is unavailable

- Tell the user full pipeline mode is unavailable.
- Continue only if the user already has a Stitch HTML export.

## Expected Local Outputs

The full pipeline should leave behind:

- one local HTML export
- one local screenshot export when available
- one screen metadata JSON
- one extracted asset JSON
- one downloaded asset directory when assets exist
- one reviewable manifest skeleton
