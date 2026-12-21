#!/usr/bin/env python3
"""한 달 가정식 식단표(오늘의 요리 달력)를 만든다.  → data/meal_plan.json

v2.9.8 · 2026-12-21 대표님 지시(#77814)
  · 1~12월 계절·제철 요리를 달마다 따로 구성한다 (months["1"] ~ months["12"]).
  · 설날·정월대보름·복날(초복·중복·말복)·추석·동지·한식·단오·칠석 등
    한국 명절·절기의 실제 양력 날짜(holidays)에 그날의 명절상을 넣는다.
  · 새해 첫날·어린이날·어버이날·성탄절처럼 양력 고정일은 annual 로 둔다.
  · 모든 요리는 data/recipes.json 에 실제로 있는 레시피 id 와 이름(dish)으로만 연결한다.
  · holidays/meals 의 banchan 은 2개(국·메인·반찬 2) 로 맞춘다.

실행:  python3 tools/build_meal_plan.py && python3 tools/build.py
"""
import json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


RECIPES = {r["id"]: r for r in load("data/recipes.json")["recipes"]}
DISH = {rid: (r.get("dish") or r["name"]) for rid, r in RECIPES.items()}


def m(rid):
    """레시피 id → {'t': 짧은 요리명, 'id': id}"""
    if rid not in RECIPES:
        raise SystemExit("! recipes.json 에 없는 id: " + rid)
    return {"t": DISH[rid], "id": rid}


def plain(t):
    return {"t": t}


# ── 밥 (달력 칸에는 안 보이지만 홈 카드·데이터용으로 달마다 다르게) ─────────────
BAP = {
    "winter": ["잡곡밥", "흰쌀밥", "보리밥", "kongnamul-bap", "mu-bap", "잡곡밥", "kimchi-bokkeumbap", "흰쌀밥", "dolsot-yeongyang-bap", "보리밥"],
    "early":  ["흰쌀밥", "잡곡밥", "mu-bap", "흰쌀밥", "kongnamul-bap", "잡곡밥", "보리밥", "흰쌀밥", "kimchi-bokkeumbap", "잡곡밥"],
    "spring": ["잡곡밥", "흰쌀밥", "보리밥", "kongnamul-bap", "bibimbap", "잡곡밥", "gondre-bap", "흰쌀밥", "보리밥", "잡곡밥"],
    "summer": ["보리밥", "잡곡밥", "흰쌀밥", "bibimbap", "보리밥", "kongnamul-bap", "잡곡밥", "김치볶음밥", "흰쌀밥", "보리밥"],
    "autumn": ["잡곡밥", "흰쌀밥", "보리밥", "gondre-bap", "잡곡밥", "beoseot-sotbap", "흰쌀밥", "dolsot-yeongyang-bap", "보리밥", "pat-bap", "yakbap"],
}

