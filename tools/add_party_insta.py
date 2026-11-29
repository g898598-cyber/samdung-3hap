#!/usr/bin/env python3
"""v2.0.0 — 인스타그램 파티 레시피 6개 추가 (실사 사진 · 짧은 릴스 연결)
   python3 tools/add_party_insta.py
"""
import json, os, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "data", "recipes.json")
YT = os.path.join(ROOT, "data", "youtube_links.json")

PEOPLE = {
    "chuchu": {"name": "추추의 한끼식사", "handle": "@chuchu_cook"},
    "eonam": {"name": "어남선생 류수영", "handle": None},
    "ttakdaki": {"name": "1분 요리 뚝딱이형", "handle": "@1mincook"},
    "okjubu": {"name": "옥주부(정종철)", "handle": "@옥주부-odj"},
}


def yt_entry(person, dish):
    p = PEOPLE[person]
    if p["handle"]:
        u = "https://www.youtube.com/%s/search?query=%s" % (
            urllib.parse.quote(p["handle"], safe="@"), urllib.parse.quote(dish))
    else:
        u = "https://www.youtube.com/results?search_query=" + urllib.parse.quote("어남선생 류수영 " + dish + " 레시피")
    return {"type": "search", "title": "%s에서 '%s' 영상 찾기" % (p["name"], dish), "url": u}


def ig_photo(user, url):
    return {"source": "인스타그램 @" + user, "artist": "@" + user,
            "license": "원작자 게시물(출처 표기)", "page": url}


