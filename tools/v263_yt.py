#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v2.6.3 · 김치 레시피 유튜브 원본영상 연결
   세 사람 채널(추추의 한끼식사 · 1분요리 뚝딱이형 · KBS 편스토랑/어남선생)의
   실제 영상만 'video'로 넣고, 없으면 채널 검색 링크('search')로 둔다.
   영상 카드에 그 사람 채널 로고가 붙으므로 채널이 다르면 절대 넣지 않는다.

  python3 tools/v263_yt.py           (미리보기)
  python3 tools/v263_yt.py apply
"""
import json
import os
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'v263'))
sys.path.insert(0, os.path.join(HERE, 'v260'))
ROOT = os.path.dirname(HERE)
APPLY = 'apply' in sys.argv

import fetch_youtube as F  # noqa: E402
import kimchi_a, kimchi_b, kimchi_c  # noqa: E402

ROWS = kimchi_a.ROWS + kimchi_b.ROWS + kimchi_c.ROWS

# id → 검색 낱말 (사람별로 앞에 채널 이름을 붙여 검색한다)
KEY = {
    'po-gi-kimchi': '포기김치', 'baechu-geotjeori': '배추겉절이', 'bomdong-geotjeori': '봄동겉절이',
    'albaeji-geotjeori': '알배기겉절이', 'chonggak-kimchi': '총각김치', 'yeolmu-kimchi': '열무김치',
    'yeolmu-mul-kimchi': '열무물김치', 'eolgari-kimchi': '얼갈이김치', 'pa-kimchi': '파김치',
    'daepa-kimchi': '대파김치', 'gat-kimchi': '갓김치', 'seokbakji': '섞박지',
    'nabak-kimchi': '나박김치', 'dongchimi': '동치미', 'baek-kimchi': '백김치',
    'mu-kimchi': '무김치', 'baechu-mul-kimchi': '물김치', 'gimjang-kimchi': '김장김치',
    'oi-sobagi': '오이소박이', 'oi-kimchi': '오이김치', 'buchu-kimchi': '부추김치',
    'buchu-geotjeori': '부추겉절이', 'bossam-kimchi': '보쌈김치', 'yangbaechu-kimchi': '양배추김치',
    'godeulppaegi-kimchi': '고들빼기김치', 'kkaennip-kimchi': '깻잎김치', 'gaji-kimchi': '가지김치',
    'silbi-kimchi': '실비김치', 'eonam-geotjeori': '겉절이', 'chuchu-po-kimchi': '김치',
    'ttakdaki-kimchi': '김치',
}

SEARCH = {
    'chuchu': '추추의 한끼식사 %s',
    'eonam': '어남선생 류수영 %s 레시피',
    'ttakdaki': '1분요리 뚝딱이형 %s',
}


def author_ok(person, author, title, want):
    a = (author or '')
    t = (title or '')
    if want not in t:
        return False
    if person == 'chuchu':
        return '추추' in a and '한끼' in a
    if person == 'ttakdaki':
        return '뚝딱이형' in a
    if person == 'eonam':
        return ('어남선생' in t or '류수영' in t) and ('KBS' in a or '편스토랑' in a)
    return False


def fallback(person, name):
    if person == 'chuchu':
        return {'type': 'search', 'title': "추추의 한끼식사에서 '%s' 영상 찾기" % name,
                'url': 'https://www.youtube.com/@chuchu_cook/search?query=' + urllib.parse.quote(name)}
    if person == 'eonam':
        return {'type': 'search', 'title': "어남선생 류수영에서 '%s' 영상 찾기" % name,
                'url': 'https://www.youtube.com/results?search_query=' + urllib.parse.quote('어남선생 류수영 %s 레시피' % name)}
    if person == 'ttakdaki':
        return {'type': 'search', 'title': "1분 요리 뚝딱이형에서 '%s' 영상 찾기" % name,
                'url': 'https://www.youtube.com/@1mincook/search?query=' + urllib.parse.quote(name)}
    return {'type': 'search', 'title': "옥주부(정종철)에서 '%s' 영상 찾기" % name,
            'url': 'https://www.youtube.com/@%EC%98%A5%EC%A3%BC%EB%B6%80-odj/search?query=' + urllib.parse.quote(name)}


def find(person, key):
    q = SEARCH[person] % key
    url = 'https://www.youtube.com/results?search_query=' + urllib.parse.quote(q)
    try:
        page = F.fetch(url, 'v263_%s_%s' % (person, abs(hash(key)) % 999999))
    except Exception:
        return None
    for vid, _ in F.parse_videos(page)[:8]:
        oe = F.oembed(vid)
        if not oe:
            continue
        if author_ok(person, oe.get('author_name'), oe.get('title'), key):
            return {'type': 'video', 'videoId': vid, 'title': oe.get('title'),
                    'author': oe.get('author_name'), 'url': 'https://www.youtube.com/watch?v=' + vid}
    return None


def main():
    path = os.path.join(ROOT, 'data/youtube_links.json')
    d = json.load(open(path, encoding='utf-8'))
    rec = d['recipes']
    hit = 0
    for r in ROWS:
        rid = r['id']
        name = r['dish']
        key = KEY[rid]
        entry = {}
        for person in ('chuchu', 'eonam', 'ttakdaki'):
            v = find(person, key) if person != 'chuchu' or True else None
            entry[person] = v or fallback(person, name)
            if v:
                hit += 1
        entry['okjubu'] = fallback('okjubu', name)
        rec[rid] = entry
        got = [p for p in ('chuchu', 'eonam', 'ttakdaki') if entry[p]['type'] == 'video']
        print('%-24s %s' % (rid, '영상: ' + ','.join(got) if got else '-'))
    print('실제 영상 %d개' % hit)
    if APPLY:
        d['generated'] = '2026-11-30T12:40:00+0900'
        json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('saved', path)


if __name__ == '__main__':
    main()