# ── 12달 제철 풀 ────────────────────────────────────────────────────────────
G_WINTER = [
    "sogogi-muguk", "miyeokguk", "bukeo-guk", "kongnamul-guk", "siraegi-guk", "auk-guk",
    "dongtae-jjigae", "kimchi-jjigae", "doenjang-jjigae", "cheonggukjang", "yukgaejang",
    "galbitang", "gamjatang", "dakgomtang", "gomtang", "eomuk-tang", "sundubu-jjigae",
    "chadol-doenjang-jjigae", "hwangtae-jjigae", "myeongnan-jjigae", "jaecheop-guk",
    "baechu-guk", "ugeoji-guk", "kalguksu", "sujebi", "biji-jjigae", "kodari-jjigae", "honghap-tang",
    "tteokguk", "tteok-manduguk",
]
G_EARLY = [
    "sogogi-muguk", "miyeokguk", "kongnamul-guk", "siraegi-guk", "auk-guk", "dongtae-jjigae",
    "kimchi-jjigae", "doenjang-jjigae", "cheonggukjang", "yukgaejang", "galbitang", "gamjatang",
    "dakgomtang", "gomtang", "eomuk-tang", "sundubu-jjigae", "chadol-doenjang-jjigae",
    "hwangtae-jjigae", "myeongnan-jjigae", "baechu-guk", "ugeoji-guk", "kalguksu", "sujebi",
    "biji-jjigae", "kodari-jjigae", "patjuk",
]
G_SPRING = [
    "naengi-doenjangguk", "geundae-guk", "auk-guk", "hobak-doenjangguk", "sigeumchi-doenjangguk",
    "kongnamul-guk", "bajirak-guk", "jaecheop-guk", "miyeokguk", "doenjang-jjigae",
    "chadol-doenjang-jjigae", "sundubu-jjigae", "yukgaejang", "maeuntang", "gamja-guk",
    "ugeoji-guk", "kongnamul-kimchiguk", "sujebi", "kalguksu", "kimchi-jjigae", "honghap-tang",
    "ojingeo-jjigae", "kkongchi-kimchi-jjigae", "dubu-saeujeot-jjigae", "galbitang",
]
G_SUMMER = [
    "miyeok-oi-naengguk", "kongnamul-guk", "doenjang-jjigae", "kimchi-jjigae",
    "kongnamul-kimchiguk", "sundubu-jjigae", "kimchi-sundubu-jjigae", "hobak-doenjangguk",
    "sigeumchi-doenjangguk", "auk-guk", "geundae-guk", "maeuntang", "honghap-tang", "bajirak-guk",
    "ojingeo-jjigae", "yeolmu-kimchi-jjigae", "kimchi-kongnamul-jjigae", "galchi-jjigae",
    "kodari-jjigae", "chamchi-kimchi-jjigae", "cheonggukjang", "jaecheop-guk",
    "dubu-saeujeot-jjigae", "sundubu-jjageuli",
]
G_AUTUMN = [
    "sogogi-muguk", "miyeokguk", "auk-guk", "doenjang-jjigae", "kimchi-jjigae", "kongnamul-guk",
    "siraegi-guk", "galbitang", "yukgaejang", "sundubu-jjigae", "beoseot-jjigae", "dongtae-jjigae",
    "bukeo-guk", "cheonggukjang", "gomtang", "dakgomtang", "gamjatang", "hwangtae-jjigae",
    "kodari-jjigae", "kimchi-kongnamul-jjigae", "chamchi-kimchi-jjigae", "galchi-jjigae",
    "ugeoji-guk", "hobak-doenjangguk", "geundae-guk", "myeongnan-jjigae", "jaecheop-guk",
    "honghap-tang", "chadol-doenjang-jjigae", "baechu-guk",
]