NEW = [
    {
        "id": "cream-wreath-dip", "name": "크리스마스 크림치즈 화환 딥",
        "category": "밥·덮밥·간식", "cats": ["메인요리", "파티"], "party": ["크리스마스", "생일"],
        "tagline": "크래커로 떠먹는 크림치즈 화환",
        "time": 10, "difficulty": "쉬움", "baseServings": 4, "rank": 301,
        "image": "assets/images/cream-wreath-dip.jpg",
        "intro": "접시 가운데에 유리컵을 세워 두고 크림치즈를 둘레에 두르면 화환 모양이 그대로 나옵니다. 불 안 쓰고 10분이면 손님이 오기 전에 완성됩니다.",
        "ingredients": {"main": [
            {"n": "크림치즈", "q": 200, "u": "g"},
            {"n": "그릭요거트", "q": 2, "u": "큰술"},
            {"n": "딸기잼(또는 크랜베리 잼)", "q": 4, "u": "큰술"},
            {"n": "올리브", "q": 10, "u": "알"},
            {"n": "루꼴라(또는 딜)", "q": None, "u": "한 줌"},
            {"n": "크래커", "q": 30, "u": "장"}],
            "sauce": [
            {"n": "꿀", "q": 1, "u": "큰술"},
            {"n": "소금", "q": None, "u": "약간"},
            {"n": "통후추", "q": None, "u": "약간"}]},
        "steps": [
            {"title": "컵 세우기", "desc": "큰 접시 가운데에 작은 유리컵을 엎어 세웁니다. 화환의 구멍이 될 자리입니다.", "timer": None},
            {"title": "크림치즈 두르기", "desc": "크림치즈에 그릭요거트·꿀·소금을 섞어 부드럽게 만든 뒤, 스푼으로 컵 둘레에 2cm 높이로 둥글게 두릅니다.", "timer": None},
            {"title": "허브 올리기", "desc": "루꼴라나 딜을 잎만 떼어 크림치즈 위에 살짝 눌러 붙입니다. 초록이 고르게 보이게 8~10군데 나눠 올리세요.", "timer": None},
            {"title": "컵 빼기", "desc": "컵을 살며시 들어 냅니다. 크림치즈가 무너지면 스푼으로 모양만 다듬으면 됩니다.", "timer": None},
            {"title": "잼·올리브", "desc": "잼을 크림치즈 위에 띄엄띄엄 올리고, 올리브를 간격을 두고 얹습니다.", "timer": None},
            {"title": "크래커 두르기", "desc": "화환 바깥쪽으로 크래커를 둥글게 세워 배치합니다. 먹기 직전에 두르면 크래커가 바삭합니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "크림치즈 리스 딥",
        "tipPoints": [
            "크림치즈는 냉장고에서 30분 미리 꺼내 두면 스푼으로 모양 내기 쉽습니다.",
            "잼은 딸기·크랜베리·페퍼 콘피튀르 어느 것이든 좋고, 산미가 있는 쪽이 크림치즈와 잘 맞습니다.",
            "크래커는 먹기 10분 전에 두르세요. 미리 두면 눅눅해집니다.",
            "남으면 냉장 2일. 다음 날은 빵에 발라 먹어도 좋습니다."],
    },
    {
        "id": "red-lace-cups", "name": "레드 레이스 크리스마스 디저트 컵",
        "category": "디저트", "cats": ["디저트", "파티"], "party": ["크리스마스", "생일"],
        "tagline": "설탕 레이스 컵에 생크림·석류",
        "time": 35, "difficulty": "보통", "baseServings": 4, "rank": 302,
        "image": "assets/images/red-lace-cups.jpg",
        "intro": "빨간 설탕을 실처럼 흘려 컵 모양으로 굳힌 뒤 생크림과 석류를 채웁니다. 사진처럼 얇고 바삭한 레이스가 나오려면 불을 약하게 유지하는 것이 전부입니다.",
        "ingredients": {"main": [
            {"n": "설탕", "q": 100, "u": "g"},
            {"n": "물엿", "q": 20, "u": "g"},
            {"n": "레드 식용색소", "q": 2, "u": "방울"},
            {"n": "생크림", "q": 200, "u": "ml"},
            {"n": "석류 알", "q": 60, "u": "g"},
            {"n": "피스타치오", "q": 10, "u": "g"}],
            "sauce": [
            {"n": "설탕", "q": 2, "u": "큰술"},
            {"n": "바닐라 익스트랙", "q": 0.5, "u": "작은술"}]},
        "steps": [
            {"title": "컵 준비", "desc": "작은 유리컵이나 머핀 틀을 뒤집어 놓고 종이호일을 깝니다. 레이스가 굳으면 바로 떼어 낼 자리입니다.", "timer": None},
            {"title": "설탕 녹이기", "desc": "냄비에 설탕·물엿을 넣고 약불에서 젓지 말고 녹입니다. 가장자리가 갈색이 되면 불을 끕니다.", "timer": 300},
            {"title": "색 넣기", "desc": "레드 색소 2방울을 넣고 젓개로 한 번만 섞습니다. 너무 많이 섞으면 결정이 생깁니다.", "timer": None},
            {"title": "레이스 만들기", "desc": "숟가락으로 설탕을 떠서 뒤집힌 컵 위에 가로세로로 실처럼 흘립니다. 3~4초 안에 굳습니다.", "timer": None},
            {"title": "떼어내기", "desc": "완전히 굳으면(약 30초) 컵에서 살며시 떼어 접시에 놓습니다. 가장자리가 깨지면 그대로 쓰면 됩니다.", "timer": 30},
            {"title": "크림 채우기", "desc": "생크림에 설탕·바닐라를 넣고 단단하게 휘핑해 짤주머니로 컵에 채웁니다.", "timer": 180},
            {"title": "마무리", "desc": "석류 알과 굵게 다진 피스타치오를 올립니다. 먹기 직전에 채워야 컵이 녹지 않습니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "설탕 레이스 컵",
        "tipPoints": [
            "설탕은 젓지 말고 기울여 녹여야 결정이 안 생기고 투명한 레이스가 나옵니다.",
            "습한 날에는 레이스가 금방 끈적해집니다. 에어컨·제습기 아래에서 만들고 먹기 직전에 채우세요.",
            "컵에 채울 크림은 90%만. 넘치면 레이스가 녹아 내립니다.",
            "레이스 컵은 밀폐 용기에 담아 실온 1일 보관. 냉장고에 넣으면 눅눅해집니다."],
    },
    {
        "id": "santa-brownie-bites", "name": "딸기 산타 브라우니 한입",
        "category": "디저트", "cats": ["디저트", "파티"], "party": ["크리스마스", "생일"],
        "tagline": "브라우니 위에 딸기 산타",
        "time": 45, "difficulty": "보통", "baseServings": 6, "rank": 303,
        "image": "assets/images/santa-brownie-bites.jpg",
        "intro": "머핀 틀에 반죽을 반만 부어 납작한 브라우니를 굽고, 그 위에 흰 크림과 딸기를 얹어 산타 모자를 만듭니다. 아이들과 같이 만들기 좋습니다.",
        "ingredients": {"main": [
            {"n": "다크초콜릿", "q": 100, "u": "g"},
            {"n": "버터", "q": 80, "u": "g"},
            {"n": "설탕", "q": 80, "u": "g"},
            {"n": "계란", "q": 2, "u": "개"},
            {"n": "박력분", "q": 60, "u": "g"},
            {"n": "딸기", "q": 12, "u": "알"},
            {"n": "생크림", "q": 150, "u": "ml"},
            {"n": "초콜릿 방울(눈·코)", "q": 20, "u": "알"}],
            "sauce": [
            {"n": "코코아파우더", "q": 1, "u": "큰술"},
            {"n": "설탕(크림용)", "q": 1.5, "u": "큰술"},
            {"n": "소금", "q": None, "u": "한 꼬집"}]},
        "steps": [
            {"title": "초콜릿 녹이기", "desc": "다크초콜릿과 버터를 중탕이나 전자레인지(30초씩)로 녹입니다.", "timer": None},
            {"title": "반죽", "desc": "설탕·계란을 섞고 녹인 초콜릿, 코코아파우더, 소금, 박력분 순서로 넣어 주걱으로 자릅니다.", "timer": None},
            {"title": "굽기", "desc": "머핀 틀에 유산지를 깔고 반죽을 1/3만 부어 180도에서 12분 굽습니다. 가운데가 살짝 촉촉해도 괜찮습니다.", "timer": 720},
            {"title": "크림 만들기", "desc": "차가운 생크림에 설탕을 넣고 단단하게 휘핑해 짤주머니(별 모양 깍지)에 담습니다.", "timer": 180},
            {"title": "산타 만들기", "desc": "브라우니 위에 크림을 수염 모양으로 짜고, 위를 자른 딸기를 모자로 올립니다. 잎을 깨끗이 다듬으세요.", "timer": None},
            {"title": "얼굴 붙이기", "desc": "크림 끝에 초콜릿 방울로 눈과 코를 붙이고, 모자 끝에도 작은 크림을 올립니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "딸기 산타 브라우니",
        "tipPoints": [
            "딸기는 씻어 물기를 완전히 닦아야 크림이 미끄러지지 않습니다.",
            "브라우니는 반죽을 얇게 부어야 딸기를 얹었을 때 무너지지 않습니다.",
            "초콜릿 방울이 없으면 초콜릿을 짤주머니에 넣어 점으로 찍어도 됩니다.",
            "만든 뒤 냉장 1일. 딸기에서 물이 나오니 먹기 2시간 전에 꺼내 두세요."],
    },
    {
        "id": "strawberry-santa", "name": "생크림 딸기 산타",
        "category": "디저트", "cats": ["디저트", "파티"], "party": ["크리스마스", "생일"],
        "tagline": "딸기·크림·초코 세 가지로",
        "time": 15, "difficulty": "쉬움", "baseServings": 4, "rank": 304,
        "image": "assets/images/strawberry-santa.jpg",
        "intro": "재료가 세 가지뿐인 초간단 산타. 딸기 밑동을 납작하게 잘라 세우고 그 위에 크림과 모자를 얹으면 바로 접시에 설 수 있습니다.",
        "ingredients": {"main": [
            {"n": "딸기", "q": 12, "u": "알"},
            {"n": "생크림", "q": 120, "u": "ml"},
            {"n": "마스카포네", "q": 40, "u": "g"},
            {"n": "초콜릿 스프링클", "q": None, "u": "약간"},
            {"n": "빨간 설탕 구슬", "q": 12, "u": "알"}],
            "sauce": [
            {"n": "슈가파우더", "q": 2, "u": "큰술"},
            {"n": "바닐라 익스트랙", "q": 0.5, "u": "작은술"}]},
        "steps": [
            {"title": "딸기 자르기", "desc": "딸기 밑동을 2mm만 잘라 평평하게 만듭니다. 위쪽 1/4은 모자로 따로 잘라 둡니다.", "timer": None},
            {"title": "딸기 세우기", "desc": "평평하게 자른 면을 아래로 두어 접시에 세웁니다.", "timer": None},
            {"title": "크림 만들기", "desc": "생크림에 슈가파우더·바닐라를 넣고 단단하게 휘핑한 뒤 마스카포네를 넣어 한 번 더 섞습니다.", "timer": 180},
            {"title": "수염 짜기", "desc": "딸기 몸통 위에 크림을 원형으로 짭니다. 별 모양 깍지로 짜면 더 예쁩니다.", "timer": None},
            {"title": "모자 얹기", "desc": "잘라 둔 딸기 위쪽을 크림 위에 얹고, 끝에 크림을 조금 짜서 방울을 만듭니다.", "timer": None},
            {"title": "얼굴 넣기", "desc": "크림에 초콜릿 스프링클로 눈을, 빨간 설탕 구슬로 코를 붙입니다. 단추 세 개를 몸통에 붙입니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "딸기 산타",
        "tipPoints": [
            "크림에 마스카포네를 섞으면 짜 놓은 모양이 잘 무너지지 않습니다.",
            "딸기 밑동을 자르지 않으면 서지 않고 굴러가니 2mm라도 평평하게 자르세요.",
            "초콜릿 스프링클이 없으면 젓가락에 초콜릿을 묻혀 점을 찍으면 됩니다.",
            "크림을 짠 뒤 20분이 지나면 흐르니 만들자마자 내세요."],
    },
    {
        "id": "cucumber-tree-skewers", "name": "오이 크리스마스 트리 꼬치",
        "category": "밥·덮밥·간식", "cats": ["반찬", "파티"], "party": ["크리스마스"],
        "tagline": "방울토마토·오이·치즈 별",
        "time": 20, "difficulty": "쉬움", "baseServings": 4, "rank": 305,
        "image": "assets/images/cucumber-tree-skewers.jpg",
        "intro": "오이를 얇게 저며 아코디언처럼 접어 꼬치에 끼우면 크리스마스 트리가 됩니다. 불을 쓰지 않고 칼과 꼬치만 있으면 되니 손님 오기 직전에 만들어도 좋습니다.",
        "ingredients": {"main": [
            {"n": "방울토마토", "q": 20, "u": "알"},
            {"n": "오이(긴 것)", "q": 2, "u": "개"},
            {"n": "슬라이스 체다치즈", "q": 6, "u": "장"},
            {"n": "이쑤시개(또는 꼬치)", "q": 20, "u": "개"},
            {"n": "다진 허브(딜·파슬리)", "q": None, "u": "약간"}],
            "sauce": [
            {"n": "올리브오일", "q": 2, "u": "큰술"},
            {"n": "꿀머스터드", "q": 1, "u": "큰술"},
            {"n": "레몬즙", "q": 1, "u": "큰술"},
            {"n": "소금", "q": None, "u": "약간"}]},
        "steps": [
            {"title": "오이 저미기", "desc": "오이를 세로로 반 갈라 씨를 살짝 긁어 내고, 필러로 길게 얇게 저밉니다(2mm).", "timer": None},
            {"title": "물기 빼기", "desc": "저민 오이에 소금을 살짝 뿌려 5분 두었다가 키친타월로 물기를 닦습니다. 그래야 꼬치에 잘 붙습니다.", "timer": 300},
            {"title": "치즈 별", "desc": "슬라이스 체다를 별 모양 틀(또는 칼)로 20개 찍어 냅니다.", "timer": None},
            {"title": "트리 만들기", "desc": "꼬치에 방울토마토를 먼저 꽂고, 오이를 지그재그로 접어 끼웁니다. 위로 갈수록 폭이 좁아지게 하세요.", "timer": None},
            {"title": "별 얹기", "desc": "꼬치 맨 위에 치즈 별을 꽂아 마무리합니다.", "timer": None},
            {"title": "드레싱", "desc": "올리브오일·꿀머스터드·레몬즙·소금을 섞어 살짝 뿌리고 다진 허브를 올립니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "오이 트리 꼬치",
        "tipPoints": [
            "오이 물기를 닦지 않으면 드레싱이 흘러 접시가 젖습니다.",
            "치즈 별은 슬라이스 체다 대신 모차렐라나 하바네로 치즈도 좋습니다.",
            "꼬치 아래에 방울토마토를 끼우면 트리가 서서 접시에 세울 수 있습니다.",
            "만들고 1시간 안에 내세요. 오이가 마르면 접히지 않습니다."],
    },
    {
        "id": "hummus-wreath-toast", "name": "후무스 화환 토스트",
        "category": "밥·덮밥·간식", "cats": ["반찬", "파티"], "party": ["크리스마스", "생일"],
        "tagline": "바삭한 토스트 위 후무스 화환",
        "time": 20, "difficulty": "쉬움", "baseServings": 4, "rank": 306,
        "image": "assets/images/hummus-wreath-toast.jpg",
        "intro": "동그랗게 오린 식빵을 바삭하게 구운 뒤 후무스를 짜고 레드커런트·민트로 홀리 장식을 합니다. 파티 접시에 여러 개 놓으면 사진이 잘 나옵니다.",
        "ingredients": {"main": [
            {"n": "식빵", "q": 4, "u": "장"},
            {"n": "후무스", "q": 150, "u": "g"},
            {"n": "레드커런트", "q": 30, "u": "알"},
            {"n": "민트잎", "q": 12, "u": "장"},
            {"n": "페타치즈", "q": 30, "u": "g"},
            {"n": "파슬리", "q": None, "u": "약간"}],
            "sauce": [
            {"n": "올리브오일", "q": 2, "u": "큰술"},
            {"n": "소금", "q": None, "u": "약간"},
            {"n": "후춧가루", "q": None, "u": "약간"}]},
        "steps": [
            {"title": "동그랗게 오리기", "desc": "식빵을 지름 6cm 원형 틀(또는 컵)로 찍고, 가운데를 지름 2cm 틀로 한 번 더 찍어 도넛 모양으로 만듭니다.", "timer": None},
            {"title": "굽기", "desc": "올리브오일을 살짝 바르고 180도 오븐에서 6~8분, 노릇하고 바삭해질 때까지 굽습니다.", "timer": 420},
            {"title": "식히기", "desc": "구운 토스트를 5분 식힙니다. 뜨거울 때 후무스를 짜면 녹아 흐릅니다.", "timer": 300},
            {"title": "후무스 짜기", "desc": "후무스를 짤주머니에 담아 링 위에 별 모양으로 둥글게 짭니다.", "timer": None},
            {"title": "홀리 장식", "desc": "레드커런트 3알과 민트잎 2장을 붙여 홀리 잎처럼 장식합니다.", "timer": None},
            {"title": "마무리", "desc": "페타를 부스러뜨려 눈처럼 뿌리고 파슬리·후춧가루를 살짝 올립니다.", "timer": None}],
        "tipsFrom": "바이럴", "viral": True, "aka": "후무스 리스 토스트",
        "tipPoints": [
            "식빵은 마르지 않게 굽기 직전에 오리세요. 미리 오려 두면 테두리가 갈라집니다.",
            "후무스는 시판 제품도 좋지만, 레몬즙을 한 작은술 더하면 훨씬 산뜻합니다.",
            "레드커런트가 없으면 크랜베리나 석류 알로 대신하세요.",
            "구운 토스트만 따로 밀폐 보관해 두고 먹기 직전에 후무스를 짜세요."],
    },
]

IG = {
    "cream-wreath-dip": ("yuliya.leksakova", "reel", "Df82FaZMT7m", 26),
    "red-lace-cups": ("sweetbydarya", "reel", "Df8EcOsz7aZ", 20),
    "santa-brownie-bites": ("dessert_lovers2", "reel", "DfpRdrVR7gs", 21),
    "strawberry-santa": ("freelyrecipes", "reel", "Dfsp2ozhzef", 15),
    "cucumber-tree-skewers": ("mysnackcorner1", "reel", "DgGGUJtjF_u", 16),
    "hummus-wreath-toast": ("kristels.kitchen", "reel", "De6_DVKOC23", 14),
}


def main():
    data = json.load(open(RP, encoding="utf-8"))
    yt = json.load(open(YT, encoding="utf-8"))
    have = {r["id"] for r in data["recipes"]}

    for r in NEW:
        user, kind, code, sec = IG[r["id"]]
        url = "https://www.instagram.com/%s/%s/" % (kind, code)
        r["photo"] = ig_photo(user, url)
        r["ig"] = {"user": user, "kind": kind, "code": code, "url": url,
                   "embed": "https://www.instagram.com/%s/%s/embed/" % (kind, code)}
        r["short"] = {"type": "ig", "code": code, "url": url, "author": "@" + user,
                      "title": r["name"], "sec": sec}
        if r["id"] not in have:
            data["recipes"].append(r)
        else:
            data["recipes"] = [r if x["id"] == r["id"] else x for x in data["recipes"]]
        yt["recipes"][r["id"]] = {k: yt_entry(k, r["name"]) for k in PEOPLE}

    data["meta"]["version"] = "2.0.0"
    data["meta"]["updated"] = "2026-11-29"
    json.dump(data, open(RP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(yt, open(YT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("recipes=%d  added=%d" % (len(data["recipes"]), len(NEW)))


if __name__ == "__main__":
    main()
