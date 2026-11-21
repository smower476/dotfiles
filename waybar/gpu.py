#!/usr/bin/env python3
"""Compact GPU and VRAM status and tooltips for Waybar."""
import json
import subprocess


try:
    result = subprocess.run(
        ['nvidia-smi', '--query-gpu=utilization.gpu,memory.used,memory.total',
         '--format=csv,noheader,nounits'],
        capture_output=True, text=True, check=True, timeout=3,
    )
    usage, used, total = (float(value.strip()) for value in result.stdout.splitlines()[0].split(','))
    gpu = round(usage)
    vram = round(100 * used / total) if total else 0
    used_gb = used * 1_048_576 / 1_000_000_000
    print(json.dumps({
        'text': f'{gpu}%\n{vram}%',
        'tooltip': f'GPU usage: {gpu}%\nVRAM used: {used_gb:.1f} GB',
    }))
except (OSError, subprocess.SubprocessError, ValueError, IndexError):
    print(json.dumps({'text': 'N/A', 'tooltip': 'GPU status unavailable'}))