M_WINTER = [
    "galbi-jjim", "la-galbi", "jeyuk", "dwaeji-galbi-jjim", "bossam", "dakbokkeumtang",
    "jjimdak", "sobulgogi", "bulgogi-jeongol", "dakgalbi", "gochujang-bulgogi", "dwaeji-bulbaek",
    "dwaeji-duruchigi", "kimchi-jjim", "tteokgalbi", "ori-jumulleok", "godeungeo-gui",
    "galchi-jorim", "samchi-gui", "jogi-gui", "galchi-gui", "maneul-tongdak", "dakgangjeong",
    "ganjang-chicken", "yangnyeom-chicken", "ojingeo-bokkeum", "kkanpunggi", "tangsuyuk",
    "donkkaseu", "hambak-steak", "dongpoyuk", "doenjang-samgyeopsal", "cheese-buldak",
]
M_SPRING = [
    "jeyuk", "jjukkumi-bokkeum", "ojingeo-bokkeum", "dakgalbi", "sobulgogi", "gochujang-bulgogi",
    "doenjang-samgyeopsal", "galbi-jjim", "bulgogi-jeongol", "dakbokkeumtang", "jjimdak",
    "dwaeji-galbi-jjim", "bossam", "dwaeji-duruchigi", "dwaeji-bulbaek", "tteokgalbi",
    "ori-jumulleok", "la-galbi", "godeungeo-gui", "galchi-jorim", "samchi-gui", "jogi-gui",
    "galchi-gui", "kkanpunggi", "tangsuyuk", "donkkaseu", "hambak-steak", "dakgangjeong",
    "ganjang-chicken", "maneul-tongdak", "yangnyeom-chicken", "kimchi-jjim", "cheese-buldak",
]
M_SUMMER = [
    "samgyetang", "dakbokkeumtang", "kong-guksu", "yeolmu-guksu", "mul-naengmyeon",
    "bibim-naengmyeon", "bibim-guksu", "jjolmyeon", "makguksu", "bibim-myeon", "bibim-dangmyeon",
    "janchi-guksu", "jeyuk", "ojingeo-bokkeum", "jjukkumi-bokkeum", "dwaeji-duruchigi",
    "dwaeji-bulbaek", "gochujang-bulgogi", "sobulgogi", "dakgalbi", "cheese-buldak",
    "dakgangjeong", "yangnyeom-chicken", "ganjang-chicken", "crispy-chicken", "kkanpunggi",
    "tangsuyuk", "donkkaseu", "hambak-steak", "tteokgalbi", "galchi-jorim", "godeungeo-gui",
    "samchi-gui", "doenjang-samgyeopsal",
]
M_AUTUMN = [
    "galbi-jjim", "sobulgogi", "bulgogi-jeongol", "la-galbi", "jeyuk", "dwaeji-galbi-jjim",
    "dakgalbi", "jjimdak", "dakbokkeumtang", "bossam", "tteokgalbi", "ori-jumulleok",
    "gochujang-bulgogi", "dwaeji-bulbaek", "dwaeji-duruchigi", "kimchi-jjim", "cheese-buldak",
    "godeungeo-gui", "galchi-jorim", "samchi-gui", "jogi-gui", "galchi-gui", "kkanpunggi",
    "tangsuyuk", "donkkaseu", "hambak-steak", "dakgangjeong", "ganjang-chicken",
    "yangnyeom-chicken", "maneul-tongdak", "dongpoyuk", "gopchang-gui", "doenjang-samgyeopsal",
    "crispy-chicken",
]

B_WINTER = [
    "sigeumchi-namul", "gosari-namul", "kongnamul-muchim", "dubu-jorim", "gamja-jorim",
    "myeolchi-bokkeum", "eomuk-bokkeum", "gyeranmari", "gyeran-jjim", "donggeurangttaeng",
    "modum-jeon", "kimchi-jeon", "haemul-pajeon", "japchae", "sogogi-jangjorim", "quail-jangjorim",
    "yeongeun-jorim", "ueong-jorim", "miyeokjulgi-bokkeum", "kongjaban", "mumallaengi-muchim",
    "oi-jangajji", "jinmichae-bokkeum", "gamjachae-bokkeum", "mu-saengchae", "oi-muchim",
    "gimjang-kimchi", "dongchimi", "kkakdugi", "seokbakji", "bossam-kimchi", "baek-kimchi",
    "buchu-geotjeori",
]
B_SPRING = [
    "bomdong-geotjeori", "sigeumchi-namul", "kongnamul-muchim", "mu-saengchae", "oi-muchim",
    "hobak-bokkeum", "gamjachae-bokkeum", "dubu-jorim", "myeolchi-bokkeum", "eomuk-bokkeum",
    "gyeranmari", "gyeran-jjim", "japchae", "modum-jeon", "donggeurangttaeng", "haemul-pajeon",
    "kimchi-jeon", "buchu-geotjeori", "pa-kimchi", "gat-kimchi", "oi-sobagi", "chonggak-kimchi",
    "eolgari-kimchi", "seokbakji", "nabak-kimchi", "yeongeun-jorim", "ueong-jorim",
    "quail-jangjorim", "sogogi-jangjorim", "kongjaban", "jinmichae-bokkeum", "miyeokjulgi-bokkeum",
    "mumallaengi-muchim", "oi-jangajji",
]
B_SUMMER = [
    "gaji-bokkeum", "oi-muchim", "oi-sobagi", "oi-kimchi", "yeolmu-kimchi", "yeolmu-mul-kimchi",
    "nabak-kimchi", "kkaennip-kimchi", "sigeumchi-namul", "kongnamul-muchim", "hobak-bokkeum",
    "mu-saengchae", "gamjachae-bokkeum", "dubu-jorim", "myeolchi-bokkeum", "eomuk-bokkeum",
    "gyeranmari", "gyeran-jjim", "haemul-pajeon", "kimchi-jeon", "japchae", "quail-jangjorim",
    "yeongeun-jorim", "ueong-jorim", "kongjaban", "jinmichae-bokkeum", "miyeokjulgi-bokkeum",
    "oi-jangajji", "mumallaengi-muchim", "chonggak-kimchi", "seokbakji", "kkakdugi",
    "buchu-geotjeori", "buchu-kimchi",
]
B_AUTUMN = [
    "sigeumchi-namul", "gosari-namul", "kongnamul-muchim", "dubu-jorim", "gamja-jorim",
    "myeolchi-bokkeum", "eomuk-bokkeum", "gyeranmari", "gyeran-jjim", "donggeurangttaeng",
    "modum-jeon", "kimchi-jeon", "haemul-pajeon", "japchae", "sogogi-jangjorim", "quail-jangjorim",
    "yeongeun-jorim", "ueong-jorim", "miyeokjulgi-bokkeum", "kongjaban", "mumallaengi-muchim",
    "oi-jangajji", "jinmichae-bokkeum", "gamjachae-bokkeum", "mu-saengchae", "oi-muchim",
    "hobak-bokkeum", "kkakdugi", "seokbakji", "chonggak-kimchi", "bossam-kimchi", "baek-kimchi",
    "eolgari-kimchi", "buchu-geotjeori", "songpyeon",
]

