#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.0 레시피 데이터 DSL — 짧게 쓰고 한 번에 검사한다.

    R(id=..., name=..., hook=..., dish=..., tag=..., cats='찌개', country='한식',
      time=20, serv=2, diff='쉬움', intro=..., main='돼지고기 150 g, 두부 0.5 모',
      sauce='고추장 2 큰술, 다진 마늘 0.5 큰술',
      steps='''제목@설명@300
제목2@설명2@0''',
      tips='''추추@...
어남@...
뚝딱@...
옥주부@...''',
      handling=..., aka=..., party='', tools='claypot,spoon', shop='gochujang,soy',
      q='Gochujang jjigae; Korean stew')

- 재료: "이름 수량 단위" 를 쉼표로. 단위는 g kg ml L 개 대 쪽 장 모 마리 컵 큰술 작은술
  꼬집 줌 알 통 인분 cm 그리고 '약간'(수량 없음).
- steps: 한 줄에 "제목@설명@초". 초가 0이면 타이머 없음.
- tips: 한 줄에 "사람@비법". 사람은 추추/어남/뚝딱/옥주부.
"""
import re

UNITS = ['큰술', '작은술', '인분', '마리', '꼬집', '캔', '토막', '조각', 'kg', 'ml', 'cm',
         '개', '대', '쪽', '장', '모', '컵', '줌', '알', '통', '봉', '줄', '팩', '톨', '공기', '스쿱', '송이', '줄기', 'g', 'L']
PEOPLE = {'추추': 'chuchu', '어남': 'eonam', '뚝딱': 'ttakdaki', '옥주부': 'okjubu'}
TOOLS = {'wok', 'pan', 'pot', 'claypot', 'spoon'}
SHOP = {'gochujang', 'gochugaru', 'soy', 'sesame-oil', 'doenjang', 'ssamjang', 'saeujeot',
        'flour', 'butter', 'sugar', 'cream', 'cheese', 'chocolate', 'vinegar', 'mayo', 'honey'}
CATS = {'세계요리', '메인요리', '국', '밥', '반찬', '면', '찌개', '디저트', '베이커리', '비법소스', '파티', '김치'}


class Bad(Exception):
    pass


def _num(s):
    s = s.strip()
    if '/' in s:
        a, b = s.split('/')
        return round(float(a) / float(b), 3)
    return float(s) if '.' in s else int(s)


def ings(text, where=''):
    out = []
    if not text:
        return out
    for part in re.split(r'\s*,\s*', text.strip()):
        if not part:
            continue
        if part.endswith('약간'):
            out.append({'n': part[:-2].strip(), 'q': None, 'u': '약간'})
            continue
        m = re.match(r'^(.+?)\s+(\d+(?:\.\d+)?|\d+/\d+)\s*(%s)$' % '|'.join(sorted(UNITS, key=len, reverse=True)), part)
        if not m:
            raise Bad('%s 재료 형식 오류: %r' % (where, part))
        out.append({'n': m.group(1).strip(), 'q': _num(m.group(2)), 'u': m.group(3)})
    return out


def steps(text, where=''):
    out = []
    for line in (text or '').strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        bits = line.split('@')
        if len(bits) < 2:
            raise Bad('%s 조리순서 형식 오류: %r' % (where, line))
        title, desc = bits[0].strip(), bits[1].strip()
        timer = int(bits[2]) if len(bits) > 2 and bits[2].strip() else None
        out.append({'title': title, 'desc': desc, 'timer': timer or None})
    if len(out) < 3:
        raise Bad('%s 조리순서가 %d개뿐' % (where, len(out)))
    return out


def tips(text, where=''):
    d, pts = {}, []
    for line in (text or '').strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        who, _, body = line.partition('@')
        key = PEOPLE.get(who.strip())
        if not key:
            raise Bad('%s 팁 사람 이름 오류: %r' % (where, who))
        d[key] = body.strip()
        if key in ('추추', 'chuchu') or key == 'chuchu':
            pts.append(body.strip())
    if 'chuchu' not in d or 'eonam' not in d or 'ttakdaki' not in d:
        raise Bad('%s 팁이 모자람' % where)
    d.setdefault('okjubu', d['ttakdaki'])
    # 만드는 포인트 3가지 = 세 사람 비법의 핵심 문장
    pts = [d['chuchu'], d['eonam'], d['ttakdaki']]
    return d, pts


def R(**kw):
    rid = kw['id']
    w = rid
    d = {
        'id': rid,
        'name': kw['name'],
        'category': kw.get('country') or '한식',
        'tagline': kw['tag'],
        'time': kw['time'],
        'difficulty': kw.get('diff', '쉬움'),
        'baseServings': kw.get('serv', 2),
        'image': 'assets/images/%s.jpg' % rid,
        'intro': kw['intro'],
        'ingredients': {'main': ings(kw.get('main'), w), 'sauce': ings(kw.get('sauce'), w)},
        'steps': steps(kw.get('steps'), w),
        'handling': kw.get('handling', ''),
        'tools': [t for t in (kw.get('tools') or 'pot,spoon').split(',') if t],
        'shopping': [s for s in (kw.get('shop') or '').split(',') if s],
        'country': kw.get('country', '한식'),
        'aka': kw.get('aka') or kw['dish'],
        'cats': [c.strip() for c in kw['cats'].split(',') if c.strip()],
        'hook': kw['hook'],
        'dish': kw['dish'],
        'tipsFrom': '바이럴',
        'viral': True,
        'short': {'type': 'search'},
        'q': kw.get('q', ''),
        'commons_cat': kw.get('ccat', ''),
    }
    tips_d, pts = tips(kw['tips'], w)
    d['tips'] = tips_d
    d['tipPoints'] = pts
    if kw.get('party'):
        d['party'] = [p.strip() for p in kw['party'].split(',') if p.strip()]
    for t in d['tools']:
        if t not in TOOLS:
            raise Bad('%s 도구 키 오류: %s' % (w, t))
    for s in d['shopping']:
        if s not in SHOP:
            raise Bad('%s 상품 키 오류: %s' % (w, s))
    for c in d['cats']:
        if c not in CATS:
            raise Bad('%s 카테고리 오류: %s' % (w, c))
    if not (2 <= len(d['tools']) <= 3):
        raise Bad('%s 도구는 2~3개: %s' % (w, d['tools']))
    if not (1 <= len(d['shopping']) <= 2):
        raise Bad('%s 추천상품은 1~2개: %s' % (w, d['shopping']))
    return d
