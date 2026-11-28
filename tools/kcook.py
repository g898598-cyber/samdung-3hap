#!/usr/bin/env python3
"""번역문 후보정 — 단위·불 세기·요리 용어를 한국 가정 요리 표현으로 다듬는다."""
import re

# ── 공통 치환 ────────────────────────────────────────────────
GLOBAL = [
    ("테이블스푼", "큰술"), ("티스푼", "작은술"), ("테이블 스푼", "큰술"), ("티 스푼", "작은술"),
    ("중간 정도의 센 불", "중강불"), ("중간 정도의 불", "중불"), ("중간 불", "중불"),
    ("중간-높은 불", "중강불"), ("중간 높은 불", "중강불"), ("중간 센 불", "중강불"),
    ("매우 센 불", "강불"), ("높은 불", "강불"), ("센 불", "강불"),
    ("약한 불", "약불"), ("낮은 불", "약불"), ("가장 낮은 불", "약불"),
    ("하십시오", "하세요"), ("십시오", "세요"),
    ("충전물", "속 재료"), ("속재료", "속 재료"),
    ("밤나무", "밤"), ("대황", "루바브"), ("질경이", "플랜틴"), ("새로운 ", "햇"),
    ("미트로브", "미트로프"), ("샬롯", "셜롯"), ("누옥참", "느억짬"),
    ("양 고추 냉이", "홀스래디시"), ("물고기", "생선"),
    ("함께 털어서", "함께 휘저어"), ("털어서", "휘저어"), ("휘젓습니다", "휘젓습니다"),
    ("중간 프라이팬", "중간 크기 프라이팬"), ("중간 그릇", "중간 크기 볼"),
    ("중간 냄비", "중간 크기 냄비"), ("작은 프라이팬", "작은 프라이팬"),
    ("즉시 봉사하세요", "바로 드세요"), ("봉사하고 즐기세요", "맛있게 드세요"), ("봉사할 준비가 되었습니다", "완성되었습니다"),
    ("봉사할 준비가", "낼 준비가"), ("봉사하세요", "드세요"), ("봉사합니다", "냅니다"), ("봉사하다", "내다"), ("봉사하고", "내고"),
    ("유약을 입혀", "윤이 나게 해"),
    ("양질의 거친 밀가루", "세몰리나"), ("충전 혼합물", "속 재료"), ("충전재", "속 재료"),
    ("처리하지 마세요", "돌리지 마세요"), ("처리합니다", "돌립니다"), ("처리하세요", "돌리세요"),
    ("충전 ", "속 "), ("손잡이 버터", "버터 약간"), ("손잡이 생강", "생강 약간"),
    ("희미해질 때까지", "기름이 반짝일 때까지"), ("중간 정도까지", "중불로"),
    ("냄비 사워 크림", "사워크림"), ("핀치 커민", "커민 약간"), ("핀치 파프리카", "파프리카 약간"),
    ("대시 솔트", "소금 약간"), ("대시 소금", "소금 약간"), ("개의 주스", "개즙"), ("의 주스", "즙"),
    (" ,", ","), (" .", "."), (" :", ":"),
]

HEADINGS = {
    "DIRECTIONS": "만드는 법", "DIRECTIONS:": "만드는 법", "INSTRUCTIONS": "만드는 법",
    "INSTRUCTIONS:": "만드는 법", "METHOD": "만드는 법", "METHOD:": "만드는 법",
    "PREPARATION": "준비", "PREPARATION:": "준비", "INGREDIENTS": "재료", "INGREDIENTS:": "재료",
    "STEPS": "만드는 법", "STEPS:": "만드는 법", "기타": "기타",
}

# ── 수량·단위 ────────────────────────────────────────────────
FRAC = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": 0.125}
NUM_RE = r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?|[½¼¾⅓⅔⅛])"


def _num(tok):
    tok = tok.strip()
    if tok in FRAC:
        return FRAC[tok]
    if "/" in tok:
        a, b = tok.replace(" ", "").split("/")
        try:
            return float(a) / float(b)
        except ZeroDivisionError:
            return None
    try:
        return float(tok)
    except ValueError:
        return None


def _fmt(v, unit):
    if v >= 100:
        v = round(v / 10.0) * 10
    elif v >= 10:
        v = round(v)
    else:
        v = round(v, 1)
    s = ("%g" % v)
    return s + unit


def _conv(text, pattern, factor, unit, when=None):
    def rep(m):
        v = _num(m.group(1))
        if v is None:
            return m.group(0)
        if when and not when(v):
            return m.group(0)
        return _fmt(v * factor, unit)
    return re.sub(pattern, rep, text)


