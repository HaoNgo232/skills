---
name: video-audio-sync
description: "Sound design, CC0/CC-BY SFX sourcing (Freesound), BGM selection & beat-grid sync, voiceover silence tightening, and frame-accurate audio-video timestamp alignment for motlab and Remotion video projects. Use when adding or fixing SFX, BGM, voiceover pacing, subtitle timing, or scene-cut sync."
---

# Video Audio & Timestamp Sync

Standalone audio pipeline extracted from `video-shotcraft` and adapted to work with both **motlab** (`project.json` + `mix.py`) and **Remotion** (`Sequence` + `Audio`).

## 1. Voiceover Silence Tightening & Subtitle Alignment

Never trust raw ASR/TTS timestamps blindly — always measure the actual waveform first:

1. **Detect silences:**
   ```bash
   ffmpeg -i voice_raw.mp3 -af "silencedetect=noise=-35dB:d=0.22" -f null -
   ```
2. **Tighten long gaps:** Trim dead leading silence (keep `0.15–0.20s` lead-in) and compress awkward mid-take pauses (`> 0.5s`) down to crisp `0.22–0.25s` breaths with a `15ms` edge crossfade so there are no clicks.
3. **Re-map subtitles & scene cuts:** Proportionally map each segment's word timestamps from `subtitles_word_level.json` into its true `[speechStart, speechEnd]` window in the tightened `voice.wav`. Place every scene transition midpoint (`cut_i`) **precisely in the breath midpoint** between segment `i` and segment `i+1`.

## 2. SFX Sourcing (Local Library First, Freesound Fallback)

1. **Check shared CC0 library first** (if `~/.agents/sfx-library/catalog.json` exists):
   ```bash
   python ~/.agents/skills/sfx-library/scripts/query.py --tag whoosh
   ```
2. **Search & download CC0/CC-BY sounds from Freesound** using this skill's bundled `scripts/sfx-source.py` (no API key required):
   ```bash
   python ~/.agents/skills/video-audio-sync/scripts/sfx-source.py search "soft whoosh" --license cc0 --max-duration 1.5 --limit 5
   python ~/.agents/skills/video-audio-sync/scripts/sfx-source.py get fs:71852 fs:878248 fs:824189 fs:878253 --out-dir ./audio/sfx
   ```
   - `get` automatically writes `audio-manifest.json`, `FREESOUND-CREDITS.md`, and measures `energy_peak_seconds` (10 ms RMS peak), `sample_peak_dbfs`, `rms_dbfs`, and `active_start/end`.
   - Use **concrete physical/material queries** (`short soft whoosh`, `mechanical switch click`, `dry paper slide`, `short cinematic impact`), not vague `click`.
   - Avoid duplicate sounds (check SHA-256) and avoid game-like synthetic bleeps unless the UI calls for them.

## 3. BGM Selection & Volume Discipline

- **Pick BGM matching the mood:** Search Freesound CC0 (`search "soft acoustic" --license cc0 --max-duration 120`) or use user-provided music.
- **Measure before setting volume:** Check `rms_dbfs` from `sfx-source.py analyze`. A `-12 dBFS` track at `volume: 0.25` will compete with speech; under voiceover, keep BGM gentle (`volume: 0.06–0.12`, around `-32` to `-36 dBFS`), with `1–2s` fade-in/out.
- **Beat-synced videos (no voiceover or strong-beat promo):** Read `references/beat-sync-and-offset.md` to fit the BPM grid (`librosa`), classify `kick / snare / hihat`, and place cuts on `beatT(n)` / `beatF(n)`.

## 4. Peak-Aligned SFX Placement & Mixing

Align every SFX by its **internal energy peak**, not file start:

```
cue_start = target_peak_time - asset_energy_peak_seconds - output_audio_offset
```

- **In `motlab`:**
  1. Export scene beats (`window.EVENTS`) into `audio/events.json` (in global video seconds, accounting for shader transition overlaps).
  2. Write `audio/cues.json` (`{ "event": "...", "file": "fs-71852", "role": "whoosh", "db": -13 }`).
  3. Mix with auto-ducking under speech:
     ```bash
     python ~/.agents/skills/motlab/scripts/mix.py audio/cues.json audio/sfx.wav --lib audio/sfx --events audio/events.json --voice audio/voice.wav --duck 9
     ```
  4. List `voice.wav`, `sfx.wav`, and the BGM track in `project.json`.
- **In `Remotion`:**
  - Use `sfxFrom(targetPeakF, src) = Math.max(0, Math.round(targetPeakF - PEAK_F[src] - OUTPUT_AUDIO_OFFSET_F))` in a central SFX registry `{ from, src, volume }[]`.
- **Anti-machine-gun rule:** For rapid sequences, alternate 2+ samples or vary `pitch` (`0.95 → 1.15`) and step volume down; use `riser → impact → sparkle` only for major reveals.

## 5. Verification Checklist

- [ ] No unintended dead silence `> 0.35s` at start or between voiceover segments.
- [ ] Every scene transition midpoint lands cleanly on the breath between sentences (or on `beatT(n)` for music-driven cuts).
- [ ] `mix.py` reports `0.0 ms` worst offset (or Remotion cross-correlation residual `<= 0.5f`).
- [ ] BGM & SFX never mask speech; combined mix peaks stay below `-1 dBFS`.
- [ ] `FREESOUND-CREDITS.md` and `audio-manifest.json` are kept with the project audio folder.
