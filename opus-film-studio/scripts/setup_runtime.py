#!/usr/bin/env python3
"""Install and verify the complete, pinned Lemo-Opuscar production library."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager

SKILL = Path(__file__).resolve().parents[1]
MANIFEST = SKILL / "upstream-manifest.json"
UPSTREAM = "https://github.com/lemomo-ai/lemo-opuscar.git"


def specification():
    spec = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if not re.fullmatch(r"[0-9a-f]{40}", spec["revision"]):
        raise ValueError("Invalid pinned upstream revision")
    for item in spec["files"]:
        p = Path(item["path"])
        if p.is_absolute() or ".." in p.parts:
            raise ValueError("Unsafe manifest path")
    return spec


def blob_hash(path):
    length = path.stat().st_size
    digest = hashlib.sha1(f"blob {length}\0".encode())
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify(root, spec=None):
    """Check every tracked file; generated dependencies and film outputs are ignored."""
    spec = spec or specification()
    problems = []
    for item in spec["files"]:
        path = root / item["path"]
        if path.is_symlink() or not path.is_file():
            problems.append(f"missing or unsafe: {item['path']}")
        elif path.stat().st_size != item["size"] or blob_hash(path) != item["sha"]:
            problems.append(f"changed: {item['path']}")
    styles = [p for p in (root / "styles").glob("*/STYLE.md") if p.parent.name != "_template"]
    if len(styles) != spec["style_count"]:
        problems.append(f"expected {spec['style_count']} styles, found {len(styles)}")
    if problems:
        shown = "\n".join(problems[:12])
        raise ValueError(f"Incomplete upstream library ({len(problems)} problems):\n{shown}")
    return {"revision": spec["revision"], "styles": len(styles), "verified_files": len(spec["files"])}


def checked(args, **kwargs):
    return subprocess.run([str(x) for x in args], check=True, **kwargs)


def require(name):
    found = shutil.which(name)
    if not found:
        raise ValueError(f"Required program not found: {name}")
    return found


@contextmanager
def lock_file(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            if not handle.read(1):
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def acquire(destination, spec=None):
    """Copy the vendored snapshot or fetch its exact commit, atomically; never overwrite."""
    spec = spec or specification()
    destination = destination.expanduser().resolve()
    with lock_file(destination.parent / ("." + destination.name + ".install.lock")):
        if destination.exists():
            if destination.is_dir() and not any(destination.iterdir()):
                destination.rmdir()
            else:
                verify(destination, spec)
                return destination
        with tempfile.TemporaryDirectory(prefix=".opus-full-", dir=destination.parent) as tmp:
            staging = Path(tmp) / "library"
            bundled = SKILL / "library"
            if (bundled / "AGENTS.md").is_file():
                verify(bundled, spec)
                shutil.copytree(bundled, staging, ignore=shutil.ignore_patterns(".git"))
            else:
                if bundled.is_dir() and any(p.name != ".git" for p in bundled.iterdir()):
                    raise ValueError("Bundled library is incomplete; initialize its pinned submodule")
                git = require("git")
                checked([git, "init", "--quiet", staging])
                checked([git, "-C", staging, "remote", "add", "origin", UPSTREAM])
                checked([git, "-C", staging, "fetch", "--quiet", "--depth=1", "origin", spec["revision"]])
                checked([git, "-C", staging, "-c", "core.autocrlf=false", "checkout", "--quiet", "--detach", spec["revision"]])
                head = subprocess.check_output([git, "-C", str(staging), "rev-parse", "HEAD"], text=True).strip()
                if head != spec["revision"]:
                    raise ValueError("Fetched revision differs from the pinned upstream")
                shutil.rmtree(staging / ".git")
            verify(staging, spec)
            staging.rename(destination)
    return destination


def library_path(spec=None):
    spec = spec or specification()
    configured = os.environ.get("LEMO_OPUSCAR_HOME")
    if configured:
        return Path(configured).expanduser().resolve()
    cache = Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache")))
    return cache / "opus-film-studio" / ("full-" + spec["revision"])


def supported_python():
    """Select an installed interpreter supported by all original voice dependencies."""
    candidates = [shutil.which(name) for name in ("python3.12", "python3.13", "python3.11")]
    candidates += [sys.executable, shutil.which("python3"), shutil.which("python")]
    seen = set()
    for candidate in candidates:
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        try:
            version = json.loads(subprocess.check_output([candidate, "-c", "import json,sys; print(json.dumps(list(sys.version_info[:2])))"], text=True))
        except (OSError, ValueError, subprocess.CalledProcessError):
            continue
        if tuple(version) >= (3, 11) and tuple(version) < (3, 14):
            return candidate
    return None


def system_status():
    missing = []
    versions = {}
    for program, minimum in (("node", 20), ("ffmpeg", 7)):
        executable = shutil.which(program)
        if not executable:
            missing.append(f"{program}>={minimum}")
            continue
        option = "--version" if program == "node" else "-version"
        first = subprocess.check_output([executable, option], text=True).splitlines()[0]
        versions[program] = first
        m = re.search(r"(?:^v|version\s+n?)(\d+)\.", first)
        if not m or int(m.group(1)) < minimum:
            missing.append(f"{program}>={minimum}")
    python = supported_python()
    if not python and not shutil.which("uv"):
        missing.append("Python 3.11-3.13 or uv (voice dependencies require Python<3.14)")
    versions["python"] = python
    if not shutil.which("ffprobe"):
        missing.append("ffprobe")
    return {"versions": versions, "missing": missing}


def dependencies(root, tiers):
    """Install all upstream dependency tiers without changing upstream source files."""
    bad = set(tiers) - {"voice", "music"}
    if bad:
        raise ValueError("Dependency tiers are voice and music")
    status = system_status()
    if status["missing"]:
        raise ValueError("Missing system tools: " + ", ".join(status["missing"]))
    with lock_file(root.parent / ("." + root.name + ".deps.lock")):
        node, npm = require("node"), require("npm")
        browser = os.environ.get("PLAYWRIGHT_CHROME")
        if browser and not (Path(browser).is_file() and os.access(browser, os.X_OK)):
            raise ValueError("PLAYWRIGHT_CHROME must be an executable browser")
        checked([npm, "ci", "--no-audit", "--no-fund", "--ignore-scripts"], cwd=root)
        if not browser:
            checked([node, "node_modules/playwright-core/cli.js", "install", "chromium-headless-shell"], cwd=root)
        venv = root / ".venv"
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        uv = shutil.which("uv")
        if not python.is_file():
            if venv.exists():
                raise ValueError("Incomplete virtual environment; choose a new runtime destination")
            if uv:
                checked([uv, "venv", "--python", "3.12", venv])
            else:
                interpreter = supported_python()
                if not interpreter:
                    raise ValueError("Install Python 3.11-3.13 or uv for the full voice pipeline")
                checked([interpreter, "-m", "venv", venv])
        requirements = ["-r", "requirements.txt"]
        for tier in sorted(set(tiers)):
            requirements += ["-r", f"requirements-{tier}.txt"]
        installer = [uv, "pip", "install", "--python", str(python)] if uv else [str(python), "-m", "pip", "install"]
        checked(installer + requirements, cwd=root)
        if os.name == "nt":
            shim = venv / "bin" / "python"
            shim.parent.mkdir(exist_ok=True)
            shim.write_text('#!/bin/sh\nPYTHONUTF8=1 PYTHONIOENCODING=utf-8 exec "$(dirname "$0")/../Scripts/python.exe" "$@"\n', encoding="utf-8")
        if "voice" in tiers:
            checked([require("sh"), "tools/fetch.sh", "voice"], cwd=root)
        verify(root)


def catalog(root):
    result = []
    for style in sorted((root / "styles").glob("*/style.json")):
        if style.parent.name == "_template":
            continue
        item = json.loads(style.read_text(encoding="utf-8"))
        item["folder"] = style.parent.name
        item["guide"] = str(style.parent / "STYLE.md")
        item["demo_source"] = str(style.parent / "demo")
        item["gallery"] = f"https://lemomo-ai.github.io/lemo-opuscar/zh/styles/{style.parent.name}/"
        result.append(item)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    deps = commands.add_parser("deps", help="Install core and optional voice/music dependencies")
    deps.add_argument("tiers", nargs="*")
    demo = commands.add_parser("demo", help="Locate a complete original demo project")
    demo.add_argument("slug")
    commands.add_parser("verify", help="Check all files against the pinned upstream manifest")
    commands.add_parser("styles", help="List the complete original style catalog")
    commands.add_parser("doctor", help="Check source completeness and local system tools")
    args = parser.parse_args(argv)
    spec = specification()
    root = acquire(library_path(spec), spec)
    if args.command == "deps":
        dependencies(root, args.tiers)
    elif args.command == "styles":
        styles = catalog(root)
        if len(styles) != spec["style_count"]:
            raise ValueError("Style metadata count does not match the upstream manifest")
        print(json.dumps({"count": len(styles), "styles": styles, "saved_styles": str(Path.home() / "lemo-my-styles")}, ensure_ascii=False, indent=2))
    elif args.command == "demo":
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
            raise ValueError("Invalid style folder")
        style = root / "styles" / args.slug
        if not (style / "STYLE.md").is_file() or not (style / "demo").is_dir():
            raise ValueError("Original demo source is missing")
        print(f"Demo source: {style / 'demo'}")
        print(f"Demo poster: {style / 'poster.jpg'}")
    else:
        print(json.dumps(verify(root, spec), ensure_ascii=False))
    status = system_status()
    if args.command == "doctor":
        print(json.dumps(status, ensure_ascii=False))
    elif status["missing"]:
        print("Missing system tools: " + ", ".join(status["missing"]))
    print(f"LIB={root}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Opus Film Studio: {error}")
