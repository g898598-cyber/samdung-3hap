"""Apply an independently reviewed canonical overlay to generated APP_DATA; never deploy.
Works as LAST build step after legacy auto-tagging. No claimed verification is manufactured.
"""
import argparse, copy, json, pathlib, re, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from validate_verified_overlay import validate, MANIFEST
PREFIX='window.APP_DATA = '
# Recipe-only attribution display aliases; original source titles and author strings stay intact.
# 2026-12-31: 축복언니 → 축복 (display label only).
DISPLAY_AUTHOR = {'추추의 한끼식사': '추추', '추추': '추추', '1분요리 뚝딱이형': '뚝딱', '뚝딱이형': '뚝딱', '은수저': '은수저', '류수영': '어남', '어남선생': '어남', '어남선생 류수영': '어남', '어남선생 류수영 (KBS Entertain)': '어남', '어남선생(류수영) / KBS Entertain': '어남', '요리왕비룡': '비룡', '요리왕비룡 셰프TV': '비룡', '김대석 셰프TV': '김대석', '김진순 점심시간': '김진순', '망치 Maangchi': '망치', 'Maangchi 망치': '망치', 'Maangchi': '망치', '킴서울 Kim seoul': '킴서울', 'Cooking tree 쿠킹트리': '쿠킹트리', '신나는셰프 김선영': '김선영', '라비키친 Rabikitchen': '라비키친', '김진옥요리가좋다': '김진옥', '임성근 임짱TV': '임성근', '여경옥 옥사부TV': '여경옥', '쿡피아 Cookpia': '쿡피아', '오메추 : 오늘의 메뉴를 추천합니다': '오메추', '손맛비법tv': '손맛비법', '맛난메뉴 Delicious menu': '맛난메뉴', '아줌마 Ajumma': '아줌마', '집밥이좋다 Korean food recipe': '집밥이좋다', '윤이련 50년 요리비결': '윤이련', '유귀열 (EBS 최고의 요리비결)': '유귀열', '원영호 셰프 (알토란)': '원영호', '알토란 맛자랑 조민수': '조민수', '착한밥상TV GoodTableTV': '착한밥상', '카페동이 오늘의 밥상': '카페동이', '반디Bandi': '반디', '정이지쿡 요리를 쉽게': '정이지쿡', '최주부 Choi JuBu': '최주부', '한식집 Korean cuisine': '한식집', 'Soon Cook TV (순쿡)': '순쿡', 'Tarika Singh / Get Curried': 'Tarika Singh', 'Chef Jean-Pierre': 'Jean-Pierre', 'Chef Jack Ovens': 'Jack Ovens', "Let's Celebrate TV": "Let's Celebrate", 'Island Vibe Cooking': 'Island Vibe', '여가네 여경래·박은영 셰프': '여경래·박은영'}
DISPLAY_AUTHOR.update({'축복언니살림꿀팁': '축복', '축복언니': '축복'})
DISPLAY_AUTHOR.update({'ファビオ飯 /イタリア料理人の世界': '파비오', 'Citalia / Gennaro Contaldo': 'Gennaro', 'Giallozafferano / Luciano Monosilio': 'Luciano', 'La Empana Light de Bego': 'Bego', 'Tasty / Brooke Williamson': 'Brooke', 'MJ의후다닥레시피': 'MJ', 'The Stay At Home Chef': 'Stay at Home Chef', 'Chef Ranveer Brar': 'Ranveer'})

