#!/usr/bin/env python3
"""v2.4.0 — 메인요리(고기·생선) 바이럴 요리 17종 추가 + 꿀팁 썸네일 사진 + 비법소스 별명 정리.

  python3 tools/v240_add.py photos   # 커먼즈 사진 내려받아 900x900 로 크롭 → assets/images/
  python3 tools/v240_add.py apply    # data/recipes.json · data/tips.json · data/photo_credits.json 반영

사진은 위키미디어 커먼즈의 자유 이용(CC0·CC BY·CC BY-SA) 실사 사진만 쓴다.
요리 id·사진 파일은 고정 목록(PICK)이라 두 번 실행해도 같은 결과가 된다.
"""
import io, json, os, sys, re, time, urllib.parse, urllib.request
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
UA = "samdung-3hap/2.4 (recipe app photo sourcing; g898598@gmail.com)"
IMG = os.path.join(ROOT, "assets/images")
CACHE = os.path.join(ROOT, ".cache_v240")

# ── 메인요리 신규 17종 ────────────────────────────────────────────
NEW = [
 dict(id="doenjang-samgyeopsal", name="구수한 된장 삼겹살구이", aka="삼겹살구이", category="고기",
      tagline="된장·마늘 양념 한 숟갈", time=20, difficulty="쉬움", baseServings=2, rank=301,
      intro="릴스에서 '된장 삼겹살'로 퍼진 조합. 밥에 올려 싸 먹으면 두부김치가 부럽지 않습니다.",
      main=[("삼겹살", 400, "g"), ("양파", 0.5, "개"), ("대파", 1, "대"), ("청양고추", 2, "개"), ("통마늘", 6, "쪽")],
      sauce=[("된장", 2, "큰술"), ("고추장", 1, "큰술"), ("진간장", 1, "큰술"), ("맛술", 2, "큰술"),
             ("설탕", 1, "큰술"), ("다진 마늘", 1, "큰술"), ("참기름", 1, "큰술"), ("후춧가루", None, "약간")],
      steps=[("양념장 만들기", "된장·고추장·간장·맛술·설탕·다진 마늘·참기름을 볼에 넣고 되직하게 섞습니다.", None),
             ("고기 재우기", "삼겹살에 양념장 3분의 2를 골고루 발라 10분 재웁니다. 남은 양념은 채소용으로 둡니다.", 600),
             ("팬 달구기", "중불로 팬을 2분 예열하고 기름을 얇게 두릅니다.", 120),
             ("앞뒤 굽기", "고기를 펼쳐 앞면 2분, 뒤집어 2분 굽습니다. 자주 뒤집지 마세요.", 240),
             ("채소 볶기", "양파·대파·통마늘·청양고추와 남은 양념장을 넣고 2분 더 볶습니다.", 120),
             ("마무리", "상추·깻잎에 싸 먹거나 밥 위에 올려 참기름을 한 방울 떨어뜨립니다.", None)],
      tipPoints=["된장이 2큰술을 넘으면 짜집니다.", "삼겹살은 1.5cm 두께가 굽기 가장 좋습니다.",
                 "재운 고기의 겉면을 키친타월로 살짝 닦아야 팬이 타지 않습니다."],
      photo="File:Samgyeopsal-gui.jpg"),
 dict(id="buchae-sal-steak", name="버터향 부채살 스테이크", aka="스테이크", category="고기",
      tagline="부채살·버터·통마늘", time=20, difficulty="보통", baseServings=2, rank=302,
      intro="틱톡 '집에서 스테이크'로 퍼진 부채살 요리. 소금·후추만 제대로 해도 고깃집 부럽지 않습니다.",
      main=[("부채살", 400, "g"), ("통마늘", 8, "쪽"), ("버터", 30, "g"), ("방울토마토", 6, "개"), ("로즈메리", 1, "줄")],
      sauce=[("소금", 1, "작은술"), ("통후추", None, "약간"), ("올리브오일", 1, "큰술"), ("발사믹 식초", 1, "큰술")],
      steps=[("실온에 두기", "냉장고에서 20분 전에 꺼내 실온에 둡니다. 그래야 속까지 고르게 익습니다.", 1200),
             ("간하기", "키친타월로 물기를 닦고 소금·통후추를 앞뒤로 뿌립니다.", None),
             ("센 불 시어링", "팬을 센 불로 3분 달군 뒤 고기를 넣어 1분 30초, 뒤집어 1분 30초 굽습니다.", 180),
             ("버터 끼얹기", "약불로 줄이고 버터·마늘·로즈메리를 넣어 숟가락으로 기름을 끼얹습니다.", 120),
             ("레스팅", "도마에 옮겨 5분 쉬게 한 뒤 결 반대로 썹니다.", 300),
             ("곁들이기", "팬에 남은 기름에 방울토마토를 굴려 껍질이 터지면 곁들입니다.", 120)],
      tipPoints=["팬이 충분히 달궈져야 겉이 바삭합니다.", "발사믹 식초는 불을 끄고 한 바퀴만 둘러야 향이 살아 있습니다.",
                 "레스팅을 건너뛰면 육즙이 다 빠집니다."],
      photo="File:Flat Iron Steak - Flat Iron 2025-05-12.jpg"),
 dict(id="honey-butter-salmon", name="달콤 꿀버터 연어구이", aka="연어구이", category="생선",
      tagline="꿀·버터·간장 3단", time=15, difficulty="쉬움", baseServings=2, rank=303,
      intro="릴스에서 '연어 잘 먹는 법'으로 퍼진 꿀버터 소스. 겉은 노릇, 속은 촉촉하게.",
      main=[("연어 스테이크", 2, "토막"), ("버터", 20, "g"), ("마늘", 3, "쪽"), ("방울토마토", 5, "개"), ("레몬", 0.5, "개")],
      sauce=[("꿀", 1, "큰술"), ("진간장", 1, "큰술"), ("맛술", 1, "큰술"), ("다진 마늘", 0.5, "큰술"), ("소금", None, "약간")],
      steps=[("물기 제거", "키친타월로 눌러 물기를 닦고 소금을 살짝 뿌려 5분 둡니다.", 300),
             ("껍질 굽기", "껍질 쪽을 아래로 두고 센 불에 3분 굽습니다.", 180),
             ("살 굽기", "뒤집어 2분 굽고 약불로 줄입니다.", 120),
             ("소스 붓기", "꿀·간장·맛술·다진 마늘을 섞어 붓고 버터를 넣습니다.", None),
             ("졸이기", "숟가락으로 소스를 끼얹으며 1분 졸입니다. 졸일수록 윤기가 납니다.", 60),
             ("마무리", "레몬을 짜고 방울토마토를 곁들입니다.", None)],
      tipPoints=["연어는 두께 2cm 정도가 가장 실패가 적습니다.", "간장은 마지막에 넣어야 비린내가 나지 않습니다.",
                 "껍질은 센 불 3분이면 충분히 바삭합니다."],
      photo="File:Grilled plated salmon fillet.jpg"),
 dict(id="garlic-butter-shrimp", name="버터 갈릭 새우구이", aka="새우구이", category="해물",
      tagline="버터·마늘·새우", time=15, difficulty="쉬움", baseServings=2, rank=304,
      intro="릴스에서 먼저 퍼진 새우 요리. 껍질을 남겨 구워야 향이 삽니다.",
      main=[("새우", 12, "마리"), ("마늘", 8, "쪽"), ("버터", 30, "g"), ("방울토마토", 6, "개"), ("파슬리", None, "약간")],
      sauce=[("올리브오일", 2, "큰술"), ("소금", 1, "작은술"), ("후추", None, "약간"), ("레몬즙", 1, "큰술")],
      steps=[("새우 손질", "새우는 등 쪽에 칼집을 넣어 내장을 빼고 껍질과 꼬리는 남깁니다.", None),
             ("마늘 준비", "마늘은 편으로 썰어 물기를 닦습니다.", None),
             ("마늘 굽기", "약불에 올리브오일과 마늘을 넣고 2분 천천히 볶아 향을 냅니다.", 120),
             ("새우 굽기", "새우를 넣고 센 불로 1분 30초, 뒤집어 1분 30초 굽습니다.", 180),
             ("버터 넣기", "버터·소금·후추를 넣고 1분 더 볶습니다.", 60),
             ("마무리", "레몬즙을 두르고 방울토마토와 파슬리를 뿌립니다.", None)],
      tipPoints=["마늘은 약불에서 천천히 익혀야 쓴맛이 안 납니다.", "새우는 익으면 금세 하얗게 변합니다. 그때 바로 꺼내세요.",
                 "껍질째 구우면 향이 훨씬 좋습니다."],
      photo="File:Butter Garlic Shrimp (with rice), Haleiwa, Hawaii.jpg"),
 dict(id="cream-chicken-steak", name="크림 닭다리살 스테이크", aka="스테이크", category="고기",
      tagline="닭다리살·양송이·크림", time=25, difficulty="보통", baseServings=2, rank=305,
      intro="릴스 '닭가슴살 대신 닭다리살'로 퍼진 크림 스테이크. 밥보다 빵이 어울립니다.",
      main=[("닭다리살", 400, "g"), ("양송이버섯", 5, "개"), ("양파", 0.5, "개"), ("마늘", 4, "쪽"), ("생크림", 200, "ml")],
      sauce=[("소금", 1, "작은술"), ("후추", None, "약간"), ("올리브오일", 1, "큰술"), ("파르메산 치즈", 2, "큰술")],
      steps=[("고기 준비", "닭다리살은 두툼한 곳을 편으로 잘라 두께를 고르게 하고 소금·후추합니다.", None),
             ("겉면 굽기", "센 불에 껍질 쪽부터 3분, 뒤집어 2분 굽고 접시에 덜어 둡니다.", 300),
             ("채소 볶기", "같은 팬에 양파·마늘·양송이를 넣고 3분 볶습니다.", 180),
             ("크림 넣기", "생크림을 붓고 약불에서 3분 졸입니다.", 180),
             ("합치기", "닭다리살을 다시 넣고 2분 익히며 소스를 끼얹습니다.", 120),
             ("마무리", "치즈와 후추를 뿌려 마무리합니다.", None)],
      tipPoints=["닭다리살 껍질을 먼저 구워야 기름이 나와 채소가 맛있습니다.", "생크림은 끓으면 분리되니 약불만 쓰세요.",
                 "치즈는 불을 끄고 넣어야 뭉치지 않습니다."],
      photo="File:Creamy Mushroom Chicken.jpg"),
 dict(id="pork-ribs-bbq", name="달콤 매콤 폭립", aka="폭립", category="고기",
      tagline="반찬 없이 한 접시", time=50, difficulty="보통", baseServings=3, rank=306,
      intro="틱톡 '폭립 만들기'로 퍼진 요리. 한 번 삶아 두면 에어프라이어로도 같은 맛이 납니다.",
      main=[("돼지 등갈비", 700, "g"), ("양파", 1, "개"), ("마늘", 6, "쪽"), ("생강", None, "약간")],
      sauce=[("진간장", 4, "큰술"), ("케첩", 4, "큰술"), ("고추장", 1, "큰술"), ("꿀", 2, "큰술"),
             ("맛술", 2, "큰술"), ("다진 마늘", 1, "큰술"), ("통후추", None, "약간")],
      steps=[("핏물 빼기", "등갈비를 찬물에 30분 담가 핏물을 뺍니다.", 1800),
             ("삶기", "양파·마늘·생강·통후추를 넣고 20분 삶아 뼈에서 쉽게 떨어지게 합니다.", 1200),
             ("소스 만들기", "간장·케첩·고추장·꿀·맛술·다진 마늘을 섞습니다.", None),
             ("재우기", "삶은 등갈비에 소스를 발라 10분 재웁니다.", 600),
             ("구워 내기", "에어프라이어 200도에서 8분, 뒤집어 소스를 한 번 더 발라 7분 굽습니다.", 900)],
      tipPoints=["삶을 때 생강을 넣어야 잡내가 잡힙니다.", "소스는 두 번 나눠 발라야 겉이 타지 않습니다.",
                 "오븐은 200도 20분이면 됩니다."],
      photo="File:BBQ RIBS pork side ribs.jpg"),
 dict(id="chadol-sukju-bokkeum", name="기름 없이 차돌 숙주볶음", aka="숙주볶음", category="고기",
      tagline="차돌박이·숙주·굴소스", time=10, difficulty="쉬움", baseServings=2, rank=307,
      intro="릴스에서 '차돌숙주'로 퍼진 10분 요리. 숙주는 마지막 30초만 볶아야 아삭합니다.",
      main=[("차돌박이", 300, "g"), ("숙주", 200, "g"), ("양파", 0.5, "개"), ("대파", 1, "대"), ("마늘", 3, "쪽")],
      sauce=[("굴소스", 2, "큰술"), ("진간장", 1, "큰술"), ("맛술", 1, "큰술"), ("설탕", 0.5, "큰술"), ("후추", None, "약간")],
      steps=[("재료 준비", "숙주는 씻어 물기를 빼고 양파·대파는 채 썹니다.", None),
             ("소스 만들기", "굴소스·간장·맛술·설탕·후추를 섞습니다.", None),
             ("차돌 볶기", "달군 팬에 차돌박이를 넣고 센 불에 2분 볶습니다.", 120),
             ("채소 넣기", "양파·대파·마늘을 넣고 1분 볶습니다.", 60),
             ("숙주 넣기", "숙주와 소스를 넣고 1분만 볶아 불을 끕니다.", 60)],
      tipPoints=["숙주는 오래 볶으면 물이 나와 국물이 됩니다.", "차돌박이는 기름이 많아 기름을 따로 두르지 않아도 됩니다.",
                 "굴소스가 없으면 간장 1큰술과 설탕 반 큰술로 대신하세요."],
      photo="File:Chadolbagi-gui.jpg"),
 dict(id="smoked-duck-buchu", name="훈제오리 부추볶음", aka="부추볶음", category="오리",
      tagline="훈제오리·부추·마늘", time=15, difficulty="쉬움", baseServings=2, rank=308,
      intro="릴스 '훈제오리 부추'로 퍼진 밥도둑. 부추는 마지막에 넣어 향을 살립니다.",
      main=[("훈제오리", 300, "g"), ("부추", 150, "g"), ("양파", 0.5, "개"), ("마늘", 4, "쪽"), ("홍고추", 1, "개")],
      sauce=[("굴소스", 1, "큰술"), ("진간장", 1, "큰술"), ("맛술", 1, "큰술"), ("참기름", 1, "큰술"), ("후추", None, "약간")],
      steps=[("재료 준비", "훈제오리는 1cm 폭으로, 부추는 5cm 길이로 썹니다.", None),
             ("오리 볶기", "팬에 훈제오리를 넣고 중불에 3분 볶아 기름을 냅니다.", 180),
             ("채소 넣기", "양파·마늘·홍고추를 넣고 1분 볶습니다.", 60),
             ("양념 넣기", "굴소스·간장·맛술을 넣고 30초 볶습니다.", 30),
             ("부추 넣기", "부추와 참기름을 넣고 30초만 볶아 불을 끕니다.", 30)],
      tipPoints=["훈제오리는 이미 익은 제품이라 데우는 정도만 하세요.", "부추는 불을 끈 뒤 넣어도 충분히 익습니다.",
                 "밥에 올리고 참기름 반 큰술을 더하면 덮밥이 됩니다."],
      photo="File:Roasted duck dish.jpg"),
 dict(id="dakbal-bokkeum", name="밤에 생각나는 닭발볶음", aka="닭발볶음", category="고기",
      tagline="닭발·고추장·삶은 달걀", time=40, difficulty="보통", baseServings=3, rank=309,
      intro="틱톡 '집에서 닭발'로 퍼진 요리. 삶아 두면 볶는 데 20분이면 됩니다.",
      main=[("닭발", 500, "g"), ("양파", 1, "개"), ("대파", 1, "대"), ("마늘", 5, "쪽"), ("삶은 달걀", 2, "개")],
      sauce=[("고추장", 3, "큰술"), ("고춧가루", 2, "큰술"), ("진간장", 2, "큰술"), ("설탕", 2, "큰술"),
             ("맛술", 2, "큰술"), ("다진 마늘", 1, "큰술")],
      steps=[("닭발 손질", "닭발을 물에 씻어 발톱을 다듬습니다.", None),
             ("삶기", "대파·마늘을 넣고 20분 삶아 부드럽게 합니다.", 1200),
             ("양념 만들기", "고추장·고춧가루·간장·설탕·맛술·다진 마늘을 섞습니다.", None),
             ("볶기", "팬에 닭발과 양념을 넣고 중불에서 8분 볶습니다.", 480),
             ("마무리", "삶은 달걀과 양파를 넣고 3분 더 볶습니다.", 180)],
      tipPoints=["삶은 뒤 찬물에 헹구면 쫄깃해집니다.", "양념은 중불에서 천천히 볶아야 탄맛이 안 납니다.",
                 "매운맛은 고춧가루 양으로 조절하세요."],
      photo="File:Spicy and sour chicken feet.jpg"),
 dict(id="dakddongjip-bokkeum", name="쫄깃쫄깃 닭똥집볶음", aka="닭똥집볶음", category="고기",
      tagline="닭똥집·마늘·버터", time=25, difficulty="쉬움", baseServings=2, rank=310,
      intro="릴스에서 '닭똥집 볶음'으로 퍼진 술안주. 밥 위에 올리면 덮밥이 됩니다.",
      main=[("닭똥집", 400, "g"), ("마늘", 8, "쪽"), ("양파", 0.5, "개"), ("청양고추", 2, "개")],
      sauce=[("진간장", 2, "큰술"), ("맛술", 2, "큰술"), ("꿀", 1, "큰술"), ("다진 마늘", 1, "큰술"),
             ("소금", None, "약간"), ("후추", None, "약간")],
      steps=[("닭똥집 손질", "닭똥집은 붙은 기름을 떼고 소금으로 문질러 씻습니다.", None),
             ("데치기", "끓는 물에 3분 데쳐 물기를 뺍니다. 이 과정을 빼면 잡내가 남습니다.", 180),
             ("마늘 볶기", "팬에 마늘을 넣고 2분 볶아 향을 냅니다.", 120),
             ("닭똥집 볶기", "닭똥집을 넣고 센 불에 4분 볶습니다.", 240),
             ("양념 넣기", "간장·맛술·꿀·다진 마늘을 넣고 2분 더 볶습니다.", 120),
             ("마무리", "양파·청양고추를 넣고 30초 볶아 마무리합니다.", 30)],
      tipPoints=["데친 뒤 물기를 닦아야 튀지 않고 노릇해집니다.", "꿀 대신 물엿을 쓰면 윤기가 더 납니다.",
                 "밥에 올려 비벼 먹으면 덮밥이 됩니다."],
      photo="File:Dak-ttongjip.jpg"),
 dict(id="tuna-steak", name="겉만 익힌 참치 스테이크", aka="스테이크", category="생선",
      tagline="참치·깨·간장", time=20, difficulty="보통", baseServings=2, rank=311,
      intro="인스타에서 '참치 스테이크'로 퍼진 한 접시. 겉만 익혀야 속이 촉촉합니다.",
      main=[("참치 토막", 300, "g"), ("방울토마토", 6, "개"), ("어린잎 채소", 1, "줌"), ("레몬", 0.5, "개")],
      sauce=[("진간장", 2, "큰술"), ("맛술", 1, "큰술"), ("참기름", 1, "큰술"), ("통깨", 1, "작은술"), ("와사비", None, "약간")],
      steps=[("참치 준비", "참치는 키친타월로 감싸 10분 두어 물기를 뺀 뒤 소금·후추합니다.", 600),
             ("센 불 굽기", "팬을 최대한 달군 뒤 참치를 넣고 30초씩 네 면을 굽습니다.", 120),
             ("식히기", "구운 참치는 바로 썰지 말고 5분 식힙니다.", 300),
             ("소스 만들기", "간장·맛술·참기름·통깨를 섞고 와사비를 곁들입니다.", None),
             ("담기", "참치를 두툼하게 썰어 접시에 담고 어린잎·방울토마토를 곁들입니다.", None)],
      tipPoints=["참치는 냉동이면 완전히 해동해야 속이 얼지 않습니다.", "한 면에 30초를 넘기면 속까지 익어 버립니다.",
                 "소스는 먹기 직전에 부어야 색이 살아 있습니다."],
      photo="File:Seared Ahi Tuna Steak.jpg"),
 dict(id="samchi-gui", name="된장 발라 구수한 삼치구이", aka="삼치구이", category="생선",
      tagline="삼치·된장·청양고추", time=20, difficulty="쉬움", baseServings=2, rank=312,
      intro="생선 비린내를 잡는 집밥 순정. 된장을 얇게 발라 구우면 잡내가 사라집니다.",
      main=[("삼치", 2, "토막"), ("밀가루", 2, "큰술"), ("청양고추", 1, "개"), ("레몬", 0.5, "개")],
      sauce=[("된장", 2, "큰술"), ("맛술", 1, "큰술"), ("다진 마늘", 0.5, "큰술"), ("참기름", 0.5, "큰술")],
      steps=[("물기 제거", "삼치는 키친타월로 눌러 물기를 빼고 소금을 아주 살짝 뿌려 3분 둡니다.", 180),
             ("밀가루 묻히기", "밀가루를 얇게 묻혀 팬에 붙지 않게 합니다.", None),
             ("양념 만들기", "된장·맛술·다진 마늘·참기름을 섞습니다.", None),
             ("굽기", "팬에 기름을 두르고 앞면 3분, 뒤집어 3분 굽습니다.", 360),
             ("양념 바르기", "뒷면에 된장 양념을 얇게 발라 2분 더 굽습니다.", 120),
             ("마무리", "청양고추와 레몬을 곁들여 냅니다.", None)],
      tipPoints=["된장은 얇게만 발라야 짜지 않습니다.", "밀가루를 묻히면 껍질이 팬에 붙지 않습니다.",
                 "레몬을 마지막에 짜면 비린내가 확 줄어듭니다."],
      photo="File:Korean.cuisine-Saengseon gui-01.jpg"),
 dict(id="galchi-gui", name="한 번만 뒤집는 갈치구이", aka="갈치구이", category="생선",
      tagline="갈치·소금·레몬", time=25, difficulty="쉬움", baseServings=2, rank=313,
      intro="소금만 잘 뿌리면 끝. 겉은 바삭하고 속은 촉촉한 갈치구이입니다.",
      main=[("갈치", 2, "토막"), ("소금", 1, "작은술"), ("레몬", 0.5, "개"), ("무청", None, "약간")],
      sauce=[("올리브오일", 1, "큰술"), ("후추", None, "약간"), ("통깨", None, "약간")],
      steps=[("손질", "갈치는 아가미 쪽 피를 씻어 내고 키친타월로 물기를 뺍니다.", None),
             ("소금 뿌리기", "소금을 앞뒤로 뿌려 15분 둡니다. 이 시간 동안 물기가 빠집니다.", 900),
             ("다시 닦기", "나온 물기를 키친타월로 다시 닦습니다.", None),
             ("굽기", "기름을 두른 팬에 앞면 4분, 뒤집어 4분 노릇하게 굽습니다.", 480),
             ("마무리", "레몬과 통깨를 뿌려 냅니다.", None)],
      tipPoints=["소금을 뿌려 두면 살이 단단해져 덜 부서집니다.", "자주 뒤집으면 살이 찢어집니다. 한 번만 뒤집으세요.",
                 "무청이나 무를 곁들이면 기름진 맛이 잡힙니다."],
      photo="File:Galchi-gui 1.jpg"),
 dict(id="jogi-gui", name="노릇노릇 조기구이", aka="조기구이", category="생선",
      tagline="조기·소금·참기름", time=20, difficulty="쉬움", baseServings=2, rank=314,
      intro="밥상 위 기본 생선. 소금 간과 약불만 지키면 노릇하게 구워집니다.",
      main=[("조기", 2, "마리"), ("소금", 1, "작은술"), ("밀가루", 1, "큰술")],
      sauce=[("참기름", 1, "작은술"), ("통깨", None, "약간")],
      steps=[("손질", "조기는 비늘과 내장을 정리하고 키친타월로 물기를 뺍니다.", None),
             ("밑간", "소금을 뿌려 10분 둔 뒤 나온 물기를 닦습니다.", 600),
             ("밀가루", "밀가루를 얇게 묻히면 껍질이 벗겨지지 않습니다.", None),
             ("굽기", "약불에서 앞면 3분 30초, 뒤집어 3분 30초 굽습니다.", 420),
             ("마무리", "참기름과 통깨를 살짝 올려 냅니다.", None)],
      tipPoints=["조기는 약불에서 천천히 구워야 뼈까지 바삭합니다.", "밀가루를 너무 두껍게 묻히면 밀가루 맛이 납니다.",
                 "구운 뒤 뒤집개로 살짝 눌러 주면 살이 잘 떨어집니다."],
      photo="File:Jogi-gui.jpg"),
 dict(id="dongpoyuk", name="입에서 녹는 동파육", aka="동파육", category="고기",
      tagline="삼겹살·간장·정향", time=90, difficulty="어려움", baseServings=4, rank=315,
      intro="중식당에서 먹던 그 맛. 약불로 오래 졸이면 젓가락으로 집기 힘들 만큼 부드럽습니다.",
      main=[("통삼겹살", 800, "g"), ("대파", 2, "대"), ("생강", 5, "쪽"), ("마늘", 5, "쪽"), ("청경채", 4, "포기")],
      sauce=[("진간장", 6, "큰술"), ("노두유", 1, "큰술"), ("맛술", 4, "큰술"), ("황설탕", 3, "큰술"),
             ("정향", 2, "개"), ("팔각", 1, "개")],
      steps=[("데치기", "통삼겹살을 끓는 물에 10분 데쳐 잡내를 뺍니다.", 600),
             ("노릇하게 굽기", "껍질 쪽을 아래로 두고 팬에 4분, 뒤집어 4분 굽습니다.", 480),
             ("냄비 준비", "냄비에 대파·생강·마늘을 깔고 고기를 앉힙니다.", None),
             ("양념 붓기", "간장·노두유·맛술·설탕·정향·팔각과 물 500ml를 붓습니다.", None),
             ("약불 졸이기", "끓어오르면 약불로 줄여 1시간 졸입니다. 중간에 국물을 끼얹습니다.", 3600),
             ("마무리", "불을 끄고 5분 두었다가 썰어 청경채와 함께 냅니다.", 300)],
      tipPoints=["노두유가 없으면 진간장으로 대신하되 설탕을 조금 줄이세요.", "졸이는 동안 뚜껑을 덮어야 겉이 마르지 않습니다.",
                 "하루 두었다 데우면 더 맛있습니다."],
      photo="File:Huangzhou Dongpo Pork (with chestnuts).jpg"),
 dict(id="kansho-shrimp", name="두 번 튀긴 깐쇼새우", aka="깐쇼새우", category="해물",
      tagline="새우·전분·칠리소스", time=30, difficulty="보통", baseServings=3, rank=316,
      intro="중식당 대표 메뉴를 집에서. 두 번 튀기면 식어도 바삭합니다.",
      main=[("새우", 16, "마리"), ("전분", 4, "큰술"), ("대파", 1, "대"), ("마늘", 3, "쪽"), ("청양고추", 1, "개")],
      sauce=[("케첩", 3, "큰술"), ("두반장", 1, "큰술"), ("설탕", 1.5, "큰술"), ("식초", 1, "큰술"),
             ("맛술", 1, "큰술"), ("물", 3, "큰술")],
      steps=[("새우 손질", "새우는 껍질을 벗기고 등에 칼집을 넣어 내장을 뺍니다.", None),
             ("밑간", "소금·후추·맛술로 10분 밑간한 뒤 물기를 닦습니다.", 600),
             ("전분 묻히기", "전분을 넣고 주물러 눌러 붙게 합니다.", None),
             ("첫 튀김", "170도 기름에 1분 튀겨 건집니다.", 60),
             ("두 번째 튀김", "180도로 올려 1분 더 튀겨 바삭하게 합니다.", 60),
             ("소스 볶기", "팬에 마늘·대파·고추를 볶고 소스를 넣어 1분 졸인 뒤 새우를 버무립니다.", 60)],
      tipPoints=["전분을 묻힌 뒤 5분 두면 튀김옷이 잘 붙습니다.", "두 번 튀기는 게 바삭함의 핵심입니다.",
                 "두반장이 없으면 고추장 1작은술로 대신하세요."],
      photo="File:Sweet and sour shrimp (4420331244).jpg"),
 dict(id="gopchang-gui", name="불맛 가득 소곱창구이", aka="소곱창구이", category="고기",
      tagline="곱창·마늘·부추", time=30, difficulty="보통", baseServings=2, rank=317,
      intro="릴스에서 '집곱창'으로 퍼진 조리. 부추와 마늘을 곁들이면 기름진 맛이 잡힙니다.",
      main=[("소곱창", 500, "g"), ("부추", 100, "g"), ("마늘", 6, "쪽"), ("양파", 0.5, "개")],
      sauce=[("소금", 1, "작은술"), ("후추", None, "약간"), ("참기름", 1, "큰술"), ("고춧가루", 0.5, "큰술")],
      steps=[("곱창 손질", "곱창은 밀가루로 문질러 씻고 10분 물에 담급니다.", 600),
             ("데치기", "끓는 물에 3분 데쳐 물기를 뺍니다.", 180),
             ("팬 달구기", "팬을 센 불로 3분 달군 뒤 곱창을 넣습니다.", 120),
             ("굽기", "센 불에 6~7분 굽습니다. 기름이 나오면 키친타월로 살짝 닦습니다.", 420),
             ("채소 넣기", "양파·마늘을 넣고 2분 볶습니다.", 120),
             ("마무리", "부추와 참기름·고춧가루를 넣고 1분 볶아 불을 끕니다.", 60)],
      tipPoints=["곱창은 센 불에 빠르게 구워야 질기지 않습니다.", "부추는 마지막 1분만 볶아야 향이 살아 있습니다.",
                 "기름이 많으면 밥을 볶아 마무리하세요."],
      photo="File:Gopchang closeup.jpg"),
]