KIMCHI = {
    "gimjang-kimchi", "dongchimi", "kkakdugi", "seokbakji", "bossam-kimchi", "baek-kimchi",
    "baechu-geotjeori", "bomdong-geotjeori", "buchu-geotjeori", "pa-kimchi", "gat-kimchi",
    "oi-sobagi", "chonggak-kimchi", "eolgari-kimchi", "nabak-kimchi", "yeolmu-kimchi",
    "yeolmu-mul-kimchi", "oi-kimchi", "kkaennip-kimchi", "buchu-kimchi", "oi-jangajji",
}
JEON = {"donggeurangttaeng", "modum-jeon", "kimchi-jeon", "haemul-pajeon"}
BROTH_MAIN = {"kong-guksu", "janchi-guksu", "bibim-guksu", "yeolmu-guksu",
              "mul-naengmyeon", "bibim-naengmyeon", "jjolmyeon", "makguksu", "bibim-myeon", "bibim-dangmyeon"}
# 면 요리(메인)와 곁들이기 좋은 맑은 국
LIGHT_GUK = ["miyeok-oi-naengguk", "kongnamul-guk", "hobak-doenjangguk", "sigeumchi-doenjangguk",
             "geundae-guk", "auk-guk", "eomuk-tang", "dubu-saeujeot-jjigae", "doenjang-jjigae", "kongnamul-kimchiguk"]
# 국수·수제비·팥죽(국 자리)과 어울리는 든든한 메인
NOODLE_GUK = {"kalguksu", "sujebi", "patjuk"}
NOODLE_PAIR = ["bossam", "galbi-jjim", "dwaeji-galbi-jjim", "tteokgalbi", "la-galbi"]
TTEOKGUK_GUK = {"tteokguk", "tteok-manduguk"}
TTEOKGUK_PAIR = ["galbi-jjim", "tteokgalbi", "bulgogi-jeongol", "sobulgogi", "la-galbi", "dwaeji-galbi-jjim"]
SAME_INGRED = ["galchi", "ojingeo", "yeolmu", "samgye", "eomuk", "kongnamul", "sigeumchi",
              "hobak", "gamja", "miyeok", "bossam"]

