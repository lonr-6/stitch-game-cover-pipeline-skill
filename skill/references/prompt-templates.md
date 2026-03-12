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