# Batch 16 aliases are scoped to newly added recipe IDs to preserve existing displays exactly.
DISPLAY_AUTHOR_BY_RECIPE = {
 'sigeumchi-doenjangguk': {'고향누나 자연식단': '고향누나', 'EBS 최고의 요리비결 (김선영)': '김선영'},
 'dwaeji-jjageuli': {'심방골주부 Korean Food Recipes': '심방골주부'},
 'spam-jjageuli': {'미묘한cook 깡이손': '깡이손', '브릴쿡 Brillcook': '브릴쿡'},
 'roast-chicken': {'Preppy Kitchen': 'Preppy', 'RecipeTin Eats': 'RecipeTin'},
 'bulgogi-jeongol': {'이종임 스타일 채널': '이종임'},
 'gochujang-jjigae': {'백종원 PAIK JONG WON': '백종원', '30년 집밥, 배여사': '배여사'},
 'ttukbaegi-bulgogi': {'오메추 : 오늘의 메뉴를 추천합니다.': '오메추'},
 'kkongchi-kimchi-jjigae': {'하루한끼 one meal a day': '하루한끼'},
 'ojingeo-jjigae': {'빡치다 빡주부': '빡주부', '민수 밥상minsucook': '민수밥상'},
}
DISPLAY_AUTHOR_BY_RECIPE.update({'hwangtae-jjigae': {'Soon Cook TV': '순쿡', '쩡이의냠냠로그': '쩡이'}, 'eomuk-jjigae': {'뚝딱Tooktak': '뚝딱', '양장금주부': '양장금'}, 'kimchi-sundubu-jjigae': {'Korean Bapsang': '코리안밥상', 'Aaron and Claire': 'Aaron & Claire'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'godeungeo-kimchi-jjigae': {'빅마마 이혜정':'빅마마','Soon Cook TV':'순쿡'}, 'ugeoji-guk': {'요미쿡 Yummy Cook':'요미쿡','구랑자랑 GU&JA':'구랑자랑'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'dakgomtang': {'성시경 SUNG SI KYUNG':'성시경'}, 'honghap-tang': {"맘스레시피북 Mom's Recipe Book":'맘스레시피북'}, 'yakbap': {'[윤이련]50년 요리비결':'윤이련'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'onigiri': {'kaede cooking':'카에데', 'まるみキッチン【簡単レシピ】':'마루미'}, 'jeonbok-sotbap': {'ENA 이엔에이':'ENA','Maangchi':'망치'}, 'ochazuke': {'Just One Cookbook':'나미','일본엄마 히데코':'히데코'}, 'taco-rice': {'孫六 ShowerTV【Japanese food &okinawa food guide】':'손로쿠','Just One Cookbook':'나미'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'gyeran-jjim': {'간단해요리 Gandan_Yori': '간단해요리'}, 'kongjaban': {'가루씨의 집밥Garussi home cooking': '가루씨', '듬삭레시피': '듬삭'}, 'mumallaengi-muchim': {'통령할미달장': '통령할미'}, 'soba': {'Just One Cookbook': '나미'}, 'jjapaguri': {'Seonkyoung Longest': '선경', 'Korean Bapsang': '코리안밥상'}, 'yakisoba': {'Cooking with Dog': '쿠킹위드독', "MASA's Cooking ABC": 'MASA'}, 'mazesoba': {'鳥羽周作のシズるチャンネル': '토바', 'ラーメンレシピルーム': '라멘레시피룸'}, 'tomato-pasta': {'弓削啓太（YUGETUBE）': '유게', 'Laura in the Kitchen': '로라'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'aglio-e-olio': {"Vincenzo's Plate": '빈첸초', "Nico's Recipes": '니코'}, 'arrabbiata': {'Chef Stefano Barbato': '스테파노', "Vincenzo's Plate": '빈첸초'}, 'curry-udon': {'Just One Cookbook': '나미', 'JapaneseCooking101': '일본요리101'}, 'ramyeon': {'하루한끼 one meal a day': '하루한끼'}, 'jjajang-ramyeon': {'Making simple Korean food': '자취요리신', 'YAMMoo': '얌무'}, 'jjamppong': {'Chung’s K Food': '청스', 'Mrs. Culinary': '미세스'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'yang-gocchi': {'曼食慢语 Amanda Tastes': '아만다', 'Souped Up Recipes': '맨디'}, 'hui-guorou': {'Chinese Cooking Demystified': 'CCD', "Yi's Sichuan Kitchen": 'Yi'}, 'xiaolongbao': {"Nick's Kitchen": '닉', 'Souped Up Recipes': '맨디'}, 'egg-fried-rice': {'Spice Eats': '스파이스이츠', 'Made With Lau': '라우'}, 'okonomiyaki': {'上沼恵美子ちゃんねる': '에미코', 'Just One Cookbook': '나미'}, 'sukiyaki': {'Just One Cookbook': '나미', 'TabiEats': '타비이츠'}, 'shoyu-ramen': {"Marion's Kitchen": '마리온', 'Ethan Chlebowski': '에단'}, 'tendon': {"CHEF'S LABO | Cook at home like a PRO": '셰프라보', 'Japanese Cooking 101': '쿠킹101'}, 'katsudon': {'Adam Liaw': '애덤'}, 'arancini': {'Chochdoch by Swissmilk': 'Chochdoch', 'Recipe30': '레시피30'}, 'meatball-marinara': {"Vincenzo's Plate": '빈첸초', 'J. Kenji López-Alt': '켄지'}, 'club-sandwich': {'Chef Juju': '주주', 'Tim - Brot mit Ei': '팀'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'caesar-salad': {'Andy Cooks': '앤디', 'Chef Jack Ovens': '잭 오븐스'}, 'gambas': {'Food Wishes': '셰프 존', 'Chef Jean-Pierre': '장피에르'}, 'fish-and-chips': {'Andy Cooks': '앤디', 'Brian Lagerstrom': '브라이언'}, 'gnocchi': {'우리집맛선생_평범한재료를 특별한요리로': '우리집맛선생', '쉽고 재미있는 요리생활, 버터얌': '버터얌'}, 'margherita-pizza': {'Anna recetasfaciles': '안나'}, 'mango-sticky-rice': {'Mark Wiens': '마크 윈스', 'Marion Grasby': '마리온'}, 'patbingsu': {'오이향 Cookbook': '오이향', '식품의약품안전처': '식약처'}, 'creme-brulee': {'Preppy Kitchen': 'Preppy', 'Natashas Kitchen': '나타샤'}, 'panna-cotta': {'Preppy Kitchen': 'Preppy'}, 'choco-mousse': {'OnePotChefShow': 'OnePotChef'}, 'mango-sago': {'MyHealthyDish': 'MyHealthyDish', 'Mamagician': 'Mamagician'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'egg-pudding': {'Cooking with Dog': '쿠킹위드독', 'ochikeron': '오치케론'}, 'gotgam-mari': {'뚝딱Tooktak': '뚝딱'}, 'patjuk': {'조리사 엄마 집밥': '조리사엄마'}, 'milk-bread': {'Kkuume 꾸움': '꾸움'}, 'baguette': {'Mr Baguette': 'Mr Baguette', 'Brian Lagerstrom': '브라이언'}, 'croissant': {'Joshua Weissman': '조슈아', 'NYT Cooking': 'NYT', 'HNC Kitchen': 'HNC'}, 'salt-bread': {'The moody bakery club (더 무디 베이커리 클럽)': '무디베이커리', 'Sunday Baking': '선데이베이킹', 'SweetHailey': '헤일리'}, 'ciabatta': {'Bincy Chris': '빈시', "Emma's Goodies": '엠마', 'Bigger Bolder Baking with Gemma Stafford': '젬마'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'bagel': {'Preppy Kitchen': 'Preppy', 'Adam Ragusea': '애덤'}, 'danpat-bbang': {'테이스티': '테이스티', '창규': '창규'}, 'banana-muffin': {'Room For Dessert': 'Room For Dessert', 'Preppy Kitchen': 'Preppy'}, 'brownie': {'쿠킹트리': '쿠킹트리', 'Martha Stewart': '마사'}, 'choco-chip-cookie': {'Philip Lemoine': '필립', 'Joshua Weissman': '조슈아'}, 'pound-cake': {'HADA at HOME하다앳홈': '하다앳홈', "Gom's Easy Baking": '곰베이킹'}, 'madeleine': {'Preppy Kitchen': 'Preppy', 'CupcakeJemma': '젬마'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'financier': {"밍스베이킹 Ming's baking": '밍스'}, 'choux': {'매일맛나 delicious day': '매일맛나', 'Preppy Kitchen': 'Preppy'}, 'pretzel': {'Preppy Kitchen': 'Preppy', 'Chef Billy Parisi': '빌리'}, 'focaccia': {'Claire Saffitz x Dessert Person': '클레어', "Alexandra's Kitchen": '알렉산드라'}, 'ssamjang': {'최주부 Choi JuBu': '최주부'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'bibim-guksu-sauce': {'이 남자의 cook': '이남자'}, 'jjajang-sauce': {'EBSCulture (EBS 교양)': '여경옥'}, 'oriental-dressing': {'바티토 BATTITO': '바티토', '써니식탁(럽쿡)': '써니식탁'}, 'caesar-dressing': {'Dishin With Di': 'Di'}, 'balsamic-dressing': {'Rockin Robin Cooks': '로빈', 'robynstable': '로빈스테이블'}, 'yuja-dressing': {'꼬수운라떼 Nutty Latte Diary': '꼬수운라떼'}, 'sesame-dressing': {'ochikeron': '오치케론'}, 'honey-mustard': {'Clarissa Culinary': 'Clarissa'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'tartar-sauce': {'KAWAHARA｜Japanese traditional food recipes': '가와하라', '랄라제이 레시피': '랄라제이'}, 'teriyaki-sauce': {'Glen And Friends Cooking': '글렌', 'Matt Santos': '맷'}, 'pesto': {'Gennaro Contaldo': 'Gennaro', 'Binging with Babish': '바비쉬'}, 'tomato-sauce': {'CookingwithSugarTV': '슈가', 'Sugar Spun Run': '슈가스펀'}, 'charcuterie-board': {'Joshua Weissman': '조슈아'}, 'gluhwein': {'Jamie Oliver - Drinks': 'Donal', 'Hanbit Cho': '한빛'}, 'roast-beef': {'Brian Lagerstrom': '브라이언'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'cheese-fondue': {'Food Wishes': '셰프 존'}, 'deviled-eggs': {'Preppy Kitchen': 'Preppy'}, 'po-gi-kimchi': {'Seonkyoung Longest': '선경', 'Korean Bapsang': '코리안밥상'}, 'baechu-geotjeori': {'딜리팟dillypot': '딜리팟', '요리다해 DAHAE': '요리다해'}, 'bomdong-geotjeori': {'아빠도 요리해봄!': '아빠도'}, 'chonggak-kimchi': {'함께해요 맛나요리': '맛나요리'}, 'yeolmu-kimchi': {'쿡톡 (빛 & 소금)': '쿡톡', 'A place to find happiness in delicious food': '소소황'}, 'yeolmu-mul-kimchi': {'뚝딱Tooktak': '뚝딱'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'gimjang-kimchi': {"숙이네 레시피Sook's Recipe": '숙이네'}, 'oi-sobagi': {'카드셰프 체리': '체리'}, 'oi-kimchi': {'딸을 위한 레시피 Recipes for daughters': '딸을위한레시피'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'yangbaechu-kimchi': {'Aaron and Claire': 'Aaron & Claire'}, 'kkaennip-kimchi': {'쿡톡 (빛 & 소금)': '쿡톡', '양장금주부': '양장금'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'salad-avocado-shrimp': {'Olivia | Primavera Kitchen': '올리비아'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'salad-chicken-caesar': {'Jamie Oliver': '제이미', 'SAM THE COOKING GUY': 'SAM', 'Entertaining With Beth': 'Beth'}, 'salad-quinoa-blackbean-bowl': {'Green Healthy Cooking': 'Green Healthy Cooking', 'Grandma Bessie’s House': 'Bessie'}, 'salad-greek-feta': {'Готовим с Оксаной Пашко': 'Oksana', 'Jamie Oliver': 'Akis'}, 'hambak-steak': {'일식(食)예보': '일식예보', 'Just One Cookbook': '나미'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'jeyuk-deopbap': {'Making simple Korean food': '자취요리신'}, 'spam-mayo': {'냠냠간단요리-Yum Yum Easy Meal': '냠냠'}, 'tuna-kimchi-rice': {'자취요리신 simple cooking': '자취요리신'}, 'maneul-tongdak': {'Cooking with Cosori (Chef Margaret)': 'Cosori', 'Munchy Goddess': 'Munchy Goddess'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'jogi-gui': {'뚝딱Tooktak': '뚝딱', 'Soon Cook TV': '순쿡'}, 'tteokgalbi': {'오메추 : 오늘의 메뉴를 추천합니다.': '오메추'}, 'beoseot-sotbap': {'살림하는 봉봉 Bonbon': '봉봉', '극한의 효율식 l freshbites': '효율식'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'myeongnan-jjigae': {'감귤이네 식탁 gamgyul table': '감귤이네'}, 'naengi-doenjangguk': {'후다닥요리': '후다닥', "Young-Ja's Kitchen": '영자씨'}, 'jjajang-bap': {'YoriTV': '요리TV'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'geundae-guk': {'사위TV_요리와 일상': '사위TV'}, 'makguksu': {'뚝딱Tooktak':'뚝딱', '쿠캣매거진':'쿠캣'}, 'modum-jeon': {'A place to find happiness in delicious food':'소소황','구름이네일상':'구름이네'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'yakgwa': {'안젤라베이킹 Anjela baking & cooking':'안젤라','EBS 최고의 요리비결':'고준영'}, 'dantanmen': {'매일진진 every day JINJIN (황진선)':'진진'}, 'sikhye': {'Maangchi':'망치','스윗더미 . Sweet The MI':'스윗더미'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'airfryer-gyeranppang': {'밥상차려주는남자':'밥차남'}, 'soboro-bbang': {"J'adore자도르":'자도르','Lovely baking 러블리베이킹':'러블리'}, 'castella': {'Just One Cookbook':'나미','HiroMaru CooK TV':'히로마루'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'ganjang-egg-rice': {'이 남자의 cook': '이남자'}, 'sujebi': {'이 남자의 cook': '이남자', '요리왕비룡': '비룡'}, 'gyeranmari': {'이 남자의 cook': '이남자'}, 'sesame-salt-sauce': {'Wandercooks': '원더쿡스', 'LCA recipes | Easy Asian Recipes for Everyone': 'LCA'}, 'khao-man-gai': {'Souped Up Recipes': '맨디', "Pailin's Kitchen": '파일린'}, 'kimchi-jjigae': {'축복언니살림꿀팁': '축복'}, 'doenjang-jjigae': {'1분요리 뚝딱이형': '뚝딱', '망치 Maangchi': '망치'}, 'tteokbokki': {'반디Bandi': '반디'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'jeyuk-sauce': {'정호영의 오늘도 요리 Kitchen Caden': '정호영', 'CookingStar': '쿠킹스타'}, 'magic-soy': {'임성근': '임성근', '이보은': '이보은'}, 'yogurt-cheesecake': {"料理研究家ゆかりのおうちで簡単レシピ / Yukari's Kitchen": '유카리', 'Kurashiru [クラシル]': '쿠라시루'}, 'brioche': {'Шеф Вивьен': '비비앙', 'Maison Kayser Academy': '카이저'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'pat-bap': {'찐 한국요리 Jin Koreanfood': '찐한국요리', '한국농수산식품유통공사': 'aT'}, 'mentaiko-butter-rice': {'くまクッキング': '쿠마', 'ハマごはん【お手軽レシピ】': '하마고한'}})

DISPLAY_AUTHOR_BY_RECIPE.update({'pad-see-ew':{'Seonkyoung Longest':'선경', "Pailin's Kitchen":'파일린'}, 'ganjang-chicken-sauce':{'FoodSpoon':'푸드스푼','Korean Bapsang':'코리안밥상'}, 'yangnyeom-sauce':{'아하부장_JOHNCOOK':'아하부장','이연복의 복주머니':'이연복'}, 'jaecheop-guk':{'봉스레시피':'봉스','tvN Joy':'수미'}, 'kongnamul-guk':{'이 남자의 cook':'이남자'}, 'gamja-jorim':{'제철음식연구소':'제철연구소'}})

# Korean-only recipe attribution display, source metadata untouched.
KOREAN_DISPLAY_AUTHOR = {'이 남자의 cook': '이남자', 'MBN Entertainment': '엠비엔', 'Tarika Singh': '타리카', 'Sweet Dumpling': '스위트덤플링', 'Aaron and Claire': '애런클레어', '뚝딱Tooktak': '뚝딱', 'Nino’s Home': '니노', 'Cooking with Dog': '쿠킹위드독', 'Just One Cookbook': '나미', "Don't worry about meal!": '끼니걱정마', 'OH BONG': '오봉', 'FoodSpoon': '푸드스푼', 'Foodie Pinoy': '푸디피노이', 'Cosori': '코소리', 'Munchy Goddess': '먼치', 'El Rincón de Belén': '벨렌', 'Daphne & Frau Meyer': '다프네', 'Home Chef Seattle': '시애틀홈셰프', "Ann's Tiny Kitchen": '앤', 'Preppy Kitchen': '프레피', 'Easy & Yummy': '이지야미', 'MONO1981': '모노', 'Sugar Geek Show': '슈거긱', 'Luvita Ho': '루비타', 'Beyond Kimchee': '비욘드김치', 'Jean-Pierre': '장피에르', 'RecipeTin Eats': '레시피틴', 'HomeCookingShow': '홈쿠킹', 'Anything with Alvin': '앨빈', 'Savor Easy': '세이버이지', 'LCA': '엘씨에이', 'Modern Pepper': '모던페퍼', 'Seonkyoung Longest': '선경', 'Yummy in my Tummy': '야미', 'Island Vibe': '아일랜드바이브', 'Food Wishes': '푸드위시', 'Jack Ovens': '잭오븐스', 'Friend-Cheap Menu': '프렌드칩', "Lulu's cooking": '룰루', "Let's Celebrate": '렛츠셀러브레이트', 'Taste Show / Chef John Zhang': '장셰프', 'ieatishootipost': '아이트', 'Marion Grasby': '매리언', 'Brian Lagerstrom': '브라이언', 'Mark Wiens': '마크윈스', 'CiCi Li, Asian Home Cooking': '씨씨리', 'Quang Tran': '꽝트란', "Helen's Recipes (Vietnamese Food)": '헬렌', 'feedthepudge': '피드더퍼지', 'Vietnamese Food': '베트남푸드', 'SRG YATHRA': '야트라', 'Ranveer': '란비르', 'Rick Bayless': '릭베일리스', 'Cooking Con Claudia': '클라우디아', 'Tenedor Libre': '테네도르', 'Gennaro Contaldo': '제나로', 'Gennaro': '제나로', 'Luciano': '루치아노', 'Binging with Babish': '바비시', 'Bego': '베고', 'Ethan Chlebowski': '이선', 'Brooke': '브룩', 'Stay at Home Chef': '홈셰프', 'Sip and Feast': '십앤피스트', 'MJ': '엠제이', 'RecipeTin': '레시피틴', 'Preppy': '프레피', 'Aaron & Claire': '애런클레어', 'aT': '농수산식품유통공사', '요리TV': '요리티비', 'ENA': '이엔에이', 'Rack of Lam': '랙오브람', 'MASA': '마사', 'Yi': '이', 'CCD': '씨씨디', 'Chochdoch': '코흐도흐', 'Tasty': '테이스티', 'Allrecipes': '올레시피', 'Downshiftology': '다운시프톨로지', 'OnePotChef': '원팟셰프', 'Mamagician': '마마지션', 'MyHealthyDish': '마이헬시디시', 'Kimiya Lim': '키미야림', 'Mr Baguette': '미스터바게트', 'HNC': '에이치엔씨', 'NYT': '뉴욕타임스', 'Room For Dessert': '룸포디저트', 'The cookbook': '더쿡북', 'Wandercooks': '원더쿡스', 'CUISINI': '퀴지니', 'Di': '디', 'Inspired Taste': '인스파이어드테이스트', 'Clarissa': '클라리사', 'Simply Home Cooked': '심플리홈쿡', 'Donal': '도널', "Dragoony's bites": '드라구니', 'The Cooking Foodie': '쿠킹푸디', 'Cocinando Corea': '코시난도코레아', 'Beth': '베스', 'SAM': '샘', 'Green Healthy Cooking': '그린헬시쿠킹', 'Bessie': '베시', 'Akis': '아키스'}

KOREAN_DISPLAY_AUTHOR.update({'정호영의 오늘도 요리 Kitchen Caden': '정호영'})

KOREAN_DISPLAY_AUTHOR.update({'백종원 PAIK JONG WON':'백종원','딸을 위한 레시피 Recipes for daughters':'딸을 위한 레시피','간단해요리 Gandan_Yori':'간단해요리','킴서울 Kim seoul':'킴서울','자취요리신 simple cooking':'자취요리신'})

DISPLAY_AUTHOR_BY_RECIPE.update({'rabokki': {'KBS Entertain':'어남'}, 'bajirak-guk':{'아하부장_JOHNCOOK':'아하부장','심방골주부 Korean Food Recipes':'심방골주부'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'jjimdak':{'KBS Entertain':'어남'}, 'gochujang-jjageuli':{"엄마와아들 Mom's Cooking":'엄마와아들','백수남편 baegsuman':'백수남편'}, 'dongchimi':{'요리하는 냥냥':'냥냥'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'hwachae':{'조이나우joynow':'조이나우'},'buchu-geotjeori':{'요리남 cook man':'요리남'},'oi-muchim':{'1분요리왕통키':'통키','요리하는 장보고_저당 집밥':'장보고'}, 'tuna-jumeokbap':{'하루한끼 one meal a day':'하루한끼'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'kimchi-jjim': {'이상한 과자가게  weird sweets shop': '이상한과자가게'}, 'donkkaseu': {'카페동이, 오늘의 밥상': '카페동이'}, 'sausage-bokkeum': {'새벽6시 도시락싸는 주부': '새벽6시', '킴서울KIMSEOUL': '킴서울'}, 'la-galbi': {'요리왕비룡 셰프TV': '비룡', '딸을 위한 레시피 Recipes for daughters': '딸레시피'}, 'ojingeo-bokkeum': {'KBS Entertain': '어남'}, 'jjukkumi-bokkeum': {'1분요리왕통키': '통키', '김진순 점심시간': '김진순'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'godeungeo-gui': {'우리의식탁 W TABLE': '강레오', '심방골주부 Korean Food Recipes': '심방골주부'}, 'gosari-namul': {'딸을 위한 레시피 Recipes for daughters': '딸레시피'}, 'jangeo-deopbap': {'강레오 걍레오': '강레오'}, 'kongnamul-muchim': {'채광_eat': '채광'}, 'mu-saengchae': {'요리왕비룡 셰프TV': '비룡'}, 'hobak-bokkeum': {'맛난메뉴 Delicious menu': '맛난메뉴'}, 'sigeumchi-namul': {'금쪽같은 내 한끼': '금쪽한끼'}, 'salmon-deopbap': {'킴서울KIMSEOUL': '킴서울', '쿠킹빈 cookingbeen': '쿠킹빈'}, 'galbitang': {'딸을 위한 레시피 Recipes for daughters': '딸레시피', 'Maangchi': '망치'}, 'udon': {'Sudachi | Japanese Recipes | Yuto Omura': '유토', '和食の旨み': '와쇼쿠'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'crispy-chicken': {'Maangchi': '망치', 'KBS Entertain': '어남', '뚱쉪TV': '뚱쉪'}, 'dwaeji-bulbaek': {'김대석 셰프TV': '김대석', '백종원 PAIK JONG WON': '백종원', 'KBS Entertain': '어남'}, 'cho-gochujang': {'[윤이련]50년 요리비결': '윤이련', '정대표 Ceojung': '정대표', '수부해TV subuhae': '수부해'}, 'bulgogi-yangnyeom': {'램블부부 Ramble Couple': '램블', 'tvN Joy': '백종원', '한국안주문화연구소': '안주연구소'}, 'yeongeun-jorim': {'배민외식업광장': '유귀열', '김대석 셰프TV': '김대석', '이종임 스타일': '이종임'}, 'dongtae-jjigae': {'백종원 PAIK JONG WON': '백종원', '[윤이련]50년 요리비결': '윤이련', '요리왕비룡 셰프TV': '비룡'}, 'malatang': {'레시피 읽어주는 여자': '레시피여자', '꿀셰프': '꿀셰프', '식탁일기 table diary': '식탁일기'}, 'cheonggukjang': {'추추의 한끼식사': '추추', '김대석 셰프TV': '김대석', '1분요리 뚝딱이형': '뚝딱'}, 'ueong-jorim': {'김대석 셰프TV': '김대석'}, 'salad-potato-herb': {'Food Network': '이나가튼', 'Taavi Moore': '타비'}, 'kimchi-bokkeumbap': {'임성근 임짱TV': '임성근', '백종원 PAIK JONG WON': '백종원'}, 'quail-jangjorim': {'추추의 한끼식사': '추추', '백종원 PAIK JONG WON': '백종원'}, 'gaji-bokkeum': {'이 남자의 cook': '이남자', '요리왕비룡 셰프TV': '비룡', '킴서울KIMSEOUL': '킴서울'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'chamchi-kimchi-jjigae': {'오메추 : 오늘의 메뉴를 추천합니다': '오메추', '이 남자의 cook': '이남자', '백종원 PAIK JONG WON': '백종원'}, 'gomtang': {'과장말고 사장하자': '사장하자', '아하부장_JOHNCOOK': '아하부장', '올리브맘 키친': '올리브맘'}, 'kungpao-chicken': {'Binging with Babish': '바비시', 'Souped Up Recipes': '맨디', 'Made With Lau': '라우'}, 'bun-cha': {"Helen's Recipes (Vietnamese Food)": '헬렌', 'Savoury Days Kitchen': '린짱', 'Marion Grasby': '마리온'}, 'cream-bbang': {'Cooking tree 쿠킹트리': '쿠킹트리', 'cook kafemaru': '카페마루', 'Cooking with Dog': '쿠킹위드독'}, 'mocha-bun': {"Nino's Home": '니노', 'Cooking tree 쿠킹트리': '쿠킹트리', '호주가이버hojugyver': '호주가이버'}, 'miyeokjulgi-bokkeum': {'신나는셰프 김선영': '김선영', '요리왕비룡 셰프TV': '비룡', '쿡피아 Cookpia': '이보은'}, 'garlic-stem-bokkeum': {'아재도 요리한다': '아재', '고향누나 자연식단': '고향누나', '최주부 Choi JuBu': '최주부'}, 'salad-red-cabbage-slaw': {'Hip Hip Gourmet | Easy Cozy Recipes': '힙힙', 'The Yummy Delights': '유미', 'Dolma': '돌마'}, 'haemul-pajeon': {'Maangchi': '망치', '추추의 한끼식사': '추추', '첫째아들': '첫째아들'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'omurice': {'백종원 PAIK JONG WON': '백종원', '하루한끼 one meal a day': '하루한끼', '오늘의팬 (Today’s Pan)': '오늘의팬'}, 'vienna-roll': {'킴_과장': '킴과장', '만개의레시피 10K Recipe': '만개', '출출한밤 Night food': '출출한밤'}, 'jamaica-chicken': {'1분요리 뚝딱이형': '뚝딱', '사장님의 비밀소스': '사장님', '쭈야공키친JJUYAGONG': '쭈야공'}, 'tuna-mayo-deopbap': {'냠냠간단요리-Yum Yum Easy Meal': '냠냠', '만개의레시피 10K Recipe': '만개', '자취요리신 simple cooking': '자취요리신'}, 'kansho-shrimp': {'이연복의 복주머니': '이연복', '얌무YAMMoo': '얌무', '우리의식탁 W TABLE': '우리의식탁'}, 'cheese-buldak': {'Maangchi': '망치', 'Seonkyoung Longest': '선경', 'Get Curried': '타리카'}, 'ganjang-chicken-sauce': {'포파 popa': '포파', '코지kOzy': '코지', '요리하는아내ㅣ투찬이네': '투찬'}, 'ganjang-gyeranbap': {'자취요리신 simple cooking': '자취요리신', '고기남자': '고기남자', '추추의 한끼식사': '추추'}, 'chili-shrimp-sauce': {'여가네 / 여경래, 박은영 셰프님': '여가네', '여경옥의 옥사부tv okcheftv': '옥사부', '이연복의 복주머니': '이연복'}, 'mala-sauce': {'Joshua Weissman': '조슈아', "Yi's Sichuan Kitchen": '이셰프', 'Souped Up Recipes': '맨디'}, 'mayak-egg': {'TIFFY BOOKS': '티피', 'Modern Pepper': '모던페퍼', '딸세끼': '딸세끼'}, 'salad-crab-avocado': {'Cooking With Ayeh': '아이에', 'How Daily': '하우데일리', 'Clove and Cumin': '클로브'}, 'salad-chicken-cobb': {'Tasty': '테이스티', 'Food Network': '케이티', 'Stop & Shop': '스탑앤샵'}, 'mapo-tofu': {'백종원 PAIK JONG WON': '백종원', '지누쿡': '지누쿡', '김진옥요리가좋다': '김진옥'}, 'eonam-geotjeori': {'KBS Entertain': '어남', '체리밀 Cherrymeal': '체리밀', '김진옥요리가좋다': '김진옥'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'kkanpunggi': {'망치 Maangchi': '망치', 'EBSCulture (EBS 교양)·여경래': '여경래', '끼리TV': '끼리'}, 'gochujang-bulgogi': {'1분요리 뚝딱이형': '뚝딱', '하루한끼 one meal a day': '하루한끼', 'MBN Entertainment': '임성근'}, 'tonkatsu-sauce': {'백종원 PAIK JONG WON': '백종원', '일등감의 쉬운 레시피': '일등감', "두리식탁Duri's table": '두리식탁'}, 'steak-sauce': {'김대석 셰프TV': '김대석', '만개의레시피 10K Recipe': '만개', '요리119': '요리119'}, 'samgyeopsal-kimchi': {'백종원 PAIK JONG WON': '백종원', '딸을 위한 레시피 Recipes for daughters': '딸레시피', '여가네 / 여경래, 박은영 셰프님': '여가네'}, 'tteokbokki-sauce': {'KBS Entertain': '어남', '슈고': '슈고', '쿡잇파파 C.E.P.P': '쿡잇파파'}, 'kong-guksu': {'쿡피아 Cookpia': '이보은', '김대석 셰프TV': '김대석', '알토란 - 집밥 레시피': '김하진'}, 'bibim-guksu': {'낭만식당': '낭만', '킴서울KIMSEOUL': '킴서울', '김진순 점심시간': '김진순'}, 'bibim-naengmyeon': {'Maangchi': '망치', '뚝딱Tooktak': '뚝딱', '오래된 식탁': '오래된식탁'}, 'chadol-doenjang-jjigae': {'백종원 PAIK JONG WON': '백종원', '추추의 한끼식사': '추추', 'KBS Entertain': '어남'}, 'salad-scrambled-egg-brunch': {'MasterChef On FOX': '램지', 'Adam Ragusea': '아담', "Dimitra's Dishes": '디미트라'}, 'salad-berry-kiwi-yogurt': {'Anastasia’s cookhouse | Easy & Healthy Recipes 🌱': '아나스타샤', 'ひまひよ': '히마히요', 'Nutritious Kids Foods': '레인보우'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'chicken-mayo': {'하루한끼 one meal a day': '하루한끼', '레미의맛RemyKitchen': '레미', '라비키친Rabikitchen': '라비키친'}, 'gilgeori-toast': {'Yooinoz': '유이노즈', '백종원 PAIK JONG WON': '백종원', "두리식탁Duri's table": '두리식탁'}, 'salad-sunny-egg-avocado': {'ABHI EGGS': '아비에그', 'Eitan Bernath': '이탄', 'Feelgoodfoodie': '필굿푸디'}, 'gyudon': {'Cooking with Dog': '쿠킹독', 'Just One Cookbook': '나미코', 'TabiEats': '타비잇츠'}, 'ganjjajang': {'PPK 박필관(도움되는 레시피 & 맛집)': '박필관', '여경옥의 옥사부tv okcheftv': '옥사부', 'Sangchil Korean food cooking': '상칠'}, 'kimchi-jeon': {'백종원 PAIK JONG WON': '백종원', 'Maangchi': '망치', '첫째아들': '첫째아들'}, 'kkakdugi': {'백종원 PAIK JONG WON': '백종원', 'Maangchi': '망치', '김대석 셰프TV': '김대석'}, 'hotteok': {'Maangchi': '망치', 'Andy Cooks': '앤디', 'Chef Chris Cho': '크리스'}, 'bungeoppang': {'Maangchi': '망치', 'Luvita Ho': '루비타', 'Beyond Kimchee': '홀리'}, 'yaki-udon': {'Aaron and Claire': '에런', "CHEF'S LABO 自宅で出来るプロの味": '타쿠', 'Joshua Weissman': '조슈아'}, 'kimchi-udon': {'BOSH!': '보쉬', 'EBS 최고의 요리비결': '최경숙', '자취요리신 simple cooking': '자취요리신'}, 'jeyuk': {'추추의 한끼식사': '추추', '김진순 점심시간': '김진순', '킴서울KIMSEOUL': '킴서울'}, 'janchi-guksu': {'박막례 할머니 Korea_Grandma': '박막례', '하루한끼 one meal a day': '하루한끼', '아하부장_JOHNCOOK': '아하부장'}, 'eomuk-tang': {'Maangchi': '망치', '엄마의손맛': '엄마손맛', 'MJ의후다닥레시피': '엠제이'}})
DISPLAY_AUTHOR_BY_RECIPE.update({'siraegi-guk': {'[윤이련]50년 요리비결': '윤이련', '요리왕비룡 셰프TV': '비룡'}, 'auk-guk': {'요리왕비룡 셰프TV': '비룡', '세라의TheSpoon': '세라'}, 'sujebi': {'이 남자의 cook': '이남자', '요리왕비룡 셰프TV': '비룡'}, 'kalguksu': {'집밥이좋다 Korean food recipe': '집밥이좋다', '한식집 Korean cuisine': '한식집'}, 'po-gi-kimchi': {'Maangchi': '망치', 'Seonkyoung Longest': '선경', 'Korean Bapsang': '밥상'}, 'pa-kimchi': {'김진옥요리가좋다': '김진옥', '하누리홈쿡': '하누리', 'Maangchi': '망치'}, 'patjuk': {'Maangchi': '망치', '조리사 엄마 집밥': '조리사엄마', '가루씨의 집밥Garussi home cooking': '가루씨'}, 'hobakjuk': {'Maangchi': '망치', 'The Sound of Cooking': '신디', 'Arirang TV': '라이언'}, 'yeolmu-guksu': {'뚜비두밥 맛있는밥': '뚜비두밥', '김진순 점심시간': '김진순', '자취요리신 simple cooking': '자취'}, 'mul-naengmyeon': {'Maangchi': '망치', '8FLAMES ENM': '이장우', 'Modern Pepper': '모던페퍼'}, 'yangnyeom-chicken': {'랏Lat': '랏', '쿡신쿡왕': '쿡신', '1분요리 뚝딱이형': '뚝딱'}, 'ganjang-chicken': {'Simpol PH': '심폴', 'FoodSpoon': '푸드스푼', 'Foodie Pinoy': '푸디피노이'}})
# Only these reviewed records had legacy display copy contradicting the new content.
REVIEWED_DISPLAY_COPY = {
    'airfryer-gyeranppang': {'intro':'반죽을 틀 1/3만 채우고 치즈·달걀·햄을 올려 170℃에서 달걀과 반죽을 완전히 익힙니다.', 'tagline':'170℃ · 노릇한 완숙 계란빵','hook':'노릇한 계란빵'},
    'yakgwa': {'intro':'반죽을 접어 겹을 잡고 두 번 튀긴 약과에 조청 집청을 충분히 배게 합니다.','tagline':'꿀 향과 바삭한 겹'},
    'geundae-guk': {'intro':'멸치다시마육수에 된장과 건새우를 넣고 근대를 부드럽게 끓입니다. 마지막으로 간을 맞춥니다.'},
    'ori-jumulleok': {'name':'매콤 훈제오리주물럭','hook':'매콤 촉촉','intro':'훈제오리에 매콤한 양념을 재워 볶고 부추무침을 곁들입니다. 조리 25분, 숙성 30분 별도.','tagline':'훈제오리와 부추무침'},
    'tteokgalbi': {'intro':'다진 소고기와 돼지고기를 섞어 치대고 노릇하게 굽습니다. 두부는 선택.','tagline':'고소하고 촉촉한 떡갈비'},
    'jogi-gui': {'tagline':'쌀뜨물·생강술로 노릇하게'},
    'myeongnan-jjigae': {'intro':'무와 명란젓, 두부로 칼칼한 국물을 끓이며 명란 속까지 충분히 익힙니다.','tagline':'얼큰한 명란 두부찌개'},
    'beoseot-sotbap': {'intro':'표고버섯과 들기름, 쯔유로 향을 낸 뒤 약불로 익혀 뜸을 들입니다.','tagline':'표고버섯 향 가득'},
}

REVIEWED_DISPLAY_COPY.update({'kimchi-jjigae': {'intro': '고기부터 끓여 국물을 내고 김치를 넣어요. 김치 볶기는 선택.', 'tagline': '돼지고기·깊은 국물'}, 'dubu-jorim': {'intro': '두부를 노릇하게 굽고 양념을 부어 자작하게 졸여요.', 'tagline': '겉바속촉·자작한 양념'}, 'tteokbokki': {'intro': '물에 양념을 풀고 떡과 어묵을 차례로 끓여요.', 'tagline': '매콤달콤·쫀득한 떡'}, 'doenjang-jjigae': {'intro': '멸치 육수에 된장과 채소를 넣고 끓여요. 쌈장 볶기는 선택.', 'tagline': '멸치 육수·구수한 된장'}, 'ganjang-egg-rice': {'intro': '달걀물에 밥을 섞고 파기름으로 볶아요. 간장은 빈 팬에서 짧게 가열.', 'tagline': '파기름·간장 향'}, 'magic-soy': {'intro': '향신 채수를 간장과 끓이고 과일을 냉장에서 하루 우려요.', 'tagline': '과일 향·감칠맛'}, 'sesame-salt-sauce': {'intro': '참기름에 소금·후추를 넣고 구운 고기에 찍어 먹어요.', 'tagline': '구운 고기와 고소한 기름장'}})

REVIEWED_DISPLAY_COPY.update({'mentaiko-butter-rice': {'intro':'따뜻한 밥에 명란·버터·크림치즈를 얹고 간장이나 쯔유로 간해요.','tagline':'고소한 버터·명란'}})

REVIEWED_DISPLAY_COPY.update({'mu-saengchae': {'intro': '무채를 액젓에 절여 물기를 빼고 매실청·식초로 새콤하게 무칩니다.'}, 'sigeumchi-namul': {'name': '고소하고 산뜻한 시금치나물', 'intro': '시금치를 짧게 데치고 물기를 짠 뒤 고소하게 무칩니다.', 'hook': '산뜻 고소', 'tagline': '짧게 데쳐 고소하게'}, 'jangeo-deopbap': {'intro': '장어를 찌고 간장 양념을 덧발라 구운 뒤 밥과 지단 위에 올립니다.', 'tagline': '촉촉한 장어·단짠 소스'}, 'kongnamul-muchim': {'intro': '김이 오르면 뚜껑을 덮고 4분 쪄 아삭하게 무칩니다.', 'tagline': '뚜껑 덮어 4분'}, 'godeungeo-gui': {'intro': '껍질의 물기를 닦고 마늘 향을 낸 기름에 중약불로 노릇하게 굽습니다.', 'tagline': '마늘 기름·바삭한 껍질'}, 'salmon-deopbap': {'intro': '냉장 소금 절임한 연어를 식힌 밥과 양파, 간장 소스에 올립니다.', 'tagline':'시원한 연어·간장소스'}, 'galbitang': {'intro':'갈비 핏물을 빼고 데친 뒤 무·파·다시마와 중불에서 90분 끓입니다.'}})

REVIEWED_DISPLAY_COPY.update({'ueong-jorim': {'intro': '가늘게 채 썬 우엉을 간장·흑설탕과 졸인 뒤 조청으로 쫀득하게 마무리합니다.'}, 'dongtae-jjigae': {'intro': '무와 동태를 함께 끓여 시원한 국물을 내고 양념·두부·대파를 넣습니다.'}, 'cheonggukjang': {'intro': '고기와 김치를 볶고 쌀뜨물에 채소를 끓인 뒤 청국장과 두부를 넣습니다.'}, 'dwaeji-bulbaek': {'intro': '갈은 양파와 간장·굴소스·된장 양념에 돼지고기를 재워 센불에 볶습니다.', 'tagline': '달큰한 양파·간장 양념'}, 'quail-jangjorim': {'intro': '깐 메추리알과 마늘을 노릇하게 볶아 간장 양념으로 졸입니다.', 'name': '윤기·단짠 메추리알장조림', 'hook': '단짠 메추리알', 'tagline': '노릇하게 볶고 간장에 졸이기'}, 'gaji-bokkeum': {'intro': '가지를 마른 팬에서 먼저 구워 수분을 날린 뒤 양념을 넣어 볶아요.', 'tagline': '기름 적게, 마른 팬에 굽기'}, 'kimchi-bokkeumbap': {'intro': '파기름에 김치와 스팸을 볶고 밥과 양념을 고루 섞어 마무리합니다.'}, 'bulgogi-yangnyeom': {'intro': '사과와 양파, 간장·설탕·마늘을 갈아 냉장 숙성하는 만능 양념장입니다.', 'tagline': '사과·양파로 달큰하게'}, 'yeongeun-jorim': {'intro': '식초를 넣은 물에 연근을 데치고 다시마 육수와 간장으로 졸여 윤기를 냅니다.', 'tagline': '식초 데침·윤기 조림'}})

REVIEWED_DISPLAY_COPY.update({'chamchi-kimchi-jjigae': {'name': '캔 하나로 칼칼한 참치김치찌개', 'intro': '김치와 김칫국물을 먼저 10분 끓이고 참치와 대파를 마지막에 넣습니다.', 'hook': '칼칼한 참치김치', 'tagline': '김칫국물로 깊은 맛'}, 'garlic-stem-bokkeum': {'intro': '마늘쫑을 짧게 볶으며 뚜껑을 10초씩 세 번 덮어 아삭하게 익힙니다.'}, 'haemul-pajeon': {'intro': '쪽파와 해물에 찬 반죽을 묻혀 기름 두른 팬에서 노릇하게 굽습니다.'}, 'gomtang': {'name': '맑고 진한 소곰탕', 'intro': '양지 핏물을 빼고 90분 이상 은근히 끓여 맑은 육수를 냅니다.', 'hook': '맑고 진한 국물', 'tagline': '거품 걷어 맑게'}, 'bun-cha': {'intro': '양념한 돼지고기를 노릇하게 굽고 새콤한 느억맘 소스, 쌀국수, 채소를 곁들입니다.'}, 'kungpao-chicken': {'intro': '닭을 흰자·전분으로 밑간하고 건고추·땅콩과 화자오 향유에 볶습니다.'}, 'salad-red-cabbage-slaw': {'name': '적양배추 요거트 슬로', 'intro': '양배추·적양배추·당근을 채 썰어 그릭요거트 드레싱에 버무립니다.', 'tagline': '아삭한 채소와 요거트'}, 'donggeurangttaeng': {'intro': '두부와 채소를 넣은 고기 반죽을 동글납작하게 빚어 중약불에서 굽습니다.'}, 'miyeokjulgi-bokkeum': {'name': '미역줄기볶음', 'intro': '비린내를 잡고 꼬들꼬들하게 볶는 밑반찬.', 'tagline': '꼬들꼬들 감칠맛', 'hook': '꼬들꼬들'}, 'mocha-bun': {'name': '추억의 모카번', 'intro': '버터 속을 품은 빵에 커피 쿠키 반죽을 얹어 바삭하게 굽습니다.', 'tagline': '겉바속촉 커피향', 'hook': '겉바속촉'}, 'cream-bbang': {'name': '달콤 크림빵', 'intro': '폭신한 빵에 부드러운 커스터드를 듬뿍 채웁니다.', 'tagline': '커스터드 가득', 'hook': '크림 가득'}})

REVIEWED_DISPLAY_COPY.update({'omurice': {'tagline': '갈색 루 소스에 몽글몽글 달걀옷', 'intro': '간장 볶음밥 위에 달걀옷을 얹고 새콤달콤한 루 소스를 끼얹습니다.'}, 'tuna-mayo-deopbap': {'intro': '참치마요와 스크램블을 밥에 얹고 간장 소스 또는 조린 양파를 곁들입니다.'}, 'ganjang-gyeranbap': {'name': '파기름 간장계란밥', 'intro': '대파와 마늘을 볶아 향을 내고 달걀과 간장 양념을 익혀 밥 위에 얹습니다.', 'tagline': '파기름·단짠 간장', 'hook': '고소한 파기름'}, 'vienna-roll': {'intro': '만두피에 비엔나를 말아 사탕처럼 꼬고 기름을 가볍게 발라 바삭하게 굽습니다.', 'tagline': '사탕 모양 만두피 비엔나'}, 'mapo-tofu': {'intro': '파기름에 고기를 볶고 만능양념·된장·두부를 넣어 걸쭉하게 조립니다.'}, 'jamaica-chicken': {'intro': '장각에 칼집 내고 고추장 양념에 냉장 숙성한 뒤 양념을 덧바르며 굽습니다.'}, 'kansho-shrimp': {'intro': '새우를 전분 반죽에 묻혀 두 번 튀기고 새콤매콤한 칠리소스를 얹습니다.'}, 'ganjang-chicken-sauce': {'intro': '간장·물엿·설탕·마늘·맛술을 섞어 짧게 가열한 뒤 완성된 치킨에 얇게 바릅니다.'}, 'chili-shrimp-sauce': {'intro': '고추기름에 향채와 두반장을 볶고 케첩·식초 양념을 전분물로 걸쭉하게 만듭니다.'}, 'mayak-egg': {'intro': '6분 삶은 달걀을 간장·물·꿀·향채 양념에 담가 냉장 숙성합니다.'}, 'salad-chicken-cobb': {'intro': '구운 닭과 베이컨, 삶은 달걀, 아보카도와 채소를 담고 드레싱을 곁들입니다.'}, 'salad-crab-avocado': {'intro': '게맛살과 오이·망고를 채 썰어 마요 드레싱에 버무리고 아보카도를 올립니다.'}, 'mala-sauce': {'intro': '화자오와 향신료, 건고추, 두반장을 기름에 볶아 마라탕·마라샹궈에 사용하는 향신 소스를 만듭니다.'}, 'eonam-geotjeori': {'intro': '배추를 절이지 않고 고춧가루·까나리액젓·식초 양념에 먹기 직전 버무립니다.'}})

REVIEWED_DISPLAY_COPY.update({'gochujang-bulgogi': {'intro': '사과를 갈아 양념에 넣고 30분 재운 뒤 약불에 볶아요.'}, 'samgyeopsal-kimchi': {'intro': '삼겹살을 먼저 굽고 김치와 양념을 볶아 두부를 곁들여요.'}, 'tteokbokki-sauce': {'intro': '어남식 농축 양념을 기본으로, 찹쌀·카레 양념은 선택해요.'}, 'tonkatsu-sauce': {'intro': '밀가루를 기름에 볶아 케첩과 간장으로 끓이는 새콤달콤 소스.'}, 'steak-sauce': {'intro': '양파를 볶고 버터·간장·케첩으로 감칠맛을 더해요.'}, 'kong-guksu': {'intro': '백태를 충분히 삶고 잣과 함께 갈아 고소한 콩국물을 만들어요.'}, 'bibim-guksu': {'intro': '오이·양파를 절이고 그 국물로 새콤달콤한 양념을 만들어요.'}, 'salad-scrambled-egg-brunch': {'intro': '버터와 달걀을 부드럽게 익혀 구운 빵·토마토·버섯을 곁들여요.', 'tagline': '부드러운 달걀과 구운 채소'}, 'salad-berry-kiwi-yogurt': {'intro': '딸기를 갈아 섞은 요거트에 키위·베리·그래놀라를 올려요.', 'tagline': '과일과 그릭요거트'}})

REVIEWED_DISPLAY_COPY.update({'chicken-mayo': {'intro': '치킨너겟과 달걀을 익혀 달큰한 양파소스·마요를 곁들여요.'}, 'gilgeori-toast': {'intro': '달걀 채소전을 노릇하게 굽고 버터에 구운 식빵에 넣어요.'}, 'salad-sunny-egg-avocado': {'intro': '버터에 구운 빵에 아보카도와 달걀을 올려요. 토마토는 곁들여요.'}, 'gyudon': {'intro': '얇은 소고기를 데친 뒤 간장·청주·미림으로 졸여 밥에 올려요.'}, 'kimchi-jeon': {'intro': '신김치와 부침가루를 얇고 바삭하게 부쳐요. 전분식은 선택.'}, 'hotteok': {'intro': '미지근한 물로 반죽해 발효하고 흑설탕·호두 속을 넣어 구워요.'}, 'yaki-udon': {'intro': '우동면과 고기·채소를 간장·굴소스로 볶아요.'}, 'kimchi-udon': {'intro': '대패삼겹살과 신김치를 볶고 우동면과 양념을 더해요.'}, 'jeyuk': {'intro': '설탕과 마늘을 먼저 볶아 고기와 양념을 센불에 볶아요.'}, 'janchi-guksu': {'intro': '멸치·표고·다시마로 국물을 내고 삶은 소면과 고명을 곁들여요.'}, 'eomuk-tang': {'intro': '무와 멸치·다시마로 진한 육수를 내고 어묵을 끓여요.'}})

def parse(path):
    txt=path.read_text(); start=txt.index(PREFIX)+len(PREFIX)
    obj,n=json.JSONDecoder().raw_decode(txt[start:])
    return txt[:start],obj,txt[start+n:]
def merge(data, overlay, validator=validate):
    errors=validator(overlay)
    if errors: raise ValueError('\n'.join(errors))
    out=copy.deepcopy(data)
    recipes={r['id']:r for r in out['recipes']}
    if len(recipes)!=len(out['recipes']): raise ValueError('duplicate recipe IDs')
    if not set(overlay)<=set(recipes): raise ValueError('missing recipe IDs in APP_DATA')
    for rid, rec in overlay.items():
        r=recipes[rid]; p=rec['recipe']; src=rec['sources']
        if r['baseServings']!=p['baseServings']: raise ValueError(rid+': servings mismatch')
        # Current app time field numeric minutes; retain exact textual range in metadata.
        m=re.fullmatch(r'(\d+)(?:[~–-](\d+))?분',p['time'].strip())
        if not m: raise ValueError(rid+': time needs numeric minute or minute range')
        time=int(m.group(2) or m.group(1))
        def label(row):
            rank=row.get('sourceRank')
            display = DISPLAY_AUTHOR_BY_RECIPE.get(rid, {}).get(src[rank-1]['author'], DISPLAY_AUTHOR.get(src[rank-1]['author'], src[rank-1]['author'])) if rank in (2,3) or (rid=='curry-rice' and rank==1) else ''
            return KOREAN_DISPLAY_AUTHOR.get(display, display)
        def prose(row):
            note=label(row)
            text=row['text'].replace('(추추 기본)','(추추)')
            return text+(' ('+note+')' if note else '')
        groups={}; comb={}
        for group,cardgroup in [('main','ing'),('sauce','sauce')]:
            groups[group]=[]; comb[cardgroup]=[]
            for x in p['ingredients'][group]:
                unit=x['unit'] if x['quantity'] is not None else x['amountText']
                name=x['name']+(' · '+x['usage'] if x.get('usage') else '')+(' (선택)' if x.get('optional') else '')
                if any(row['n']==name for gg in groups.values() for row in gg):
                    raise ValueError(rid+': duplicate ingredient display name '+name)
                item={'id':x['id'],'n':name,'q':x['quantity'],'u':unit,'verifiedQuantity':True}
                if label(x): item['note']=label(x)
                groups[group].append(item)
                comb[cardgroup].append(dict(item,u={'큰술':'T','작은술':'t'}.get(unit,unit)))
        steps=[{'title':s.get('title') or '조리 '+str(i+1),'desc':prose(s),'timer':s.get('timer')} for i,s in enumerate(p['steps'])]
        tips=[prose(t) for t in p['tipPoints']]
        r.update(ingredients=groups,steps=steps,handling=p.get('handling',''),tipPoints=tips,
                 tips={},time=time,difficulty=p['difficulty'],verifiedTop3=copy.deepcopy(src),
                 verifiedReview={'reviewedAt':rec['reviewedAt'],'style':rec['style'],'rankingMethod':rec['rankingMethod'],'timeLabel':p['time'],'status':rec['status'],'releaseBasis':rec.get('releaseBasis'),'playbackStatus':'confirmed' if all(s.get('playbackCheckedAt') for s in src) else 'pending'})
        if p.get('tagline'): r['tagline']=p['tagline']
        if rid in REVIEWED_DISPLAY_COPY: r.update(REVIEWED_DISPLAY_COPY[rid])
        # Old unverified short and videos are superseded only for this ID.
        r['short']={**src[0],'type':'yt','url':'https://www.youtube.com/watch?v='+src[0]['videoId']}
        r['videos']={}
        out['comboCards']['cards'][rid]={'title':r.get('dish') or r['name'],'time':time,'diff':r['difficulty'],'base':r['baseServings'],**comb,'steps':[{'t':s['desc']} for s in steps]}
        # Three point cards preserve ranking. No invented tips for a rank without a distinctive addition.
        cards=[]
        for rank in (1,2,3):
            t=[{'t':prose(x),'k':[]} for x in p['tipPoints'] if (x.get('sourceRank') or 1)==rank]
            if not t: t=[{'t':'별도 추가 비법 없음','k':[]}]
            cards.append({'k':'top'+str(rank),'time':p['time'],'tips':t,'steps':[]})
        out['chefCards']['cards'][rid]={'lead':'원본 영상 참고 (실제 재생 별도 확인)' if rec['status']=='recipe_ready' else '검증된 원본 영상 참고','cards':cards}
    for old,new in zip(data['recipes'],out['recipes']):
        assert old['id']==new['id']
        if old['id'] not in overlay: assert old==new
    for key in ('chefCards','comboCards'):
        assert all(out[key]['cards'][k]==v for k,v in data[key]['cards'].items() if k not in overlay)
    assert all(out[k]==v for k,v in data.items() if k not in ('recipes','chefCards','comboCards'))
    return out
def main():
    a=argparse.ArgumentParser(); a.add_argument('input',type=pathlib.Path); a.add_argument('overlay',type=pathlib.Path); a.add_argument('output',type=pathlib.Path); args=a.parse_args()
    if args.input.resolve()==args.output.resolve(): raise SystemExit('Refusing in-place writes')
    pre,data,post=parse(args.input); new=merge(data,json.loads(args.overlay.read_text()))
    args.output.write_text(pre+json.dumps(new,ensure_ascii=False,separators=(',',':'))+post)
if __name__=='__main__': main()