THEMES = {
    "1": "겨울 · 새해·설맞이 제철",
    "2": "겨울 · 설날·정월대보름",
    "3": "봄 · 봄나물 제철",
    "4": "봄 · 냉이·쭈꾸미 제철",
    "5": "봄 · 가정의 달 특선",
    "6": "초여름 · 장마·보양 제철",
    "7": "한여름 · 복날 보양식",
    "8": "한여름 · 입추·말복 제철",
    "9": "가을 · 추석·송편",
    "10": "가을 · 버섯·제철 수확",
    "11": "늦가을 · 김장철",
    "12": "초겨울 · 동지·연말",
}

# 달마다 조금씩 바꾸는 제철 강조 재료 (그 달 풀 앞쪽에 놓는다)
MONTH_BOOST = {
    1: (["tteokguk", "tteok-manduguk", "galbitang", "gamjatang"], ["galbi-jjim", "tteokgalbi", "bulgogi-jeongol", "sobulgogi"], ["gimjang-kimchi", "dongchimi", "modum-jeon", "donggeurangttaeng"]),
    2: (["tteokguk", "tteok-manduguk", "galbitang", "sogogi-muguk"], ["galbi-jjim", "la-galbi", "bulgogi-jeongol", "bossam"], ["modum-jeon", "donggeurangttaeng", "japchae"]),
    3: (["naengi-doenjangguk", "geundae-guk", "auk-guk", "hobak-doenjangguk"], ["jjukkumi-bokkeum", "jeyuk", "doenjang-samgyeopsal"], ["bomdong-geotjeori", "haemul-pajeon"]),
    4: (["naengi-doenjangguk", "geundae-guk", "sigeumchi-doenjangguk", "bajirak-guk"], ["jjukkumi-bokkeum", "jeyuk", "jjimdak"], ["bomdong-geotjeori", "oi-sobagi"]),
    5: (["auk-guk", "hobak-doenjangguk", "bajirak-guk", "jaecheop-guk"], ["galbi-jjim", "bulgogi-jeongol", "tangsuyuk", "dakgangjeong"], ["haemul-pajeon", "oi-sobagi"]),
    6: (["miyeok-oi-naengguk", "kongnamul-guk", "hobak-doenjangguk", "yeolmu-kimchi-jjigae"], ["kong-guksu", "samgyetang", "jeyuk", "jjukkumi-bokkeum"], ["gaji-bokkeum", "yeolmu-kimchi"]),
    7: (["miyeok-oi-naengguk", "kongnamul-guk", "kimchi-kongnamul-jjigae", "ojingeo-jjigae"], ["samgyetang", "kong-guksu", "mul-naengmyeon", "bibim-naengmyeon"], ["gaji-bokkeum", "oi-sobagi"]),
    8: (["miyeok-oi-naengguk", "maeuntang", "honghap-tang", "sigeumchi-doenjangguk"], ["samgyetang", "yeolmu-guksu", "jjolmyeon", "makguksu"], ["gaji-bokkeum", "yeolmu-mul-kimchi"]),
    9: (["sogogi-muguk", "beoseot-jjigae", "galbitang", "sundubu-jjigae"], ["galbi-jjim", "sobulgogi", "bulgogi-jeongol", "jeyuk"], ["modum-jeon", "japchae", "songpyeon"]),
    10: (["beoseot-jjigae", "siraegi-guk", "dongtae-jjigae", "galbitang"], ["galbi-jjim", "bossam", "tteokgalbi", "dongpoyuk"], ["japchae", "modum-jeon"]),
    11: (["sogogi-muguk", "siraegi-guk", "bukeo-guk", "dongtae-jjigae"], ["bossam", "kimchi-jjim", "galbi-jjim", "dwaeji-galbi-jjim"], ["gimjang-kimchi", "seokbakji"]),
    12: (["patjuk", "kalguksu", "eomuk-tang", "sujebi"], ["bossam", "galbi-jjim", "la-galbi", "dongpoyuk"], ["gimjang-kimchi", "dongchimi"]),
}
def month_pool(month):
    if month in (1, 2):
        return G_WINTER, M_WINTER, B_WINTER, BAP["early" if month == 1 else "winter"]
    if month in (3, 4, 5):
        return G_SPRING, M_SPRING, B_SPRING, BAP["spring"]
    if month in (6, 7, 8):
        return G_SUMMER, M_SUMMER, B_SUMMER, BAP["summer"]
    if month in (9, 10):
        return G_AUTUMN, M_AUTUMN, B_AUTUMN, BAP["autumn"]
    return G_EARLY, M_WINTER, B_WINTER, BAP["winter"]


