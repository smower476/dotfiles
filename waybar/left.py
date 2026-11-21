#!/usr/bin/env python3
"""Keep Waybar on Niri's leftmost active output."""

import json
import os
from pathlib import Path
import subprocess
import sys
import time


CONFIG = Path.home() / ".config/waybar/config.jsonc"
STYLE = Path.home() / ".config/waybar/style.css"
RUNTIME_CONFIG = Path(os.environ["XDG_RUNTIME_DIR"]) / "waybar-left.jsonc"


def leftmost_output():
    result = subprocess.run(
        ["niri", "msg", "-j", "outputs"], capture_output=True, text=True, check=True
    )
    outputs = json.loads(result.stdout)
    active = [
        (data["logical"]["x"], data["logical"]["y"], name)
        for name, data in outputs.items()
        if data.get("logical") is not None
    ]
    return min(active)[2] if active else None


def write_config(output):
    source = CONFIG.read_text()
    opening = source.index("{") + 1
    RUNTIME_CONFIG.write_text(
        source[:opening] + "\n    \"output\": " + json.dumps(output) + "," + source[opening:]
    )


def main():
    bar = None
    current_output = None
    try:
        while True:
            try:
                output = leftmost_output()
                if output != current_output or (output and (bar is None or bar.poll() is not None)):
                    if bar is not None and bar.poll() is None:
                        bar.terminate()
                        try:
                            bar.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            bar.kill()
                            bar.wait()
                    bar = None
                    current_output = output
                    if output:
                        write_config(output)
                        bar = subprocess.Popen(
                            ["waybar", "-c", str(RUNTIME_CONFIG), "-s", str(STYLE)]
                        )
                events = subprocess.Popen(
                    ["niri", "msg", "-j", "event-stream"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                )
                try:
                    for line in events.stdout:
                        if "OutputsChanged" in json.loads(line) and leftmost_output() != current_output:
                            break
                finally:
                    if events.poll() is None:
                        events.terminate()
                    events.wait()
            except (OSError, ValueError, subprocess.CalledProcessError) as exc:
                print(f"waybar-left: {exc}", file=sys.stderr)
            time.sleep(1)
    finally:
        if bar is not None and bar.poll() is None:
            bar.terminate()


if __name__ == "__main__":
    main()
