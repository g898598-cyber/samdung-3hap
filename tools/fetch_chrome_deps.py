#!/usr/bin/env python3
"""헤드리스 크로미움 실행에 필요한 라이브러리를 Ubuntu noble 저장소에서 받아
   /workspace/.local/chromedeps 에 풀어 두는 스크립트 (root 불필요)."""
import gzip, io, os, sys, urllib.request, lzma, tarfile, shutil

BASE = "http://archive.ubuntu.com/ubuntu"
DEST = "/workspace/.local/chromedeps"
CACHE = "/workspace/.tmp/deb"

PKGS = ["libnspr4", "libnss3", "libxcomposite1", "libxdamage1", "libxfixes3", "libxrandr2",
        "libasound2t64", "libatk1.0-0t64", "libatk-bridge2.0-0t64", "libatspi2.0-0t64",
        "libdbus-1-3", "libxkbcommon0", "libglib2.0-0t64", "libcups2t64", "libxext6", "libxi6",
        "libxtst6", "libpango-1.0-0", "libcairo2", "libexpat1", "libudev1", "libxcb1", "libxrender1"]


def index(suite, comp):
    url = "%s/dists/%s/%s/binary-amd64/Packages.gz" % (BASE, suite, comp)
    with urllib.request.urlopen(url, timeout=60) as r:
        data = gzip.decompress(r.read()).decode("utf-8", "ignore")
    out = {}
    for block in data.split("\n\n"):
        if not block.strip():
            continue
        f = {}
        for line in block.split("\n"):
            if line.startswith(" ") or ":" not in line:
                continue
            k, v = line.split(":", 1)
            f[k.strip()] = v.strip()
        if "Package" in f and "Filename" in f:
            out.setdefault(f["Package"], []).append(f)
    return out


def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return path
    with urllib.request.urlopen(url, timeout=120) as r, open(path, "wb") as f:
        shutil.copyfileobj(r, f)
    return path


def extract(deb, dest):
    import struct
    with open(deb, "rb") as f:
        assert f.read(8) == b"!<arch>\n"
        while True:
            hdr = f.read(60)
            if len(hdr) < 60:
                break
            name = hdr[0:16].decode().strip()
            size = int(hdr[48:58].decode().strip())
            data = f.read(size)
            if size % 2:
                f.read(1)
            if name.startswith("data.tar"):
                if name.endswith(".xz"):
                    raw = lzma.decompress(data)
                elif name.endswith(".zst"):
                    import zstandard
                    raw = zstandard.ZstdDecompressor().decompress(data, max_output_size=200 * 1024 * 1024)
                else:
                    raw = gzip.decompress(data)
                with tarfile.open(fileobj=io.BytesIO(raw)) as t:
                    t.extractall(dest, filter="data")
                return True
    return False


def main():
    os.makedirs(DEST, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    idx = {}
    for comp in ("main", "universe"):
        try:
            idx.update(index("noble", comp))
        except Exception as e:
            print("index fail", comp, e)
    got = []
    for p in PKGS:
        cands = idx.get(p) or []
        if not cands:
            print("skip (not in index):", p)
            continue
        c = cands[0]
        url = BASE + "/" + c["Filename"]
        path = os.path.join(CACHE, os.path.basename(c["Filename"]))
        try:
            fetch(url, path)
            extract(path, DEST)
            got.append(p)
        except Exception as e:
            print("fail", p, e)
    print("extracted:", len(got), "packages ->", DEST)
    libdir = os.path.join(DEST, "usr/lib/x86_64-linux-gnu")
    print("libs:", len(os.listdir(libdir)) if os.path.isdir(libdir) else 0)


if __name__ == "__main__":
    main()