def deck(pool, n, rng):
    """pool 을 섞어가며 n개를 뽑는다. 이웃한 같은 항목은 피한다."""
    out, cur = [], []
    while len(out) < n:
        if not cur:
            cur = list(pool)
            rng.shuffle(cur)
        if out:
            j = len(cur) - 1
            while j >= 0 and cur[j] == out[-1]:
                j -= 1
            if j >= 0 and j != len(cur) - 1:
                cur[j], cur[-1] = cur[-1], cur[j]
        out.append(cur.pop())
    return out


def build_month(month):
    rng = random.Random(1200 + month)
    gp, mp, bp, baps = month_pool(month)
    bg, bm, bb = MONTH_BOOST[month]
    # 제철 강조 재료를 앞에 두고, 나머지는 섞는다
    gp = [x for x in bg if x in gp] + [x for x in gp if x not in bg]
    mp = [x for x in bm if x in mp] + [x for x in mp if x not in bm]
    bp = [x for x in bb if x in bp] + [x for x in bp if x not in bb]

    # 31일치 국·메인·반찬(2개씩)
    def seq(pool, boost, n=31):
        pool = list(pool)
        b = [x for x in boost if x in pool]
        rest = [x for x in pool if x not in b]
        out = deck(rest, max(0, n - len(b)), rng) + b
        rng.shuffle(out)
        if out and out[0] == out[-1]:  # 순환 경계도 안 겹치게
            out[0], out[1] = out[1], out[0]
        return out
    guks = seq(gp, bg)
    mains = seq(mp, bm)
    # 반찬 2개씩 묶어 하루치로. 같은 날 같은 반찬·전 2개는 피한다.
    ban_deck = deck(bp * 2, 84, rng)
    pairs, i = [], 0
    while len(pairs) < 31 and i + 1 < len(ban_deck):
        a, b = ban_deck[i], ban_deck[i + 1]
        i += 2
        bad = (a == b) or (a in JEON and b in JEON)
        if bad:
            j = next((k for k in range(i, len(ban_deck))
                      if ban_deck[k] != a and not (a in JEON and ban_deck[k] in JEON)), None)
            if j is not None:
                ban_deck[i], ban_deck[j] = ban_deck[j], ban_deck[i]
                b = ban_deck[i]
                i += 1
            else:
                continue
        pairs.append([a, b])
    while len(pairs) < 31:  # 안전망
        k = len(pairs)
        pairs.append([bp[(k * 2) % len(bp)], bp[(k * 2 + 1) % len(bp)]])

    days = []
    for d in range(1, 32):
        g, mn, bs = guks[d - 1], mains[d - 1], pairs[d - 1]
        # 같은 날 국·메인·반찬에 같은 id 가 겹치지 않게
        if g == mn:
            alt = [x for x in gp if x != mn and x != g]
            g = alt[(d * 3) % len(alt)]
        # 면 요리 메인에는 맑은 국을 곁들인다
        if mn in BROTH_MAIN:
            cand = [x for x in LIGHT_GUK if x in gp]
            if cand:
                g = cand[(d * 2) % len(cand)]
        # 국수·수제비·팥죽(국 자리)에는 든든한 메인을
        if g in NOODLE_GUK:
            cand = [x for x in NOODLE_PAIR if x in mp]
            if cand:
                mn = cand[(d * 3) % len(cand)]
        # 떡국·떡만둣국에는 명절상에 어울리는 메인을
        if g in TTEOKGUK_GUK:
            cand = [x for x in TTEOKGUK_PAIR if x in mp]
            if cand:
                mn = cand[(d * 2) % len(cand)]
        # 같은 재료가 국과 메인에 겹치지 않게 (갈치찌개+갈치구이 등)
        if any(tok in g and tok in mn for tok in SAME_INGRED):
            cand = [x for x in mp if x != mn and not any(tok in g and tok in x for tok in SAME_INGRED)]
            if cand:
                mn = cand[(d * 5) % len(cand)]
        bs = [x for x in bs if x != g and x != mn
              and not any(tok in g and tok in x for tok in SAME_INGRED)
              and not any(tok in mn and tok in x for tok in SAME_INGRED)]
        if len(bs) < 2:
            extra = [x for x in bp if x != g and x != mn and x not in bs
                     and not any(tok in g and tok in x for tok in SAME_INGRED)
                     and not any(tok in mn and tok in x for tok in SAME_INGRED)]
            bs += extra[: 2 - len(bs)]
        bap_src = baps[(d - 1) % len(baps)]
        bap = m(bap_src) if bap_src in RECIPES else plain(bap_src)
        days.append({
            "d": d,
            "bap": bap,
            "guk": m(g),
            "main": m(mn),
            "banchan": [m(bs[0]), m(bs[1])],
        })
    return days


