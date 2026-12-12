#!/usr/bin/env python3
"""Exercise the unchanged 2D/WebGL renderers and mastering on short test inputs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


def run(args, **kwargs):
    subprocess.run([str(x) for x in args], check=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    args = parser.parse_args()
    lib = args.library.resolve()
    env = dict(os.environ)
    env.setdefault("LEMO_ANGLE", "swiftshader")
    with tempfile.TemporaryDirectory(prefix="opus-media-") as td:
        root = Path(td)
        for kind in ("2d", "3d"):
            film = root / kind; film.mkdir()
            if kind == "2d":
                html = '''<canvas width="320" height="180"></canvas><script>
const c=document.querySelector('canvas'),x=c.getContext('2d');
window.DUR=2;window.render=t=>{x.fillStyle='#18283c';x.fillRect(0,0,320,180);x.fillStyle='#ffba55';x.beginPath();x.arc(70+t*80,90,28,0,7);x.fill();};window.READY=true;
</script>'''
            else:
                html = '''<script type="module">
import * as T from '/node_modules/three/build/three.module.js';
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(320,180);document.body.appendChild(r.domElement);
const s=new T.Scene();s.background=new T.Color('#18283c');const c=new T.PerspectiveCamera(45,320/180,.1,50);c.position.z=4;
const m=new T.Mesh(new T.BoxGeometry(1.4,1.4,1.4),new T.MeshNormalMaterial());s.add(m);
window.DUR=2;window.render=t=>{m.rotation.x=t*.7;m.rotation.y=t;r.render(s,c);};window.READY=true;
</script>'''
            (film / "index.html").write_text(html)
            output = film / "video.mp4"
            run(["node", "core/render/video.mjs", film, "--fps", "12", "--size", "320x180", "--workers", "1", "--out", output], cwd=lib, env=env)
            raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(output), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"])
            frame_size = 320 * 180 * 3
            assert len(raw) >= frame_size * 20, f"{kind}: missing frames"
            first, last = raw[:frame_size], raw[-frame_size:]
            assert first != last, f"{kind}: animation did not change"
            assert len({first[i:i+3] for i in range(0,frame_size,3)}) > 10, f"{kind}: blank frame"
            print(json.dumps({"render":kind,"frames":len(raw)//frame_size,"animated":True}))
        audio = root / "mix.wav"
        run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2:sample_rate=48000", "-ac", "2", audio])
        final = root / "mastered.mp4"
        run(["sh", "core/render/mux.sh", root / "2d/video.mp4", audio, final, "12", "0"], cwd=lib, env=env)
        probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(final)]))
        assert {s['codec_type'] for s in probe['streams']} >= {'video','audio'}
        assert abs(float(probe['format']['duration'])-2) < .25
        print(json.dumps({"mastering":"passed","audio_video":True}))


if __name__ == "__main__":
    main()
