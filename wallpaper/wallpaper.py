#!/usr/bin/env python3
"""Choose desktop wallpapers and control playback during gaming."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import random
import subprocess
import sys


LIBRARY = Path.home() / "Pictures" / "Wallpaper"
PRIMARY = "DP-1"
STATIC = {".avif", ".bmp", ".jpeg", ".jpg", ".png", ".webp"}
VIDEO = {".gif", ".m4v", ".mkv", ".mov", ".mp4", ".webm"}


def install_picker_defaults():
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    config_dir = Path(os.environ.get("SKWD_WALL_V2_CONFIG") or config_home / "skwd-wall-v2")
    config_dir.mkdir(parents=True, exist_ok=True)
    defaults = Path(__file__).with_name("skwd-wall.json").read_text(encoding="utf-8")
    try:
        with (config_dir / "config.json").open("x", encoding="utf-8") as config:
            config.write(defaults)
    except FileExistsError:
        pass


def random_wallpapers(animate):
    outputs = json.loads(subprocess.check_output(["niri", "msg", "-j", "outputs"]))
    active = sorted(name for name, output in outputs.items() if output.get("logical"))
    if not active:
        raise ValueError("No active monitors.")

    media = [
        path for path in LIBRARY.rglob("*")
        if path.suffix.lower() in STATIC | VIDEO and path.is_file()
    ]
    photos = [path for path in media if path.suffix.lower() in STATIC]
    videos = [path for path in media if path.suffix.lower() in VIDEO]
    if not photos and not videos:
        raise ValueError(f"No supported wallpapers found in {LIBRARY}.")

    # Keep one animated wallpaper at most when choosing for multiple monitors.
    primary = PRIMARY if PRIMARY in active else active[0]
    chosen = set()
    assignments = []
    for output in sorted(active, key=lambda name: name != primary):
        candidates = photos + videos if output == primary else photos
        if not candidates:
            continue
        path = random.choice([path for path in candidates if path not in chosen] or candidates)
        chosen.add(path)
        assignment = {
            "outputs": [output],
            "source": {
                "kind": "video" if path.suffix.lower() in VIDEO else "static",
                "path": str(path),
            },
            "mute": True,
        }
        if animate:
            assignment["transition"] = {"effect": "fade", "duration_ms": 220}
        assignments.append(assignment)

    manifest = {
        "assignments": assignments,
        "policy": {"output_fps": {primary: 30}, "transition_fps": 60},
    }
    subprocess.run(
        ["skwd-paper-v2", "apply", "--manifest", "-"],
        input=json.dumps(manifest),
        text=True,
        check=True,
        timeout=30,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("startup", "random", "pause", "resume"))
    action = parser.parse_args().action
    lock_path = Path(os.environ["XDG_RUNTIME_DIR"]) / "dotfiles-wallpaper.lock"
    try:
        with lock_path.open("a") as lock:
            if action == "random":
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    return 0
            else:
                fcntl.flock(lock, fcntl.LOCK_EX)
            if action == "startup":
                install_picker_defaults()
            if action in ("startup", "random"):
                random_wallpapers(animate=action == "random")
            else:
                subprocess.run(["skwd-paper-v2", action], check=True, timeout=30)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"Wallpaper: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
