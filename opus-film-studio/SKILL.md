---
name: opus-film-studio
description: Direct and make code-driven films using the full Lemo-Opuscar library. Use for short films, explainers, promos, animation, edited documentaries, and original films from photos, footage, scans, CAD models, or data. Use to choose from the film style catalog, preview a demo, adapt an existing style, design a new style, or make a film in a saved style. 中文触发包括短片、动画、宣传片、科普、产品拆解、剪辑纪实、选风格和定制风格。
---

# Opus Film Studio

Use the Lemo-Opuscar production library as the source of truth for style definitions, sample films, directing, custom styles, and production tools. The library is maintained by Lemomo (LemoLab).

## Open the library

1. From the user's working directory run `sh "<skill-directory>/scripts/setup.sh"`. Read the final `LIB=<path>` line and use that absolute path below. The bootstrap reuses the tested version of the library when available, or downloads the pinned upstream revision into a versioned cache. `LEMO_OPUSCAR_HOME` can point to that same revision or a fresh destination. Read the setup output for missing system tools.
2. Read `$LIB/AGENTS.md` and follow its routing. Use this skill’s setup command for the guide’s bootstrap, dependency, and demo-download steps. Use `$LIB/styles/README.md` for style names and folders, `$LIB/DIRECTOR.md` for directing and delivery, `$LIB/TECHNIQUE.md` and `$LIB/core/README.md` for production, and `$LIB/MY-STYLES.md` for creating, testing, and saving styles. Start with the user's saved styles when applicable. Use the available host input mechanism for any necessary questions and make creative choices the user delegates.
3. For a style browsing or preview request, use the catalog, the style's `STYLE.md` and the official gallery. Include the original preview links. For a production request, use the workflow below.

[Official gallery and demo films](https://lemomo-ai.github.io/lemo-opuscar/) · [Upstream repository and licensing](https://github.com/lemomo-ai/lemo-opuscar)

## Run production

- Start core dependency setup early when rendering a film. Run `sh "<skill-directory>/scripts/setup.sh" deps`. Add `voice` or `music` to that command when needed. When the browser download is unavailable and a compatible Chrome or Chromium is installed, set `PLAYWRIGHT_CHROME` to its absolute executable path for setup and rendering. Use the asset-specific commands in the upstream guides for sample libraries, 3D assets, and other optional dependencies. Report missing system tools as part of the brief.
- Resolve the style by its English name, Chinese name, alias, or folder. Read its `STYLE.md`. For image-assisted styles, run the upstream image-generation check before committing to the style. Use the renderer, source-material tools, and asset requirements named by the actual style.
- Follow the upstream brief, treatment, storyboard, production, and quality checks. Write the treatment before opening the demo's source. For a style that edits real material, use the source-gathering tools named by its `STYLE.md` at the point specified in the upstream workflow. Fetch a demo with `sh "<skill-directory>/scripts/setup.sh" demo <slug>` when its source is needed.
- Create the film project in the user's working directory. Run library commands from `$LIB` with the film project's absolute path. For web-based renders use the library's served paths (such as `/core/lib.js`) and its `/@film/` project route. Create an original treatment for the user's subject. Deliver the files and checks listed in `$LIB/DIRECTOR.md`.
- For a custom style, use `$LIB/MY-STYLES.md` for the style frame, comparison when applicable, demo, and save. Use the upstream saved-style location so existing personal styles work with either skill entry point.

The previous `scripts/opus_studio.py` command remains available for projects already using its `film.json` format.