def units(text):
    text = _conv(text, NUM_RE + r"\s*(?:파운드|파운드|lbs?|파운드)", 453.6, "g")
    text = _conv(text, NUM_RE + r"\s*(?:온스|oz)", 28.35, "g")
    text = _conv(text, NUM_RE + r"\s*(?:쿼트|qt)", 0.946, "L")
    text = re.sub(NUM_RE + r"\s*인치",
                  lambda m: _fmt((_num(m.group(1)) or 0) * 2.54, "cm") if _num(m.group(1)) else m.group(0),
                  text)
    text = re.sub(NUM_RE + r"\s*°?\s*F(?![A-Za-z])", lambda m: _fmt(((_num(m.group(1)) or 0) - 32) * 5 / 9, "°C"), text)
    text = re.sub(r"화씨\s*" + NUM_RE + r"\s*도?", lambda m: _fmt(((_num(m.group(1)) or 0) - 32) * 5 / 9, "°C"), text)
    return text


def polish(ko, en=""):
    ko = (ko or "").strip()
    if ko in HEADINGS:
        return HEADINGS[ko]
    ko = units(ko)
    for a, b in GLOBAL:
        ko = ko.replace(a, b)
    low = (en or "").lower()
    if "고추장" in ko and "gochujang" not in low:
        ko = ko.replace("고추장", "핫소스")
    if "egg roll" in low:
        ko = ko.replace("계란말이", "에그롤").replace("달걀말이", "에그롤")
    if "vine" in low and "포도나무" in ko:
        ko = ko.replace("포도나무", "덩굴")
    ko = re.sub(r"[^.\s]*의?\s*유약을 제거합니다", "팬 바닥의 눌은 재료를 풀어냅니다", ko)
    ko = re.sub(r"[^.\s]*의?\s*유약을 제거하고", "팬 바닥의 눌은 재료를 풀어내고", ko)
    ko = re.sub(r"[^.\s]*의?\s*유약을 제거하세요", "팬 바닥의 눌은 재료를 풀어내세요", ko)
    ko = ko.replace("유약을 바릅니다", "윤이 나게 바릅니다")
    if ":" in ko[-4:]:
        ko = re.sub(r"(요리|만들|준비|조리)하세요\s*:$", "만들기:", ko)
        ko = re.sub(r"(요리|만들|준비|조리)합니다\s*:$", "만들기:", ko)
        ko = re.sub(r"(만드세요|준비하세요)\s*:$", "만들기:", ko)
    ko = re.sub(r"그라운드\s+(\S+)", r"\1 가루", ko)
    ko = re.sub(r"(\d+°C)\s*\(섭씨[^)]*\)", r"\1", ko)
    ko = re.sub(r"섭씨\s*(\d+)\s*도?\s*/\s*(\d+°C)", r"\2", ko)
    ko = re.sub(r"\s+", " ", ko)
    return ko.strip()


# ── 재료 줄 ──────────────────────────────────────────────────
ING_PREFIX = [
    (r"^(?:to serve|serve)\s+(.+)$", "곁들임: {}"),
    (r"^to taste\s+(.+)$", "{} 약간"),
    (r"^(?:garnish with|garnish)\s+(.+)$", "고명: {}"),
    (r"^for brushing\s+(.+)$", "{}(바르는 용)"),
    (r"^for frying\s+(.+)$", "{}(튀김용)"),
    (r"^for dusting\s+(.+)$", "{}(뿌리는 용)"),
    (r"^to glaze\s+(.+)$", "{}(표면에 바르는 용)"),
    (r"^topping\s+(.+)$", "고명: {}"),
    (r"^optional\s+(.+)$", "{}(선택)"),
]


def split_prefix(en):
    """'To serve Duck Sauce' → ('곁들임: {}', 'Duck Sauce') / None"""
    for pat, fmt in ING_PREFIX:
        m = re.match(pat, en.strip(), re.I)
        if m:
            return fmt, m.group(1).strip()
    return None


def ingredient(ko, en):
    ko = polish(ko, en)

    ko = ko.replace("꼬집기", "약간").replace("꼬집어", "약간").replace("한 꼬집", "약간")
    ko = _ing_units(ko)
    for a, b in ING_FIX:
        if a in ko:
            ko = ko.replace(a, b)
    ko = re.sub(r"(를|을)\s*약간$", " 약간", ko)
    ko = _reorder(ko)
    ko = re.sub(r"\s*(을|를)\s*제공하기 위해$", " (곁들임)", ko)
    ko = re.sub(r"\s*제공하기 위해$", "", ko)
    ko = re.sub(r"\s*브러싱용$", "(바르는 용)", ko)
    return re.sub(r"\s+", " ", ko).strip()


