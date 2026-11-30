#!/usr/bin/env python3
"""Opus Film Studio CLI: style catalog, project initializer, per-line TTS & SRT timer, Karplus-Strong score synthesizer, native frame renderer, and -14 LUFS FFmpeg mastering."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

BUILT_IN_STYLES: dict[str, dict] = {
    "watercolor-brush": {
        "category": "Painting & Illustration",
        "paper": "#F6EFE2",
        "ink": "#2B2623",
        "primary": "#8C4A27",
        "secondary": "#4A6B53",
        "accent": "#D97736",
        "scale": "pentatonic",
        "root_hz": 220.0,
        "bpm": 74,
    },
    "impasto-oil": {
        "category": "Painting & Illustration",
        "paper": "#1F1B18",
        "ink": "#F5F0E6",
        "primary": "#EAB308",
        "secondary": "#1E3A8A",
        "accent": "#DC2626",
        "scale": "lydian",
        "root_hz": 196.0,
        "bpm": 68,
    },
    "ukiyo-woodblock": {
        "category": "Print & Printmaking",
        "paper": "#F3E8D2",
        "ink": "#1A1918",
        "primary": "#1B4965",
        "secondary": "#3D5A45",
        "accent": "#C84B31",
        "scale": "hirajoshi",
        "root_hz": 246.94,
        "bpm": 72,
    },
    "archival-documentary": {
        "category": "Edit & Documentary",
        "paper": "#161412",
        "ink": "#E7E2D8",
        "primary": "#D97706",
        "secondary": "#78716C",
        "accent": "#B91C1C",
        "scale": "dorian",
        "root_hz": 164.81,
        "bpm": 78,
    },
    "chalk-blackboard": {
        "category": "Sketch & Board",
        "paper": "#1B2421",
        "ink": "#F4F4F0",
        "primary": "#FDE047",
        "secondary": "#7DD3FC",
        "accent": "#FDA4AF",
        "scale": "major",
        "root_hz": 261.63,
        "bpm": 84,
    },
    "cut-paper-collage": {
        "category": "Traditional Crafts",
        "paper": "#EFE5D5",
        "ink": "#1F2937",
        "primary": "#2563EB",
        "secondary": "#15803D",
        "accent": "#F43F5E",
        "scale": "pentatonic",
        "root_hz": 293.66,
        "bpm": 88,
    },
    "swiss-kinetic-type": {
        "category": "Graphic & Type",
        "paper": "#F5F5F0",
        "ink": "#111111",
        "primary": "#FF3B1D",
        "secondary": "#52525B",
        "accent": "#FF3B1D",
        "scale": "dorian",
        "root_hz": 110.0,
        "bpm": 96,
    },
    "blueprint-patent": {
        "category": "Line Diagrams",
        "paper": "#0C2340",
        "ink": "#F8FAFC",
        "primary": "#38BDF8",
        "secondary": "#1E40AF",
        "accent": "#FBBF24",
        "scale": "lydian",
        "root_hz": 220.0,
        "bpm": 80,
    },
    "cel-anime-scenic": {
        "category": "Cartoons & Cel",
        "paper": "#1E1B4B",
        "ink": "#FEF3C7",
        "primary": "#3B82F6",
        "secondary": "#818CF8",
        "accent": "#F472B6",
        "scale": "lydian",
        "root_hz": 261.63,
        "bpm": 82,
    },
    "pixel-diorama": {
        "category": "Games & Pixel",
        "paper": "#1A1C2C",
        "ink": "#F4F4F4",
        "primary": "#38B764",
        "secondary": "#566C86",
        "accent": "#FFCD75",
        "scale": "pentatonic",
        "root_hz": 261.63,
        "bpm": 92,
    },
    "noir-ink-cinema": {
        "category": "Film & Tape",
        "paper": "#09090B",
        "ink": "#F4F4F5",
        "primary": "#52525B",
        "secondary": "#27272A",
        "accent": "#DC2626",
        "scale": "minor",
        "root_hz": 146.83,
        "bpm": 64,
    },
    "retro-crt-terminal": {
        "category": "Screens & Interfaces",
        "paper": "#070B08",
        "ink": "#33FF66",
        "primary": "#33FF66",
        "secondary": "#14532D",
        "accent": "#FFB000",
        "scale": "dorian",
        "root_hz": 130.81,
        "bpm": 86,
    },
    "lidar-point-cloud": {
        "category": "Light & Lines",
        "paper": "#05080F",
        "ink": "#F8FAFC",
        "primary": "#06B6D4",
        "secondary": "#10B981",
        "accent": "#F59E0B",
        "scale": "ambient",
        "root_hz": 110.0,
        "bpm": 70,
    },
    "forensic-evidence-board": {
        "category": "Instruments & Evidence",
        "paper": "#1C1917",
        "ink": "#FAF8F5",
        "primary": "#EF4444",
        "secondary": "#E7CBA9",
        "accent": "#F59E0B",
        "scale": "minor",
        "root_hz": 164.81,
        "bpm": 76,
    },
    "satellite-cartography": {
        "category": "Data & Maps",
        "paper": "#0B192C",
        "ink": "#F8FAFC",
        "primary": "#38BDF8",
        "secondary": "#334155",
        "accent": "#F59E0B",
        "scale": "dorian",
        "root_hz": 196.0,
        "bpm": 80,
    },
}

SCALES_SEMITONES: dict[str, list[int]] = {
    "pentatonic": [0, 2, 4, 7, 9, 12, 14, 16],
    "hirajoshi": [0, 2, 3, 7, 8, 12, 14, 15],
    "dorian": [0, 2, 3, 5, 7, 9, 10, 12],
    "lydian": [0, 2, 4, 6, 7, 9, 11, 12],
    "minor": [0, 2, 3, 5, 7, 8, 10, 12],
    "major": [0, 2, 4, 5, 7, 9, 11, 12],
    "ambient": [0, 7, 12, 14, 19, 24],
}


def find_bin(name: str) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    for prefix in ("/opt/homebrew/bin", "/usr/local/bin"):
        candidate = Path(prefix) / name
        if candidate.exists():
            return str(candidate)
    return None


def load_custom_styles() -> dict[str, dict]:
    custom: dict[str, dict] = {}
    root = Path.home() / "my-film-styles"
    if not root.exists():
        return custom
    for style_md in root.glob("*/STYLE.md"):
        slug = style_md.parent.name
        txt = style_md.read_text(encoding="utf-8")
        meta: dict[str, str] = {}
        m = re.match(r"^---\n(.*?)\n---", txt, re.DOTALL)
        if m:
            for ln in m.group(1).splitlines():
                if ":" in ln:
                    k, v = ln.split(":", 1)
                    meta[k.strip()] = v.strip().strip("\"'")
        custom[slug] = {
            "category": meta.get("category", "Custom"),
            "paper": meta.get("paper", "#F5F1E8"),
            "ink": meta.get("ink", "#1C1917"),
            "primary": meta.get("primary", "#C2410C"),
            "secondary": meta.get("secondary", "#475569"),
            "accent": meta.get("accent", "#F59E0B"),
            "scale": meta.get("scale", "pentatonic"),
            "root_hz": float(meta.get("root_hz", 220.0)),
            "bpm": int(meta.get("bpm", 76)),
            "custom_path": str(style_md),
        }
    return custom


def all_styles() -> dict[str, dict]:
    merged = dict(BUILT_IN_STYLES)
    merged.update(load_custom_styles())
    return merged


def cmd_styles(_args: argparse.Namespace) -> None:
    catalog = all_styles()
    out = [{"slug": k, **v} for k, v in catalog.items()]
    print(json.dumps({"count": len(out), "styles": out}, indent=2, ensure_ascii=False))


STAGE_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>__TITLE__ — Opus Film Stage</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 1920px; height: 1080px; overflow: hidden; background: #000; }
    canvas { width: 1920px; height: 1080px; display: block; }
  </style>
</head>
<body>
  <canvas id="film-canvas" width="1920" height="1080"></canvas>
  <script>
    window.FILM_MANIFEST = __FILM_JSON__;
    const canvas = document.getElementById("film-canvas");
    const ctx = canvas.getContext("2d");

    function mulberry32(a) {
      return function() {
        let t = a += 0x6D2B79F5;
        t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }

    window.__renderFrame = function(tSec) {
      const M = window.FILM_MANIFEST;
      const P = M.palette;
      const W = canvas.width, H = canvas.height;
      const sc = M.scenes.find((s) => tSec >= s.startSec && tSec < s.startSec + s.durationSec) || M.scenes[M.scenes.length - 1];
      const localT = Math.max(0, tSec - sc.startSec);
      const prog = Math.min(1, localT / Math.max(0.01, sc.durationSec));
      const rng = mulberry32(sc.id.length * 9973 + 17);

      ctx.fillStyle = P.paper;
      ctx.fillRect(0, 0, W, H);

      // Procedural layered washes / geometric atmosphere
      for (let i = 0; i < 9; i++) {
        const cx = W * (0.18 + 0.64 * rng()) + Math.sin(tSec * 0.4 + i) * 28;
        const cy = H * (0.22 + 0.56 * rng()) + Math.cos(tSec * 0.35 + i) * 18;
        const rx = (220 + rng() * 340) * (0.94 + 0.08 * prog);
        const ry = (120 + rng() * 220) * (0.94 + 0.08 * prog);
        ctx.save();
        ctx.globalAlpha = 0.16;
        ctx.fillStyle = i % 3 === 0 ? P.primary : (i % 3 === 1 ? P.secondary : P.accent);
        ctx.beginPath();
        ctx.ellipse(cx, cy, rx, ry, rng() * Math.PI, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }

      // Chapter & Shot framing
      ctx.fillStyle = P.accent;
      ctx.font = "700 24px 'Plus Jakarta Sans', 'PingFang SC', sans-serif";
      ctx.fillText(sc.chapter || sc.id.toUpperCase(), 120, 118);

      ctx.fillStyle = P.ink;
      ctx.font = "700 68px 'Noto Serif SC', 'PingFang SC', Georgia, serif";
      ctx.fillText(M.title, 120, 205);

      // Subtitle preview bar
      ctx.globalAlpha = 0.88;
      ctx.font = "500 38px 'PingFang SC', 'Plus Jakarta Sans', sans-serif";
      ctx.fillText(sc.narration || "", 120, H - 110);
      ctx.globalAlpha = 1.0;
      return sc.id;
    };

    let startWall = performance.now();
    function previewLoop(now) {
      const total = window.FILM_MANIFEST.scenes.reduce((acc, s) => Math.max(acc, s.startSec + s.durationSec), 8);
      window.__renderFrame(((now - startWall) / 1000) % total);
      requestAnimationFrame(previewLoop);
    }
    if (!new URLSearchParams(location.search).has("headless")) {
      requestAnimationFrame(previewLoop);
    } else {
      window.__renderFrame(0);
    }
  </script>
</body>
</html>
"""