# ── 꿀팁 10장 썸네일 사진 ─────────────────────────────────────────
TIP_PHOTOS = [
 ("tip-01", "File:Garlic Bulbs (Unsplash).jpg"),
 ("tip-02", "File:Fried egg cooking in a pan.jpg"),
 ("tip-03", "File:Green onions (331495843).jpg"),
 ("tip-04", "File:Støpejern-kasserolle.jpg"),
 ("tip-05", "File:Sliced pork belly - Bo Ssam Boiled Pork Belly - Sydney Madang Restaurant AUD27 small.jpg"),
 ("tip-06", "File:Perfectly cooked hard-boiled egg cross-section showing latebra structure.jpg"),
 ("tip-07", "File:A bowl of rice.jpg"),
 ("tip-08", "File:Korean.food-Kimchi-01.jpg"),
 ("tip-09", "File:Tiefkühlschublade.JPEG"),
 ("tip-10", "File:Onion on White.JPG"),
]

TIP_SUBS = ["전자레인지 10초면 끝", "물기만 닦아도 반은 성공", "키친타월로 감아 세워 두기", "문지르지 말고 끓이세요",
            "핏물 30분이 8할", "소금·식초·찬물 3단계", "30분 불리고 10분 뜸", "설탕보다 물엿 한 숟갈",
            "전자레인지보다 찬물이 안전", "냉장 30분 + 뿌리 남기기"]