# ── 명절·절기 상 (그 날짜에만 덮어쓴다) ────────────────────────────────────────
def meal(bap, guk, main, ban):
    return {
        "bap": m(bap) if bap in RECIPES else plain(bap),
        "guk": m(guk),
        "main": m(main),
        "banchan": [m(x) for x in ban],
    }


FEAST = {
    # 양력 고정일 (annual, 매년)
    "새해 첫날":  meal("흰쌀밥", "tteokguk", "sobulgogi", ["japchae", "donggeurangttaeng"]),
    "어린이날":   meal("omurice", "miyeokguk", "hambak-steak", ["gyeranmari", "gamjachae-bokkeum"]),
    "어버이날":   meal("흰쌀밥", "sogogi-muguk", "galbi-jjim", ["japchae", "modum-jeon"]),
    "성탄절":     meal("흰쌀밥", "hobakjuk", "roast-chicken", ["cream-wreath-dip", "cucumber-tree-skewers"]),
    # 음력·절기 명절상 (그날）
    "설날":       meal("흰쌀밥", "tteokguk", "galbi-jjim", ["modum-jeon", "japchae"]),
    "설 연휴":    meal("흰쌀밥", "tteok-manduguk", "bulgogi-jeongol", ["donggeurangttaeng", "sigeumchi-namul"]),
    "설 연휴 끝": meal("흰쌀밥", "sogogi-muguk", "la-galbi", ["japchae", "kkakdugi"]),
    "정월대보름": meal("yakbap", "bukeo-guk", "bossam", ["sigeumchi-namul", "gosari-namul"]),
    "한식":       meal("흰쌀밥", "naengi-doenjangguk", "jjukkumi-bokkeum", ["bomdong-geotjeori", "sigeumchi-namul"]),
    "단오":       meal("흰쌀밥", "sujebi", "bossam", ["modum-jeon", "oi-muchim"]),
    "칠석":       meal("흰쌀밥", "miyeok-oi-naengguk", "janchi-guksu", ["haemul-pajeon", "oi-muchim"]),
    "추석":       meal("흰쌀밥", "sogogi-muguk", "galbi-jjim", ["songpyeon", "modum-jeon"]),
    "추석 연휴":  meal("흰쌀밥", "miyeokguk", "bulgogi-jeongol", ["japchae", "donggeurangttaeng"]),
    "추석 연휴 끝": meal("흰쌀밥", "tteok-manduguk", "sobulgogi", ["songpyeon", "gosari-namul"]),
    "초복":       meal("흰쌀밥", "miyeok-oi-naengguk", "samgyetang", ["kkakdugi", "oi-sobagi"]),
    "중복":       meal("보리밥", "kongnamul-guk", "dakbokkeumtang", ["oi-muchim", "yeolmu-kimchi"]),
    "말복":       meal("흰쌀밥", "miyeok-oi-naengguk", "samgyetang", ["oi-muchim", "kkakdugi"]),
    "동지":       meal("흰쌀밥", "patjuk", "bossam", ["gimjang-kimchi", "dongchimi"]),
}

