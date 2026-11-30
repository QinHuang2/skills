# Technical Production Pipeline (`TECHNIQUE.md`)

Read this specification to orchestrate picture rendering, TTS voice alignment, physical-modeling score synthesis, and EBU R128 `-14 LUFS` FFmpeg mastering cleanly and deterministically.

---

## 1. `film.json` Master Production Manifest

Every project initialized by `scripts/opus_studio.py init` centers on `film.json`:

```json
{
  "title": "The Mountain Roast",
  "style": "watercolor-brush",
  "language": "zh",
  "voice": "Tingting",
  "canvas": { "width": 1920, "height": 1080, "fps": 30 },
  "music": {
    "scale": "pentatonic",
    "root_hz": 220.0,
    "bpm": 76,
    "pad_gain": 0.16,
    "pluck_gain": 0.34
  },
  "palette": {
    "paper": "#F6EFE2",
    "ink": "#2B2623",
    "primary": "#8C4A27",
    "secondary": "#4A6B53",
    "accent": "#D97736"
  },
  "scenes": [
    {
      "id": "sc01_dawn",
      "shotScale": "WS",
      "chapter": "I. ALTITUDE 1,800M",
      "visualMotif": "mist-mountains",
      "narration": "清晨六点，云南高黎贡山的云雾还没有散去。",
      "leadInSec": 0.45,
      "tailSec": 0.55,
      "startSec": 0.0,
      "durationSec": 4.5
    }
  ]
}
```

---

## 2. Four-Stage Deterministic Pipeline

### Stage A: Voice-First Timeline Locking (`opus_studio.py voice`)
1. Synthesizes each scene's `narration` into `audio/lines/scXX.wav` (`44.1kHz`, `16-bit` mono/stereo PCM) using:
   - `edge-tts` (if installed and online), or
   - macOS native `/usr/bin/say` + `/usr/bin/afconvert` (`Tingting` for `zh`, `Samantha` for `en`), or
   - Deterministic syllable-timed PCM silence stem if running inside a restricted headless sandbox without speech IPC.
2. Measures exact spoken duration (`spokenSec`) of each WAV file.
3. Computes exact `scene.durationSec = leadInSec + spokenSec + tailSec`, updates `scene.startSec` cumulatively across `film.json`, concatenates the full `audio/voice_stem.wav`, and writes frame-accurate `out/subtitles.srt`.

### Stage B: Single-Clock Visual Rendering (`stage.html` / `render-frames`)
- **Browser / Headless Chrome Path**: `stage.html` reads `film.json` and exposes `window.__renderFrame(tSec)` on an HTML5 `<canvas>` (or WebGL2 context). Every brush stroke, particle, scanline, terrain contour, and camera pan uses a seeded PRNG (`mulberry32(seed)`) + `tSec`, never `Math.random()`.
- **Native Zero-Node Path (`opus_studio.py render-frames`)**: Uses macOS native `CoreGraphics` / `AppKit` via `/usr/bin/swift` (or pure-Python fallback) to draw procedural layered textures, atmospheric gradients, geometric motifs, grain, vignette, chapter typography, and animated progress directly to `frames/frame_%05d.png`.

### Stage C: Karplus-Strong Physical-Modeling Score (`opus_studio.py score`)
- Synthesizes `audio/score_stem.wav` matching exact total film duration:
  - **Plucked Strings (`Karplus-Strong` waveguide delay-line algorithm)**: Excites a short filtered noise burst of length `N = round(sampleRate / freq)` and feeds it through a two-point averaging low-pass feedback loop (`y[n] = decay * 0.5 * (y[n-N] + y[n-N-1])`), producing warm, realistic acoustic guitar/harp/guzheng plucks arpeggiated in the style's scale!
  - **Warm Harmonic Pad**: Slow-breathing detuned sine/triangle fifths swelling gently at scene transitions.
  - **Subtle Transition Foley**: Soft air/brush swells aligned to `scene.startSec`.

### Stage D: Ducking & Broadcast Mastering (`opus_studio.py master`)
1. **Sidechain Music Ducking**: Compresses `score_stem.wav` using `voice_stem.wav` as sidechain key (`sidechaincompress=threshold=0.03:ratio=6:attack=25:release=380`) so narration cuts through effortlessly while music blooms in pauses.
2. **EBU R128 Loudness Normalization**: Applies FFmpeg `loudnorm=I=-14:TP=-1.6:LRA=11` for streaming-platform standard loudness (`-14 LUFS`, `-1.6 dBFS` true peak).
3. **Final Muxing**: Encodes PNG frames (`-framerate fps`) + mastered stereo audio into `H.264` (`-pix_fmt yuv420p -crf 18`) `.mp4` alongside `.srt` subtitles.
