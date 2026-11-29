#!/usr/bin/env python3
"""공개 레시피 1,920개에 '완성 사진'을 붙인다 (v2.4.1).

공개 데이터(식약처·TheMealDB)에는 사진이 없다. 그래서 이름을 보고
  1) DISH  : 요리 이름이 그대로 있으면 그 요리 사진        → '완성 사진'
  2) FORM  : 요리 형태(볶음밥·파스타·케이크…) 낱말이 있으면  → '참고 사진'
  3) ING   : 재료 낱말(닭·돼지·생선·채소…) 기준 대표 사진    → '참고 사진'
  4) 분류(반찬/고기/밥/국) 대표 사진                        → '참고 사진'
순서로 고르고, DISH 로 고른 것만 '완성 사진'으로 표시한다.

결과: data/pub_photos.json  {"v":1,"map":{id:slug},"approx":[id,...]}
사진은 assets/images/<slug>.jpg 에 반드시 있어야 한다(없으면 빌드 중단).
   python3 tools/pub_photos.py [--sample]
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "images")
PUB = os.path.join(ROOT, "data", "public_recipes.json")
OUT = os.path.join(ROOT, "data", "pub_photos.json")

# ── 1) 요리 이름 그대로 ────────────────────────────────────────────────────
DISH = {
    "samgyetang": ["삼계탕", "삼계치킨", "영계백숙", "백숙", "닭한마리"],
    "kimchi-jjigae": ["김치찌개", "김칫찌개", "묵은지찌개", "김치찌게"],
    "chamchi-kimchi-jjigae": ["참치김치찌개", "참치김치찌게"],
    "kimchi-jjim": ["김치찜", "김치찜닭"],
    "sundubu-jjigae": ["순두부찌개", "순두부찌게", "순두부"],
    "doenjang-jjigae": ["된장찌개", "된장찌게", "된장국"],
    "chadol-doenjang-jjigae": ["차돌된장"],
    "cheonggukjang": ["청국장"],
    "biji-jjigae": ["비지찌개", "비지찌게"],
    "budae-jjigae": ["부대찌개", "부대찌게", "존슨탕"],
    "dongtae-jjigae": ["동태찌개", "동태탕"],
    "yukgaejang": ["육개장", "육계장"],
    "gamjatang": ["감자탕", "뼈해장국"],
    "galbitang": ["갈비탕", "소갈비탕"],
    "sogogi-muguk": ["소고기무국", "쇠고기무국", "무국"],
    "bukeo-guk": ["북엇국", "북어국", "황태국"],
    "siraegi-guk": ["시래기국", "시래기된장국"],
    "auk-guk": ["아욱국", "아욱된장국"],
    "kongnamul-guk": ["콩나물국", "콩나물해장국"],
    "sundaeguk": ["순대국", "순댓국"],
    "tteokguk": ["떡국", "떡만둣국", "만둣국"],
    "miyeokguk": ["미역국"],
    "galchi-jorim": ["갈치조림"],
    "galchi-gui": ["갈치구이"],
    "godeungeo-gui": ["고등어구이"],
    "samchi-gui": ["삼치구이"],
    "jogi-gui": ["조기구이"],
    "dongpoyuk": ["동파육", "동포육"],
    "mapo-tofu": ["마파두부"],
    "dubu-jorim": ["두부조림", "두부부침", "두부구이"],
    "japchae": ["잡채"],
    "jeyuk": ["제육볶음", "돈불고기"],
    "sobulgogi": ["소불고기", "사태찜"],
    "gochujang-bulgogi": ["고추장불고기", "불고기"],
    "dwaeji-bulbaek": ["불백", "돼지불백"],
    "dwaeji-duruchigi": ["두루치기"],
    "dwaeji-galbi-jjim": ["돼지갈비찜", "돼지갈비"],
    "galbi-jjim": ["갈비찜", "찜갈비"],
    "tteokgalbi": ["떡갈비"],
    "bossam": ["보쌈", "수육"],
    "sogogi-jangjorim": ["장조림"],
    "quail-jangjorim": ["메추리알장조림", "메추리알"],
    "dakgalbi": ["닭갈비", "춘천닭갈비"],
    "dakbokkeumtang": ["닭볶음탕", "닭도리탕"],
    "jjimdak": ["찜닭", "안동찜닭"],
    "dakgangjeong": ["닭강정"],
    "yangnyeom-chicken": ["양념치킨"],
    "ganjang-chicken": ["간장치킨", "허니콤보"],
    "crispy-chicken": ["후라이드치킨", "프라이드치킨", "통닭", "닭튀김"],
    "maneul-tongdak": ["마늘통닭"],
    "cheese-buldak": ["불닭", "치즈불닭"],
    "kkanpunggi": ["깐풍기", "깐풍"],
    "tangsuyuk": ["탕수육", "탕수"],
    "donkkaseu": ["돈가스", "돈까스", "포크커틀릿", "커틀릿"],
    "hambak-steak": ["함박스테이크", "함박"],
    "pork-ribs-bbq": ["폭립", "바비큐립"],
    "buchae-sal-steak": ["부채살스테이크"],
    "cream-chicken-steak": ["닭다리살스테이크", "크림치킨스테이크"],
    "honey-butter-salmon": ["꿀버터연어", "연어구이", "연어스테이크"],
    "garlic-butter-shrimp": ["새우구이", "갈릭새우", "버터새우"],
    "smoked-duck-buchu": ["훈제오리", "오리부추"],
    "ori-jumulleok": ["오리주물럭"],
    "chadol-sukju-bokkeum": ["차돌숙주", "숙주볶음"],
    "doenjang-samgyeopsal": ["삼겹살구이", "된장삼겹"],
    "samgyeopsal-kimchi": ["삼겹살김치", "김치볶음"],
    "kimchi-bokkeumbap": ["김치볶음밥"],
    "tuna-kimchi-rice": ["참치김치볶음밥"],
    "saewoo-bokkeumbap": ["새우볶음밥"],
    "ganjang-egg-rice": ["간장계란볶음밥", "계란볶음밥"],
    "bibimbap": ["비빔밥", "돌솥밥"],
    "jeyuk-deopbap": ["제육덮밥"],
    "tuna-mayo-deopbap": ["참치마요"],
    "spam-mayo": ["스팸마요"],
    "chicken-mayo": ["치킨마요"],
    "curry-rice": ["카레라이스", "카레밥"],
    "omurice": ["오므라이스", "오무라이스"],
    "gyudon": ["규동"],
    "ganjang-gyeranbap": ["간장계란밥"],
    "tuna-jumeokbap": ["주먹밥"],
    "gimbap": ["김밥", "삼각김밥"],
    "gilgeori-toast": ["길거리토스트"],
    "bread-pizza": ["식빵피자", "빵피자"],
    "garlic-baguette": ["갈릭바게트", "마늘바게트"],
    "cream-cheese-garlic-bread": ["갈릭브레드", "크림치즈브레드"],
    "kimchi-jeon": ["김치전"],
    "haemul-pajeon": ["해물파전", "파전"],
    "bungeoppang": ["붕어빵"],
    "hotteok": ["호떡"],
    "scone": ["스콘"],
    "yakgwa": ["약과"],
    "songpyeon": ["송편"],
    "croffle": ["크로플"],
    "egg-tart": ["에그타르트"],
    "lemon-tart": ["레몬타르트"],
    "dubai-cookie": ["두바이쿠키", "두바이"],
    "marshmallow-cookie": ["마시멜로쿠키"],
    "cup-tiramisu": ["티라미수"],
    "yogurt-cheesecake": ["요거트치즈케이크"],
    "souffle-pancake": ["수플레팬케이크", "수플레"],
    "choco-strawberry": ["초코딸기", "딸기초코"],
    "strawberry-cake": ["딸기케이크", "딸기생크림케이크"],
    "strawberry-tanghulu": ["탕후루"],
    "vienna-roll": ["비엔나롤"],
    "santa-brownie-bites": ["브라우니"],
    "hummus-wreath-toast": ["후무스"],
    "tteokbokki": ["떡볶이"],
    "tteok-ramyeon": ["떡라면"],
    "rabokki": ["라볶이"],
    "jjolmyeon": ["쫄면"],
    "bibim-guksu": ["비빔국수"],
    "bibim-naengmyeon": ["비빔냉면"],
    "mul-naengmyeon": ["물냉면"],
    "kong-guksu": ["콩국수"],
    "kalguksu": ["칼국수"],
    "janchi-guksu": ["잔치국수"],
    "sujebi": ["수제비", "옹심이"],
    "yeolmu-guksu": ["열무국수"],
    "yaki-udon": ["야끼우동"],
    "kimchi-udon": ["김치우동"],
    "ganjjajang": ["간짜장", "짜장면", "짜장"],
    "gaji-bokkeum": ["가지볶음"],
    "hobak-bokkeum": ["애호박볶음", "호박볶음"],
    "eomuk-bokkeum": ["어묵볶음", "오뎅볶음"],
    "myeolchi-bokkeum": ["멸치볶음"],
    "jinmichae-bokkeum": ["진미채볶음"],
    "gamja-jorim": ["감자조림"],
    "gamjachae-bokkeum": ["감자채볶음"],
    "sigeumchi-namul": ["시금치나물", "시금치무침"],
    "kongnamul-muchim": ["콩나물무침"],
    "gosari-namul": ["고사리나물"],
    "mu-saengchae": ["무생채"],
    "oi-muchim": ["오이무침", "오이생채"],
    "yeongeun-jorim": ["연근조림"],
    "ueong-jorim": ["우엉조림"],
    "miyeokjulgi-bokkeum": ["미역줄기볶음"],
    "garlic-stem-bokkeum": ["마늘쫑볶음", "마늘종볶음"],
    "kkakdugi": ["깍두기"],
    "donggeurangttaeng": ["동그랑땡"],
    "sausage-bokkeum": ["소시지야채볶음", "소시지볶음"],
    "jjukkumi-bokkeum": ["쭈꾸미볶음", "주꾸미볶음"],
    "ojingeo-bokkeum": ["오징어볶음"],
    "mayak-egg": ["마약계란", "계란장"],
    "gyeranmari": ["계란말이", "달걀말이"],
    "burrata-salad": ["부라타샐러드", "부라타"],
    "la-galbi": ["la갈비", "엘에이갈비"],
    "gopchang-gui": ["곱창구이"],
    "dakbal-bokkeum": ["닭발볶음"],
    "dakddongjip-bokkeum": ["닭똥집볶음"],
    "magic-soy": ["만능간장"],
    "jeyuk-sauce": ["제육양념"],
    "tteokbokki-sauce": ["떡볶이양념"],
    "sesame-salt-sauce": ["참기름장"],
    "garlic-sauce": ["갈릭버터"],
    "red-lace-cups": ["디저트컵"],
    "cucumber-tree-skewers": ["오이꼬치"],
}

# ── 2) 요리 형태 ──────────────────────────────────────────────────────────
# STRONG: 그 자체로 모습이 뚜렷한 요리(밥·면·빵·디저트) — 재료보다 먼저 본다
STRONG = [
    (["볶음밥", "비리야니", "필라우", "리조또", "risotto", "파에야", "라이스", "덮밥", "죽", "그라탕"], "bibimbap"),
    (["파스타", "스파게티", "마카로니", "라자냐", "푸실리", "페투치네", "리가토니", "토르텔리니", "라비올리",
      "카르보나라", "볼로네제", "알프레도", "페스토", "누들", "noodle", "국수", "소바", "우동", "짬뽕"], "yaki-udon"),
    (["카레"], "curry-rice"),
    (["샐러드", "salad", "슬로"], "burrata-salad"),
    (["스튜", "스프", "수프", "soup", "스토브", "chowder", "가스파초", "똠얌"], "doenjang-jjigae"),
    (["케이크", "cake", "컵케이크"], "strawberry-cake"),
    (["쿠키", "cookie", "비스킷", "마들렌", "초콜릿", "초코", "chocolate", "캔디", "퐁당"], "marshmallow-cookie"),
    (["타르트", "tart", "파이", "pie", "타탱"], "lemon-tart"),
    (["푸딩", "무스", "젤리", "아이스크림", "빙수", "셔벗", "요거트", "요구르트", "라떼", "스무디"], "cup-tiramisu"),
    (["빵", "bread", "토스트", "베이글", "브리오슈", "크루아상", "도넛"], "garlic-baguette"),
    (["피자", "pizza"], "bread-pizza"),
    (["김밥", "초밥"], "gimbap"),
    (["떡", "모찌", "모치", "찹쌀", "경단"], "tteokbokki"),
    (["만두", "딤섬", "교자", "엠빠나다", "만두피"], "haemul-pajeon"),
    (["전", "전병", "부침", "빈대떡", "크레이프", "팬케이크", "와플", "도라야키"], "kimchi-jeon"),
    (["튀김", "크로켓", "크로케타", "까스", "커틀릿", "튀긴"], "donkkaseu"),
]

# WEAK: 조리법 낱말 — 재료를 먼저 보고, 재료가 없을 때만 쓴다
WEAK = [
    (["찌개", "찌게", "전골", "나베", "해장국", "국밥", "만두국", "탕"], "doenjang-jjigae"),
    (["찜", "조림", "수육"], "galbi-jjim"),
    (["구이", "그릴", "바비큐", "아사도", "스테이크", "steak"], "buchae-sal-steak"),
    (["볶음", "볶은", "비빔", "무침"], "jeyuk"),
]

# ── 3) 재료 ───────────────────────────────────────────────────────────────
ING = [
    (30, ["닭가슴살", "닭고기", "닭", "치킨", "계육", "chicken", "poultry"], "crispy-chicken"),
    (30, ["돼지고기", "돼지", "삼겹", "목살", "항정", "족발", "베이컨", "포크", "pork", "리브"], "jeyuk"),
    (30, ["소고기", "쇠고기", "사태", "양지", "등심", "안심", "차돌", "갈비", "비프", "beef", "와규"], "sobulgogi"),
    (30, ["양고기", "램", "lamb", "머튼"], "pork-ribs-bbq"),
    (28, ["연어"], "honey-butter-salmon"),
    (28, ["참치", "꽁치", "고등어", "생선", "대구", "명태", "광어", "도미", "코다리", "장어", "삼치",
          "임연수", "숭어", "농어", "청어", "정어리", "멸치", "조기", "가자미", "병어", "참돔", "우럭", "fish", "살몬", "대서양"], "godeungeo-gui"),
    (28, ["새우", "shrimp", "슈림프", "프론"], "garlic-butter-shrimp"),
    (28, ["오징어", "낙지", "문어", "쭈꾸미", "주꾸미"], "ojingeo-bokkeum"),
    (26, ["해물", "해산물", "조개", "홍합", "바지락", "굴", "전복", "꽃게", "크램", "게살"], "haemul-pajeon"),
    (26, ["오리"], "smoked-duck-buchu"),
    (24, ["두부", "연두부", "유부", "콩비지"], "dubu-jorim"),
    (24, ["달걀", "계란", "에그", "egg", "오믈렛", "메추리알"], "gyeranmari"),
    (22, ["감자", "포테이토", "potato"], "gamja-jorim"),
    (22, ["고구마"], "gamja-jorim"),
    (22, ["김치", "묵은지"], "samgyeopsal-kimchi"),
    (20, ["가지"], "gaji-bokkeum"),
    (20, ["애호박", "호박"], "hobak-bokkeum"),
    (18, ["버섯", "표고", "느타리", "새송이", "양송이", "팽이"], "sigeumchi-namul"),
    (16, ["양배추", "채소", "야채", "나물", "시금치", "콩나물", "브로콜리", "비트", "아스파라거스",
          "파프리카", "토마토", "아보카도", "옥수수", "가지", "오이", "당근", "무 ", "우엉", "연근"], "sigeumchi-namul"),
    (16, ["소시지", "소세지", "sausage", "살시차", "메트볼", "미트볼", "햄"], "sausage-bokkeum"),
    (16, ["콩", "렌틸", "병아리콩", "퀴노아"], "sigeumchi-namul"),
    (10, ["고기", "미트", "meat"], "jeyuk"),
    (10, ["밥", "rice", "찹쌀밥"], "bibimbap"),
]

CAT = {"반찬": "sigeumchi-namul", "고기": "jeyuk", "밥·덮밥·간식": "bibimbap", "국·찌개": "doenjang-jjigae"}
LAST = "bibimbap"
# '세 가지'·'두 가지'의 '가지'를 채소로 오해하지 않게 지운다
FALSE = re.compile(r"(세|두|한|몇|여러|한두|두세|네|다섯)\s*가지")


def norm(s):
    s = FALSE.sub(" ", s or "")
    return re.sub(r"\s+", "", s).lower()


def build():
    recipes = json.load(open(PUB, encoding="utf-8"))["recipes"]
    have = {os.path.splitext(f)[0] for f in os.listdir(IMG) if f.endswith(".jpg")}

    dish = sorted(((norm(k), s) for s, ks in DISH.items() for k in ks), key=lambda x: -len(x[0]))
    strong = sorted(((norm(k), s) for ks, s in STRONG for k in ks), key=lambda x: -len(x[0]))
    weak = sorted(((norm(k), s) for ks, s in WEAK for k in ks), key=lambda x: -len(x[0]))
    ing = sorted(((norm(k), s, w) for w, ks, s in ((w, ks, s) for w, ks, s in ING) for k in ks),
                 key=lambda x: (-x[2], -len(x[0])))

    for slug in list(DISH) + [s for _, s in STRONG] + [x[1] for x in ing] + [s for _, s in WEAK] + list(CAT.values()):
        if slug not in have:
            sys.exit("!! 사진 없음: %s.jpg" % slug)

    mapping, approx, stats = {}, [], {"dish": 0, "form": 0, "ing": 0, "cat": 0}
    for r in recipes:
        n = norm(r["name"])
        slug, tier = None, None
        for k, s in dish:
            if k in n:
                slug, tier = s, "dish"
                break
        if not slug:
            for k, s in strong:
                if k in n:
                    slug, tier = s, "form"
                    break
        if not slug:
            for k, s, w in ing:
                if k in n:
                    slug, tier = s, "ing"
                    break
        if not slug:
            for k, s in weak:
                if k in n:
                    slug, tier = s, "form"
                    break
        if not slug:
            slug, tier = CAT.get(r["category"], LAST), "cat"
        mapping[r["id"]] = slug
        stats[tier] += 1
        if tier != "dish":
            approx.append(r["id"])

    json.dump({"v": 1, "map": mapping, "approx": approx},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    total = len(recipes)
    print("공개 레시피 %d개 → 사진 배정 완료" % total)
    print("  이름 일치 %d (%.0f%%) · 형태 %d · 재료 %d · 분류 %d"
          % (stats["dish"], 100 * stats["dish"] / total, stats["form"], stats["ing"], stats["cat"]))
    print("  참고 사진 표시 %d개" % len(approx))
    print("  파일 %s (%.0fKB) · 쓰인 사진 %d종"
          % (os.path.relpath(OUT, ROOT), os.path.getsize(OUT) / 1024, len(set(mapping.values()))))
    return mapping, set(approx), recipes


if __name__ == "__main__":
    mapping, approx, recipes = build()
    if "--sample" in sys.argv:
        step = max(1, len(recipes) // 45)
        for r in recipes[::step]:
            print(("참고 " if r["id"] in approx else "완성 "), r["name"][:34], "→", mapping[r["id"]])
