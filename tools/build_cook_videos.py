#!/usr/bin/env python3
"""상위 30개 요리 '조리 과정' 짧은 영상(MP4)을 만든다.

  data/cook_video_sources.json  (원본 클립 + 자를 위치)
      -> assets/videos/{id}.mp4   (480x360 · 무음 · 6~7초 · 컷 4개)
      -> data/cook_videos.json    (앱이 읽는 목록: 파일·자막 단계·시각)

원본 클립은 Pexels 무료 라이선스 조리 영상과 Mixkit 무료 클립을 내려받아
.tmp_video/src, .tmp_video/mksrc 에 둔 것이다(빌드 산출물에는 들어가지 않는다).
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = os.path.join(ROOT, ".tmp_video")
SRC_DIRS = [os.path.join(TMP, "src"), os.path.join(TMP, "mksrc")]
OUT_DIR = os.path.join(ROOT, "assets", "videos")
SEG = 1.9          # 컷 하나 길이(초)
FADE = 0.25        # 컷 사이 겹침(초)
W, H = 480, 360

import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()


def clip_path(key):
    for d in SRC_DIRS:
        p = os.path.join(d, key + ".mp4")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(key)


def duration(path):
    out = subprocess.run([FF, "-i", path], capture_output=True, text=True).stderr
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("Duration:"):
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def build(rid, item, force=False):
    dst = os.path.join(OUT_DIR, rid + ".mp4")
    if os.path.exists(dst) and not force and os.path.getsize(dst) > 40000:
        return os.path.getsize(dst)
    cuts = item["cuts"]
    inputs, filters, starts = [], [], []
    for i, (key, frac) in enumerate(cuts):
        p = clip_path(key)
        d = duration(p)
        start = max(0.0, min(d - SEG - 0.1, d * frac))
        starts.append(round(start, 2))
        inputs += ["-ss", "%.2f" % start, "-t", "%.2f" % (SEG + 0.1), "-i", p]
        filters.append(
            "[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1,fps=25,eq=brightness=0.06:contrast=1.06:saturation=1.18,format=yuv420p[v%d]"
            % (i, W, H, W, H, i))
    chain, prev = [], "v0"
    for i in range(1, len(cuts)):
        off = i * (SEG - FADE)
        out = "x%d" % i
        chain.append("[%s][v%d]xfade=transition=fade:duration=%.2f:offset=%.2f[%s]"
                     % (prev, i, FADE, off, out))
        prev = out
    fc = ";".join(filters + chain)
    cmd = [FF, "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
        "-filter_complex", fc, "-map", "[%s]" % prev,
        "-t", "%.1f" % (len(cuts) * SEG - (len(cuts) - 1) * FADE - 0.05),
        "-an", "-c:v", "libx264", "-profile:v", "main", "-level", "3.1",
        "-preset", "veryfast", "-crf", "30", "-g", "50",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", rid, r.stderr[-400:])
        return 0
    return os.path.getsize(dst)


def main():
    force = "--force" in sys.argv
    src = json.load(open(os.path.join(ROOT, "data/cook_video_sources.json"), encoding="utf-8"))
    os.makedirs(OUT_DIR, exist_ok=True)
    out = {"credit": src["credit"], "items": {}}
    total = 0
    for rid, item in src["items"].items():
        size = build(rid, item, force)
        total += size
        ats = [round(i * (SEG - FADE), 2) for i in range(len(item["cuts"]))]
        out["items"][rid] = {
            "file": "assets/videos/%s.mp4" % rid,
            "dur": round(len(item["cuts"]) * SEG - (len(item["cuts"]) - 1) * FADE, 2),
            "steps": [{"t": t, "at": a} for t, a in zip(item["steps"], ats)],
        }
        print("%-20s %6.1fKB" % (rid, size / 1024))
    json.dump(out, open(os.path.join(ROOT, "data/cook_videos.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("total %.1fMB / %d개" % (total / 1024 / 1024, len(out["items"])))


if __name__ == "__main__":
    main()
