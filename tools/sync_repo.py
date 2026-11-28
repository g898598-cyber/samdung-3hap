#!/usr/bin/env python3
"""apps/samdung-3hap → 배포 저장소(work/samdung-3hap-git) 동기화
   python3 tools/sync_repo.py [--dest /workspace/work/samdung-3hap-git]
"""
import os, shutil, sys, filecmp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = sys.argv[sys.argv.index("--dest") + 1] if "--dest" in sys.argv else "/workspace/work/samdung-3hap-git"

TOP_FILES = ["index.html", "privacy.html", "manifest.json", "sw.js", "README.md", "package.json",
             "capacitor.config.json", ".gitignore"]
DIRS = ["assets", "config", "tools", "ci", "data"]
DATA_SKIP = {"photo_candidates.json", "photo_picks.json", "photo_deep.json",
             "series_match.json", "commons_series.json"}
SKIP_PAT = (".cache", "__pycache__", ".DS_Store")


def copy_tree(src, dst):
    n = 0
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(SKIP_PAT)]
        rel = os.path.relpath(base, src)
        target = os.path.join(dst, rel) if rel != "." else dst
        os.makedirs(target, exist_ok=True)
        for f in files:
            if f.startswith(SKIP_PAT):
                continue
            if rel == "." and src.endswith("data") and f in DATA_SKIP:
                continue
            s, d = os.path.join(base, f), os.path.join(target, f)
            if os.path.exists(d) and filecmp.cmp(s, d, shallow=True):
                continue
            shutil.copy2(s, d)
            n += 1
    return n


def main():
    total = 0
    for f in TOP_FILES:
        s = os.path.join(ROOT, f)
        if not os.path.exists(s):
            continue
        d = os.path.join(DEST, f)
        if os.path.exists(d) and filecmp.cmp(s, d, shallow=True):
            continue
        shutil.copy2(s, d)
        total += 1
    for dname in DIRS:
        s = os.path.join(ROOT, dname)
        if os.path.isdir(s):
            total += copy_tree(s, os.path.join(DEST, dname))
    print("synced files:", total, "→", DEST)


if __name__ == "__main__":
    main()
