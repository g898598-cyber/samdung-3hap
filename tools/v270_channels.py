#!/usr/bin/env python3
"""v2.7.0 · 방송·채널 22곳 이상 목록 만들기 → assets/js/channels.js
   실제 데이터(공개 영상 저자·3합 영상)에서 채널별 레시피를 뽑는다. 없는 채널을 지어내지 않는다.
"""
import json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, 'data/recipes.json'), encoding='utf-8'))
shorts = json.load(open(os.path.join(ROOT, 'data/shorts.json'), encoding='utf-8'))
yt = json.load(open(os.path.join(ROOT, 'data/youtube_links.json'), encoding='utf-8'))['recipes']
recipes = R['recipes']

# ── 3합 + 참고 채널 ─────────────────────────────────────────────
PEOPLE = [
    ('chuchu', '추추의 한끼식사', '3합 · @chuchu_cook', '#E8571F', 'assets/images/creators/chuchu.jpg',
     'https://www.youtube.com/@chuchu_cook'),
    ('eonam', '어남선생 류수영', '3합 · 편스토랑', '#1F6FEB', 'assets/images/creators/eonam.svg',
     'https://www.youtube.com/results?search_query=' + '%EC%96%B4%EB%82%A8%EC%84%A0%EC%83%9D+%EB%A5%98%EC%88%98%EC%98%81'),
    ('ttakdaki', '1분요리 뚝딱이형', '3합 · @1mincook', '#0E9F6E', 'assets/images/creators/ttakdaki.jpg',
     'https://www.youtube.com/@1mincook'),
    ('okjubu', '살림왕 옥주부', '참고 채널', '#B45309', 'assets/images/creators/okjubu.jpg',
     'https://www.youtube.com/results?search_query=' + '%EC%82%B4%EB%A6%BC%EC%99%95+%EC%98%A5%EC%A3%BC%EB%B6%80'),
]

# ── 공개 영상 저자로 확인된 방송·채널 (이름은 영상 저자 그대로) ──
SHORT_CH = [
    ('sosohwang', '소소황 Cook & Eat', '반찬·집밥', '#F97316', ['소소황 Cook & Eat']),
    ('manrecipe', '만개의레시피', '10K Recipe', '#EF4444', ['만개의레시피 10K Recipe']),
    ('jachwi', '자취요리신', 'simple cooking', '#22C55E', ['자취요리신 simple cooking', '자취요리 Jinju']),
    ('choejubu', '최주부', 'Choi JuBu', '#0EA5E9', ['최주부 Choi JuBu']),
    ('haruhanki', '하루한끼', 'one meal a day', '#F59E0B', ['하루한끼 one meal a day', '하루세끼 daily meals']),
    ('siktak', '식탁일기', 'table diary', '#8B5CF6', ['식탁일기 table diary']),
    ('ttal', '딸을 위한 레시피', '정성 가득 집밥', '#EC4899', ['딸을 위한 레시피 Recipes for daughters']),
    ('choeyobi', '최고의 요리비결', 'EBS · 최요비', '#1D4ED8', ['EBS 최고의 요리비결']),
    ('yullyeon', '50년 요리비결', '윤이련', '#B91C1C', ['[윤이련]50년 요리비결']),
    ('mbn', 'MBN 방송 레시피', 'MBN Entertainment', '#0F766E', ['MBN Entertainment']),
    ('recipelounge', '레시피라운지', '집밥 연구소', '#7C3AED', ['레시피라운지']),
    ('yuksik', '육식맨', '양껏! 고기에 진심', '#78350F', ['양껏! 고기에 진심인 남자']),
    ('yangjang', '양장금주부', '살림 고수', '#DB2777', ['양장금주부']),
    ('eommason', '엄마의손맛', 'Mom\'s taste', '#EA580C', ['엄마의손맛', '엄마의집밥', '엄마네집밥 Mom\'s home-cooked meal']),
    ('wtable', '우리의식탁', 'W TABLE', '#059669', ['우리의식탁 W TABLE']),
    ('maeil', '매일맛나', 'delicious day', '#D97706', ['매일맛나 delicious day']),
    ('jachwisaeng', '자취생존', '자취 요리', '#65A30D', ['자취생존']),
    ('cookitpapa', '쿡잇파파', 'C.E.P.P', '#0891B2', ['쿡잇파파 C.E.P.P']),
    ('gomseu', '곰쓰 쉬운 베이킹', 'Gom\'s Easy Baking', '#A16207', ['곰쓰 쉬운 베이킹 Gom\'s Easy Baking']),
    ('yuralla', '유랄라TV', '집밥 채널', '#C026D3', ['유랄라TV']),
    ('kimjinok', '김진옥 요리가좋다', '한식 기본', '#9333EA', ['김진옥요리가좋다']),
    ('junsbistro', '준스 비스트로', 'Juns Bistro', '#475569', ['Juns Bistro 준스 비스트로']),
    ('spoonb', '스푼비', 'SpoonB', '#0284C7', ['스푼비 SpoonB']),
]