def cmd_init(args: argparse.Namespace) -> None:
    styles = all_styles()
    if args.style not in styles:
        raise SystemExit(f"Unknown style '{args.style}'. Run 'opus_studio.py styles' to see available styles.")
    st = styles[args.style]

    proj = args.dir.resolve()
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "audio" / "lines").mkdir(parents=True, exist_ok=True)
    (proj / "frames").mkdir(exist_ok=True)
    (proj / "out").mkdir(exist_ok=True)

    is_zh = args.lang.lower().startswith("zh")
    default_voice = "Tingting" if is_zh else "Samantha"
    scenes = (
        [
            {
                "id": "sc01_opening",
                "shotScale": "ECU",
                "chapter": "I. ORIGIN",
                "visualMotif": "horizon-wash",
                "narration": f"在一切喧嚣开始之前，{args.title}的故事藏在最细微的纹理里。",
                "leadInSec": 0.45,
                "tailSec": 0.55,
                "startSec": 0.0,
                "durationSec": 4.5,
            },
            {
                "id": "sc02_journey",
                "shotScale": "WS",
                "chapter": "II. CRAFT",
                "visualMotif": "layered-ridge",
                "narration": "时间缓慢推进，每一次打磨都在重塑光影与秩序。",
                "leadInSec": 0.30,
                "tailSec": 0.55,
                "startSec": 4.5,
                "durationSec": 4.5,
            },
            {
                "id": "sc03_resonance",
                "shotScale": "MS",
                "chapter": "III. RESONANCE",
                "visualMotif": "focal-emblem",
                "narration": "当最后一笔落下，留白之处便有了回响。",
                "leadInSec": 0.30,
                "tailSec": 1.60,
                "startSec": 9.0,
                "durationSec": 5.0,
            },
        ]
        if is_zh
        else [
            {
                "id": "sc01_opening",
                "shotScale": "ECU",
                "chapter": "I. ORIGIN",
                "visualMotif": "horizon-wash",
                "narration": f"Long before the noise begins, the story of {args.title} lives in quiet details.",
                "leadInSec": 0.45,
                "tailSec": 0.55,
                "startSec": 0.0,
                "durationSec": 4.5,
            },
            {
                "id": "sc02_journey",
                "shotScale": "WS",
                "chapter": "II. CRAFT",
                "visualMotif": "layered-ridge",
                "narration": "Across shifting light and patient craft, every stroke reshapes the frame.",
                "leadInSec": 0.30,
                "tailSec": 0.55,
                "startSec": 4.5,
                "durationSec": 4.5,
            },
            {
                "id": "sc03_resonance",
                "shotScale": "MS",
                "chapter": "III. RESONANCE",
                "visualMotif": "focal-emblem",
                "narration": "When the final note settles, what remains is clarity.",
                "leadInSec": 0.30,
                "tailSec": 1.60,
                "startSec": 9.0,
                "durationSec": 5.0,
            },
        ]
    )

    manifest = {
        "title": args.title,
        "style": args.style,
        "styleCategory": st["category"],
        "language": args.lang,
        "voice": args.voice or default_voice,
        "canvas": {"width": 1920, "height": 1080, "fps": args.fps},
        "music": {
            "scale": st["scale"],
            "root_hz": st["root_hz"],
            "bpm": st["bpm"],
            "pad_gain": 0.14,
            "pluck_gain": 0.36,
        },
        "palette": {
            "paper": st["paper"],
            "ink": st["ink"],
            "primary": st["primary"],
            "secondary": st["secondary"],
            "accent": st["accent"],
        },
        "scenes": scenes,
    }

    film_json = proj / "film.json"
    film_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    stage_html = (
        STAGE_HTML_TEMPLATE.replace("__TITLE__", args.title)
        .replace("__FILM_JSON__", json.dumps(manifest, ensure_ascii=False))
    )
    (proj / "stage.html").write_text(stage_html, encoding="utf-8")

    print(
        json.dumps(
            {"project": str(proj), "film_json": str(film_json), "style": args.style, "scenes": len(scenes)},
            indent=2,
            ensure_ascii=False,
        )
    )


