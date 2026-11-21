#!/usr/bin/env python3
"""RAM usage in percent and decimal GB for Waybar."""
import json


values = {}
with open('/proc/meminfo', encoding='ascii') as meminfo:
    for line in meminfo:
        key, value, *_ = line.split()
        values[key.rstrip(':')] = int(value)

total = values['MemTotal']
used = total - values['MemAvailable']
percentage = round(100 * used / total)
gigabytes = used * 1024 / 1_000_000_000
print(json.dumps({
    'text': f'{percentage}%',
    'tooltip': f'RAM used: {gigabytes:.1f} GB',
}))
