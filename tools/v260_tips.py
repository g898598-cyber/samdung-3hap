#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 주방 꿀팁 15개 — data/tips.json 에 덧붙인다.

  python3 tools/v260_tips.py fetch   # 사진 후보 → .tmp_v260/tip_cands.json + .cache_v260/tip-*.jpg
  python3 tools/v260_tips.py apply   # data/tips.json + assets/images/tips/tip-18~32.jpg
"""
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v260_photos as V

ROOT = V.ROOT
TMP = V.TMP
IMG = os.path.join(ROOT, 'assets', 'images', 'tips')

TIPS = [
    dict(emoji='🍳', tag='팬 관리', title='눌어붙은 프라이팬 10분에 되살리기',
         sub='베이킹소다 + 물 1컵', q='Burnt frying pan; Stainless steel frying pan',
         steps=['팬에 물 1컵과 베이킹소다 2큰술을 넣습니다.',
                '중불에서 10분 끓입니다. 눌어붙은 기름때가 일어납니다.',
                '불을 끄고 식힌 뒤 나무 주걱으로 긁어냅니다.',
                '설거지 후 물기를 완전히 닦고 약불에서 1분 말립니다.']),
    dict(emoji='🔪', tag='칼 관리', title='머그컵으로 칼 날 세우기',
         sub='숫돌 없을 때 3분', q='Chef knife; Kitchen knife blade',
         steps=['머그컵을 엎어 물기 없는 행주 위에 놓습니다.',
                '칼날을 20도 각도로 컵 바닥 거친 면에 댑니다.',
                '한 방향으로 10번, 반대면도 10번 밀어 줍니다.',
                '신문지로 잘라보아 걸리지 않으면 완성입니다.']),
    dict(emoji='🥩', tag='손질', title='고기 핏물 10분에 빼기',
         sub='키친타월 + 소금 반 스푼', q='Raw pork belly meat; Raw beef meat',
         steps=['고기를 키친타월 위에 놓고 위를 한 장 더 덮습니다.',
                '소금을 아주 얇게 뿌리고 10분 둡니다.',
                '나온 물기를 키친타월로 눌러 닦아냅니다.',
                '바로 양념하면 잡내 없이 양념이 붙습니다.']),
    dict(emoji='🥬', tag='보관', title='채소 일주일 싱싱하게 보관',
         sub='키친타월 한 장이면 끝', q='Vegetables refrigerator; Fresh vegetables',
         steps=['상추·시금치는 씻지 말고 물기만 털어냅니다.',
                '밀폐용기 바닥에 키친타월을 깔고 채소를 넣습니다.',
                '위를 한 장 더 덮어 뚜껑을 닫습니다.',
                '타월이 젖으면 갈아주면 일주일도 싱싱합니다.']),
    dict(emoji='🍚', tag='보관', title='냉동밥 1인분 3분 완성',
         sub='랩 대신 밀폐용기', q='Cooked rice bowl; Steamed white rice',
         steps=['따뜻한 밥을 200g씩 밀폐용기에 담습니다.',
                '가운데를 살짝 눌러 평평하게 펴고 뚜껑을 닫습니다.',
                '완전히 식은 뒤 냉동합니다. 2주 안에 먹습니다.',
                '먹을 때 물 1큰술을 뿌려 전자레인지 3분 돌립니다.']),
    dict(emoji='🧽', tag='설거지', title='설거지 전 기름 한 번 닦기',
         sub='수세미가 오래갑니다', q='Dishwashing sponge; Kitchen sponge',
         steps=['볼에 물을 받아 기름기 있는 그릇을 담급니다.',
                '키친타월로 기름을 한 번 닦아냅니다.',
                '그다음 수세미로 씻으면 거품이 두 배로 납니다.',
                '수세미는 사용 후 물기를 짜서 세워 말립니다.']),
    dict(emoji='🚿', tag='설거지', title='싱크대 배수구 냄새 없애기',
         sub='소다 + 식초 5분', q='Kitchen sink drain; Sink drain',
         steps=['배수구에 베이킹소다 3큰술을 붓습니다.',
                '식초 5큰술을 부으면 거품이 올라옵니다.',
                '5분 두었다가 뜨거운 물을 1L 부어 헹굽니다.',
                '일주일에 한 번이면 냄새가 올라오지 않습니다.']),
    dict(emoji='🪵', tag='위생', title='도마 냄새·세균 없애기',
         sub='소금 + 레몬 10분', q='Cutting board wooden; Wooden chopping board',
         steps=['도마에 굵은소금을 뿌립니다.',
                '레몬 반을 잘라 문질러 줍니다.',
                '10분 두었다가 흐르는 물로 헹굽니다.',
                '세워서 완전히 말려야 곰팡이가 생기지 않습니다.']),
    dict(emoji='🥘', tag='팬 관리', title='스테인리스 냄비 물때 지우기',
         sub='식초 + 물 5분', q='Stainless steel pot; Saucepan',
         steps=['냄비에 물 2컵과 식초 3큰술을 넣습니다.',
                '5분 끓인 뒤 불을 끄고 10분 둡니다.',
                '수세미로 닦으면 하얀 물때가 사라집니다.',
                '마지막에 물기를 닦고 약불로 말립니다.']),
    dict(emoji='🍚', tag='위생', title='밥솥 냄새 잡기',
         sub='식초 한 컵이면 끝', q='Rice cooker; Electric rice cooker',
         steps=['밥솥 내솥에 물 2컵과 식초 1컵을 넣습니다.',
                '취사 버튼을 눌러 10분 끓입니다.',
                '식힌 뒤 부드러운 수세미로 닦습니다.',
                '뚜껑 고무패킹도 식초물로 닦아 주세요.']),
    dict(emoji='🥚', tag='보관', title='달걀 신선도 3초 확인',
         sub='물에 띄워 보기', q='Chicken eggs; Eggs carton',
         steps=['볼에 물을 7부 담습니다.',
                '달걀을 넣어 봅니다. 가라앉으면 신선합니다.',
                '비스듬히 서면 1~2주 된 것, 뜨면 버리세요.',
                '달걀은 뾰족한 쪽을 아래로 두고 보관합니다.']),
    dict(emoji='🍠', tag='조리', title='고구마 20분에 포슬포슬',
         sub='물 반 컵 + 약불', q='Sweet potato; Roasted sweet potato',
         steps=['고구마를 씻어 껍질째 냄비에 담습니다.',
                '물 반 컵만 붓고 뚜껑을 덮어 중불 10분.',
                '약불로 줄여 10분 더 익힙니다.',
                '젓가락이 쑥 들어가면 완성, 뚜껑을 열어 물기를 날립니다.']),
    dict(emoji='🍲', tag='위생', title='김치 냄비 냄새 없애기',
         sub='커피 찌꺼기 5분', q='Kimchi; Korean kimchi bowl',
         steps=['김치를 담았던 냄비에 물 1컵을 넣습니다.',
                '커피 찌꺼기 2큰술(또는 식초 2큰술)을 넣습니다.',
                '5분 끓인 뒤 식혀서 씻습니다.',
                '뚜껑까지 같은 방법으로 닦으면 냄새가 남지 않습니다.']),
    dict(emoji='🧼', tag='위생', title='수세미 삶아 소독하기',
         sub='전자레인지 1분', q='Scouring pad; Cleaning sponge kitchen',
         steps=['수세미를 물에 적셔 전자레인지 용기에 담습니다.',
                '전자레인지에 1분 돌립니다.',
                '뜨거우니 집게로 꺼내 식힙니다.',
                '이틀에 한 번이면 냄새와 세균이 잡힙니다.']),
    dict(emoji='🍷', tag='보관', title='남은 와인 요리에 쓰기',
         sub='얼려서 큐브로', q='Red wine glass; Wine glass red',
         steps=['남은 와인을 얼음틀에 부어 냉동합니다.',
                '스테이크·볼로네제 소스에 큐브 2개를 넣습니다.',
                '고기 삶을 때 넣으면 잡내가 사라집니다.',
                '와인은 냉장에서 3일, 얼리면 3개월 씁니다.']),
]


def fetch():
    out = {}
    for i, t in enumerate(TIPS, 18):
        cands = []
        for q in t['q'].split(';'):
            for p in V.search(q.strip(), limit=6):
                if not p.get('imageinfo'):
                    continue
                sc = V.score(p, [])
                if sc <= -20:
                    continue
                ii = p['imageinfo'][0]
                md = ii.get('extmetadata') or {}
                cands.append({'title': p['title'], 'score': sc,
                              'thumb': ii.get('thumburl') or ii.get('url'),
                              'license': V.meta(md, 'LicenseShortName'),
                              'artist': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', V.meta(md, 'Artist'))).strip()[:60],
                              'page': ii.get('descriptionurl')})
        cands.sort(key=lambda x: -x['score'])
        out['tip-%02d' % i] = cands[:6]
        print('tip-%02d %-28s %d' % (i, t['title'][:24], len(cands)))
    json.dump(out, open(os.path.join(TMP, 'tip_cands.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    for key, cs in out.items():
        for n, c in enumerate(cs[:3]):
            fn = os.path.join(V.CACHE, '%s__%d.jpg' % (key, n))
            if os.path.exists(fn) and os.path.getsize(fn) > 8000:
                continue
            try:
                req = urllib.request.Request(c['thumb'], headers={'User-Agent': V.UA})
                with urllib.request.urlopen(req, timeout=60) as r, open(fn, 'wb') as f:
                    f.write(r.read())
            except Exception as e:
                print('!!', key, n, e)


def apply():
    cands = json.load(open(os.path.join(TMP, 'tip_cands.json'), encoding='utf-8'))
    picks = json.load(open(os.path.join(TMP, 'tip_picks.json'), encoding='utf-8'))
    tp = os.path.join(ROOT, 'data/tips.json')
    data = json.load(open(tp, encoding='utf-8'))
    have = {t['title'] for t in data['tips']}
    for i, t in enumerate(TIPS, 18):
        key = 'tip-%02d' % i
        c = picks.get(key) or (cands[key][0] if cands.get(key) else None)
        if not c:
            print('!! no photo', key)
            continue
        n = c['idx']
        V.crop900(os.path.join(V.CACHE, '%s__%d.jpg' % (key, n)),
                  os.path.join(IMG, 'tip-%02d.jpg' % i))
        item = {'emoji': t['emoji'], 'tag': t['tag'], 'title': t['title'], 'sub': t['sub'],
                'steps': t['steps'], 'image': 'assets/images/tips/tip-%02d.jpg' % i,
                'photo': {'source': 'Wikimedia Commons', 'artist': c['artist'] or 'Wikimedia Commons',
                          'license': c['license'] or 'CC BY', 'page': c['page']}}
        if t['title'] in have:
            for old in data['tips']:
                if old['title'] == t['title']:
                    old.clear()
                    old.update(item)
        else:
            data['tips'].append(item)
    data['meta']['version'] = '2.6.0'
    data['meta']['updated'] = '2026-11-29'
    json.dump(data, open(tp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('tips total', len(data['tips']))


if __name__ == '__main__':
    {'fetch': fetch, 'apply': apply}[sys.argv[1] if len(sys.argv) > 1 else 'fetch']()
