#!/usr/bin/env python3
"""data/chef_cards.json(v5 · 3인 카드) → data/combo_cards.json (v3 · 무이름 한 장 레시피)

전상숙 님 2026-12-09 확정(`삼둥3합_안전판_시안_v3.png`) 구조를 379개 메뉴 전부에 적용한다.
  · 제목 `삼둥3합 · {요리명}` · 부제 `3대 유명 셰프 스타일을 합친 3합 요리`
  · `3합 핵심 비법` 박스 — 비법 ①·②·③ (기존 3인 팁에서 그대로 가져온다)
  · 컴팩트 재료/양념 · 조리 순서(진한 검정 + 빨간 핵심어) + 오른쪽 `비법 ①` 태그
  · 타인·채널 이름 0건 (이름 칸은 아예 만들지 않는다)

  python3 tools/build_combo_cards.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHEF = os.path.join(ROOT, "data/chef_cards.json")
RECIPES = os.path.join(ROOT, "data/recipes.json")
OUT = os.path.join(ROOT, "data/combo_cards.json")

# ── 단계 → 짧은 이름표 ────────────────────────────────────────────────
LABEL_RULES = [
    (r"불\s*끄|여열|마무리", "마무리"),
    (r"밑간|재워|재우|버무려|간이 배", "밑간"),
    (r"계량|숟가락|비율", "계량"),
    (r"물기|핏물|키친타월|씻|손질|썰|다지|채 |불리|해동|소금물", "손질"),
    (r"뚜껑|익히|졸이|졸여|졸입|중불|약불", "익히기"),
    (r"굽|에어프라이|오븐|노릇", "굽기"),
    (r"지지|튀|달군|센 불", "불 조절"),
    (r"끓", "끓이기"),
    (r"볶", "볶기"),
    (r"무치|버무|섞", "섞기"),
    (r"붓", "붓기"),
    (r"담아|담기|그릇|올려|얹", "담기"),
    (r"식히|굳히|냉장", "식히기"),
]

# 단계 순서(1 준비 · 2 간·양념 · 3 불·조리 · 4 마무리)
STAGE = {
    1: r"물기|핏물|키친타월|씻|손질|썰|다지|채 |불리|해동|소금물|밑간|재우|버무|모양|두께",
    2: r"계량|숟가락|비율|양념|간장|고추장|설탕|맛술|간을|간하|고춧가루",
    3: r"끓|익히|졸|데치|찌|삶|뚜껑|굽|볶|튀|지지|노릇|달군|센 불|중불|약불",
    4: r"불 끄|여열|마무리|참기름|깨|향|그릇|담아|올려|식히",
}

# ── 비법 ↔ 단계 연결에 쓰는 역할 분류 ─────────────────────────────────
ROLE = {
    "prep": r"물기|핏물|키친타월|씻|손질|썰|다지|채 |불리|해동|소금물|밑간|재우|버무|모양|두께",
    "season": r"계량|숟가락|비율|양념|간장|고추장|설탕|소스|간을|간하|고춧가루|맛술",
    "fire": r"센 불|중불|약불|불 |지지|노릇|굽|볶|튀|달군|팬",
    "finish": r"불 끄|여열|마무리|참기름|대파|깨|향|그릇|담아|올려",
    "cook": r"끓|익히|졸|데치|찌|삶|뚜껑",
}


def label_of(text):
    for pat, lab in LABEL_RULES:
        if re.search(pat, text or ""):
            return lab
    return "순서"


def roles(text):
    return {k for k, pat in ROLE.items() if re.search(pat, text or "")}


def stages(text):
    got = [n for n, pat in STAGE.items() if re.search(pat, text or "")]
    return got or [2]


def words(text):
    return {w for w in re.sub(r"[^0-9A-Za-z가-힣]+", " ", text or "").split() if len(w) >= 2}


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().rstrip(".")


def power_of(card):
    """카드 한 장 → 비법 한 칸 (값 = 첫 팁, 설명 = 둘째 팁)"""
    tips = card.get("tips") or []
    v = clean(tips[0]["t"]) if tips else ""
    d = clean(tips[1]["t"]) if len(tips) > 1 else ""
    return {
        "v": v,
        "kv": list(tips[0].get("k") or []) if tips else [],
        "d": d,
        "kd": list(tips[1].get("k") or []) if len(tips) > 1 else [],
    }


def tag_steps(steps, cards):
    """각 단계를 가장 잘 맞는 비법(①·②·③)에 잇는다. 맞는 것이 없으면 단계 위치로 잇는다."""
    proles, ptext, pstages = [], [], []
    for c in cards:
        tips = c.get("tips") or []
        txt = " ".join(clean(t["t"]) for t in tips)
        ptext.append(txt)
        proles.append(roles(txt))
        pstages.append(stages(txt))
    n = len(steps)
    out = []
    for i, st in enumerate(steps):
        sr = roles(st["t"])
        sw = words(st["t"])
        scores = []
        for j, c in enumerate(cards):
            tips = c.get("tips") or []
            s = 3 * len(sr & proles[j]) + 2 * len(sw & words(ptext[j]))
            for t in tips:
                for k in (t.get("k") or []):
                    if k and k in st["t"]:
                        s += 4
            scores.append(s)
        best = max(scores)
        if best > 0:
            top = [scores.index(best) + 1]
        else:
            # 키워드로 못 이으면 단계(준비·간·조리·마무리)가 가장 가까운 비법에 잇는다
            sst = stages(st["t"])
            gaps = [min(abs(a - b) for a in sst for b in pstages[j]) for j in range(len(cards))]
            top = [gaps.index(min(gaps)) + 1]
        out.append({
            "t": st["t"],
            "k": list(st.get("k") or []),
            "tag": top,
            "label": label_of(st["t"]),
        })
    return out


# 제육볶음 — 확정 시안(v3) 문안 그대로 (덮어쓰지 말 것)
JEYUK = {
    "powers": [
        {"v": "물기 꾹 빼기", "kv": ["꾹"], "d": "잡내 ZERO, 첫 단계부터", "kd": ["ZERO"]},
        {"v": "센 불 2분 지지기", "kv": ["센 불", "2분"], "d": "뒤집지 말고 그대로!", "kd": []},
        {"v": "숟가락 계량 + 배즙", "kv": ["숟가락 계량"], "d": "뚜껑 덮어 중불 5분이 비법", "kd": ["중불 5분"]},
    ],
    "steps": [
        {"t": "고기 600g, 키친타월로 물기를 꾹 눌러 빼기", "k": ["600g", "키친타월", "물기", "꾹"],
         "tag": [1], "label": "잡내 제거"},
        {"t": "양념을 숟가락으로 계량해 한 볼에 단숨에 풀기", "k": ["숟가락", "계량"],
         "tag": [3], "label": "계량 비법"},
        {"t": "고기에 양념 2/3만 버무려 10분 밑간해 두기", "k": ["2/3", "10분", "밑간"],
         "tag": [1], "label": "간이 배게"},
        {"t": "달군 팬에 고기를 펼쳐 센 불에서 2분 손대지 않기", "k": ["센 불", "2분", "손대지 않기"],
         "tag": [2], "label": "지지기"},
        {"t": "뒤집어 1분 더 지진 뒤 양파·마늘·남은 양념 넣고 뚜껑 덮어 중불 5분 익히기",
         "k": ["1분", "뚜껑", "중불 5분"], "tag": [2, 3], "label": "익히기"},
        {"t": "불 끄고 대파와 참기름 1큰술 넣어 여열로 마무리", "k": ["불 끄고", "1큰술", "여열"],
         "tag": [1], "label": "향 살리기"},
    ],
}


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
        item = {
            "title": dish,
            "time": int(r.get("time") or 20),
            "diff": r.get("difficulty") or "쉬움",
            "base": base,
            "powers": [power_of(c) for c in cards],
        }
        if rid == "jeyuk":
            item["powers"] = JEYUK["powers"]
            item["steps"] = JEYUK["steps"]
        else:
            item["steps"] = tag_steps(cards[0].get("steps") or [], cards)
        out[rid] = item

    json.dump({"meta": {"version": "v3", "updated": "2026-12-09", "menus": len(out)},
               "cards": out}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print("combo cards:", len(out), "→", OUT)


if __name__ == "__main__":
    main()
