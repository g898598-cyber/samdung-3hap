#!/usr/bin/env python3
"""data/chef_cards.json(3인 카드) + data/recipes.json → data/combo_cards.json (v4 · 한 장 레시피)

2026-12-21 전상숙 님 확정 시안(`시안_삼둥3합_지코바치킨_손글씨최종_20261221.png`) 구조.
  · 흰 카드 1장 안에 `재료` · `양념` · `조리 순서` 딱 3칸
  · 재료·양념은 ` · `로 이어 한 줄씩 흐르게, 큰술→T · 작은술→t
  · 숫자만 빨강(#CD2D2D), 단위는 검정 (화면·PNG 가 같은 model() 으로 그림)
  · 진짜 특별한 비법에만 2~3글자 약칭 괄호 (한 메뉴 최대 3명) — 기본 재료에는 괄호 0개
  · 없는 재료·단계를 지어내지 않는다 (기존 recipes·chef_cards 데이터만 사용)

  python3 tools/build_combo_cards.py
"""
import json
import os
import re
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHEF = os.path.join(ROOT, "data/chef_cards.json")
RECIPES = os.path.join(ROOT, "data/recipes.json")
OUT = os.path.join(ROOT, "data/combo_cards.json")

# 3인 약칭 (2글자) — 괄호 안에만 쓴다
ABBR = {"chuchu": "추추", "ttakdaki": "뚝딱", "eonam": "어남"}

# 당연한 기본 재료 — 괄호를 절대 붙이지 않는다
BASIC = set("""
떡 떡사리 대파 청양고추 진간장 다진마늘 간장 양파 마늘 통마늘 소금 설탕 물 후추 후춧가루
참기름 식용유 깨 통깨 고춧가루 고추장 된장 맛술 물엿 미림 생강 당근 무 두부 달걀 계란 배
버터 밀가루 전분 실파 쪽파 파 호박 감자 양배추 배추 김치 밥 면 소면 쌀 만능간장 굴소스
""".split())

# 이름 표기 정리
NAME_FIX = {
    "다진 마늘": "다진마늘", "다진 생강": "다진생강", "고운 고춧가루": "고운고춧가루",
    "청양 고추": "청양고추", "닭 정육": "닭정육", "떡 사리": "떡사리",
    "돼지고기 앞다리살": "돼지고기앞다리살", "대 패치": "대패치",
}

STOP = set("""
있습니다 있고 합니다 입니다 됩니다 넣으면 넣고 두면 때 것 수 더 좀 잘 안 못 요 니다 습니
하면 해요 돼요 납니다 줍니다 주세요 있어요 없어요 그냥 아주 매우 진짜 완전 정말 가장 먼저
마지막 정도 반 약간 이거 저거 그것 이것 그리고 하지만 그래서 때문 위해 통해 대로 부터 까지
""".split())


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def fix_units(s):
    s = re.sub(r"\s*작은술", "t", s)
    s = re.sub(r"\s*큰술", "T", s)
    return s


def fix_name(n):
    n = clean(n)
    return NAME_FIX.get(n, n)


def norm_word(w):
    return w.strip(".,·()[]!?~").strip()


def tip_text(card):
    return " ".join(clean(t.get("t") if isinstance(t, dict) else t) for t in (card.get("tips") or []))


def tip_words(text):
    ws = [norm_word(w) for w in re.split(r"[^0-9A-Za-z가-힣]+", text or "")]
    return [w for w in ws if len(w) >= 2 and w not in STOP]


def longest_common(tip, step):
    """tip 과 step 사이 가장 긴 공통 글자 덩어리 (2글자 이상)"""
    if not tip or not step:
        return ""
    sm = SequenceMatcher(None, tip, step, autojunk=False)
    m = sm.find_longest_match(0, len(tip), 0, len(step))
    frag = tip[m.a:m.a + m.size]
    frag = clean(frag)
    if len(frag) < 2 or not re.search(r"[가-힣A-Za-z0-9]", frag):
        return ""
    return frag


def expand_word(step, i, j):
    """step 안의 조각 [i,j) 를 낱말 경계(공백·가운뎃점·문장부호)까지 넓힌다 — 낱말 중간에 괄호가 끼지 않게."""
    bnd = " \t·,.;:!?()[]\n"
    a = i
    while a > 0 and step[a - 1] not in bnd:
        a -= 1
    b = j
    while b < len(step) and step[b] not in bnd:
        b += 1
    return step[a:b].strip(), a


