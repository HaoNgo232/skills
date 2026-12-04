---
name: search-assets
description: Search, visually vet via preview, and download stock photos/videos (Pexels, Pixabay, Unsplash), historical/public-domain media (Wikimedia), or real-world product/news images via 9Router Web Search, with 9:16 crop and blur thumbnail preprocessing.
argument-hint: "[stock | historical | web | setup]"
license: MIT
---

# Search Assets

Multi-source media search, visual vetting, and preprocessing (photos, 1080x1920 vertical videos, `<name>_blur.jpg`) for video, Remotion, and HyperFrames pipelines.

## 1. Source Routing by Context

| Need | Subcommand / Source | Notes |
| --- | --- | --- |
| **B-roll, lifestyle, nature, vertical video** | `stock` (Pexels, Pixabay, Unsplash) | Use `--queries "primary \| alt 1 \| alt 2"` for automatic fallback queries |
| **Historical figures, events, science** | `historical` (Wikimedia Commons) | Free, no API key required |
| **Specific products, app UIs, news, local landmarks** | `web` (9Router `/v1/search` + `/v1/web/fetch`) | Use when stock and Wikimedia lack the real-world asset |

Run `node ~/.agents/skills/search-assets/scripts/setup.mjs` to check API keys (`PEXELS_API_KEY`, `PIXABAY_API_KEY`, `UNSPLASH_ACCESS_KEY`, `NINEROUTER_URL`, `NINEROUTER_KEY`) and `ffmpeg`.

## 2. Three-Step Vetting Workflow

```
[1. Search List (--queries / --search)] ──> [2. Visual Preview (--preview-dir)] ──> [3. Targeted Download]
```

### Step 1: Fetch candidates (with fallback queries)
- **Stock:** pass pipe-separated English scene queries:
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs \
    --type photo --orientation portrait --queries "farmer spraying crops | rice field agriculture | green paddy field" --limit 4
  ```
- **Historical:**
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-historical-assets.mjs --search "Albert Einstein 1921" --limit 4
  ```
- **Web (9Router):** add `--deep` to extract embedded images from top result pages when search results lack direct image URLs:
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-web-assets.mjs --search "iPhone 16 Pro official press image" --deep --limit 6
  ```

### Step 2: Visual preview inspection
Batch-download lightweight previews (`--preview-dir`) or a single thumbnail (`--preview`) to inspect candidates with Vision before downloading full assets:
```bash
node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs \
  --type photo --queries "farmer spraying crops | rice field" --preview-dir "./temp/previews" --limit 4
```
Verify three criteria: **script relevance**, **center framing** (9:16 crop will not cut off the subject), and **visual style consistency**. If none match, broaden `--queries` or switch to `web`.

### Step 3: Download & preprocess
- **Stock photo:** `--id <id> --dest "./assets/hero.jpg"` (or `--slug <slug> --name <name>` to save into `public/<slug>/` with `<name>_blur.jpg`).
- **Stock video:** `--type video --id <id> --duration 8 --dest "./assets/bg.mp4"` (trims duration, mutes audio, crops to 1080x1920).
- **Web / Historical:** `--download "<url>" --dest "./assets/item.jpg"` (or `--slug <slug> --name <name>`).

Run `node ~/.agents/skills/search-assets/scripts/search-assets.mjs --help` for the full CLI reference.

## 3. Completion Criteria
1. Command exits `0` and prints JSON with `"status": "ready"`.
2. Output file at `"path"` exists on disk and is `> 0 bytes` (plus `_blur.jpg` when using `--slug` for photos).
