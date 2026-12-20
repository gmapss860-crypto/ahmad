"""Shared helpers for the football-edit pipeline (stdlib + numpy + Pillow only)."""
import argparse, json, os, subprocess, sys
from pathlib import Path

FPS = 60
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def base_parser(desc):
    p = argparse.ArgumentParser(description=desc)
    p.add_argument("--project", default=str(Path(__file__).resolve().parent.parent),
                   help="project folder (contains input/, config/, work/, output/)")
    return p


class Project:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.input = self.root / "input"
        self.work = self.root / "work"
        self.output = self.root / "output"
        self.config_path = self.root / "config" / "edit.json"
        self.work.mkdir(exist_ok=True, parents=True)
        self.output.mkdir(exist_ok=True, parents=True)

    def config(self):
        return json.loads(self.config_path.read_text())

    def files(self, sub, exts):
        d = self.input / sub
        return sorted(p for p in d.glob("*") if p.suffix.lower() in exts and not p.name.startswith("."))

    def load(self, name):
        return json.loads((self.work / name).read_text())

    def save(self, name, obj):
        (self.work / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False))


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(map(str, cmd))[:200]}")
    return r


def ffprobe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path])
    return json.loads(r.stdout)


def tc(t, fps=FPS):
    """seconds -> mm:ss:ff (frame-accurate timecode)"""
    f = int(round(t * fps))
    m, rem = divmod(f, fps * 60)
    s, ff = divmod(rem, fps)
    return f"{m:02d}:{s:02d}:{ff:02d}"