ANNUAL = {
    "01-01": dict(FEAST["새해 첫날"], name="새해 첫날"),
    "05-05": dict(FEAST["어린이날"], name="어린이날"),
    "05-08": dict(FEAST["어버이날"], name="어버이날"),
    "12-25": dict(FEAST["성탄절"], name="성탄절"),
}

# 2026~2028 한국천문연구원 월력요항·KASI 기준 (설·대보름·단오·칠석·추석·한식 / 복날 / 동지)
HOLIDAYS_SRC = [
    # year, 설날(y-m-d), 정월대보름, 한식, 단오, 칠석, 추석, (초복, 중복, 말복), 동지
    (2026, "2026-02-17", "2026-03-03", "2026-04-06", "2026-06-19", "2026-08-19", "2026-09-25",
     ("2026-07-15", "2026-07-25", "2026-08-14"), "2026-12-22"),
    (2027, "2027-02-07", "2027-02-21", "2027-04-06", "2027-06-09", "2027-08-08", "2027-09-15",
     ("2027-07-20", "2027-07-30", "2027-08-09"), "2027-12-22"),
    (2028, "2028-01-27", "2028-02-10", None, "2028-05-28", "2028-08-26", "2028-10-03",
     ("2028-07-14", "2028-07-24", "2028-08-13"), "2028-12-21"),
]


def date_shift(ymd, delta):
    y, mo, d = [int(x) for x in ymd.split("-")]
    import datetime
    dt = datetime.date(y, mo, d) + datetime.timedelta(days=delta)
    return dt.isoformat()


def build_holidays():
    out = {}
    def put(ymd, name, feast_name):
        if ymd in out:
            return
        out[ymd] = dict(FEAST[feast_name], name=name)

    for (year, seol, daeboreum, hansik, dano, chilseok, chuseok, bok, dongji) in HOLIDAYS_SRC:
        # 설 연휴 (전날·다음날)
        put(date_shift(seol, -1), "설 연휴", "설 연휴")
        put(seol, "설날", "설날")
        put(date_shift(seol, 1), "설 연휴", "설 연휴 끝")
        put(daeboreum, "정월대보름", "정월대보름")
        if hansik:
            put(hansik, "한식", "한식")
        put(dano, "단오", "단오")
        put(chilseok, "칠석", "칠석")
        # 추석 연휴 (전날·다음날)
        put(date_shift(chuseok, -1), "추석 연휴", "추석 연휴")
        put(chuseok, "추석", "추석")
        put(date_shift(chuseok, 1), "추석 연휴", "추석 연휴 끝")
        for ymd, nm in zip(bok, ("초복", "중복", "말복")):
            put(ymd, nm, nm)
        put(dongji, "동지", "동지")
    return dict(sorted(out.items()))


def main():
    months = {str(mm): build_month(mm) for mm in range(1, 13)}
    holidays = build_holidays()
    data = {
        "meta": {
            "title": "한 달 가정식 식단표",
            "updated": "2026-12-21",
            "schema": 2,
            "note": "1~12월 제철·명절 식단 (tools/build_meal_plan.py 로 생성)",
        },
        "themes": THEMES,
        "months": months,
        "annual": ANNUAL,
        "holidays": holidays,
    }
    dst = os.path.join(ROOT, "data/meal_plan.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("built %s  months=12  days=%d  holidays=%d  annual=%d" % (
        dst, sum(len(v) for v in months.values()), len(holidays), len(ANNUAL)))


if __name__ == "__main__":
    main()