def step_anchor(tip, step):
    """step 안에서 괄호를 붙일 자리(낱말 통째). 기본 재료 하나뿐이면 빈 문자열."""
    frag = longest_common(tip, step)
    if not frag:
        return ""
    i = step.find(frag)
    if i < 0:
        return ""
    word, _ = expand_word(step, i, i + len(frag))
    if not word or len(word) > 24:
        return ""
    core = re.sub(r"(은|는|이|가|을|를|에|도|와|과|로|으로)$", "", word)
    if len(core) < 2 or core in BASIC:
        return ""
    if core in STOP or word in STOP:
        return ""
    if word in ("번", "번만", "한", "한번", "때까지", "않기", "조금", "대로", "뿐", "수", "것", "모양", "정도", "느낌"):
        return ""
    return word


def add_note_step(text, anchor, abbr):
    i = text.find(anchor)
    if i < 0:
        return text
    j = i + len(anchor)
    return text[:j] + "(" + abbr + ")" + text[j:]


def build_steps(rid, cards, base_steps):
    """조리 단계 + 비법 괄호 (사람별 최대 1개, 한 단계에 1개, 최대 3명)"""
    steps = []
    for s in base_steps:
        t = clean(fix_units(s.get("t") if isinstance(s, dict) else s))
        t = t.replace("\n", " ")
        t = re.sub(r"\s+", " ", t).strip()
        steps.append({"t": t})

    used = set()
    for ci, card in enumerate(cards[:3]):
        k = card.get("k") or ""
        abbr = ABBR.get(k)
        if not abbr:
            continue
        tip = tip_text(card)
        tw = tip_words(tip)
        if not tw:
            continue
        best_j, best_score, best_anchor = -1, 0, ""
        for j, st in enumerate(steps):
            if "(" in st["t"]:
                continue
            sc = 0
            for w in tw:
                if w in st["t"]:
                    sc += 2
                elif len(w) >= 3 and w[:2] in st["t"]:
                    sc += 1
            anc = step_anchor(tip, st["t"])
            if anc:
                sc += 3 + min(len(anc), 6)
            if sc > best_score:
                best_j, best_score, best_anchor = j, sc, anc
        if best_j < 0 or best_score < 4:
            continue
        st = steps[best_j]
        if best_anchor and best_anchor in st["t"] and ("(" + abbr + ")") not in st["t"]:
            st["t"] = add_note_step(st["t"], best_anchor, abbr)
            used.add(abbr)
        elif best_score >= 8 and ("(" + abbr + ")") not in st["t"]:
            # 붙일 낱말이 없으면 문장 끝에 괄호 (마침표 앞)
            t = st["t"]
            m = re.search(r"([.!?]?)$", t)
            st["t"] = t[:m.start()].rstrip() + "(" + abbr + ")" + (m.group(1) or "")
            used.add(abbr)
    return steps


def build_ings(r, cards):
    ing = r.get("ingredients") or {}
    main = []
    sauce = []
    seen = set()

    def row(x):
        n = fix_name(x.get("n"))
        q = x.get("q")
        u = x.get("u")
        if u == "큰술":
            u = "T"
        elif u == "작은술":
            u = "t"
        return {"n": n, "q": q, "u": u}

    for x in ing.get("main") or []:
        it = row(x)
        if it["n"] in seen:
            continue
        seen.add(it["n"])
        main.append(it)
    for x in ing.get("sauce") or []:
        it = row(x)
        if it["n"] in seen:
            continue
        seen.add(it["n"])
        sauce.append(it)

    # 재료 괄호 — 기본 재료가 아니면서 그 사람 팁이 이름을 직접 언급할 때만 (사람당 1개)
    notes_used = set()
    for card in cards[:3]:
        abbr = ABBR.get(card.get("k") or "")
        tip = tip_text(card)
        if not abbr or not tip:
            continue
        for arr in (main, sauce):
            for it in arr:
                if it.get("note") or it["n"] in BASIC or len(it["n"]) < 2:
                    continue
                if it["n"] in tip and abbr not in notes_used:
                    it["note"] = abbr
                    notes_used.add(abbr)
                    break
    return main, sauce