def estimate_speech_sec(text: str, lang: str) -> float:
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return 1.2
    if lang.lower().startswith("zh"):
        cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", clean))
        other_words = len(re.sub(r"[\u4e00-\u9fff]", " ", clean).split())
        return max(1.4, round(cjk_chars / 4.1 + other_words / 2.6, 2))
    words = len(clean.split())
    return max(1.4, round(words / 2.55, 2))


def write_pcm_silence_or_guide(wav_path: Path, duration_sec: float, sample_rate: int = 44100, soft_guide: bool = False) -> None:
    n = max(1, int(round(duration_sec * sample_rate)))
    buf = bytearray()
    for i in range(n):
        if soft_guide:
            t = i / sample_rate
            env = math.sin(math.pi * min(1.0, t / max(0.01, duration_sec))) ** 0.5
            mod = 0.55 + 0.45 * math.sin(2 * math.pi * 3.8 * t)
            val = int(0.08 * env * mod * math.sin(2 * math.pi * 185.0 * t) * 32767)
        else:
            val = 0
        buf.extend(struct.pack("<hh", val, val))
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(buf))


def synth_line_tts(text: str, out_wav: Path, voice: str, lang: str) -> tuple[float, str]:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    say_bin = find_bin("say")
    afconvert_bin = find_bin("afconvert")

    if say_bin and afconvert_bin and text.strip():
        with tempfile.TemporaryDirectory() as td:
            aiff = Path(td) / "line.aiff"
            r1 = subprocess.run([say_bin, "-v", voice, "-o", str(aiff), text], capture_output=True)
            if r1.returncode == 0 and aiff.exists() and aiff.stat().st_size > 512:
                r2 = subprocess.run(
                    [afconvert_bin, "-f", "WAVE", "-d", "LEI16@44100", "-c", "2", str(aiff), str(out_wav)],
                    capture_output=True,
                )
                if r2.returncode == 0 and out_wav.exists():
                    with wave.open(str(out_wav), "rb") as wf:
                        frames = wf.getnframes()
                        rate = wf.getframerate()
                        if frames > int(rate * 0.15):
                            return round(frames / float(rate), 3), "macos-say-tts"

    # Fallback when speech daemon IPC is unavailable (e.g., restricted CI/sandbox)
    est = estimate_speech_sec(text, lang)
    write_pcm_silence_or_guide(out_wav, est, sample_rate=44100, soft_guide=False)
    return est, "syllable-timed-silent-stem"


