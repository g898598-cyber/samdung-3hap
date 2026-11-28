#!/usr/bin/env python3
"""식품안전나라 '조리식품의 레시피' 공개 화면을 수집해 캐시한다.

- 목록: /portal/cookrcp/searchRcpInfoList.do?show_cnt=16&start_idx=N  (JSON, 총 1,156건)
- 상세: /portal/cookrcp/cookrcpInfoDtl.do?...&rcp_seq=SEQ  (재료·만드는 법·저감 TIP·영양성분)

인증키 없이 공개된 화면이므로, 앱에는 미리 받아 둔 결과만 넣는다(실행 중 외부 요청 없음).
사용:  python3 tools/fetch_foodsafety_pages.py [--budget 240]
       (중간에 멈춰도 .cache_fs/ 에 이어서 받는다)
"""
import json, os, re, sys, time, urllib.request, html
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache_fs")
DETAIL = os.path.join(CACHE, "detail")
os.makedirs(DETAIL, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BASE = "https://www.foodsafetykorea.go.kr"
LIST = BASE + "/portal/cookrcp/searchRcpInfoList.do?show_cnt=%d&start_idx=%d"
DTL = BASE + "/portal/cookrcp/cookrcpInfoDtl.do?menu_grp=MENU_NEW03&menu_no=3608&rcp_seq=%s"

TAG = re.compile(r"<[^>]+>")


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", errors="ignore")
        except Exception as e:
            if a == 2:
                return None
            time.sleep(0.8 * (a + 1))


def txt(s):
    s = TAG.sub(" ", s or "")
    s = html.unescape(s)
    s = s.replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


def get_list():
    path = os.path.join(CACHE, "list.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    rows, total = [], None
    # show_cnt 를 크게 주면 한 번에 전부 돌려준다(페이지 이동은 80건까지만 허용됨)
    raw = get(LIST % (1200, 1))
    if raw:
        d = json.loads(raw)
        total = int(d.get("total_cnt") or 0)
        rows = d.get("rcpInfoList") or []
    json.dump({"total": total, "rows": rows}, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    print("목록 수집:", len(rows), "/", total)
    return {"total": total, "rows": rows}


def parse_detail(raw):
    out = {"ingredients": "", "steps": [], "tip": "", "nutrition": {}}
    if not raw:
        return out
    # 재료
    i = raw.find("재료")
    if i > -1:
        seg = raw[i:i + 4000]
        m = re.search(r"<div[^>]*>(.*?)</div>", seg, re.S)
        if m:
            out["ingredients"] = txt(m.group(1))
    # 만드는 법
    for m in re.finditer(r'<div class="make-des">(.*?)</div>', raw, re.S):
        v = txt(m.group(1))
        if len(v) >= 4:
            out["steps"].append(v)
    # 저감 조리법 TIP
    m = re.search(r"저감 조리법 Tip</h2>\s*<div>(.*?)</div>", raw, re.S)
    if m:
        out["tip"] = txt(m.group(1)).strip("• ").strip()
    # 영양성분
    m = re.search(r"<tbody>(.*?)</tbody>", raw, re.S)
    if m:
        cells = [txt(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), re.S)]
        keys = ["kcal", "car", "pro", "fat", "na"]
        for k, v in zip(keys, cells):
            out["nutrition"][k] = v
    return out


def fetch_one(seq):
    path = os.path.join(DETAIL, "%s.json" % seq)
    if os.path.exists(path):
        return
    raw = get(DTL % seq)
    data = parse_detail(raw)
    data["seq"] = seq
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False)


def main():
    budget = 240
    if "--budget" in sys.argv:
        budget = int(sys.argv[sys.argv.index("--budget") + 1])
    lst = get_list()
    seqs = [str(r["rcp_seq"]) for r in lst["rows"]]
    todo = [s for s in seqs if not os.path.exists(os.path.join(DETAIL, "%s.json" % s))]
    print("상세 대상:", len(todo), "완료:", len(seqs) - len(todo))
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as ex:
        for _ in ex.map(fetch_one, todo):
            if time.time() - t0 > budget:
                break
    done = len([s for s in seqs if os.path.exists(os.path.join(DETAIL, "%s.json" % s))])
    print("이번 실행 후 상세 캐시:", done, "/", len(seqs), " 경과 %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
