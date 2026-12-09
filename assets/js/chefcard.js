/* ══════════════════════════════════════════════════════════════
   삼둥3합 · chefcard.js — 무이름 안전판 v3 '한 장 레시피'
   전상숙 님 2026-12-09 확정 시안 (`삼둥3합_안전판_시안_v3.png`)
     · 제목 `삼둥3합 · 요리명` · 부제 `3대 유명 셰프 스타일을 합친 3합 요리`
     · `3합 핵심 비법` 박스 — 비법 ①·②·③ (조리 순서 아래 · 가로 3줄)
     · 컴팩트 재료/양념 · 진한 검정(#0D0D0D) + 빨간 핵심어(#DC2626) 조리 순서
     · 단계 오른쪽 `비법 ①` 태그 · 푸터 `사진 출처 + 삼둥3합`
   특정인·채널 이름은 만들지도 쓰지도 않는다 (저작권·상표권 안전).
   화면(app.js)과 다운로드 PNG(extras.js)가 같은 model() 을 쓴다.
   데이터: data/combo_cards.json → APP_DATA.comboCards (tools/build_combo_cards.py)
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var INK = '#0D0D0D';
  var INK_SUB = '#5B4A38';
  var RED = '#DC2626';
  var ORANGE = '#C2410C';
  var ACC = [
    { ac: '#C2410C', tint: '#FFF2E8', deep: '#9A3412' },
    { ac: '#047857', tint: '#E7F7EF', deep: '#065F46' },
    { ac: '#1E40AF', tint: '#EAF2FE', deep: '#1E3A8A' }
  ];
  var NUMS = ['①', '②', '③', '④', '⑤'];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  /* ── 빨간 강조 규칙 (2026-12-09 전상숙 님 지시로 전면 교체) ──────────
     서술어·동사(볶습니다·끓입니다·넣습니다·굽습니다·섞습니다·냅니다·봅니다 …)는
     절대 빨갛게 하지 않는다. 오직 수량·시간·온도·불 세기 + 핵심 명사만 빨갛게.
     · 데이터의 k(옛 키워드)에 서술어가 섞여 있어도 화면·PNG가 같은 규칙을 쓴다.
     · 그래서 segs(text, keys) 는 keys 를 쓰지 않고 글자에서 직접 핵심어를 뽑는다. */
  var FIRE = ['중약불', '센 불', '센불', '중불', '약불', '강불', '약한 불', '약한불'];
  var CORE = ['물기', '핏물', '밑간', '잡내', '잡냄새', '뚜껑', '여열', '키친타월',
    '계량', '숟가락', '노릇', '끓는 물', '찬물', '비율', '꾹'];
  var QTY_SRC = '(\\d[\\d.,~/]*\\s?(?:분|초|시간|도|g|kg|ml|mL|L|cm|mm|개|모|장|쪽|대|컵|큰술|작은술|T|t|%|덩이|공기|팩|줌|인분|배))'
    + '|(\\d+\\/\\d+)'
    + '|((?:한|두|세|네|반)\\s?(?:큰술|작은술|컵|개|모|장|대|쪽|줌|공기|팩|분|시간))';

  function coreMarks(text) {
    var out = [], m, re = new RegExp(QTY_SRC, 'g');
    while ((m = re.exec(text))) {
      var w = m[0].replace(/\s+$/, '');
      if (w.length > 1) out.push([m.index, m.index + w.length]);
    }
    FIRE.concat(CORE).forEach(function (word) {
      var from = 0, at;
      while ((at = text.indexOf(word, from)) > -1) {
        out.push([at, at + word.length]);
        from = at + word.length;
      }
    });
    out.sort(function (a, b) { return a[0] - b[0]; });
    var merged = [];
    out.forEach(function (r) {
      var last = merged[merged.length - 1];
      if (last && r[0] <= last[1]) last[1] = Math.max(last[1], r[1]);
      else merged.push([r[0], r[1]]);
    });
    return merged;
  }

  /* 글자 → [{t, hl}]  ·  핵심어(수량·시간·온도·불 세기·핵심 명사)만 빨갛게 */
  function segs(text) {
    text = String(text == null ? '' : text);
    var marks = coreMarks(text);
    var out = [], i = 0;
    marks.forEach(function (m) {
      if (m[0] > i) out.push({ t: text.slice(i, m[0]), hl: false });
      out.push({ t: text.slice(m[0], m[1]), hl: true });
      i = m[1];
    });
    if (i < text.length) out.push({ t: text.slice(i), hl: false });
    if (!out.length) out.push({ t: text, hl: false });
    return out;
  }

  /* 재료 — 인분에 맞춰 양을 계산한다. 양념이 모두 큰술이면 '모두 큰술' 표기 */
  function ingredients(r, servings, qtyText) {
    var base = r.baseServings || 2;
    var q = function (x) {
      if (qtyText) return qtyText(x, base, servings);
      return x.q == null ? (x.u || '약간') : (x.q + (x.u || ''));
    };
    var main = (r.ingredients && r.ingredients.main ? r.ingredients.main : []).map(function (x) {
      return [x.n, q(x)];
    });
    var sauce = (r.ingredients && r.ingredients.sauce ? r.ingredients.sauce : []).map(function (x) {
      return [x.n, q(x)];
    });
    var units = (r.ingredients && r.ingredients.sauce ? r.ingredients.sauce : []).map(function (x) { return x.u; });
    var allSpoon = units.length > 0 && units.every(function (u) { return u === '큰술'; });
    var allSmall = units.length > 0 && units.every(function (u) { return u === '작은술'; });
    return {
      main: main, sauce: sauce,
      unitNote: allSpoon ? '모두 큰술' : (allSmall ? '모두 작은술' : '')
    };
  }

  function db() {
    return (window.APP_DATA && window.APP_DATA.comboCards && window.APP_DATA.comboCards.cards) || {};
  }

  /* 이 요리의 비법 3개 (없으면 3인 카드 데이터에서 그 자리에서 만든다) */
  function powers(r) {
    var cc = db()[r.id];
    if (cc && cc.powers && cc.powers.length) return cc.powers;
    var old = (window.APP_DATA && window.APP_DATA.chefCards && window.APP_DATA.chefCards.cards) || {};
    var oc = old[r.id];
    if (!oc || !oc.cards) return [];
    return oc.cards.map(function (c) {
      var tips = c.tips || [];
      return {
        v: tips[0] ? tips[0].t : '',
        kv: tips[0] ? tips[0].k || [] : [],
        d: tips[1] ? tips[1].t : '',
        kd: tips[1] ? tips[1].k || [] : []
      };
    });
  }

  function model(r, servings, qtyText) {
    var cc = db()[r.id];
    if (!cc) return null;
    var sv = servings || r.baseServings || 2;
    return {
      title: cc.title || r.dish || String(r.name || '').replace(/^.*!\s*/, ''),
      lead: '3대 유명 셰프 스타일을 합친 3합 요리',
      photo: r.image || '',
      servings: sv,
      time: cc.time || r.time || 20,
      diff: cc.diff || r.difficulty || '쉬움',
      powers: powers(r),
      ings: ingredients(r, sv, qtyText),
      steps: cc.steps || []
    };
  }

  /* ── 화면용 HTML ─────────────────────────────────────────── */
  function segHTML(text, keys) {
    return segs(text, keys).map(function (s) {
      var t = esc(s.t).replace(/\n/g, '<br>');
      return s.hl ? '<b class="hl">' + t + '</b>' : t;
    }).join('');
  }

  function ingLine(items) {
    if (!items.length) return '';
    return items.map(function (it) {
      return '<span class="tc3__ig">' + esc(it[0]) + ' <b>' + esc(it[1]) + '</b></span>';
    }).join('<i class="tc3__dot">·</i>');
  }

  function tagHTML(tag) {
    if (!tag || !tag.length) return '';
    var nums = tag.map(function (n) { return NUMS[n - 1] || ''; }).join('·');
    return '<span class="tc3__tag"><u>비법 ' + esc(nums) + '</u></span>';
  }

  function sheetHTML(r, servings, qtyText) {
    var m = model(r, servings, qtyText);
    if (!m) return '';
    /* v2.9.2 · 비법 한 칸 = 가로 1줄(보조 설명은 카드에서 뺀다) — 세로 높이를 확 줄인다 */
    var ps = m.powers.map(function (p, i) {
      return '<div class="tc3__p is-' + (i + 1) + '">' +
        '<span class="tc3__pn">비법 <b>' + NUMS[i] + '</b></span>' +
        '<p class="tc3__v">' + segHTML(p.v, p.kv) + '</p>' +
      '</div>';
    }).join('');
    var steps = m.steps.map(function (s, i) {
      return '<li class="tc3__st">' +
        '<span class="tc3__n">' + (i + 1) + '</span>' +
        '<p class="tc3__t">' + segHTML(s.t, s.k) + '</p>' +
        '<span class="tc3__tagbox">' + tagHTML(s.tag) + '<i>' + esc(s.label || '') + '</i></span>' +
      '</li>';
    }).join('');
    var ingRows = '';
    if (m.ings.main.length) {
      ingRows += '<div class="tc3__ir"><span class="tc3__lab">재료</span><p class="tc3__in">' + ingLine(m.ings.main) + '</p></div>';
    }
    if (m.ings.sauce.length) {
      ingRows += '<div class="tc3__ir"><span class="tc3__lab is-sauce">양념</span><p class="tc3__in">' +
        (m.ings.unitNote ? '<em class="tc3__unit">' + esc(m.ings.unitNote) + '</em>' : '') + ingLine(m.ings.sauce) + '</p></div>';
    }
    var cr = (r.photo && r.photo.artist) ? ('사진 · ' + r.photo.artist + (r.photo.license ? ' · ' + r.photo.license : '')) : '';
    return '<section class="tc3" id="secCard" aria-label="한 장 레시피">' +
      '<div class="tc3__head">' +
        '<div class="tc3__txt">' +
          '<p class="tc3__eb"><i></i>한 장 레시피</p>' +
          '<h2 class="tc3__title"><span class="tc3__brand">삼둥3합</span><i>·</i><em>' + esc(m.title) + '</em></h2>' +
          '<p class="tc3__sub">3대 유명 셰프 스타일을 합친 <b>3합 요리</b></p>' +
          '<div class="tc3__chips"><span>총 <b>약 ' + esc(m.time) + '분</b></span><span><b>' + m.servings + '인분</b></span><span>난이도 <b>' + esc(m.diff) + '</b></span></div>' +
        '</div>' +
        (m.photo ? '<span class="tc3__ph"><img src="' + esc(m.photo) + '" alt="" loading="lazy" decoding="async"></span>' : '') +
      '</div>' +
      (ingRows ? '<div class="tc3__box tc3__ings">' + ingRows + '</div>' : '') +
      '<div class="tc3__how">' +
        '<div class="tc3__htop"><span class="tc3__hk">조리 순서</span><span class="tc3__ht">1번부터 ' + m.steps.length + '번까지 그대로 따라 하세요</span></div>' +
        '<ol class="tc3__steps">' + steps + '</ol>' +
      '</div>' +
      '<div class="tc3__box tc3__powers">' +
        '<div class="tc3__ptop"><span class="tc3__pk">3합 핵심 비법</span><span class="tc3__pt">이 세 가지만 지키면 실패가 없어요</span></div>' +
        '<div class="tc3__prow">' + ps + '</div>' +
      '</div>' +
      '<div class="tc3__foot"><span>시간은 재료 준비와 도구에 따라 달라져요 · ' + m.servings + '인분 기준</span><b>삼둥3합</b></div>' +
      (cr ? '<p class="tc3__cr">' + esc(cr) + '</p>' : '') +
    '</section>';
  }

  window.S3CH = {
    INK: INK, INK_SUB: INK_SUB, RED: RED, ORANGE: ORANGE, ACC: ACC, NUMS: NUMS,
    esc: esc, segs: segs, model: model, powers: powers, sheetHTML: sheetHTML
  };
})();
