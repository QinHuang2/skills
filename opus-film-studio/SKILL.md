---
name: opus-film-studio
description: >-
  Direct and produce films with the complete Lemo-Opuscar library: all 99 original styles, original demo sources, Canvas/WebGL/3D rendering, Chinese/English narration, speech checks, sampled and synthesized music, sound effects, subtitles, mastering, documentary source material, and saved custom styles. Use for short films, explainers, promos, animation, style browsing, demo previews, or adapting and saving a film style. 中文：短片、动画、宣传片、科普、产品拆解、剪辑纪实、选风格、定制风格。
---

# Opus Film Studio

Use the original Lemo-Opuscar library, by Lemomo (LemoLab), as the production implementation. The full upstream snapshot is attached at `library/` as a pinned Git submodule. A recursive clone includes all its original files. Skill installers that omit submodules are supported: setup downloads the same complete pinned snapshot. `upstream-manifest.json` identifies and checks every original file. Never substitute the former 15 presets, generic geometric frames, silent voice tracks or a simplified pipeline.

## Start

1. Run `sh "<skill-directory>/scripts/setup.sh"` from the user's working directory. It prepares a complete verified runtime and prints `LIB=<absolute-path>` on its final line. It never overwrites an existing incomplete or edited destination. Set `LEMO_OPUSCAR_HOME` to another destination when necessary.
2. Read `$LIB/AGENTS.md` completely and follow its routing. Use the host's available question mechanism when the guide names a different host's tool. Honor information and creative decisions the user has already supplied.
3. Read the user's saved-style index at `~/lemo-my-styles/README.md` when present. Preserve this upstream location and custom-style structure so either entry point can use saved styles.
4. For the catalog, run `sh "<skill-directory>/scripts/setup.sh" styles` or read `$LIB/styles/README.md`. Resolve Chinese names, English names, aliases and folders against the original index. Show the original gallery and demo links. Do not mix the 99 production styles with the separate OPUSCAR 98 showcase.

## Production

- Read `$LIB/DIRECTOR.md`, `$LIB/TECHNIQUE.md`, `$LIB/core/README.md` and the selected style's `$LIB/styles/<slug>/STYLE.md`. Read `$LIB/MY-STYLES.md` for modifying, creating or using a saved style. These original guides define the complete workflow, including source gathering, treatment, storyboard, production, checks and delivery.
- Start dependencies with `sh "<skill-directory>/scripts/setup.sh" deps`. Add `voice music` when needed. The original requirements, voice models, instrument fetcher and production tools are preserved. Optional packages and source data required by individual styles are installed in the film project as its guide specifies.
- For image-assisted styles, run `python3 core/image/gen_image.py --check` from `$LIB`. Use the user's available image generator when the CLI is unavailable; follow the style's exact asset prompts, naming and consistency rules. Report a missing generator rather than substituting code-drawn characters.
- Write the treatment before reading a demo's source. Every original demo is present in the full runtime; `sh "<skill-directory>/scripts/setup.sh" demo <slug>` prints its location. Follow the original guide's order for documentary source material and custom-style approval.
- Create each film project in the working directory requested by the user. Run `core/` and `tools/` commands from `$LIB` with the film's absolute path. Serve library resources at `/core/...` and project resources through `/@film/`, as the original tools require.
- Render the actual film HTML using `node core/render/video.mjs "<absolute-project>" --fps <fps> --out "<project>/out/video.mp4"`. The page must implement `window.render(t)`, `window.READY`, and `window.DUR`. Never export a different native scene in place of that HTML.
- Use original `core/tts/tts.py`, `tts_zh.py`, `asr_check.py`, `core/audio/sampler.py`, `pluck.py`, `sfx.py`, and `core/render/mux.sh` as appropriate. Treat errors as errors; never complete narrated work using an estimated silent substitute.
- Review contact sheets, key-action strips, text readability, voice recognition, synchronization and loudness, then watch the final film with sound. Deliver the MP4, poster, subtitles when applicable, treatment, credits and reproducible source/build script required by `$LIB/DIRECTOR.md`.

## Completeness and environment

- Run `sh "<skill-directory>/scripts/setup.sh" verify` to compare every source file with the pinned upstream Git blob manifest. `doctor` also checks Node 20+, FFmpeg 7+, ffprobe and Python 3.11+ or uv. Do not install system software without authorization.
- Use `PLAYWRIGHT_CHROME` for an existing compatible browser. Set `LEMO_ANGLE=swiftshader` for software WebGL on a virtualized GPU when required. Retain upstream options for render size, frame rate, sample libraries, model mirrors and source-specific tools.
- The full library and workflows are preserved; model downloads, instrument packs, source datasets, image-generation access and some style-specific packages remain runtime dependencies, exactly as in the original.
- The upstream files in `library/` are unmodified. The Opus entry point, full-snapshot installation, integrity verification and host adaptation are additions. Preserve the original licences, attribution and third-party credits. See `LICENSE.lemo-opuscar` and `library/LICENSE`.

[Original gallery](https://lemomo-ai.github.io/lemo-opuscar/zh/) · [Lemo-Opuscar by Lemomo (LemoLab)](https://github.com/lemomo-ai/lemo-opuscar)