# ── 지코바 치킨 — 2026-12-21 대표님 확정 시안 문안 그대로 ────────────────
JIKOBA = {
    "title": "지코바 치킨",
    "time": 30,
    "diff": "쉬움",
    "base": 2,
    "top": 3,
    "ing": [
        {"n": "닭정육", "q": "500~600", "u": "g", "note": ""},
        {"n": "떡사리", "q": 1, "u": "줌", "note": ""},
        {"n": "대파", "q": 1, "u": "대", "note": ""},
        {"n": "청양고추", "q": "2~4", "u": "개", "note": ""},
        {"n": "우유", "q": 200, "u": "ml", "note": "뚝딱"},
        {"n": "참기름·김가루·깨", "q": None, "u": "", "note": ""},
    ],
    "sauce": [
        {"n": "고운고춧가루", "q": 1, "u": "T", "note": ""},
        {"n": "청양고춧가루", "q": 1, "u": "T", "note": ""},
        {"n": "흑설탕", "q": 4, "u": "T", "note": "랏쿡"},
        {"n": "진간장", "q": 2, "u": "T", "note": ""},
        {"n": "다진마늘", "q": 2, "u": "T", "note": ""},
        {"n": "물엿", "q": 4, "u": "T", "note": ""},
        {"n": "미림", "q": 2, "u": "T", "note": ""},
        {"n": "굴소스", "q": 2, "u": "t", "note": ""},
        {"n": "생강가루", "q": 1, "u": "t", "note": ""},
        {"n": "다시다", "q": 2, "u": "t", "note": ""},
        {"n": "미원", "q": 2, "u": "t", "note": "랏쿡"},
        {"n": "후추", "q": 1, "u": "t", "note": ""},
        {"n": "물", "q": 2, "u": "T", "note": ""},
        {"n": "고추장", "q": 2, "u": "T", "note": "뚝딱"},
        {"n": "케첩", "q": 2, "u": "T", "note": "뚝딱"},
    ],
    "steps": [
        {"t": "양념을 모두 섞어 냉장고 24시간 숙성(랏쿡)하면 가장 맛있어요."},
        {"t": "닭정육은 우유·후추에 30분(뚝딱) 재운 뒤 씻어 물기를 빼요."},
        {"t": "팬에 닭을 껍질부터 노릇하게 굽고 한입 크기로 자른 뒤, 떡사리·대파·청양고추를 함께 볶아요."},
        {"t": "양념을 2/3부터 조절해(혜야) 붓고 센 불에 3분간 바짝 볶아요."},
        {"t": "마지막에 토치로 불맛(뚝딱)을 입히고, 치밥은 참기름·김가루·깨!"},
    ],
}

# 제육볶음 — 기존 v3 확정 문안 6단계 (그대로 유지)
JEYUK_STEPS = [
    "고기 600g, 키친타월로 물기를 꾹 눌러 빼기",
    "양념을 숟가락으로 계량해 한 볼에 단숨에 풀기",
    "고기에 양념 2/3만 버무려 10분 밑간해 두기",
    "달군 팬에 고기를 펼쳐 센 불에서 2분 손대지 않기",
    "뒤집어 1분 더 지진 뒤 양파·마늘·남은 양념 넣고 뚜껑 덮어 중불 5분 익히기",
    "불 끄고 대파와 참기름 1큰술 넣어 여열로 마무리",
]


def main():
    with open(CHEF, encoding="utf-8") as f:
        chef = json.load(f)["cards"]
    with open(RECIPES, encoding="utf-8") as f:
        recipes = json.load(f)["recipes"]
    rmap = {r["id"]: r for r in recipes}

    out = {}
    for rid, v in chef.items():
        cards = v.get("cards") or []
        if len(cards) < 3:
            continue
        r = rmap.get(rid) or {}
        dish = r.get("dish") or str(r.get("name") or rid)
        base = r.get("baseServings") or 2
        if rid == "yangnyeom-chicken":
            item = dict(JIKOBA)
        else:
            if rid == "jeyuk":
                base_steps = [{"t": t} for t in JEYUK_STEPS]
            else:
                base_steps = cards[0].get("steps") or []
            main_ings, sauce_ings = build_ings(r, cards)
            item = {
                "title": dish,
                "time": int(r.get("time") or 20),
                "diff": r.get("difficulty") or "쉬움",
                "base": base,
                "ing": main_ings,
                "sauce": sauce_ings,
                "steps": build_steps(rid, cards, base_steps),
            }
        out[rid] = item

    json.dump({"meta": {"version": "v4", "updated": "2026-12-21", "menus": len(out)},
               "cards": out}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    n_note = sum(1 for c in out.values() for s in c.get("steps", []) if "(" in s["t"])
    print("combo cards v4:", len(out), "→", OUT, "| 괄호 붙은 단계:", n_note)


if __name__ == "__main__":
    main()
