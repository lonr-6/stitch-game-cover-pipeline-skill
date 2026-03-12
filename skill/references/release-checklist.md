# Release Checklist

Use this checklist before publishing changes to the repository.

## Automated Checks

1. Run local unit tests:
   - `python -m unittest discover -s tests -p "test_*.py"`
2. Confirm the GitHub Actions `ci` workflow passes on the target commit.

## Live Export Smoke Validation

Use the GitHub Actions `live-export-smoke` workflow when you have a real Stitch export available.

Required input:

- `html_url`

Optional inputs:

- `screenshot_url`
- `project_id`
- `screen_id`
- `title`

Expected outputs:

- downloaded HTML export
- downloaded screenshot export when provided
- extracted `assets.json`
- downloaded asset files when extraction succeeds
- generated `cover-manifest.json`
- generated `smoke-summary.json`

If the smoke workflow returns zero assets:

- first treat it as a board-quality or prompt issue
- regenerate the Stitch board with lower density
- only allow zero assets when you explicitly want to inspect the export without enforcing success

## True MCP Boundary

This repository can validate the export-processing half automatically.

It cannot fully automate Codex or Claude MCP tool invocation inside GitHub Actions, because the live agent runtime and MCP transport are outside the repository.

Before a release that changes the documented full pipeline, do one manual verification in a real agent runtime:

1. trigger the skill from the agent
2. generate a Stitch board
3. call `get_screen`
4. download the export URLs
5. run the extraction flow
6. confirm the resulting manifest matches the exported assets

## Release Decision

Only publish when:

- unit tests pass
- the smoke workflow passes or has a documented reason for `allow_zero_assets`
- the manual MCP verification still matches the documented workflow