# 앱 데이터에는 아직 영상이 없지만 그분이 꼽은 채널 — 유튜브로 바로 보낸다(레시피 수는 비움)
LINK_ONLY = [
    ('altonaran', '알토란', 'MBN · 월요일 밤', '#166534', 'https://www.youtube.com/results?search_query=' + '%EC%95%8C%ED%86%A0%EB%9E%80+%EB%A0%88%EC%8B%9C%ED%94%BC'),
    ('cookingharu', '쿠킹하루', 'Cooking Haru', '#9D174D', 'https://www.youtube.com/results?search_query=' + '%EC%BF%A0%ED%82%B9%ED%95%98%EB%A3%A8+%EB%A0%88%EC%8B%9C%ED%94%BC'),
    ('arikitchin', '아리키친', ' Ari Kitchen', '#BE123C', 'https://www.youtube.com/results?search_query=' + '%EC%95%84%EB%A6%AC%ED%82%A4%EC%B9%9C+%EB%A0%88%EC%8B%9C%ED%94%BC'),
    ('sumine', '수미네 반찬', 'tvN', '#1E40AF', 'https://www.youtube.com/results?search_query=' + '%EC%88%98%EB%AF%B8%EB%84%A4+%EB%B0%98%EC%B0%AC+%EB%A0%88%EC%8B%9C%ED%94%BC'),
    ('cookingtree', '쿠킹트리', 'Cooking Tree', '#0D9488', 'https://www.youtube.com/results?search_query=' + '%EC%BF%A0%ED%82%B9%ED%8A%B8%EB%A6%AC+%EB%A0%88%EC%8B%9C%ED%94%BC'),
    ('kimdaeseok', '김대석 셰프TV', '한식 셰프', '#7F1D1D', 'https://www.youtube.com/results?search_query=' + '%EA%B9%80%EB%8C%80%EC%84%9D+%EC%85%B0%ED%94%84+%EB%A0%88%EC%8B%9C%ED%94%BC'),
]


def norm(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', (s or ''))).strip()


by_short = {}
for r in recipes:
    a = norm((shorts.get(r['id']) or {}).get('author'))
    if a:
        by_short.setdefault(a, []).append(r['id'])

channels = []
for cid, name, sub, color, img, url in PEOPLE:
    ids = [r['id'] for r in recipes if ((yt.get(r['id'], {}).get(cid) or {}).get('type') == 'video')]
    channels.append(dict(id=cid, name=name, sub=sub, color=color, img=img, url=url,
                         kind='3합' if cid != 'okjubu' else '참고', ids=ids))

# 편스토랑 — 어남선생 영상 제목에 '편스토랑'이 있는 요리 (KBS 방송분)
py = [r['id'] for r in recipes
      if '편스토랑' in ((yt.get(r['id'], {}).get('eonam') or {}).get('title') or '')]
channels.insert(1, dict(id='pyeon', name='편스토랑', sub='KBS · 어남선생', color='#2563EB',
                        img='', url='https://www.youtube.com/results?search_query=' + '%ED%8E%B8%EC%8A%A4%ED%86%A0%EB%9E%91+%EB%A0%88%EC%8B%9C%ED%94%BC',
                        kind='방송', ids=py))

for cid, name, sub, color, aliases in SHORT_CH:
    ids = []
    for a in aliases:
        ids += by_short.get(norm(a), [])
    seen, uniq = set(), []
    for i in ids:
        if i not in seen:
            seen.add(i); uniq.append(i)
    channels.append(dict(id=cid, name=name, sub=sub, color=color, img='', url='',
                         kind='채널', ids=uniq))

for cid, name, sub, color, url in LINK_ONLY:
    channels.append(dict(id=cid, name=name, sub=sub, color=color, img='', url=url,
                         kind='유튜브', ids=[]))

with_ids = [c for c in channels if c['ids']]
print('채널 %d곳 (레시피 있는 곳 %d · 유튜브 연결 %d)' % (len(channels), len(with_ids), len(channels) - len(with_ids)))
for c in channels:
    print('%-14s %-22s %4d  %s' % (c['id'], c['name'], len(c['ids']), c['kind']))

out = {
    'meta': {'version': '2.7.0', 'updated': '2026-12-01'},
    'channels': channels,
}
os.makedirs(os.path.join(ROOT, 'assets/js'), exist_ok=True)
with open(os.path.join(ROOT, 'assets/js/channels.js'), 'w', encoding='utf-8') as f:
    f.write('/* 자동 생성: tools/v270_channels.py — 실제 공개 영상 저자 기준 채널 목록 */\n')
    f.write('window.S3_CHANNELS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\n')
print('저장: assets/js/channels.js')
