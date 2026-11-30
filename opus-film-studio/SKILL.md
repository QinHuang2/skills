---
name: opus-film-studio
description: >-
  Direct, score, narrate, and render stylized narrative short films (20-90s)
  entirely through deterministic code (HTML5 Canvas/WebGL2, procedural painting
  and documentary visual styles, per-line TTS narration, Karplus-Strong musical
  scores, and FFmpeg -14 LUFS broadcast mastering). Use when the user asks to
  create a stylized short film, artistic explainer, documentary vignette,
  watercolor/ink/retro-CRT/LiDAR/anime animation, or multi-scene narrated video
  from a story brief without relying on cloud text-to-video models.
---

# Opus Film Studio

## Overview

Operate as a self-contained **code-driven mini-film studio**. Instead of delegating to unpredictable cloud diffusion video APIs, direct and produce complete stylized short films (`20s–90s`) through code:

1. **Directing (`references/director-guide.md`)**: Narrative treatment, shot-scale alternation, J-cut/L-cut transitions, and emotional pacing.
2. **Visual Style Bibles (`references/style-encyclopedia.md`)**: 15 procedural film categories (Watercolor Brush, Impasto Oil, Ukiyo-e Woodblock, Archival Documentary, LiDAR Survey, Satellite Briefing, Retro CRT, Cut-Paper Stop-Motion, Cel Anime, Noir Ink, Data Cartography, etc.) plus custom styles in `~/my-film-styles/`.
3. **Engineering Pipeline (`references/technique-pipeline.md`)**: Voice-first timeline locking, single-clock Canvas/WebGL2 rendering, Karplus-Strong physical-modeling music synthesis, sidechain ducking, and EBU R128 `-14 LUFS` loudness mastering.

## Upfront Interactive Workflow

1. **Gather Directing Brief**: Unless the user already specified everything, confirm:
   - **Topic & Core Emotion** (what story we are telling and how it should feel)
   - **Visual Style** (pick from `scripts/opus_studio.py styles` or `references/style-encyclopedia.md`, or offer 3 fitting style options)
   - **Language, Voice & Duration** (e.g., Chinese/English narration, instrumental-only vs narrated, target `30s–60s`)
   - **Storyboard Gate**: Ask whether they want to review the text treatment & shot-by-shot storyboard before full rendering (recommended).
2. **Initialize Film Project & Storyboard**: Read `references/director-guide.md` and `references/style-encyclopedia.md`. Run `scripts/opus_studio.py init` to scaffold `film.json` and `stage.html`, then customize the scenes, narration lines, and Canvas/WebGL2 drawing logic in `stage.html`.
3. **Lock Voiceover Timeline First (`Voice -> Timeline`)**: Run `scripts/opus_studio.py voice` to synthesize each narration line individually, measure exact spoken durations, apply J-cut/L-cut breath padding, update `film.json` scene timestamps, and emit `voice_stem.wav` + `subtitles.srt`.
4. **Compose Original Musical Score**: Run `scripts/opus_studio.py score` to synthesize a timeline-matched stereo `score_stem.wav` (Karplus-Strong plucked acoustic strings + warm harmonic pad + transition foley tuned to the style's musical scale).
5. **Render Procedural Frames**: Customize the procedural art inside `stage.html` (`window.__renderFrame(t)`), then capture deterministic PNG frames via headless Chromium/Playwright or run `scripts/opus_studio.py render-frames` for native CoreGraphics stylized frame rendering.
6. **Master & Verify Final Film (`-14 LUFS`)**: Run `scripts/opus_studio.py master` to sidechain-duck music under narration, normalize integrated loudness to `-14 LUFS` (`-1.6 dBFS` true-peak ceiling), mux H.264 `yuv420p` `.mp4` + `.srt`, and verify stream sync.

## Hard Filmmaking Rules

- **Voice Drives Picture Duration**: Never guess how long a spoken sentence takes. Always synthesize voice lines first, measure actual audio duration, and lock scene lengths to real speech + `0.35s–0.60s` breathing room.
- **Enforce Shot-Scale Contrast**: Never chain three medium shots at identical scale. Alternate **Wide Establishing (`WS`) -> Medium Subject (`MS`) -> Extreme Detail Close-Up (`ECU`)**.
- **Use J-Cuts & L-Cuts**: Let incoming narration or ambient foley lead visual cuts by `0.20s–0.40s` where appropriate so scene transitions feel cinematic rather than slideshow-stiff.
- **Procedural Materiality**: Every frame must exhibit living texture (paper grain, wet pigment bleed, phosphor scanlines, film halation, or point-cloud parallax)—never flat untextured `fillRect` boxes.
- **Broadcast Audio Mastering**: Always duck background score by `6–9 dB` under voiceover and master final output with FFmpeg `loudnorm=I=-14:TP=-1.6:LRA=11`.

## CLI Commands

```bash
# 1. Browse built-in 15-category style presets (+ ~/my-film-styles)
python3 opus-film-studio/scripts/opus_studio.py styles

# 2. Scaffold a new film workspace (film.json + procedural Canvas stage.html)
python3 opus-film-studio/scripts/opus_studio.py init \
  --dir ./coffee-film \
  --title "The Mountain Roast" \
  --style watercolor-brush \
  --lang zh

# 3. Synthesize per-line TTS voiceover, update scene timings, and emit subtitles.srt
python3 opus-film-studio/scripts/opus_studio.py voice \
  --project ./coffee-film

# 4. Synthesize Karplus-Strong plucked string + harmonic score matched to timeline
python3 opus-film-studio/scripts/opus_studio.py score \
  --project ./coffee-film

# 5. Render deterministic PNG frame sequence from film.json / procedural engine
python3 opus-film-studio/scripts/opus_studio.py render-frames \
  --project ./coffee-film

# 6. Duck music under voice, master to -14 LUFS, and mux final H.264 MP4
python3 opus-film-studio/scripts/opus_studio.py master \
  --project ./coffee-film \
  --output ./coffee-film/out/final_film.mp4
```

## Final QA

Accept the finished short film only when:

- Every narration line finishes cleanly without mid-syllable truncation or > 1.5s awkward dead silence.
- Visual style strictly honors the chosen `STYLE.md` palette, surface grain, typography, and motion tempo.
- `subtitles.srt` timestamps match `voice_stem.wav` within `<= 80ms`.
- Mastered `.mp4` plays universally (`H.264 yuv420p` + `AAC`) with clear voice intelligibility over ducked musical score.
