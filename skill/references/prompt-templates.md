# Prompt Templates

## Default Cover Experiment Prompt

Use this when the goal is to harvest reusable cover art instead of designing a full product page.

```text
Create a mobile screen called Game Cover Lab.
Use a light Mint Workshop style.
Show 8 game cards in a two-column grid.
Each card must include:
1. a Chinese game title
2. one small standalone illustration
3. one very short subtitle

The illustrations must be visually independent.
Do not merge multiple games into one continuous scene.
Do not use dark mode.
Do not add complex filters, long descriptions, or heavy business UI.
This screen is for extracting reusable game cover images later.
```

## Full Pipeline Prompt

Use this when Stitch MCP is available and you want the agent to run the complete flow.

```text
Use $stitch-game-cover-pipeline to create a Stitch cover experiment board, read the generated screen exports, download the HTML and screenshot locally, extract reusable image assets from the HTML, and prepare a reviewable cover manifest.
```

## Regeneration Prompt

Use this when the first board produces `0` extractable assets or has collapsed into icons.

```text
Regenerate the cover experiment board with lower density and more independent illustrations.
Use 6 cards instead of 8.
Keep the two-column grid.
Each card must still include one Chinese title, one standalone illustration, and one very short subtitle.
Do not use continuous scene art, icon-only cards, gradients in place of scenes, dark mode, or heavy business UI.
This board must be suitable for later HTML asset extraction.
```

## Recommended Density Rules

- Best quality: `6` games
- Safe upper bound: `8` games
- High risk: `10+` games

## Add Titles Explicitly

Always write the exact Chinese game titles in the prompt.

Good:

```text
Titles:
夹纸牌
找东西
你画我猜
扔水瓶
彩虹糖大作战
乒乓球拍立纸杯
```

Bad:

```text
Show several party games with playful illustrations.
```

The vague version often produces decorative filler instead of reusable card art.

## Tool Call Checklist

When running the full pipeline with Stitch MCP, always do all of the following:

1. Create or choose a Stitch project
2. Generate the cover experiment board
3. Call `get_screen`
4. Read `htmlCode.downloadUrl`
5. Read `screenshot.downloadUrl`
6. Download both locally before running extraction
7. Run `extract_stitch_html_assets.py`
8. If extracted asset count is `0`, regenerate before attempting screenshot cropping
