#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""배포 저장소(work/samdung-3hap-git) → 앱 소스(apps/samdung-3hap) 역동기화
   tools/sync_repo.py 는 apps → repo 방향이라, repo 에서 고친 파일을 AAB 빌드 전에 맞춘다.

   python3 tools/sync_back.py [--dry]
"""
import filecmp
import os
import shutil
import sys

SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = '/workspace/apps/samdung-3hap'
DRY = '--dry' in sys.argv

TOP = ["index.html", "privacy.html", "manifest.json", "sw.js", "README.md", "package.json",
       "capacitor.config.json", ".gitignore"]
DIRS = ["assets", "config", "tools", "ci", "data"]
SKIP_DIR = (".cache", ".tmp", "node_modules", "__pycache__", ".git", "www", "android",
            "shots_", ".DS_Store", "backup_before")


def ok(rel):
    return not any(x in rel for x in SKIP_DIR)


def main():
    n = 0
    for f in TOP:
        s = os.path.join(SRC, f)
        d = os.path.join(DEST, f)
        if not os.path.exists(s):
            continue
        if os.path.exists(d) and filecmp.cmp(s, d, shallow=True):
            continue
        print(('  ' if DRY else 'copy ') + f)
        if not DRY:
            shutil.copy2(s, d)
        n += 1
    for dname in DIRS:
        base = os.path.join(SRC, dname)
        for b, dirs, files in os.walk(base):
            dirs[:] = [x for x in dirs if ok(x)]
            rel = os.path.relpath(b, SRC)
            tdir = os.path.join(DEST, rel)
            if not DRY:
                os.makedirs(tdir, exist_ok=True)
            for f in files:
                if f.startswith(('.cache', '.DS_Store')) or not ok(f):
                    continue
                s = os.path.join(b, f)
                d = os.path.join(tdir, f)
                if os.path.exists(d) and filecmp.cmp(s, d, shallow=True):
                    continue
                if not DRY:
                    shutil.copy2(s, d)
                n += 1
    print(('(dry) ' if DRY else '') + 'synced %d files → %s' % (n, DEST))


if __name__ == '__main__':
    main()
