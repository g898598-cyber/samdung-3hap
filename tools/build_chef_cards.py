#!/usr/bin/env python3
"""삼둥3합 · 3인 통합 한 장 레시피(v5) 데이터 생성기

data/recipes.json + data/youtube_links.json 을 읽어
  · 실명(류수영·정종철)·'어남선생' 표기를 '어남요리'/'옥주부'로 바꾸고
  · 모든 메뉴에 3인 카드(01 추추 · 02 뚝딱이 · 03 어남요리)의
    팁 2가지 · 5단계 조리순서 · (재료는 원본에서 실시간 계산) 을 만들어
data/chef_cards.json 에 저장한다.

카드 문안은 원문(레시피 단계 설명·인물별 팁)만으로 만들며,
없는 조리 단계를 새로 지어내지 않는다. 단계가 5개보다 적으면 쉼표·연결어
경계에서만 나누고, 그래도 5개가 안 되면 원문 단계 수를 그대로 둔다.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECIPES = os.path.join(ROOT, "data/recipes.json")
YT = os.path.join(ROOT, "data/youtube_links.json")
OUT = os.path.join(ROOT, "data/chef_cards.json")

NAME_MAP = [
    ("어남선생 류수영", "어남요리"),
    ("어남선생", "어남요리"),
    ("류수영", "어남요리"),
    ("류 선생", "어남요리"),
    ("옥주부(정종철)", "옥주부"),
    ("옥주부 정종철", "살림왕 옥주부"),
    ("정종철", "옥주부"),
]


def clean(t):
    if not isinstance(t, str):
        return t
    out = t
    for a, b in NAME_MAP:
        out = out.replace(a, b)
    return out


def clean_obj(o):
    if isinstance(o, str):
        return clean(o)
    if isinstance(o, list):
        return [clean_obj(x) for x in o]
    if isinstance(o, dict):
        return {k: clean_obj(v) for k, v in o.items()}
    return o


# ── 팁 다듬기 ───────────────────────────────────────────────
HEAT = ["센 불", "중불", "중간 불", "약불", "약한 불", "강불", "불을 끄고", "불 끄고", "불을 낮추고", "불을 올리고"]
KEYWORDS = [
    "손대지 않기", "뚜껑 덮", "뚜껑을 덮", "숟가락 계량", "키친타월", "핏물", "물기", "밑간",
    "여열", "노릇", "잡내", "불향", "찬물", "끓는 물", "식초물", "마지막에", "먼저", "바로",
    "한 번에", "단숨에", "미리", "식힌", "데친", "헹궈", "불을 끈", "기름 두", "소금 간",
]
ACTIONS = ["볶습니다", "끓입니다", "졸입니다", "굽습니다", "데칩니다", "헹굽니다", "섞습니다", "부칩니다",
           "썹니다", "넣습니다", "올립니다", "뿌립니다", "익힙니다", "빼줍니다", "풉니다", "맞춥니다",
           "마무리합니다", "담습니다", "펼칩니다", "누릅니다", "두릅니다"]
UNIT = "kg|mL|ml|cc|L|g|컵|큰술|작은술|티스푼|스푼|개|쪽|대|장|모|줌|알|마리|통|봉|캔|팩|조각|인분|분|초|시간|도|cm|%|T|t"
QTY_RE = re.compile(r"[0-9][0-9,]*(?:\.[0-9]+)?(?:\s*[~/∼-]\s*[0-9][0-9,]*(?:\.[0-9]+)?)?\s*(?:%s)(?![가-힣])" % UNIT)


def find_keys(text, limit=2):
    """문장에서 빨갛게 표시할 핵심어(양·시간·불 세기·중요 동작)를 앞에서부터 고른다."""
    cands = []
    for m in QTY_RE.finditer(text):
        cands.append((m.start(), m.end(), m.group(0).strip()))
    for w in HEAT + KEYWORDS:
        for m in re.finditer(re.escape(w), text):
            cands.append((m.start(), m.end(), w))
    if not cands:
        for w in ACTIONS:
            for m in re.finditer(re.escape(w), text):
                cands.append((m.start(), m.end(), w))
    if not cands:
        words = text.split()
        tail = " ".join(words[-2:]) if len(words) >= 2 else (words[-1] if words else "")
        if tail and len(tail) <= 14:
            cands.append((text.rfind(tail), text.rfind(tail) + len(tail), tail))
    cands.sort(key=lambda c: (c[0], -(c[1] - c[0])))
    out, taken = [], []
    for s, e, w in cands:
        if any(not (e <= s2 or s >= e2) for s2, e2 in taken):
            continue
        taken.append((s, e))
        out.append(w)
        if len(out) >= limit:
            break
    return out


def strip_end(t):
    t = t.strip()
    t = re.sub(r"[ \t\u00a0]+", " ", t)
    t = re.sub(r"\n{2,}", "\n", t)
    return t.rstrip(".。!?·").strip()


def clip(text, limit):
    """낱말 경계에서 limit 자 이내로 자른다 (말줄임표 없이)."""
    text = strip_end(text)
    if len(text) <= limit:
        return text
    cut = text[:limit]
    if " " in cut:
        cut = cut[: cut.rfind(" ")]
    cut = cut.strip(" ,·")
    return cut or text[:limit]


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", strip_end(text)) if s.strip()]


SPLIT_RE = re.compile(r"(,\s+|며\s+|고\s+)")
TIP_SPLIT_RE = re.compile(r"(,\s+|면\s+|야\s+|며\s+|고\s+|지만\s+)")


def split_clause(text, wide=False):
    """쉼표·연결어에서만 두 토막으로 나눈다. (문장을 지어내지 않음)
    wide=True 는 팁 문장용 — '…면 / …야' 같은 조건절에서 나눠도 읽힌다.
    두 토막이 가장 고르게 나뉘는 경계를 고른다."""
    text = strip_end(text)
    best = None
    for m in (TIP_SPLIT_RE if wide else SPLIT_RE).finditer(text):
        a, b = text[:m.end()].strip(" ,"), text[m.end():].strip()
        if len(a) < (20 if (not wide and a.strip().endswith("고")) else 6) or len(b) < 8:
            continue
        score = max(len(a), len(b))
        if best is None or score < best[0]:
            best = (score, a, b)
    if not best:
        return None
    return best[1], best[2]


GENERIC = {
    "chuchu": "센 불에 한 번에 볶아야 불맛",
    "ttakdaki": "재료 손질은 한 번에 모아두기",
    "eonam": "숟가락 계량만 기억하면 끝",
}


def make_tips(r, chef):
    tips = (r.get("tips") or {})
    src = tips.get(chef)
    if not src and chef == "okjubu":
        src = tips.get("okjubu")
    out = []
    if src:
        sents = sentences(src)
        if len(sents) >= 2:
            out = [sents[0], sents[1]]
        else:
            sp = split_clause(strip_end(sents[0] if sents else src), wide=True)
            out = list(sp) if sp else [strip_end(sents[0] if sents else src)]
    if not out:
        src = r.get("handling") or ""
        sents = sentences(src)
        if sents:
            sp = split_clause(sents[0])
            out = list(sp) if sp else [sents[0]]
    # 그래도 두 번째 팁이 없을 때만 이 요리의 '손질 팁'(handling)에서 한 토막을 가져온다
    if len(out) < 2 and r.get("handling"):
        for s in sentences(r["handling"]):
            sp = split_clause(s, wide=True)
            if sp and len(sp[1]) >= 8:
                out.append(sp[1])
                break
    out = [strip_end(x) for x in out if strip_end(x)]
    out = [(x if len(x) <= 48 else clip(x, 48)) for x in out]
    if not out:
        out = [GENERIC.get(chef, "한 번에 끝내는 집밥 비법")]
    return [(t, find_keys(t, 2)) for t in out[:2]]


# ── 단계 묶기 ──────────────────────────────────────────────
def step_text(s):
    d = strip_end(s.get("desc") or "")
    sents = sentences(d)
    if len(sents) > 1:
        # 설명문(잡내의 8할…)보다 조리 지시문을 남긴다
        keep = [x for x in sents if re.search(r"(하세요|합니다|습니다|주세요|해요|둡니다|냅니다|줍니다|씁니다|넣습니다|볶습니다|끓입니다|빼줍니다|섞습니다|덮습니다|맞춥니다|제거합니다|살립니다|풀어|지집니다|익힙니다|두릅니다|올립니다|썰|자릅니다|데칩니다|헹굽니다|바릅니다|부칩니다|싸줍니다|누릅니다|펼칩니다|놓습니다|담습니다|비빕니다|무칩니다|찍습니다|짓습니다|빚습니다|굽습니다|튀깁니다|발라|돌립니다|올려|내립니다|식힙니다|떼고|냅니다)", x)]
        d = "\n".join(keep) if keep else sents[0]
    return strip_end(d)


def group_steps(texts, target=5, mode=0):
    """원문 단계 문장들을 target개 묶음으로 만든다.
    mode 0: 앞쪽 준비 단계를 그대로 두고 뒤에서 묶음
    mode 1: 앞쪽을 먼저 묶음 (초간단형)
    mode 2: 가운데를 묶음 (원팬형)"""
    items = list(texts)
    # 1) 많으면 이웃끼리 묶는다
    while len(items) > target:
        pairs = []
        for i in range(len(items) - 1):
            pairs.append((len(items[i]) + len(items[i + 1]), i))
        if mode == 1:
            pairs.sort(key=lambda p: (p[1], p[0]))
        elif mode == 2:
            mid = len(items) / 2
            pairs.sort(key=lambda p: (abs(p[1] - mid), p[0]))
        else:
            pairs.sort(key=lambda p: (abs(p[1] - (len(items) - 1)), p[0]))
        _, i = pairs[0]
        items[i:i + 2] = [items[i].rstrip(" .") + "\n" + items[i + 1]]
    # 2) 적으면 쉼표·연결어에서 나눈다
    guard = 0
    while len(items) < target and guard < 12:
        guard += 1
        order = sorted(range(len(items)), key=lambda i: -len(items[i]))
        if mode == 1:
            order = order[::-1]
        done = False
        for i in order:
            sp = split_clause(items[i])
            if sp:
                items[i:i + 1] = [sp[0], sp[1]]
                done = True
                break
        if not done:
            break
    return items


def main():
    data = json.load(open(RECIPES, encoding="utf-8"))
    yt = json.load(open(YT, encoding="utf-8"))

    # 1) 표기 정리 (실명 제거)
    data = clean_obj(data)
    yt = clean_obj(yt)
    p = data["people"]
    p["eonam"].update({"name": "어남요리", "short": "어남요리",
                       "desc": "편스토랑에서 검증한 '평생 레시피'. 계량과 비율이 확실한 맛."})
    p["ttakdaki"].update({"name": "1분요리 뚝딱이형", "short": "뚝딱이"})
    p["chuchu"].update({"name": "추추의 한끼식사", "short": "추추"})
    p["okjubu"].update({"name": "살림왕 옥주부", "short": "옥주부"})
    data["meta"]["subtitle"] = "추추 · 뚝딱이 · 어남요리, 세 사람의 한 끼를 한 그릇에"

    cards_out = {}
    stat = {"exact5": 0, "less5": 0, "more": 0, "madeup": 0}
    recipes = data["recipes"]
    for r in recipes:
        texts = [step_text(s) for s in (r.get("steps") or []) if step_text(s)]
        if not texts:
            continue
        base_time = r.get("time") or 20
        specs = [
            ("chuchu", 0, base_time),
            ("ttakdaki", 1, max(5, int(round(base_time * 0.5 / 5.0)) * 5)),
            ("eonam", 2, max(5, int(round(base_time * 0.7 / 5.0)) * 5)),
        ]
        cards = []
        for chef, mode, t in specs:
            # 2026-12-09 #42881 · 조리 순서 줄 수는 원문 그대로 (4~7줄 자유)
            g = [strip_end(x) for x in texts]
            stat["exact5" if len(g) == 5 else "less5"] += 1
            steps = []
            for s2 in g:
                steps.append({"t": s2, "k": find_keys(s2, 2)})
            tips = make_tips(r, chef)
            cards.append({
                "k": chef,
                "name": p[chef]["short"],
                "sub": p[chef]["name"] if chef != "eonam" else "편스토랑 · 10분 원팬 집밥",
                "time": "약 %d분" % t,
                "tips": [{"t": a, "k": k} for a, k in tips],
                "steps": steps,
            })
        cards_out[r["id"]] = {"lead": "같은 한 접시, 세 사람의 방식이 이렇게 달라요", "cards": cards}

    # 제육볶음 · 확정 시안(v4) 문안은 그대로 고정한다
    cards_out["jeyuk"] = {
        "lead": "같은 한 접시, 세 사람의 방식이 이렇게 달라요",
        "cards": [
            {"k": "chuchu", "name": "추추", "sub": "추추의 한끼식사", "time": "약 30분",
             "tips": [{"t": "물기 꾹 빼야 잡내 ZERO", "k": ["잡내 ZERO"]},
                      {"t": "참기름은 불 끄고 마지막에", "k": ["불 끄고", "마지막에"]}],
             "steps": [
                 {"t": "고기 물기를 키친타월로 꾹 눌러 빼기", "k": ["키친타월"]},
                 {"t": "양념 2/3만 풀어 10분간 밑간해 두기", "k": ["2/3", "10분간"]},
                 {"t": "센 불로 팬을 달군 뒤 고기 펼쳐 2분", "k": ["센 불", "2분"]},
                 {"t": "뒤집어 1분, 양파·마늘·남은 양념 볶기", "k": ["1분"]},
                 {"t": "불 끄고 대파·참기름 넣어 마무리하기", "k": ["불 끄고"]}]},
            {"k": "ttakdaki", "name": "뚝딱이", "sub": "1분요리 뚝딱이형", "time": "약 15분",
             "tips": [{"t": "넣자마자 2분간 손대지 않기", "k": ["2분간", "손대지 않기"]},
                      {"t": "양념은 마지막에 부어 섞기", "k": ["마지막에"]}],
             "steps": [
                 {"t": "양념은 한 볼에 숟가락으로 단숨에 풀기", "k": ["숟가락"]},
                 {"t": "센 불 팬에 고기 넣고 2분간 손대지 않기", "k": ["센 불", "2분간"]},
                 {"t": "한 면이 지져지면 뒤집어 1분 더 지지기", "k": ["1분"]},
                 {"t": "양파 넣고 2분 볶은 뒤 양념 부어 섞기", "k": ["2분"]},
                 {"t": "불 끄고 대파 넣어 여열로 향 살리기", "k": ["불 끄고", "여열"]}]},
            {"k": "eonam", "name": "어남요리", "sub": "편스토랑 · 10분 원팬 집밥", "time": "약 10분",
             "tips": [{"t": "숟가락 계량만 기억하면 끝", "k": ["숟가락 계량"]},
                      {"t": "뚜껑 덮어 중불 5분이 비법", "k": ["중불 5분"]}],             "steps": [
                 {"t": "고추장·간장·설탕·맛술을 숟가락으로 계량", "k": ["숟가락"]},
                 {"t": "팬에 고기·양파·마늘 깔고 양념·배즙 붓기", "k": ["양념"]},
                 {"t": "센 불에서 3분, 뒤집개로 고루 섞어 주기", "k": ["센 불", "3분"]},
                 {"t": "뚜껑 덮고 중불에서 5분, 양념이 배게", "k": ["중불", "5분"]},
                 {"t": "뚜껑 열고 센 불 1분, 대파 넣어 마무리", "k": ["센 불", "1분"]}]},
        ],
    }

    json.dump({"meta": {"version": "v5", "updated": "2026-12-09", "target_steps": 5},
               "cards": cards_out}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    json.dump(data, open(RECIPES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(yt, open(YT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("cards:", len(cards_out), stat)
    print("→", OUT)


if __name__ == "__main__":
    main()
