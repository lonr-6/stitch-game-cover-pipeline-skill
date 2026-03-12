---
name: "stitch-game-cover-pipeline"
description: "Extract reusable game cover images from Stitch-generated HTML exports and turn them into production-ready cover assets. Use when Codex needs to: (1) generate a Stitch cover experiment board, (2) inspect Stitch HTML for direct image URLs, (3) prefer direct asset download over manual cropping, (4) determine how many game cards fit in one Stitch image before quality collapses, or (5) prepare and apply cover_image batches for app content catalogs."
---

# Stitch Game Cover Pipeline

## Overview

Use this skill when the goal is not just to make a pretty Stitch screen, but to harvest reusable game thumbnail artwork from Stitch output.

Default rule:

1. Prefer direct image extraction from Stitch HTML.
2. Use manual cropping only as a fallback.
3. Keep one Stitch experiment board to `6-8` games when the board is meant to produce reusable cover art.

## Workflow

### 1. Generate a Stitch experiment board

Do not start from a full business screen unless the user explicitly wants that.

For cover harvesting, ask Stitch for:

- a light mobile board
- a two-column grid
- `6-8` game cards
- one Chinese game name per card
- one standalone illustration per card
- one very short subtitle per card
- no continuous shared background
- no dark mode
- no heavy UI chrome

If you need prompt wording, read:

- `references/prompt-templates.md`

### 2. Save both HTML and screenshot

Always keep:

- the Stitch HTML export
- the screen screenshot

The screenshot is for visual review.
The HTML is for actual asset extraction.

### 3. Inspect the HTML before cropping anything

First check whether the HTML already contains reusable images.

Look for:

- `<img src="https://...">`
- `background-image: url("https://...")`

If direct image URLs exist, download them first.
Do not crop a large screenshot if the HTML already exposes the images.

Use the bundled helper:

- `scripts/extract_stitch_html_assets.py`

### 4. Judge whether the experiment density is acceptable

Use this quick rule:

- `6` games: ideal
- `8` games: usually still safe
- `10+` games: high risk

Common failure mode when density is too high:

- illustrations collapse into icons
- cards keep text but lose unique artwork
- gradients replace real scene images

If the HTML contains `0` reusable images, assume the density or prompt is wrong and regenerate before doing manual cleanup.

### 5. Download and normalize the usable assets

After extraction:

1. download the assets
2. review each image against the card title
3. remove weak matches
4. convert them into square derivatives for app use

Recommended delivery target:

- `320x320`
- `webp` for app delivery
- `png` optional as backup/export format

### 6. Map images to real game IDs carefully

Use three mapping levels:

- `Exact match`: title and image clearly match the official game
- `Weak semantic match`: image props match the official game closely enough
- `No confident match`: keep the asset unused and wait for a later batch

Never force a wrong match just to use every generated asset.

### 7. Apply the cover batch

If the current project already has a batch apply script, use it.

Expected manifest fields usually include:

- `game_id`
- `title`
- `source_mode`
- `source_url`
- `downloaded_file`
- `output_file`
- `cover_image`
- `status`
- `notes`

## Decision Rules

### Use direct download when

- Stitch HTML exposes direct image URLs
- each card has an independent illustration
- the image composition already works as a card thumbnail

### Use manual crop when

- HTML exposes no reusable images
- one large scene contains multiple games
- direct images are too small or compositionally bad
- Stitch has fallen back to icon-only cards

## Output Checklist

Before declaring the batch usable, verify:

1. extracted image count is non-zero
2. each used asset has a clear mapping rationale
3. delivery files are small enough for the app package or remote hosting plan
4. unused assets are explicitly marked instead of silently discarded
5. the final `cover_image` paths match the target app runtime format

## Resources

### scripts/

- `scripts/extract_stitch_html_assets.py`
  - Extracts direct image URLs from Stitch HTML exports
  - Optionally downloads them locally

### references/

- `references/prompt-templates.md`
  - Ready-to-reuse prompt templates
  - Includes recommended density limits and wording
