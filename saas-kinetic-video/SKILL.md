---
name: saas-kinetic-video
description: Author, animate, and produce high-converting SaaS product explainer videos in the modern kinetic motion style (Zelios / Supahub aesthetic). Use when the user wants to create tech promo videos, beat-synced kinetic typography, 3D vector UI showcases, or HyperFrames compositions locked to music beats.
---

# SaaS Kinetic Video Skill

A specialized production skill for crafting high-retention, rhythm-locked SaaS promotional videos and product explainers (inspired by Zelios Studio & modern tech launch videos like Supahub).

---

## 1. Aesthetic DNA & Core Architecture

1. **Tempo-Locked Cuts (105 BPM Standard Grid)**: Every visual cut, word pop, and UI docking aligns to the musical beat grid (1 beat ≈ `0.57s`, 1 bar 4/4 ≈ `2.29s`).
2. **Alternating Dark & Pastel Contrast**: Swapping between deep dark focus (`#0c0d19`) and luminous lavender-white radial gradients (`#ffffff` / `#f3e8ff`) every 5–8 seconds resets viewer attention.
3. **Kinetic Typography with Sparkle Anchor**: Chunky geometric sans-serif (Inter / Plus Jakarta Sans), neon gradient highlights, anchored by a 4-pointed star (`✦`).
4. **Abstract Vector UI (3D Isometric Tilt)**: Never use raw screen recordings. Use simplified card layouts with skeleton loaders, rounded corners (`border-radius: 20px`), and subtle 3D perspective (`rotateX(12deg) rotateY(-8deg)`).
5. **Gamification & Social Proof**: 3D animated emoji avatars reacting with smiles/thumbs-up, real integration badges (Slack, Discord, Gmail), and rapid upvote counters.
6. **3-Layer Audio Stacking**: Upbeat Funk/Indie Pop BGM + Transition Impacts (risers/drops) + Micro UI SFX (pops, clicks, dings).

---

## 2. Default Royalty-Free Audio & Beat-Grid Synchronization

The skill bundles a 100% royalty-free, commercial-safe default BGM:
- **Default Asset**: `assets/default_bgm.mp3` (WavebeatsMusic Upbeat Funk Commercial)
- **Duration**: ~59.7s (Standard 60-second shorts/reels/promo format)
- **Tempo**: **119 BPM** (1 beat = `0.5042s`, 1 bar 4/4 = `2.0168s`)
- **License**: Royalty-Free, safe for YouTube, Facebook Ads, TikTok, without Content ID claims.

### Default 119 BPM Milestone Anchors (60s Master):
* **Bar 1.1 (`0.00s`)**: Cold Hook text start ("The Problem").
* **Bar 1.3 (`1.01s`)**: Hook sub-phrase punches in.
* **Bar 2.1 (`2.02s`)**: Hook climax + Sparkle ✦ star activates.
* **Bar 3.1 (`4.03s`)**: **BEAT DROP & FLASH CUT** — Transitions to Bright Pastel, Brand Logo pops with elastic bounce.
* **Bar 4.1 (`6.05s`)**: Feature 1 Start / 3D Tag Cloud entry.
* **Bar 6.1 (`10.08s`)**: Multi-channel Orbit / Docking badges into central hub.
* **Bar 8.1 (`14.12s`)**: Interactive UI Board showcase (Dark 3D tilt).
* **Bar 11.1 (`20.17s`)**: Customization / White-label multi-theme cards.
* **Bar 15.1 (`28.24s`)**: Public Roadmap / Kanban view.
* **Bar 19.1 (`36.30s`)**: Updates & Animated Memoji reactions.
* **Bar 24.1 (`46.39s`) – Outro (`57s - 60s`)**: Final CTA lockup and URL.

*(Note: If using an alternative custom track, run `python scripts/sync_beat_grid.py --bpm <your_bpm> --duration <sec>` to recompute markers).*

---

## 3. Audio Copyright & Licensing Rules

> [!WARNING]
> **Track "Feelin' Lucky Now" by Sonny Cleveland**:
> - **Rights Holder**: Managed by **Position Music** (USA).
> - **YouTube Content ID**: Active. Unlicensed uploads will trigger automatic Content ID copyright claims, leading to ad revenue redirection or territorial muting.
> - **Commercial Rights**: Requires custom synchronization license from `contact@positionmusic.com` or `positionmusic.com/licensing`.