def fmt_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    ms = ms_total % 1000
    s_total = ms_total // 1000
    s = s_total % 60
    m_total = s_total // 60
    m = m_total % 60
    h = m_total // 60
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cmd_voice(args: argparse.Namespace) -> None:
    proj = args.project.resolve()
    film_path = proj / "film.json"
    manifest = json.loads(film_path.read_text(encoding="utf-8"))
    voice = manifest.get("voice", "Tingting")
    lang = manifest.get("language", "zh")
    sample_rate = 44100

    cursor_sec = 0.0
    full_pcm = bytearray()
    srt_blocks: list[str] = []
    engine_used = "unknown"

    for idx, sc in enumerate(manifest["scenes"], start=1):
        narration = str(sc.get("narration", "")).strip()
        lead_in = float(sc.get("leadInSec", 0.35))
        tail = float(sc.get("tailSec", 0.55))
        line_wav = proj / "audio" / "lines" / f"{sc['id']}.wav"

        if narration:
            spoken_sec, engine_used = synth_line_tts(narration, line_wav, voice, lang)
            with wave.open(str(line_wav), "rb") as wf:
                line_bytes = wf.readframes(wf.getnframes())
        else:
            spoken_sec = 0.0
            line_bytes = b""
            engine_used = "instrumental-no-voice"

        lead_frames = int(round(lead_in * sample_rate))
        tail_frames = int(round(tail * sample_rate))
        full_pcm.extend(b"\x00\x00\x00\x00" * lead_frames)
        full_pcm.extend(line_bytes)
        full_pcm.extend(b"\x00\x00\x00\x00" * tail_frames)

        sc_dur = round(lead_in + spoken_sec + tail, 3)
        sc["startSec"] = round(cursor_sec, 3)
        sc["spokenSec"] = round(spoken_sec, 3)
        sc["durationSec"] = sc_dur

        if narration:
            sub_st = cursor_sec + lead_in
            sub_en = sub_st + spoken_sec
            srt_blocks.append(f"{idx}\n{fmt_srt_ts(sub_st)} --> {fmt_srt_ts(sub_en)}\n{narration}\n")

        cursor_sec += sc_dur

    manifest["totalDurationSec"] = round(cursor_sec, 3)
    film_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    # Refresh embedded manifest in stage.html if present
    stage_path = proj / "stage.html"
    if stage_path.exists():
        stage_txt = stage_path.read_text(encoding="utf-8")
        stage_txt = re.sub(
            r"window\.FILM_MANIFEST\s*=\s*\{.*?\};\n",
            f"window.FILM_MANIFEST = {json.dumps(manifest, ensure_ascii=False)};\n",
            stage_txt,
            count=1,
            flags=re.DOTALL,
        )
        stage_path.write_text(stage_txt, encoding="utf-8")

    voice_stem = proj / "audio" / "voice_stem.wav"
    voice_stem.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(voice_stem), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(full_pcm))

    srt_path = proj / "out" / "subtitles.srt"
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(srt_blocks), encoding="utf-8")

    print(
        json.dumps(
            {
                "voice_stem": str(voice_stem),
                "subtitles_srt": str(srt_path),
                "tts_engine": engine_used,
                "total_duration_sec": manifest["totalDurationSec"],
                "scenes_timed": len(manifest["scenes"]),
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def karplus_strong_pluck(freq: float, duration_sec: float, sample_rate: int, rng: random.Random, decay: float = 0.994) -> list[float]:
    """Synthesize realistic plucked acoustic string via Karplus-Strong delay-line waveguide."""
    n_samples = max(1, int(duration_sec * sample_rate))
    delay_len = max(2, int(round(sample_rate / max(40.0, freq))))
    ring = [rng.uniform(-1.0, 1.0) for _ in range(delay_len)]
    # Smooth initial burst slightly for warm finger-plucked tone
    for i in range(1, delay_len):
        ring[i] = 0.6 * ring[i] + 0.4 * ring[i - 1]

    out = [0.0] * n_samples
    pos = 0
    for i in range(n_samples):
        nxt = (pos + 1) % delay_len
        avg = decay * 0.5 * (ring[pos] + ring[nxt])
        out[i] = ring[pos]
        ring[pos] = avg
        pos = nxt
    return out


def cmd_score(args: argparse.Namespace) -> None:
    proj = args.project.resolve()
    manifest = json.loads((proj / "film.json").read_text(encoding="utf-8"))
    music_cfg = manifest.get("music", {})
    scale_name = music_cfg.get("scale", "pentatonic")
    semitones = SCALES_SEMITONES.get(scale_name, SCALES_SEMITONES["pentatonic"])
    root_hz = float(music_cfg.get("root_hz", 220.0))
    bpm = float(music_cfg.get("bpm", 76.0))
    pad_gain = float(music_cfg.get("pad_gain", 0.14))
    pluck_gain = float(music_cfg.get("pluck_gain", 0.36))

    total_dur = float(
        manifest.get("totalDurationSec")
        or sum(float(s.get("durationSec", 4.0)) for s in manifest.get("scenes", []))
    )
    sr = 44100
    total_samples = max(1, int(round(total_dur * sr)))
    left = [0.0] * total_samples
    right = [0.0] * total_samples

    # 1. Warm breathing harmonic pad (root + fifth + octave)
    for i in range(total_samples):
        t = i / sr
        fade = max(0.0, min(1.0, t / 1.1, (total_dur - t) / 1.6))
        breath = 0.72 + 0.28 * math.sin(2 * math.pi * 0.14 * t)
        pad = (
            0.52 * math.sin(2 * math.pi * (root_hz * 0.5) * t)
            + 0.30 * math.sin(2 * math.pi * (root_hz * 0.75) * t)
            + 0.18 * math.sin(2 * math.pi * root_hz * t)
        ) * pad_gain * breath * fade
        left[i] += pad * 0.95
        right[i] += pad * 1.05

    # 2. Arpeggiated Karplus-Strong plucked motif locked to beat subdivisions
    rng = random.Random(108)
    step_sec = 60.0 / max(40.0, bpm) / 2.0  # eighth-note grid
    pattern = [0, 2, 4, 3, 5, 4, 2, 1]
    beat_idx = 0
    t_cur = 0.12
    while t_cur < max(0.2, total_dur - 1.2):
        # Leave gentle sparse rests so score breathes
        if beat_idx % 8 not in (6,):
            deg = pattern[beat_idx % len(pattern)]
            semi = semitones[deg % len(semitones)]
            note_hz = root_hz * (2.0 ** (semi / 12.0))
            note_dur = min(2.4, total_dur - t_cur)
            samples = karplus_strong_pluck(note_hz, note_dur, sr, rng, decay=0.9945)
            pan = -0.28 + 0.56 * ((beat_idx % 5) / 4.0)
            lg = math.sqrt(0.5 * (1.0 - pan)) * pluck_gain
            rg = math.sqrt(0.5 * (1.0 + pan)) * pluck_gain
            s0 = int(t_cur * sr)
            for k, val in enumerate(samples):
                if s0 + k >= total_samples:
                    break
                left[s0 + k] += val * lg
                right[s0 + k] += val * rg
        t_cur += step_sec
        beat_idx += 1

    # 3. Soft brush/air swell foley on scene transitions
    for sc in manifest.get("scenes", [])[1:]:
        st = max(0.0, float(sc.get("startSec", 0.0)) - 0.18)
        n_sw = int(0.42 * sr)
        s0 = int(st * sr)
        prev = 0.0
        for k in range(n_sw):
            if s0 + k >= total_samples:
                break
            p = k / max(1, n_sw)
            env = math.sin(math.pi * p) ** 1.8
            prev = prev + 0.14 * (rng.uniform(-1.0, 1.0) - prev)
            v = prev * env * 0.16
            left[s0 + k] += v
            right[s0 + k] += v

    peak = max(max((abs(x) for x in left), default=0.0), max((abs(x) for x in right), default=0.0))
    norm = 0.88 / peak if peak > 0.88 else 1.0
    pcm = bytearray()
    for lv, rv in zip(left, right):
        li = max(-32767, min(32767, int(lv * norm * 32767)))
        ri = max(-32767, min(32767, int(rv * norm * 32767)))
        pcm.extend(struct.pack("<hh", li, ri))

    score_path = proj / "audio" / "score_stem.wav"
    score_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(score_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(pcm))

    print(
        json.dumps(
            {
                "score_stem": str(score_path),
                "scale": scale_name,
                "bpm": bpm,
                "duration_sec": round(total_dur, 3),
            },
            indent=2,
        )
    )


SWIFT_FRAME_RENDERER = """
import AppKit
import Foundation

struct Palette: Decodable {
    let paper: String
    let ink: String
    let primary: String
    let secondary: String
    let accent: String
}
struct CanvasCfg: Decodable {
    let width: Int
    let height: Int
    let fps: Int
}
struct SceneSpec: Decodable {
    let id: String
    let shotScale: String?
    let chapter: String?
    let narration: String?
    let startSec: Double
    let durationSec: Double
}
struct FilmSpec: Decodable {
    let title: String
    let style: String
    let canvas: CanvasCfg
    let palette: Palette
    let scenes: [SceneSpec]
}

func hexColor(_ hex: String, alpha: CGFloat = 1.0) -> NSColor {
    let h = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
    var v: UInt64 = 0
    Scanner(string: h).scanHexInt64(&v)
    return NSColor(
        srgbRed: CGFloat((v >> 16) & 0xFF) / 255.0,
        green: CGFloat((v >> 8) & 0xFF) / 255.0,
        blue: CGFloat(v & 0xFF) / 255.0,
        alpha: alpha
    )
}

let filmURL = URL(fileURLWithPath: CommandLine.arguments[1])
let outDir = URL(fileURLWithPath: CommandLine.arguments[2])
let film = try JSONDecoder().decode(FilmSpec.self, from: try Data(contentsOf: filmURL))

let W = film.canvas.width
let H = film.canvas.height
let wf = Double(W)
let hf = Double(H)
let fps = film.canvas.fps
let totalSec = film.scenes.map { $0.startSec + $0.durationSec }.max() ?? 6.0
let totalFrames = max(1, Int((totalSec * Double(fps)).rounded()))

func renderSingleFrame(_ f: Int) {
    let t: Double = Double(f) / Double(fps)
    var sc = film.scenes[film.scenes.count - 1]
    for item in film.scenes {
        if t >= item.startSec && t < (item.startSec + item.durationSec) {
            sc = item
            break
        }
    }
    let localT: Double = max(0.0, t - sc.startSec)
    let prog: Double = min(1.0, localT / max(0.01, sc.durationSec))

    guard let rep = NSBitmapImageRep(
        bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H,
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
        colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0
    ) else { return }

    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

    hexColor(film.palette.paper).setFill()
    NSRect(x: 0.0, y: 0.0, width: wf, height: hf).fill()

    let seedBase: Double = Double(sc.id.count * 37)
    for i in 0..<8 {
        let di: Double = Double(i)
        let phase: Double = seedBase + di * 1.7
        let normX: Double = 0.2 + 0.6 * (0.5 + 0.45 * sin(phase))
        let normY: Double = 0.25 + 0.5 * (0.5 + 0.45 * cos(phase * 1.3))
        let cx: Double = wf * normX + sin(t * 0.55 + di) * 34.0
        let cy: Double = hf * normY + cos(t * 0.45 + di) * 22.0
        let scaleMod: Double = 0.94 + 0.10 * prog
        let rw: Double = (260.0 + di * 48.0) * scaleMod
        let rh: Double = (150.0 + di * 28.0) * scaleMod

        let col: String
        if i % 3 == 0 {
            col = film.palette.primary
        } else if i % 3 == 1 {
            col = film.palette.secondary
        } else {
            col = film.palette.accent
        }
        hexColor(col, alpha: 0.18).setFill()
        let ovalRect = NSRect(x: cx - rw * 0.5, y: cy - rh * 0.5, width: rw, height: rh)
        NSBezierPath(ovalIn: ovalRect).fill()
    }

    hexColor(film.palette.ink, alpha: 0.18).setStroke()
    let framePath = NSBezierPath(rect: NSRect(x: 64.0, y: 64.0, width: wf - 128.0, height: hf - 128.0))
    framePath.lineWidth = 1.5
    framePath.stroke()

    let chapFont = NSFont.boldSystemFont(ofSize: 22.0)
    let chapAttrs: [NSAttributedString.Key: Any] = [
        .font: chapFont,
        .foregroundColor: hexColor(film.palette.accent)
    ]
    let chapStr = sc.chapter ?? sc.id.uppercased()
    NSString(string: chapStr).draw(at: NSPoint(x: 110.0, y: hf - 140.0), withAttributes: chapAttrs)

    let titleFont = NSFont(name: "PingFangSC-Semibold", size: 58.0) ?? NSFont.boldSystemFont(ofSize: 58.0)
    let titleAlpha = CGFloat(min(1.0, localT / 0.45))
    let titleAttrs: [NSAttributedString.Key: Any] = [
        .font: titleFont,
        .foregroundColor: hexColor(film.palette.ink, alpha: titleAlpha)
    ]
    NSString(string: film.title).draw(at: NSPoint(x: 110.0, y: hf - 225.0), withAttributes: titleAttrs)

    if let narr = sc.narration, !narr.isEmpty {
        let pStyle = NSMutableParagraphStyle()
        pStyle.alignment = .center
        let subFont = NSFont(name: "PingFangSC-Medium", size: 36.0) ?? NSFont.systemFont(ofSize: 36.0)
        let subAttrs: [NSAttributedString.Key: Any] = [
            .font: subFont,
            .foregroundColor: hexColor(film.palette.ink, alpha: 0.92),
            .paragraphStyle: pStyle
        ]
        let subRect = NSRect(x: 140.0, y: 96.0, width: wf - 280.0, height: 96.0)
        NSString(string: narr).draw(in: subRect, withAttributes: subAttrs)
    }

    NSGraphicsContext.restoreGraphicsState()
    if let png = rep.representation(using: .png, properties: [:]) {
        let fn = String(format: "frame_%05d.png", f)
        try? png.write(to: outDir.appendingPathComponent(fn))
    }
}

for f in 0..<totalFrames {
    autoreleasepool {
        renderSingleFrame(f)
    }
}
"""


def cmd_render_frames(args: argparse.Namespace) -> None:
    proj = args.project.resolve()
    film_path = proj / "film.json"
    manifest = json.loads(film_path.read_text(encoding="utf-8"))
    frames_dir = proj / "frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    swift_bin = find_bin("swift")
    if swift_bin:
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "render_frames.swift"
            sp.write_text(SWIFT_FRAME_RENDERER, encoding="utf-8")
            subprocess.run([swift_bin, str(sp), str(film_path), str(frames_dir)], check=True)
        rendered = len(list(frames_dir.glob("frame_*.png")))
        engine = "macos-coregraphics-procedural"
    else:
        ffmpeg = find_bin("ffmpeg")
        if not ffmpeg:
            raise SystemExit("Neither swift nor ffmpeg available to rasterize frames.")
        fps = int(manifest["canvas"]["fps"])
        w = int(manifest["canvas"]["width"])
        h = int(manifest["canvas"]["height"])
        dur = float(manifest.get("totalDurationSec") or sum(float(s["durationSec"]) for s in manifest["scenes"]))
        paper = manifest["palette"]["paper"].lstrip("#")
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-f",
                "lavfi",
                "-i",
                f"color=c=0x{paper}:s={w}x{h}:r={fps}:d={dur}",
                str(frames_dir / "frame_%05d.png"),
            ],
            check=True,
            capture_output=True,
        )
        rendered = len(list(frames_dir.glob("frame_*.png")))
        engine = "ffmpeg-color-fallback"

    print(
        json.dumps(
            {"frames_dir": str(frames_dir), "frames_rendered": rendered, "engine": engine},
            indent=2,
        )
    )


def has_audible_signal(wav_path: Path) -> bool:
    if not wav_path.exists():
        return False
    with wave.open(str(wav_path), "rb") as wf:
        raw = wf.readframes(min(wf.getnframes(), 44100 * 10))
    for i in range(0, len(raw) - 1, 2):
        sample = struct.unpack_from("<h", raw, i)[0]
        if abs(sample) > 40:
            return True
    return False


def cmd_master(args: argparse.Namespace) -> None:
    ffmpeg = find_bin("ffmpeg")
    ffprobe = find_bin("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SystemExit("ffmpeg and ffprobe are required for mastering.")

    proj = args.project.resolve()
    manifest = json.loads((proj / "film.json").read_text(encoding="utf-8"))
    fps = int(manifest["canvas"]["fps"])
    frames_pattern = proj / "frames" / "frame_%05d.png"
    voice_stem = proj / "audio" / "voice_stem.wav"
    score_stem = proj / "audio" / "score_stem.wav"

    if not list((proj / "frames").glob("frame_*.png")):
        raise SystemExit("No rendered PNG frames found in frames/; run render-frames first.")
    if not score_stem.exists():
        raise SystemExit("Missing audio/score_stem.wav; run score first.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    voice_audible = has_audible_signal(voice_stem)

    total_dur = float(
        manifest.get("totalDurationSec")
        or sum(float(s.get("durationSec", 4.0)) for s in manifest.get("scenes", []))
    )
    if voice_audible:
        # Pad voice stem to full film duration so sidechaincompress never truncates the closing hold
        audio_filter = (
            f"[1:a]apad=whole_dur={total_dur:.3f},asplit=2[v_sc][v_mix];"
            "[2:a][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=25:release=380[ducked_score];"
            "[v_mix][ducked_score]amix=inputs=2:duration=first:dropout_transition=0,"
            "loudnorm=I=-14:TP=-1.6:LRA=11[aout]"
        )
        cmd = [
            ffmpeg,
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(frames_pattern),
            "-i",
            str(voice_stem),
            "-i",
            str(score_stem),
            "-filter_complex",
            audio_filter,
            "-map",
            "0:v",
            "-map",
            "[aout]",
        ]
        mix_mode = "sidechain-ducked-voice+score-loudnorm-14LUFS"
    else:
        # Instrumental / silent-voice stem: master score directly to -14 LUFS
        audio_filter = "[1:a]loudnorm=I=-14:TP=-1.6:LRA=11[aout]"
        cmd = [
            ffmpeg,
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(frames_pattern),
            "-i",
            str(score_stem),
            "-filter_complex",
            audio_filter,
            "-map",
            "0:v",
            "-map",
            "[aout]",
        ]
        mix_mode = "score-loudnorm-14LUFS"

    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(args.output),
        ]
    )
    subprocess.run(cmd, check=True, capture_output=True)

    probe = json.loads(
        subprocess.check_output(
            [ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(args.output)],
            text=True,
        )
    )
    v_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = float(probe.get("format", {}).get("duration", 0.0))

    print(
        json.dumps(
            {
                "output": str(args.output),
                "mix_mode": mix_mode,
                "duration_sec": round(dur, 2),
                "resolution": f"{v_stream.get('width')}x{v_stream.get('height')}",
                "pix_fmt": v_stream.get("pix_fmt"),
                "subtitles_srt": str(proj / "out" / "subtitles.srt"),
                "size_bytes": args.output.stat().st_size,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Opus Film Studio production CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_st = sub.add_parser("styles", help="List built-in and custom ~/my-film-styles presets")
    p_st.set_defaults(func=cmd_styles)

    p_in = sub.add_parser("init", help="Scaffold film.json and procedural Canvas stage.html")
    p_in.add_argument("--dir", type=Path, required=True)
    p_in.add_argument("--title", type=str, required=True)
    p_in.add_argument("--style", type=str, default="watercolor-brush")
    p_in.add_argument("--lang", type=str, default="zh")
    p_in.add_argument("--voice", type=str, default=None)
    p_in.add_argument("--fps", type=int, default=24)
    p_in.set_defaults(func=cmd_init)

    p_vc = sub.add_parser("voice", help="Synthesize per-line narration, lock scene timings, emit .srt")
    p_vc.add_argument("--project", type=Path, required=True)
    p_vc.set_defaults(func=cmd_voice)

    p_sc = sub.add_parser("score", help="Synthesize Karplus-Strong plucked strings + harmonic pad score")
    p_sc.add_argument("--project", type=Path, required=True)
    p_sc.set_defaults(func=cmd_score)

    p_rf = sub.add_parser("render-frames", help="Render stylized PNG frames from film.json")
    p_rf.add_argument("--project", type=Path, required=True)
    p_rf.set_defaults(func=cmd_render_frames)

    p_ms = sub.add_parser("master", help="Sidechain-duck score, normalize to -14 LUFS, and mux MP4")
    p_ms.add_argument("--project", type=Path, required=True)
    p_ms.add_argument("--output", type=Path, required=True)
    p_ms.set_defaults(func=cmd_master)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
