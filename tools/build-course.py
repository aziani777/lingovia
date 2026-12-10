#!/usr/bin/env python3
"""Copies the written courses (course/<native>-<target>/<LEVEL>.json) to assets/course/, compact, where the app reads them.
Usage: python3 tools/build-course.py     (run it after editing a course file; course/check.py must pass first)"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
n = 0
for pair in sorted(p for p in (root / 'course').iterdir() if p.is_dir() and '-' in p.name):
    out = root / 'assets' / 'course' / pair.name
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(pair.glob('*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        (out / f.name).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        n += 1
print('course files written:', n)