# ── 요리 이름 ────────────────────────────────────────────────
NAME_FIX = {
    "Air Fryer Egg Rolls": "에어프라이어 에그롤",
    "Beef Lo Mein": "비프 러우미엔",
    "Chicken Congee": "닭죽",
    "Sweet and Sour Chicken": "닭고기 탕수육",
    "Sweet and Sour Pork": "돼지고기 탕수육",
    "Japanese gohan rice": "일본식 밥(고한)",
    "Tonkatsu pork": "돈카츠",
    "Beetroot latkes": "비트 라트케",
    "Blackberry Fool": "블랙베리 풀",
    "Date squares": "대추 스퀘어",
    "Fish fofos": "생선 포포스",
    "Spotted Dick": "스파티드 딕(영국 건포도 푸딩)",
    "Toad In The Hole": "토드 인 더 홀(소시지 요크셔 푸딩)",
    "Sweet and Sour": "탕수육",
    "Vegetarian Chilli": "채식 칠리",
    "Apple pie pops": "애플파이 팝",
    "Apricot & Turkish delight mess": "살구·터키시 딜라이트 메스",
    "Banana den Forno": "오븐 구이 바나나",
    "Split Pea Soup": "완두콩 수프",
    "Strawberry Rhubarb Pie": "딸기 루바브 파이",
    "Quark and Rhubarb Pie": "쿼크 루바브 파이",
    "Pan-fried hake, white bean & chorizo broth": "팬구이 헤이크와 흰 콩·초리조 국물",
    "Clear Soup with Semolina Dumplings": "세몰리나 만두 맑은 수프",
    "Codfish deviled eggs": "대구 데빌드 에그",
    "Dal fry": "달 프라이(인도 렌틸콩 볶음)",
    "Grits": "그리츠(옥수수 죽)",
    "Black bean & meat stew - feijoada": "페이조아다(검은콩 고기 스튜)",
    "Crock Pot Chicken Baked Tacos": "슬로우쿠커 치킨 타코",
    "Flan": "플랑",
    "Griddled aubergines with sesame dressing": "참깨 드레싱을 곁들인 가지 구이",
    "Old-fashioned Danish Apple Trifle": "덴마크식 사과 트라이플",
    "Oyster Mushroom Soup": "느타리버섯 수프",
    "Picadillo de Vainicas (Green Beans Picadillo)": "피카디요 데 바이니카스(그린빈 피카디요)",
    "Presh me Oriz Leek and Rice Bake": "리크와 쌀 오븐구이(알바니아)",
    "Tall Skoleboller": "스콜레볼러(노르웨이 시나몬 빵)",
    "Tavë me Presh ska Mish Meatless Leek Bake": "고기 없는 리크 오븐구이(알바니아)",
    "Turkey Bánh mì": "칠면조 반미",
    "Venezuelan turnovers": "베네수엘라 턴오버(고기 파이)",
    "Vietnamese veg parcels": "베트남 채소 롤",
    "Saltfish and Ackee": "솔트피시와 아키",
    "Laksa King Prawn Noodles": "락사 새우 국수",
    "Lamb Rogan josh": "양고기 로건 조시",
    "Slagroomtaart": "슬라흐룸타르트(네덜란드 크림 케이크)",
    "Venezuelan Shredded Beef": "베네수엘라식 찢은 소고기",
    "kabse": "카브사(사우디 쌀밥)",
    "Banana Pancakes": "바나나 팬케이크",
    "Mango Tropical Salsa": "망고 트로피컬 살사",
    "Baghlaw-e-Khanagi": "바글라우에 카나기(아프가니스탄 페이스트리)",
    "Feteer Meshaltet": "페티르 메샬테트(이집트 페이스트리)",
    "Gevulde speculaas": "헤불더 스페큘라스(네덜란드 향신료 과자)",
}


def name(ko, en):
    if en in NAME_FIX:
        return NAME_FIX[en]
    ko = polish(ko, en)
    ko = re.sub(r"\s*레시피$", "", ko)
    ko = ko.replace(" & ", "·")
    ko = re.sub(r"^(\S+)\s*\(([^)]+)\)$", lambda m: m.group(0), ko)
    return ko.strip()


# ── 재료 표현 다듬기 ─────────────────────────────────────────
ING_FIX = [
    ("소화제 비스킷", "다이제스티브 비스킷"), ("튀긴 콩", "리프라이드 빈"),
    ("다용도 밀가루", "중력분"), ("일반 밀가루", "중력분"), ("평범한 밀가루", "중력분"),
    ("흑설탕", "설탕"), ("중국 잎", "청경채"), ("핀치 페퍼", "후추 약간"),
    ("핀치 소금", "소금 약간"), ("손잡이 생강", "생강 한 조각"),
    ("소수의 고수풀 잎", "고수 잎 한 줌"), ("고수풀", "고수"), ("다발", "한 단"),
    ("생선 소스", "피시 소스"), ("참깨씨", "참깨"), ("소금맛을 보려면", "소금 약간"),
    ("후추맛을 보려면", "후추 약간"), ("맛을 보려면", "약간"), ("계란", "달걀"),
    ("버거번", "버거 번"), ("소금 한 꼬집", "소금 약간"), ("한줌", "한 줌"),
]

