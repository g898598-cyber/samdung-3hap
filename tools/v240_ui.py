#!/usr/bin/env python3
"""v2.4.0 화면 개편 — 저장소 루트(index.html·assets/js/app.js·assets/css/app.css)에 반영.
   www/ 는 tools/make_www.py 가 루트에서 다시 만든다. (여러 번 실행해도 안전)"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def patch(rel, pairs):
    p = os.path.join(ROOT, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        if old not in s:
            print("!! 못 찾음:", rel, "|", old[:60].replace("\n", " "))
            continue
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)
    print("ok", rel, len(s))


# ── index.html ────────────────────────────────────────────────
patch("index.html", [
    ("""      <button class="hbtn hbtn--music" id="bgmToggle" type="button" aria-pressed="false" aria-label="배경음악 재생">
        <span class="hbtn__ico" id="bgmIcon" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M9 18V6.5l8.5-1.6v11.4"/><circle cx="6.6" cy="18" r="2.4"/><circle cx="15.1" cy="16.3" r="2.4"/></svg>
        </span>
        <span class="hbtn__txt" id="bgmLabel">음악</span>
      </button>""",
     """      <button class="hbtn hbtn--music" id="bgmToggle" type="button" aria-pressed="false" aria-label="음악감상 — 배경음악 재생">
        <span class="hbtn__yt" id="bgmIcon" aria-hidden="true">
          <svg viewBox="0 0 24 24"><path d="M9.6 6.6v10.8L18.9 12z" fill="#fff" stroke="none"/></svg>
        </span>
        <span class="hbtn__txt" id="bgmLabel">음악감상</span>
      </button>"""),
    ("""  <!-- ── 광고 없는 조리 미리보기 (9:16) ──────────────────────────
       상세 상단 사진을 누르면 열린다. 유튜브 임베드가 아니라 사진 + 조리 단계 카드라
       프리롤 광고가 뜨지 않는다. 영상은 아래 버튼으로 유튜브·인스타에서 본다. -->""",
     """  <!-- ── 조리 미리보기 (9:16) ────────────────────────────────
       상세 상단 사진을 누르면 열린다. 유튜브 임베드가 아니라 사진 + 조리 단계 카드라
       프리롤 광고가 뜨지 않는다. 영상은 아래 버튼으로 유튜브·인스타에서 본다. -->"""),
    ('<p class="sheet__label">광고 없는 조리 미리보기</p>', '<p class="sheet__label">조리 미리보기</p>'),
    ("광고 없이 사진과 조리 순서만 보여 드려요. 영상은 위 버튼을 누르면 열립니다.",
     "사진과 조리 순서만 보여 드려요. 영상은 위 버튼을 누르면 열립니다."),
    ('<title>🔥 &quot;오늘 뭐 해먹지?&quot; 어남선생·추추·뚝딱이형 3합 레시피 2,062+ | 삼둥3합</title>',
     '<title>🔥 &quot;오늘 뭐 해먹지?&quot; 어남선생·추추·뚝딱이형 3합 레시피 2,079+ | 삼둥3합</title>'),
])

# ── assets/js/app.js ──────────────────────────────────────────
patch("assets/js/app.js", [
    # 1) 카테고리 — '면' 추가
    ("""    { id: '찌개', label: '찌개', sub: '얼큰 보글' },
    { id: '비법소스', label: '비법소스', sub: '만능 양념' },""",
     """    { id: '찌개', label: '찌개', sub: '얼큰 보글' },
    { id: '면', label: '면', sub: '국수·분식' },
    { id: '비법소스', label: '비법소스', sub: '만능 양념' },"""),
    ("""    '디저트': I.cake, '찌개': I.pot, '비법소스': I.sauce, '파티': I.party,""",
     """    '디저트': I.cake, '찌개': I.pot, '면': I.noodle, '비법소스': I.sauce, '파티': I.party,"""),
    # 2) 공개 아카이브 낱말 묶음 — 메인요리에 생선·해물, 면 추가
    ("""    '메인요리': /(고기|닭|돼지|소고기|갈비|불고기|치킨|스테이크|함박|탕수육|까스|볶음|구이|조림|찜|면|국수)/,
    '국': /(국|탕|스프|수프|전골|샤브)/,""",
     """    '메인요리': /(고기|닭|돼지|소고기|갈비|불고기|치킨|스테이크|함박|탕수육|까스|볶음|구이|조림|찜|오리|생선|연어|갈치|조기|삼치|참치|새우|해물|곱창|닭발|폭립|동파육)/,
    '면': /(면|국수|라면|파스타|우동|냉면|칼국수|수제비|쫄면|라볶이|짜장|스파게티)/,
    '국': /(국|탕|스프|수프|전골|샤브)/,"""),
    # 3) 요리 종류 타일 대표 사진
    ("""      '디저트': 'dubai-cookie', '찌개': 'kimchi-jjigae', '비법소스': 'magic-soy', '파티': 'galbi-jjim',""",
     """      '디저트': 'dubai-cookie', '찌개': 'kimchi-jjigae', '면': 'janchi-guksu', '비법소스': 'magic-soy', '파티': 'galbi-jjim',"""),
    # 4) 꿀팁 — 카드뉴스 슬라이드 → 2열 썸네일 카드
    ("""  /* v2.0.0 · 꿀팁을 카드뉴스로 — 한 장에 한 요령, 옆으로 넘겨 보는 슬라이드 */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function tipsGrid() {
    if (!TIPS.length) return '<p class="note-line">꿀팁을 불러오는 중이에요.</p>';
    const cards = TIPS.map(function (t, i) {
      return '<article class="cn__card" role="listitem" aria-label="' + (i + 1) + '번째 꿀팁 ' + esc(t.title) + '">' +
        '<div class="cn__top">' +
          '<span class="cn__no">' + pad2(i + 1) + '</span>' +
          '<span class="cn__tag">' + esc(t.tag || '요령') + '</span>' +
          '<span class="cn__emo" aria-hidden="true">' + esc(t.emoji || '🍳') + '</span>' +
        '</div>' +
        '<h3 class="cn__t">' + esc(t.title) + '</h3>' +
        '<p class="cn__s">' + esc(t.sub || '') + '</p>' +
        '<ol class="cn__steps">' + (t.steps || []).map(function (s, k) {
          return '<li><i aria-hidden="true">' + (k + 1) + '</i><span>' + esc(s) + '</span></li>';
        }).join('') + '</ol>' +
        '<p class="cn__page">' + (i + 1) + ' / ' + TIPS.length + '</p>' +
      '</article>';
    }).join('');
    return '<div class="cn" data-cn>' +
        '<div class="cn__rail" role="list" aria-label="주방 꿀팁 카드뉴스">' + cards + '</div>' +
        '<div class="cn__dots" aria-hidden="true">' + TIPS.map(function (_, i) {
          return '<i' + (i === 0 ? ' class="is-on"' : '') + '></i>';
        }).join('') + '</div>' +
      '</div>' +
      '<p class="note-line">옆으로 넘기면 다음 요령이 나옵니다. 꿀팁은 여러 요리 영상에서 공통으로 쓰는 방법을 정리한 것입니다. 기름·불은 약하게 시작하세요.</p>';
  }""",
     """  /* v2.4.0 · 꿀팁도 다른 카테고리처럼 2열 썸네일 카드 → 누르면 그 꿀팁 카드뉴스가 열린다 */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function tipsGrid() {
    if (!TIPS.length) return '<p class="note-line">꿀팁을 불러오는 중이에요.</p>';
    const cards = TIPS.map(function (t, i) {
      const title = String(t.title || '');
      const size = title.length > 12 ? ' card__hook--xs' : title.length > 9 ? ' card__hook--s' : title.length > 7 ? ' card__hook--m' : '';
      return '<div class="card card--tip">' +
        '<button class="card__img" type="button" data-act="tipcard" data-i="' + i + '" aria-label="' + esc(title) + ' 꿀팁 열기">' +
          '<img src="' + esc(t.image || 'assets/images/jeyuk.jpg') + '" alt="" loading="lazy" decoding="async" />' +
          '<span class="card__num" aria-hidden="true">' + pad2(i + 1) + '</span>' +
          '<span class="card__pop">' +
            '<em class="card__hook' + size + '">' + esc(title) + '</em>' +
            '<b class="card__dish">' + esc(t.tag || '꿀팁') + '</b>' +
          '</span>' +
        '</button>' +
        '<div class="card__body"><p class="card__meta">' + esc(t.sub || '') + '</p></div>' +
      '</div>';
    }).join('');
    return '<div class="grid">' + cards + '</div>' +
      '<p class="note-line">카드를 누르면 요령이 순서대로 펼쳐집니다. 꿀팁은 여러 요리 영상에서 공통으로 쓰는 방법을 정리한 것입니다. 기름·불은 약하게 시작하세요.</p>';
  }"""),
    # 5) 꿀팁 머리말 숫자
    ("(state.cat === '꿀팁' ? TIPS.length + ' · 옆으로 넘기기' : list.length)",
     "(state.cat === '꿀팁' ? TIPS.length + '가지 요령' : list.length)"),
    # 6) BGM 곡 안내 토스트 — 작은 알약
    ("""      toast('🎵 ' + BGM_TRACKS[bgmState.idx].ko + ' · ' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length + ' — 길게 누르면 다음 곡');""",
     """      toast('♪ ' + BGM_TRACKS[bgmState.idx].ko + ' · ' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length, 'bgm');"""),
    ("""    if (!silent) toast('다음 곡 · ' + BGM_TRACKS[bgmState.idx].ko + ' (' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length + ')');""",
     """    if (!silent) toast('♪ ' + BGM_TRACKS[bgmState.idx].ko + ' · ' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length, 'bgm');"""),
    ("""  let toastT = null;
  function toast(msg) {
    const el = $('#toast');
    el.textContent = msg;
    el.classList.add('is-on');
    clearTimeout(toastT);
    toastT = setTimeout(function () { el.classList.remove('is-on'); }, 2200);
  }""",
     """  let toastT = null;
  /* v2.4.0 · kind='bgm' 이면 화면 가운데를 가리지 않는 작은 알약 토스트(상단)로 띄운다 */
  function toast(msg, kind) {
    const el = $('#toast');
    el.textContent = msg;
    el.classList.toggle('toast--bgm', kind === 'bgm');
    el.classList.add('is-on');
    clearTimeout(toastT);
    toastT = setTimeout(function () { el.classList.remove('is-on'); }, kind === 'bgm' ? 2600 : 2200);
  }"""),
    ("toast('음악을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.')",
     "toast('음악을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.', 'bgm')"),
    # 7) 유튜브 채널 이름 통일
    ("esc((tv.name || '요리건강tv').charAt(0))", "esc((tv.name || '삼둥3합').charAt(0))"),
    ("esc(tv.name || '요리건강tv')", "esc(tv.name || '삼둥3합')"),
])

# ── assets/css/app.css ────────────────────────────────────────
CSS = r"""
/* ══ v2.4.0 · 상단 [▶ 음악감상] — 빨간 유튜브 심볼 + 글자 ══════════
   유튜브 앱 아이콘처럼 빨간 둥근 사각형 안에 흰 삼각형을 넣고, 옆에 '음악감상'.
   360px에서도 로고·음악감상·큰 글씨 세 덩이가 한 줄에 겹침 없이 들어간다. */
