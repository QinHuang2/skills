#!/usr/bin/env python3
"""Set up an isolated checkout of the tested Lemo-Opuscar runtime."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


UPSTREAM = "https://github.com/lemomo-ai/lemo-opuscar.git"
REVISION = "439b98af08b04400f8fd8a8dd19cd773c0c96532"
SPARSE_PATHS = (
    "/*", "!/styles/*/demo/", "!/styleboard/", "!/docs/readme/",
    "!/docs/cover.jpg", "!/styles/*/poster.jpg",
)


def git(root, *args, capture=False):
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, text=True,
        capture_output=capture,
    )


def is_runtime(root):
    if not (root / "AGENTS.md").is_file() or not (root / "core" / "render").is_dir():
        return False
    try:
        commit = git(root, "rev-parse", "HEAD", capture=True).stdout.strip()
    except subprocess.CalledProcessError:
        return False
    return commit == REVISION


def library_path():
    custom = os.environ.get("LEMO_OPUSCAR_HOME")
    if custom:
        return Path(custom).expanduser().resolve()
    existing = Path.home() / "lemo-opuscar"
    if is_runtime(existing):
        return existing
    return Path.home() / ".cache" / "opus-film-studio" / REVISION


def ensure_runtime(root):
    if is_runtime(root):
        return
    if root.exists():
        raise ValueError(f"{root} already exists. Choose a new destination "
                         "or the tested checkout through LEMO_OPUSCAR_HOME.")
    root.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading Lemo-Opuscar {REVISION[:12]} to {root}", flush=True)
    with tempfile.TemporaryDirectory(prefix=".opuscar-", dir=root.parent) as workspace:
        clone = Path(workspace) / "library"
        clone.mkdir()
        git(clone, "init", "--quiet")
        git(clone, "remote", "add", "origin", UPSTREAM)
        git(clone, "config", "remote.origin.promisor", "true")
        git(clone, "config", "remote.origin.partialclonefilter", "blob:none")
        git(clone, "sparse-checkout", "set", "--no-cone", *SPARSE_PATHS)
        git(clone, "fetch", "--quiet", "--depth=1", "--filter=blob:none", "origin", REVISION)
        git(clone, "checkout", "--quiet", "--detach", REVISION)
        if not is_runtime(clone):
            raise ValueError("The downloaded library did not match the tested version.")
        try:
            clone.rename(root)
        except OSError:
            if not is_runtime(root):
                raise


def require_program(name):
    path = shutil.which(name)
    if path is None:
        raise ValueError(f"Install {name} before setting up this dependency tier.")
    return path


@contextmanager
def dependency_lock(root):
    lock = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path",
                    "opus-film-studio-deps.lock", capture=True).stdout.strip())
    with lock.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def setup_dependencies(root, tiers):
    node, npm = require_program("node"), require_program("npm")
    browser = os.environ.get("PLAYWRIGHT_CHROME")
    if browser and not (Path(browser).is_file() and os.access(browser, os.X_OK)):
        raise ValueError("PLAYWRIGHT_CHROME must name a usable browser executable.")
    subprocess.run(
        [npm, "install", "--ignore-scripts", "--no-audit", "--no-fund"],
        cwd=root, check=True,
    )
    if not browser:
        subprocess.run(
            [node, "node_modules/playwright-core/cli.js", "install", "chromium-headless-shell"],
            cwd=root, check=True,
        )

    venv = root / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    uv = shutil.which("uv")
    if not python.is_file():
        if venv.exists():
            raise ValueError(f"The environment at {venv} is incomplete. Use a separate runtime path "
                             "or repair that environment.")
        if uv:
            subprocess.run([uv, "venv", "--python", "3.12", str(venv)], check=True, cwd=root)
        else:
            if sys.version_info < (3, 11):
                raise ValueError("Lemo-Opuscar needs Python 3.11+ or uv.")
            subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, cwd=root)

    requirements = ["-r", "requirements.txt"]
    for tier in sorted(set(tiers)):
        requirements.extend(["-r", f"requirements-{tier}.txt"])
    installer = [uv, "pip", "install", "--python", str(python)] if uv else [
        str(python), "-m", "pip", "install"
    ]
    subprocess.run([*installer, *requirements], check=True, cwd=root)
    if os.name == "nt":
        shim = venv / "bin" / "python"
        shim.parent.mkdir(exist_ok=True)
        if not shim.exists():
            shim.write_text(
                '#!/bin/sh\nPYTHONUTF8=1 exec "$(dirname "$0")/../Scripts/python.exe" "$@"\n',
                encoding="utf-8",
            )
    if "voice" in tiers:
        subprocess.run([require_program("sh"), "tools/fetch.sh", "voice"], check=True, cwd=root)


def fetch_demo(root, slug):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError("Choose a style folder from styles/README.md.")
    style = root / "styles" / slug
    if not (style / "STYLE.md").is_file():
        raise ValueError(f"Unknown style: {slug}")
    if not (style / "demo").is_dir() or not (style / "poster.jpg").is_file():
        git(root, "sparse-checkout", "add", f"/styles/{slug}/demo/", f"/styles/{slug}/poster.jpg")
    print(f"Demo source: {style / 'demo'}")
    print(f"Demo poster: {style / 'poster.jpg'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    deps = commands.add_parser("deps", help="install core dependencies and selected extra tiers")
    deps.add_argument("tiers", nargs="*", metavar="voice|music")
    demo = commands.add_parser("demo", help="fetch a style's demo source and poster")
    demo.add_argument("slug")
    args = parser.parse_args()
    if args.command == "deps" and set(args.tiers) - {"voice", "music"}:
        parser.error("dependency tiers are voice or music")
    require_program("git")
    root = library_path().resolve()
    ensure_runtime(root)
    if args.command == "deps":
        with dependency_lock(root):
            setup_dependencies(root, args.tiers)
    if args.command == "demo":
        fetch_demo(root, args.slug)
    missing = [name for name in ("node", "ffmpeg") if not shutil.which(name)]
    if missing:
        print(f"Missing system tools: {', '.join(missing)}")
    print(f"LIB={root}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Opus Film Studio setup: {error}")
