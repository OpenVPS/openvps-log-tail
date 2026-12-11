#!/usr/bin/env python3
"""openvps-log-tail: read or follow a log file with filters.

Pure Python 3, no dependencies. Like tail, with level filtering, a regex
filter, JSON output and log-rotation handling.

Usage:
  python3 log_tail.py /var/log/app.log --lines 50
  python3 log_tail.py /var/log/app.log --follow --level error
  python3 log_tail.py /var/log/app.log --lines 100 --grep 'timeout|refused' --json

--level keeps lines that contain that level name, so --level error matches
ERROR and error alike. --grep takes a regular expression, matched
case-insensitively unless you pass --case.
"""
import argparse
import json
import os
import re
import sys
import time

LEVELS = ("debug", "info", "warn", "warning", "error", "critical", "fatal", "trace")


def level_of(line):
    """Return the first known level name found in the line, or None."""
    low = line.lower()
    for level in ("critical", "fatal", "error", "warning", "warn", "info", "debug", "trace"):
        if level in low:
            return "warn" if level == "warning" else level
    return None


def matches(line, level, pattern):
    if level and level_of(line) != level:
        return False
    if pattern and not pattern.search(line):
        return False
    return True


def emit(line, path, number, as_json):
    line = line.rstrip("\n")
    if as_json:
        print(json.dumps({"file": path, "line": number, "level": level_of(line), "text": line}))
    else:
        print(line, flush=True)


def tail_lines(path, count, level, pattern, as_json):
    """Print the last `count` matching lines."""
    if count <= 0:
        return 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        keep = []
        for number, line in enumerate(f, 1):
            if matches(line, level, pattern):
                keep.append((number, line))
                if len(keep) > count:
                    keep.pop(0)
    for number, line in keep:
        emit(line, path, number, as_json)
    return len(keep)


def follow(path, level, pattern, as_json):
    """Follow the file, printing new matching lines, and survive rotation."""
    handle = open(path, "r", encoding="utf-8", errors="replace")
    handle.seek(0, os.SEEK_END)
    number = 0
    with open(path, "rb") as counter:
        for _ in counter:
            number += 1
    try:
        while True:
            line = handle.readline()
            if line:
                number += 1
                if matches(line, level, pattern):
                    emit(line, path, number, as_json)
                continue
            time.sleep(0.3)
            try:
                st = os.stat(path)
            except OSError:
                time.sleep(0.5)
                continue
            if st.st_ino != os.fstat(handle.fileno()).st_ino:
                # rotated: reopen the new file from the start
                handle.close()
                try:
                    handle = open(path, "r", encoding="utf-8", errors="replace")
                except OSError:
                    time.sleep(0.5)
                    handle = None
                number = 0
            elif st.st_size < handle.tell():
                handle.seek(0)  # truncated in place
    except KeyboardInterrupt:
        return 0
    finally:
        if handle:
            handle.close()


def main():
    ap = argparse.ArgumentParser(description="Read or follow a log file with filters")
    ap.add_argument("path", help="log file to read")
    ap.add_argument("--lines", type=int, default=20, help="how many matching lines to show first, default 20")
    ap.add_argument("--follow", action="store_true", help="keep printing new lines as they are written")
    ap.add_argument("--grep", help="regular expression the line must match")
    ap.add_argument("--case", action="store_true", help="make --grep case sensitive")
    ap.add_argument("--level", choices=LEVELS, help="only lines with this level")
    ap.add_argument("--json", action="store_true", help="one JSON object per line")
    a = ap.parse_args()

    pattern = None
    if a.grep:
        flags = 0 if a.case else re.IGNORECASE
        try:
            pattern = re.compile(a.grep, flags)
        except re.error as e:
            print("bad --grep pattern: %s" % e)
            return 2

    level = "warn" if a.level == "warning" else a.level

    if not os.path.exists(a.path):
        if not a.follow:
            print("no such file: %s" % a.path)
            return 2
        while not os.path.exists(a.path):
            time.sleep(0.5)

    try:
        tail_lines(a.path, a.lines, level, pattern, a.json)
    except OSError as e:
        print("cannot read %s: %s" % (a.path, e))
        return 2

    if a.follow:
        follow(a.path, level, pattern, a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
