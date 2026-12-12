#!/bin/bash
set -euo pipefail
python3 - <<'PY'
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

REPOSITORY = "https://github.com/QinHuang2/skills.git"
REVISION = "3edc18b09000e5bbd979f0c56e97d02b70b62e4c"
for program in ("git", "node", "npm", "ffmpeg", "ffprobe"):
    if not shutil.which(program):
        sys.exit("缺少 " + program + "，请先安装该工具后重新运行。")
skills = Path(os.environ.get("CODEX_HOME", str(Path.home()/".codex"))) / "skills"
destination = skills / "opus-film-studio"
if destination.exists() or destination.is_symlink():
    sys.exit("安装位置已存在，已保留原文件：" + str(destination))
skills.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(prefix="opus-source-") as temp:
    repository = Path(temp)/"skills"
    print("正在获取你自己的技能和完整原版源码……", flush=True)
    subprocess.run(["git","init","--quiet",str(repository)],check=True)
    subprocess.run(["git","-C",str(repository),"remote","add","origin",REPOSITORY],check=True)
    subprocess.run(["git","-C",str(repository),"fetch","--depth=1","origin",REVISION],check=True)
    subprocess.run(["git","-C",str(repository),"checkout","--detach",REVISION],check=True)
    subprocess.run(["git","-C",str(repository),"submodule","update","--init","--recursive","--depth=1"],check=True)
    source = repository/"opus-film-studio"
    with tempfile.TemporaryDirectory(prefix=".opus-install-",dir=skills) as stage:
        staged = Path(stage)/"opus-film-studio"
        shutil.copytree(source,staged,ignore=shutil.ignore_patterns(".git","__pycache__"))
        print("正在校验 99 套风格和全部文件，安装配音、配乐与渲染依赖……",flush=True)
        subprocess.run(["sh",str(staged/"scripts/setup.sh"),"deps","voice","music"],check=True)
        subprocess.run(["sh",str(staged/"scripts/setup.sh"),"verify"],check=True)
        staged.rename(destination)
print("安装完成：" + str(destination))
print("使用时说：用 opus-film-studio 制作一支……")
PY