def api(params):
    params = dict(params, format="json", formatversion=2)
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def meta(md, k):
    v = (md or {}).get(k)
    return re.sub(r"<[^>]+>", "", str(v.get("value", ""))).strip() if v else ""


def info(title):
    d = api({"action": "query", "titles": title, "prop": "imageinfo",
             "iiprop": "url|size|extmetadata", "iiurlwidth": 1600})
    pages = (d.get("query") or {}).get("pages") or []
    pages = pages if isinstance(pages, list) else list(pages.values())
    for p in pages:
        if p.get("imageinfo"):
            return p
    return None


def compose(raw, out_path):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    w, h = im.size
    side = min(w, h)
    im = im.crop(((w - side) // 2, int((h - side) * 0.45), (w - side) // 2 + side, int((h - side) * 0.45) + side))
    im = im.resize((900, 900), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.06)
    im = ImageEnhance.Contrast(im).enhance(1.03)
    im.save(out_path, "JPEG", quality=84, optimize=True)


def fetch_photos():
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    credits = json.load(open(os.path.join(ROOT, "data/photo_credits.json"), encoding="utf-8"))
    plan = [(r["id"], r["photo"]) for r in NEW] + TIP_PHOTOS
    for rid, title in plan:
        out = os.path.join(IMG, (rid if not rid.startswith("tip-") else "tips/" + rid) + ".jpg")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        p = info(title)
        if not p:
            print("!! 없는 파일:", title)
            continue
        ii = p["imageinfo"][0]
        md = ii.get("extmetadata") or {}
        cache = os.path.join(CACHE, os.path.basename(out))
        if not os.path.exists(cache):
            url = ii.get("thumburl") or ii.get("url")
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r:
                open(cache, "wb").write(r.read())
        compose(open(cache, "rb").read(), out)
        credits[rid] = {"name": rid, "source": "Wikimedia Commons", "file": title,
                        "artist": meta(md, "Artist") or meta(md, "Credit"),
                        "license": meta(md, "LicenseShortName"),
                        "page": ii.get("descriptionurl") or "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_")}
        print("ok %-26s %-40s %6dKB  %s" % (rid, title[5:45], os.path.getsize(out) // 1024,
                                            meta(md, "LicenseShortName")))
        time.sleep(0.2)
    json.dump(credits, open(os.path.join(ROOT, "data/photo_credits.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


# ── 데이터 반영 ───────────────────────────────────────────────────
RENAMES = {
    # 비법소스 — 비율 숫자 대신 바이럴 별명으로
    "magic-soy": dict(name="밥도둑 만능간장", aka="만능간장", tagline="무엇에나 두 숟갈"),
    "jeyuk-sauce": dict(name="줄서는 제육양념", aka="제육양념장", tagline="고기엔 이 양념"),
    "tteokbokki-sauce": dict(name="분식집 떡볶이양념", aka="떡볶이양념장", tagline="그 국물 맛 그대로"),
    "sesame-salt-sauce": dict(name="고소한 참기름장", aka="참기름장", tagline="고기·나물 다 됨"),
    "garlic-sauce": dict(name="빵집 갈릭버터", aka="갈릭버터소스", tagline="빵 굽는 집 그 향"),
    "mayak-egg": dict(name="중독성 마약계란장", aka="마약계란장", tagline="6분 반숙에 간장장"),
    # 이름에 비율 숫자가 들어가 썸네일에 '3:' 이 보이던 요리
    "doenjang-jjigae": dict(name="구수한 황금비율 된장찌개", aka="된장찌개", tagline="된장·쌈장·다시마"),
    "gyudon": dict(name="달큰 간장맛술 규동", aka="규동", tagline="간장·맛술에 졸인 소고기"),
    # 비율이 태그라인에 남아 카드 아래가 잘리던 것
    "scone": dict(tagline="버터·생크림 반반"),
    "strawberry-tanghulu": dict(tagline="유리처럼 코팅되는 비법"),
}

# 메인요리에서 빼서 제자리로 보내는 요리 (면·피자·샐러드·전·빵·딥)
MOVES = {
    "tteokbokki": ["면"], "bibim-guksu": ["면"], "kalguksu": ["면"], "sujebi": ["면"],
    "kong-guksu": ["면"], "jjolmyeon": ["면"], "rabokki": ["면"], "yaki-udon": ["면"],
    "ganjjajang": ["면"], "mul-naengmyeon": ["면"], "yeolmu-guksu": ["면"], "kimchi-udon": ["면"],
    "bibim-naengmyeon": ["면"], "tteok-ramyeon": ["면"], "janchi-guksu": ["면"],
    "bread-pizza": ["밥", "베이커리"], "gilgeori-toast": ["밥", "베이커리"],
    "kimchi-jeon": ["밥", "파티"], "haemul-pajeon": ["밥", "파티"],
    "dakgangjeong": ["메인요리"],           # 닭강정은 고기라 메인요리에 남긴다
    "burrata-salad": ["반찬", "파티"],
    "cream-wreath-dip": ["디저트", "파티"],
}


def apply():
    rp = os.path.join(ROOT, "data/recipes.json")
    data = json.load(open(rp, encoding="utf-8"))
    credits = json.load(open(os.path.join(ROOT, "data/photo_credits.json"), encoding="utf-8"))
    by = {r["id"]: r for r in data["recipes"]}

    for rid, ch in RENAMES.items():
        if rid in by:
            by[rid].update(ch)

    for rid, cats in MOVES.items():
        if rid in by:
            by[rid]["cats"] = cats

    for r in NEW:
        img = "assets/images/%s.jpg" % r["id"]
        cr = credits.get(r["id"], {})
        rec = {
            "id": r["id"], "name": r["name"], "category": r["category"], "cats": ["메인요리"],
            "tagline": r["tagline"], "time": r["time"], "difficulty": r["difficulty"],
            "baseServings": r["baseServings"], "rank": r["rank"], "image": img,
            "intro": r["intro"],
            "ingredients": {
                "main": [{"n": n, "q": q, "u": u} for n, q, u in r["main"]],
                "sauce": [{"n": n, "q": q, "u": u} for n, q, u in r["sauce"]],
            },
            "steps": [{"title": t, "desc": d, "timer": tm} for t, d, tm in r["steps"]],
            "tipsFrom": "바이럴", "tipPoints": r["tipPoints"], "viral": True, "aka": r["aka"],
            "photo": {"source": cr.get("source", "Wikimedia Commons"), "artist": cr.get("artist", ""),
                      "license": cr.get("license", ""), "page": cr.get("page", "")},
        }
        if r["id"] in by:
            by[r["id"]].update(rec)
        else:
            data["recipes"].append(rec)

    data["meta"]["version"] = "2.4.0"
    data["meta"]["updated"] = "2026-11-29"
    json.dump(data, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    tp = os.path.join(ROOT, "data/tips.json")
    tips = json.load(open(tp, encoding="utf-8"))
    for i, t in enumerate(tips["tips"]):
        if i < len(TIP_SUBS):
            t["sub"] = TIP_SUBS[i]
            t["image"] = "assets/images/tips/tip-%02d.jpg" % (i + 1)
            c = credits.get("tip-%02d" % (i + 1), {})
            t["photo"] = {"source": c.get("source", "Wikimedia Commons"), "artist": c.get("artist", ""),
                          "license": c.get("license", ""), "page": c.get("page", "")}
    tips["meta"]["version"] = "2.4.0"
    json.dump(tips, open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("recipes=%d  tips=%d" % (len(data["recipes"]), len(tips["tips"])))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "photos"
    {"photos": fetch_photos, "apply": apply}[cmd]()
