#!/usr/bin/env python3
"""무료 번역 엔드포인트(clients5 구글 사전) 래퍼 + 캐시. 번역 파이프라인 전용."""
import json, os, time, urllib.parse, urllib.request

CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "translation_cache.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def load_cache():
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cache(c):
    tmp = CACHE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False)
    os.replace(tmp, CACHE_PATH)


def _get(qs, sl="en", tl="ko", tries=4):
    url = ("https://clients5.google.com/translate_a/t?client=dict-chrome-ex&sl=%s&tl=%s&" % (sl, tl)) + \
          "&".join("q=" + urllib.parse.quote(x) for x in qs)
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            raw = urllib.request.urlopen(req, timeout=40).read().decode("utf-8")
            out = json.loads(raw)
            if len(out) == len(qs):
                return out
            last = "len mismatch %d/%d" % (len(out), len(qs))
        except Exception as e:  # noqa
            last = repr(e)
        time.sleep(1.5 * (i + 1))
    raise RuntimeError("translate failed: %s" % last)


def translate_many(texts, cache, batch_chars=1800, log=None):
    """texts: list[str] (unique, not in cache). cache is updated in place."""
    todo = [t for t in texts if t not in cache]
    batches, cur, n = [], [], 0
    for t in todo:
        if cur and (n + len(t) > batch_chars or len(cur) >= 20):
            batches.append(cur); cur, n = [], 0
        cur.append(t); n += len(t) + 4
    if cur:
        batches.append(cur)
    done = 0
    for b in batches:
        out = _get(b)
        for src, dst in zip(b, out):
            if not (dst or "").strip():
                # 빈 응답은 한 건씩 다시 시도
                try:
                    dst = _get([src], tries=3)[0]
                except Exception:
                    dst = ""
            cache[src] = dst
        done += len(b)
        if log and done % 400 < len(b):
            log("  번역 %d/%d" % (done, len(todo)))
        time.sleep(0.4)
    save_cache(cache)
    return len(todo)