.hbtn--music { padding: 0 11px 0 8px; gap: 6px; color: var(--ink-2); }
.hbtn__yt {
  flex: none; display: inline-flex; align-items: center; justify-content: center;
  width: 26px; height: 18px; border-radius: 6px;
  background: #FF0000;
  box-shadow: 0 2px 5px -1px rgba(255, 0, 0, .45), inset 0 1px 0 rgba(255, 255, 255, .28);
}
.hbtn__yt svg { width: 14px; height: 14px; display: block; }
.hbtn--music .hbtn__txt { font-size: .74rem; font-weight: 700; letter-spacing: -0.03em; }
/* 재생 중 — 버튼이 빨갛게 덮이지 않고 심볼만 살짝 두근거린다 */
.hbtn--music[aria-pressed="true"] {
  background: #FFF0EC; border-color: #F7B7A6; color: var(--brand-deep);
  box-shadow: 0 4px 12px -5px rgba(241, 89, 42, .45);
}
.hbtn--music[aria-pressed="true"] .hbtn__yt { animation: bgmBeat 2.4s ease-in-out infinite; }
.hbtn--music[aria-pressed="true"] .hbtn__yt svg { animation: none; }
@media (max-width: 374px) {
  .hbtn--music { padding: 0 9px 0 7px; gap: 5px; }
  .hbtn__yt { width: 24px; height: 17px; border-radius: 5px; }
  .hbtn__yt svg { width: 13px; height: 13px; }
  .hbtn--music .hbtn__txt { font-size: .7rem; }
  html.large .hbtn--music .hbtn__txt { font-size: .66rem; }
}

