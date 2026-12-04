# Beat-Grid Sync & Output Audio Offset Calibration

## 1. BPM & Beat-Grid Fitting (`librosa` + `scipy`)

Never trust `librosa.beat.beat_track`'s scalar `tempo` alone. Fit a least-squares linear grid `t_i = t0 + i * T` to the detected beat sequence:

```python
import numpy as np, librosa

y, sr = librosa.load("bgm.mp3", sr=None, mono=True)
_, beats = librosa.beat.beat_track(y=y, sr=sr, tightness=400, units="time")
i = np.arange(len(beats))
A = np.vstack([i, np.ones_like(i)]).T
(T, t0), *_ = np.linalg.lstsq(A, beats, rcond=None)
bpm = 60.0 / T
residual = beats - (t0 + i * T)
print(f"BPM={bpm:.2f}  t0={t0:.4f}s  T={T:.5f}s  max_err={np.abs(residual).max()*1000:.1f}ms")
```

- **Verify 0.5x / 1x / 2x ambiguity** against kick transients (`40–160 Hz`): on the true grid, kicks land on integer beats, not half-beats.
- **Band classification:**
  - `kick` (`40–160 Hz`): major slams / camera hits (limit full-screen hits to <= 3 per video).
  - `snare` (`150–500 Hz` + `1–3 kHz`): scene cuts / layout swaps.
  - `hihat` (`6–14 kHz`): micro-motion density.
- **Timeline math:** Keep all times in floating-point seconds (`beatT(n) = t0 + offset + n * T`), rounding to frames `beatF(n) = Math.round(beatT(n) * fps)` only at the final render step.

## 2. Measuring Encoder Output Audio Offset

AAC encoders add priming samples (typically 1024–2112 samples at 48 kHz, ~1–1.3 frames at 30 fps) that shift the rendered audio track later than the video frames. Measure once per render pipeline:

```bash
ffmpeg -i out/render.mp4 -vn -acodec pcm_s16le /tmp/render-audio.wav
```

Cross-correlate 2–3 sharp SFX source files against `/tmp/render-audio.wav` with `numpy.correlate` to find the exact frame offset (`OUTPUT_AUDIO_OFFSET_F`), then subtract it in `sfxFrom(...)`. Re-verify after rendering until residual error is `<= 0.5` frames.