QTY_UNIT = r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?|[½¼¾⅓⅔⅛])"
UNIT_WORD = r"(큰술|작은술|컵|개|쪽|대|장|캔|봉지|줄기|조각|g|kg|ml|L|리터|그램)"


def _ing_units(ko):
    ko = re.sub(r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?)\s*(?:tbs|tbsp|tablespoons?|TBSP)\b", r"\1큰술", ko)
    ko = re.sub(r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?)\s*(?:tsp|tsps|teaspoons?)\b", r"\1작은술", ko)
    ko = re.sub(r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?)\s*(?:pounds?|lbs?)\b", lambda m: _fmt((_num(m.group(1)) or 0) * 453.6, "g"), ko)
    ko = re.sub(r"(\d+\s*/\s*\d+|\d+(?:\.\d+)?)\s*(?:oz|ounces?)\b", lambda m: _fmt((_num(m.group(1)) or 0) * 28.35, "g"), ko)
    return ko


def _reorder(ko):
    """'1/2 작은술 소금' → '소금 1/2작은술', '2 할라피뇨' → '할라피뇨 2개'"""
    m = re.match(r"^" + QTY_UNIT + r"\s*" + UNIT_WORD + r"\s+(.+)$", ko)
    if m:
        q, u, rest = m.group(1), m.group(2), m.group(3)
        return "%s %s%s" % (rest.strip(), q, u)
    m = re.match(r"^" + QTY_UNIT + r"\s+(.+)$", ko)
    if m:
        q, rest = m.group(1), m.group(2)
        if not re.match(r"^(큰술|작은술|컵|개|쪽|대|장|캔|g|kg|ml|L)", rest):
            return "%s %s개" % (rest.strip(), q)
    return ko


TAGS = {
    "Alcoholic": "술안주", "BBQ": "바베큐", "Baking": "베이킹", "Beans": "콩",
    "Breakfast": "아침식사", "Brunch": "브런치", "Bun": "번", "Cake": "케이크",
    "Calorific": "고열량", "Caramel": "캐러멜", "Casserole": "캐서롤", "Celebration": "잔치",
    "Cheap": "저렴한", "Cheasy": "치즈", "Cheesy": "치즈맛", "Chilli": "매콤한", "Chocolate": "초콜릿",
    "Christmas": "크리스마스", "Curry": "카레", "Dairy": "유제품", "DateNight": "데이트",
    "Desert": "디저트", "DinnerParty": "파티요리", "Easter": "부활절", "Egg": "달걀", "Eid": "이드",
    "Expensive": "고급", "Fish": "생선", "Fresh": "산뜻한", "Fruity": "과일향", "Fusion": "퓨전",
    "Glazed": "글레이즈", "Greasy": "기름진", "Halloween": "할로윈", "Haloween": "할로윈",
    "HangoverFood": "해장", "Heavy": "든든한", "HighFat": "고지방", "Kebab": "케밥", "Keto": "케토",
    "Light": "가벼운", "LowCalorie": "저칼로리", "LowCarbs": "저탄수", "MainMeal": "한 끼",
    "Meat": "고기", "Mild": "순한맛", "Nutty": "고소한", "Onthego": "간편식", "Paella": "빠에야",
    "Paleo": "팔레오", "Pancake": "팬케이크", "Party": "파티", "Pasta": "파스타", "Pie": "파이",
    "Pudding": "푸딩", "Pulse": "콩류", "Salad": "샐러드", "Sandwich": "샌드위치", "Sausages": "소시지",
    "Savory": "짭짤한", "Seafood": "해산물", "Shellfish": "조개류", "SideDish": "곁들임",
    "Snack": "간식", "Soup": "수프", "Sour": "새콤한", "Speciality": "별미", "Spicy": "매운맛",
    "Stew": "스튜", "Streetfood": "길거리음식", "StrongFlavor": "진한맛", "Summer": "여름",
    "Sweet": "달콤한", "Tart": "타르트", "Treat": "간식", "UnHealthy": "기름진",
    "Vegan": "비건", "Vegetables": "채소", "Vegetarian": "채식", "Warm": "따뜻한",
    "Warming": "몸보신", "heavy": "든든한",
}