/* ── 곡이 바뀔 때 — 화면 가운데를 가리지 않는 작은 알약 토스트 ── */
.toast.toast--bgm {
  top: calc(env(safe-area-inset-top) + 62px); bottom: auto;
  max-width: 88%; padding: 8px 15px; border-radius: 14px;
  font-size: .72rem; font-weight: 700; line-height: 1.34; letter-spacing: -0.01em;
  white-space: normal; overflow: visible; text-overflow: clip;
  background: rgba(22, 21, 15, .82);
  box-shadow: 0 8px 20px -10px rgba(0, 0, 0, .55);
  transform: translate(-50%, -8px);
}
.toast.toast--bgm.is-on { transform: translate(-50%, 0); }

/* ── 꿀팁 2열 썸네일 카드 ─────────────────────────────────── */
.card--tip .card__img { padding: 0; border: 0; background: #E7E2D8; text-align: left; }
.card__num {
  position: absolute; left: 9px; top: 9px; z-index: 2;
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 26px; height: 22px; padding: 0 6px;
  border-radius: 7px; background: rgba(22, 21, 15, .7);
  color: #fff; font-size: .68rem; font-weight: 800; letter-spacing: 0;
  backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
}
.card--tip .card__meta { color: var(--ink-2); font-weight: 600; }

/* ── '면' 카테고리 색 ─────────────────────────────────────── */
.cat[data-cat="면"] { --c: #2C77D0; --t: #E9F1FC; --b: rgba(44, 119, 208, .26); }
/* 하위 카테고리 7개 — 좁은 화면에서도 글자가 겹치지 않게 */
.cats--sub .cat--sub { flex: 1 1 0; min-width: 0; }
.cats--sub .cat__label { letter-spacing: -0.055em; }
@media (max-width: 374px) {
  .cats--sub { gap: 4px; }
  .cats--sub .cat__label { font-size: .6rem; }
}
"""

p = os.path.join(ROOT, "assets/css/app.css")
s = open(p, encoding="utf-8").read()
if "v2.4.0 · 상단 [▶ 음악감상]" not in s:
    s = s.rstrip("\n") + "\n" + CSS
    open(p, "w", encoding="utf-8").write(s)
    print("ok assets/css/app.css +", len(CSS))
else:
    print("skip css (이미 반영)")