### Safe Royalty-Free & Commercial Alternatives:
1. **Artlist / Epidemic Sound / Envato Elements**:
   * Search keywords: `Indie Funk`, `Upbeat Brass Pop`, `Neo-Soul Groove`, `BPM: 100-110`.
   * Clear for worldwide commercial distribution.
2. **AI Music Generators (Suno / Udio)**:
   * Prompt: `Upbeat modern indie funk pop, bright brass horns, bouncy groovy bassline, energetic clapping rhythm, tempo 105 bpm, no vocals, high production value`.
3. **YouTube Audio Library**:
   * Free 100% royalty-free tracks without Content ID risk.

---

## 4. HyperFrames Authoring Rules

### HTML Contract
* The root container must declare composition ID, duration, and dimensions:
  ```html
  <div id="root" data-composition-id="main" data-start="0" data-duration="14" data-width="1920" data-height="1080">
  ```
* BGM audio must specify `data-timeline-role="music"`:
  ```html
  <audio id="bgm" data-timeline-role="music" data-start="0" data-duration="14" src="audio/bgm.mp3"></audio>
  ```

### Seek-Safe GSAP Rule
* Always use a paused timeline bound to `window.__timelines["main"]`:
  ```javascript
  const tl = gsap.timeline({ paused: true });
  window.__timelines["main"] = tl;
  // Use absolute time positions matching the beat grid
  tl.fromTo("#hook-text", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, 0.0);
  tl.seek(0);
  ```
* Avoid infinite CSS `@keyframes` loops for linear narrative events — prefer GSAP tweens with explicit time parameters.

### Dual-Theme Brand Assets (Contrast Safety)
Alternating dark-and-pastel palettes require contrast-safe logos:
* **Two Asset Variants**: Provide `logo_dark_text.png` for bright pastel scenes and `logo_light_text.png` (white typography `#ffffff`) for dark focus scenes (`#0c0d19` / `#090a16`).
* **Protective Badge Enclosure**: When only a single dark-text logo is available, enclose it within an elevated white container (`background: #ffffff; border-radius: 28px; box-shadow: 0 20px 50px rgba(0,0,0,0.15);`) to prevent black brand text from blending into dark backgrounds.

### Orbit Clearance Grid (Anti-Collision)
Multi-badge docking and orbit systems in 1920×1080 canvas must maintain spatial clearance:
* **Container Footprint**: Minimum `1100px` width × `650px` height (preferred `1200px × 720px`).
* **Radial Clearance**: Place orbiting badges at least `380px – 440px` horizontally from the central hub to eliminate badge-on-badge collision during scale and float animations.
* **Text Wrapping Bound**: Enforce `white-space: nowrap;` on all pill badges to maintain predictable horizontal bounds.

---

## 5. Production Workflow & Inspection Gate

When authoring or delegating a video build:
1. **Scaffold Project**:
   ```bash
   npx hyperframes init <project_dir>
   ```
2. **Prepare Storyboard & BGM**:
   * Save `STORYBOARD.md` and copy BPM-aligned audio into `<project_dir>/audio/bgm.mp3`.
3. **Dispatch Subagent (`invoke_subagent`)**:
   * Provide the target duration, BPM beat marks, and design theme.
   * Instruct subagent to code `index.html` with GSAP timeline adhering to contrast safety and orbit clearance.
4. **Validation Gate**:
   * Run `npx hyperframes check` (must exit with code `0`).
5. **Render Master Cut**:
   * Run `npx hyperframes render -o output/video.mp4`.
6. **Visual Frame Gate (FFmpeg Milestone Check)**:
   * Automated syntax checks do not catch visual overlap or low contrast. Extract and visually inspect milestone frames:
     ```bash
     ffmpeg -ss <beat_drop_sec> -i output/video.mp4 -frames:v 1 scratch/verify_drop.jpg -y
     ffmpeg -ss <orbit_sec> -i output/video.mp4 -frames:v 1 scratch/verify_orbit.jpg -y
     ffmpeg -ss <cta_sec> -i output/video.mp4 -frames:v 1 scratch/verify_cta.jpg -y
     ```
   * **Completion Criterion**: The video task is complete ONLY when milestone frames confirm:
     1. Zero overlapping pill badges or truncated labels.
     2. 100% brand logo and typography legibility across both dark and pastel backgrounds.
     3. Crisp contact info and CTA URLs.
