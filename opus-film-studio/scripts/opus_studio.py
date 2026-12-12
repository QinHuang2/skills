#!/usr/bin/env python3
"""Compatibility entry point for the complete upstream library; no placeholder renderer."""
import sys
from setup_runtime import main

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in {"init", "voice", "score", "render-frames", "master"}:
        sys.exit("The old film.json placeholder pipeline is retired. Run setup.sh, read LIB/AGENTS.md and use the original core/render, core/tts and core/audio tools. Custom HTML must expose window.render(t), window.READY and window.DUR; render it with core/render/video.mjs.")
    main()
