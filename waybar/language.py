#!/usr/bin/env python3
"""Niri keyboard layout with an English Waybar tooltip."""
import json
import subprocess
import sys


def show():
    result = subprocess.run(['niri', 'msg', '-j', 'keyboard-layouts'],
                            capture_output=True, text=True, check=True, timeout=3)
    layouts = json.loads(result.stdout)
    name = layouts['names'][layouts['current_idx']]
    label = 'RU' if 'Russian' in name else 'EN' if 'English' in name else name[:2].upper()
    value = (label, name)
    if value != show.previous:
        print(json.dumps({'text': label, 'tooltip': f'Keyboard layout: {name}'}), flush=True)
        show.previous = value


show.previous = None
try:
    show()
    with subprocess.Popen(['niri', 'msg', '-j', 'event-stream'],
                          stdout=subprocess.PIPE, text=True) as stream:
        for line in stream.stdout:
            if 'KeyboardLayoutSwitched' in line or 'KeyboardLayoutsChanged' in line:
                show()
except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError) as error:
    print(f'Waybar language: {error}', file=sys.stderr)
