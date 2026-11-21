#!/usr/bin/env python3
"""Compact CPU status and tooltip for Waybar."""
import json
import time


def sample():
    with open('/proc/stat', encoding='ascii') as stat:
        values = list(map(int, stat.readline().split()[1:]))
    idle = values[3] + values[4]
    return sum(values), idle


first_total, first_idle = sample()
time.sleep(0.15)
last_total, last_idle = sample()
elapsed = last_total - first_total
usage = round(100 * (1 - (last_idle - first_idle) / elapsed)) if elapsed else 0
print(json.dumps({'text': f'{usage}%', 'tooltip': f'CPU usage: {usage}%'}))
