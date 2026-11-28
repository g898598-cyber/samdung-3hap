#!/usr/bin/env python3
"""커먼즈 'Korean cuisine' 계열 전문 촬영 시리즈 목록 캐시
   python3 tools/commons_series.py
"""
import json, os, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "samdung-3hap/1.2 (recipe app; g898598@gmail.com)"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PREFIXES = ["Korean cuisine", "Korean.cuisine", "Korean stew", "Korean soup", "Korean noodles",
            "Korean barbeque", "Korean pancake", "Korean snacks", "Korean side dishes",
            "Korean food", "Korean.food", "Korean dishes", "Korean dessert", "Korean rice"]


def api(params, tries=5):
    for i in range(tries):
        p = dict(params)
        p["format"] = "json"
        p["formatversion"] = "2"
        url = API + "?" + urllib.parse.urlencode(p)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            wait = 2 + i * 4
            print("  retry", i, e, "wait", wait)
            time.sleep(wait)
    return {}


def main():
    out = {}
    for prefix in PREFIXES:
        cont = {}
        n0 = len(out)
        while True:
            p = {"action": "query", "list": "allimages", "aiprefix": prefix,
                 "ailimit": "500", "aiprop": "url|size"}
            p.update(cont)
            d = api(p)
            for im in (d.get("query") or {}).get("allimages", []):
                out[im["name"]] = {"w": im.get("width"), "h": im.get("height"), "url": im.get("url")}
            if "continue" in d:
                cont = d["continue"]
                time.sleep(0.6)
            else:
                break
            time.sleep(0.6)
        print(prefix, "+", len(out) - n0, "total", len(out), flush=True)
        time.sleep(0.8)
    json.dump(out, open(os.path.join(ROOT, "data/commons_series.json"), "w"), ensure_ascii=False)
    print("saved", len(out))


if __name__ == "__main__":
    main()
