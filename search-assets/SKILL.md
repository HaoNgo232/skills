---
name: search-assets
description: Search, visually vet via preview, and download stock photos/videos (Pexels, Pixabay, Unsplash), biological field specimens (iNaturalist, GBIF), historical media (Wikimedia), or web images via 9Router, supporting both 16:9 landscape and 9:16 portrait video pipelines.
argument-hint: "[stock | bio | historical | web | setup]"
license: MIT
---

# Search Assets

Multi-source media search, contextual vetting, and preprocessing for Remotion, HyperFrames, and programmatic video pipelines (both `16:9` landscape and `9:16` portrait).

## 1. Source Routing by Context

| Need | Subcommand / Source | Notes |
| --- | --- | --- |
| **B-roll, lifestyle, general nature, video** | `stock` (Pexels, Pixabay, Unsplash) | Pass `--orientation landscape` (16:9) or `portrait` (9:16), `--queries "q1 \| q2"` |
| **Plants, weeds, crops, insects, pests** | `bio` (iNaturalist, GBIF) | Free, no API key; read [`references/agriculture-bio.md`](references/agriculture-bio.md) |
| **Historical figures, events, science** | `historical` (Wikimedia Commons) | Free, no API key required |
| **Specific products, UIs, local scenes** | `web` (9Router `/v1/search` + `/v1/web/fetch`) | Auto-filters icons/thumbnails `< 800px` (`--min-width`) |

Run `node ~/.agents/skills/search-assets/scripts/setup.mjs` to verify API keys and `ffmpeg`.

## 2. Contextual Sourcing & Verification Loop

```
[1. Entity + Context Expansion] ──> [2. Preview Batch + Tech Gate] ──> [3. Visual Rubric (>=8/10)]
         ▲                                                                         │
         └────────────────── Refine queries / switch source (max 2 loops) ─────────┘
```

### Step 1: Decompose Entity, Context & Source Language
Before calling any tool, break the brief into three parts:
1. **Subject:** exact object, species, or product.
2. **Environment / Context:** where the subject must appear (e.g., growing *among* rice plants, not isolated on concrete).
3. **Database Language:** translate into the native language of the target source (English for `stock`, Latin binomial + habitat for `bio`, local/English keywords for `web`). Formulate 2–3 distinct queries.

### Step 2: Candidate Retrieval (`--preview-dir`)
Download lightweight previews into a temporary folder before committing to final assets:
- **Stock:**
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-stock-assets.mjs \
    --type photo --orientation landscape --queries "rice paddy field | farmer rice" --preview-dir "./temp/previews" --limit 4
  ```
- **Bio (real field specimens):**
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-bio-assets.mjs \
    --taxon "Leptochloa chinensis" --context "rice" --preview-dir "./temp/previews" --limit 6
  ```
- **Web (9Router):**
  ```bash
  node ~/.agents/skills/search-assets/scripts/search-web-assets.mjs \
    --search '"Leptochloa chinensis" "paddy field"' --deep --preview-dir "./temp/previews" --limit 6
  ```

### Step 3: 3-Criteria Visual Verification Gate
Inspect every downloaded preview directly with Vision (`read_file`) and score 0–10 on three criteria:
1. **Subject Accuracy:** Does the morphology, product, or identity match reality?
2. **Context Fit:** Is the subject inside the required environment/interaction?
3. **Video Usability:** Sharp focus, clean framing for target ratio (`16:9` vs `9:16`), free of watermarks or ad overlays.

- **Accept** only when all three criteria score **>= 8/10**.
- **Retry (max 2 loops):** If candidates fail, refine context keywords or switch source (`stock` -> `bio` / `web`).
- **Fallback:** If no real photo passes after 2 loops, stop, report the exact gap, and provide ready-to-search keywords (local + English/scientific) so the user can supply an authentic photo. Only generate an image-to-image reference composite via `generate-media` if the user explicitly requests it.

### Step 4: Targeted Download
- **Stock photo:** `--id <id> --dest "./assets/hero.jpg"` (add `--no-blur` when blur thumbnail is not needed).
- **Stock video:** `--type video --id <id> --duration 8 --dest "./assets/bg.mp4"`.
- **Bio / Web / Historical:** `--download "<url>" --dest "./assets/item.jpg"`.

Run `node ~/.agents/skills/search-assets/scripts/search-assets.mjs --help` for the full CLI reference.

## 3. Completion Criteria
1. Command exits `0` and prints JSON with `"status": "ready"`.
2. Output file at `"path"` exists on disk, is `> 0 bytes`, and passed the visual verification gate.
