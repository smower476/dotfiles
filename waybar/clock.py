#!/usr/bin/env python3
"""Print time and a centered Monday-first calendar for Waybar."""

import calendar
from datetime import datetime
import json


PINK = "#FFC0FF"
CALENDAR = calendar.Calendar(firstweekday=calendar.MONDAY)
WEEKDAYS = "Mo Tu We Th Fr Sa Su"
WIDTH = len(WEEKDAYS)


def calendar_tooltip(now):
    title = f"{now.year} {calendar.month_name[now.month]}".center(WIDTH)
    lines = [f"<b>{title}</b>", WEEKDAYS]
    for week in CALENDAR.monthdayscalendar(now.year, now.month):
        cells = []
        for day in week:
            cell = f"{day:2}" if day else "  "
            if day == now.day:
                cell = (
                    f"<span background='{PINK}' foreground='#2d2d2d' "
                    f"weight='bold'>{cell}</span>"
                )
            cells.append(cell)
        lines.append(" ".join(cells))
    return "<tt>" + "\n".join(lines) + "</tt>"


def main():
    now = datetime.now().astimezone()
    print(json.dumps({
        "text": now.strftime("%H\n%M"),
        "tooltip": calendar_tooltip(now),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
