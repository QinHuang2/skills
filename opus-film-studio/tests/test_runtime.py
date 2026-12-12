import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

MODULE = Path(__file__).resolve().parents[1] / "scripts/setup_runtime.py"
spec = importlib.util.spec_from_file_location("opus_runtime", MODULE)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class RuntimeTests(unittest.TestCase):
    def fixture(self, root):
        files = {"AGENTS.md": b"Production guide", "styles/example/STYLE.md": b"An original style", "styles/example/demo/index.html": b"real demo", "styles/example/style.json": b'{"en":"Example","cn":"test"}'}
        entries = []
        for name, content in files.items():
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(content)
            sha = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
            entries.append({"path": name, "size": len(content), "sha": sha, "mode": "100644"})
        return {"schema": 1, "revision": "a" * 40, "style_count": 1, "files": entries}

    def test_pinned_full_manifest_includes_all_styles_and_production(self):
        manifest = runtime.specification()
        paths = {x["path"] for x in manifest["files"]}
        styles = {p.split("/")[1] for p in paths if p.startswith("styles/") and p.endswith("/STYLE.md") and not p.startswith("styles/_template/")}
        self.assertEqual(len(styles), 99)
        for name in styles:
            self.assertIn(f"styles/{name}/DEMO.md", paths)
            self.assertTrue(any(p.startswith(f"styles/{name}/demo/") for p in paths))
        for p in ["MY-STYLES.md", "DIRECTOR.md", "TECHNIQUE.md", "core/render/video.mjs", "core/tts/tts_zh.py", "core/tts/asr_check.py", "core/audio/sampler.py", "core/three/post.js", "core/image/gen_image.py"]:
            self.assertIn(p, paths)

    def test_integrity_rejects_modified_content_even_at_same_size(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.fixture(root)
            runtime.verify(root, manifest)
            (root / "styles/example/demo/index.html").write_bytes(b"fake demo")
            with self.assertRaisesRegex(ValueError, "changed"):
                runtime.verify(root, manifest)

    def test_integrity_requires_demo_and_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.fixture(root)
            p = root / "styles/example/demo/index.html"
            content = p.read_bytes()
            p.unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                runtime.verify(root, manifest)
            other = root / "elsewhere"; other.write_bytes(content)
            p.symlink_to(other)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                runtime.verify(root, manifest)

    def test_bundled_install_works_offline_and_preserves_generated_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            skill = root / "skill"
            manifest = self.fixture(skill / "library")
            (skill / "library/.git").write_text("gitdir: ../../.git/modules/library")
            dest = root / "cache" / "runtime"
            with patch.object(runtime, "SKILL", skill), patch.object(runtime, "require", side_effect=AssertionError("network path used")):
                runtime.acquire(dest, manifest)
                self.assertFalse((dest / ".git").exists())
                generated = dest / "node_modules/local-state"; generated.parent.mkdir(); generated.write_text("keep")
                runtime.acquire(dest, manifest)
                self.assertEqual(generated.read_text(), "keep")

    def test_incomplete_destination_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            manifest = self.fixture(root / "source")
            dest = root / "existing"; dest.mkdir()
            sentinel = dest / "user-file"; sentinel.write_text("keep me")
            with self.assertRaises(ValueError):
                runtime.acquire(dest, manifest)
            self.assertEqual(sentinel.read_text(), "keep me")

    def test_empty_submodule_uses_full_pinned_clone_fallback(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); skill = root / "skill"
            (skill / "library").mkdir(parents=True)
            manifest = self.fixture(root / "expected")
            calls = []
            def fake_checked(args, **kwargs):
                calls.append([str(x) for x in args])
                if args[1] == "init":
                    p = Path(args[-1]); (p / ".git").mkdir(parents=True)
                    for item in manifest["files"]:
                        target = p / item["path"]; target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes((root / "expected" / item["path"]).read_bytes())
            with patch.object(runtime, "SKILL", skill), patch.object(runtime, "require", return_value="git"), patch.object(runtime, "checked", side_effect=fake_checked), patch.object(runtime.subprocess, "check_output", return_value=manifest["revision"]):
                runtime.acquire(root / "cache/full", manifest)
            self.assertTrue(any("fetch" in c and manifest["revision"] in c for c in calls))
            self.assertFalse(any("--sparse" in c or "sparse-checkout" in c for c in calls))

    def test_empty_destination_can_be_materialized_without_overwriting_data(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); skill = root / "skill"
            manifest = self.fixture(skill / "library")
            dest = root / "empty"; dest.mkdir()
            with patch.object(runtime, "SKILL", skill):
                runtime.acquire(dest, manifest)
            self.assertEqual(runtime.verify(dest, manifest)["styles"], 1)

    def test_voice_python_discovery_ignores_unsupported_bootstrap(self):
        def which(name):
            return "/python312" if name == "python3.12" else None
        with patch.object(runtime.shutil, "which", side_effect=which), patch.object(runtime.sys, "executable", "/python314"), patch.object(runtime.subprocess, "check_output", return_value="[3, 12]"):
            self.assertEqual(runtime.supported_python(), "/python312")

    def test_voice_python_314_is_rejected(self):
        with patch.object(runtime.shutil, "which", return_value=None), patch.object(runtime.sys, "executable", "/python314"), patch.object(runtime.subprocess, "check_output", return_value="[3, 14]"):
            self.assertIsNone(runtime.supported_python())

    def test_catalog_retains_original_names_and_demo_paths(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.fixture(root)
            entries = runtime.catalog(root)
            self.assertEqual(entries[0]["en"], "Example")
            self.assertTrue(Path(entries[0]["demo_source"]).is_dir())


if __name__ == "__main__":
    unittest.main()
