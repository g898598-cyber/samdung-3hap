/* ══════════════════════════════════════════════════════════════
   삼둥이의3합 · step-inline.js  (v1.5 · 2026-11-28)
   조리 순서 문장 안에 재료와 인분에 맞춘 양을 직접 넣는다.

   - 단계 카드 아래에 따로 붙던 '재료 스티커'는 없앤다.
   - 문장에 나온 재료 이름 뒤에 양을 붙인다.  예) 두부 1모를 1cm 두께로 …
   - 같은 재료는 처음 나온 단계에서만 양을 적는다(뒤 단계는 이름만).
   - '양념을 미리 섞어'처럼 뭉뚱그린 단계는 양념 재료와 양을 괄호 안에 펼친다.
   - 시간·길이(1분·5분·1cm·30초) 같은 수치는 손대지 않는다.
     (문장은 그대로 두고 재료 양만 덧붙이므로 조리 시간이 바뀔 일이 없다.)
   ══════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  /* ── 재료 → 그림 (v1.7.10 · 핵심 주재료만) ─────────────────────
     "핵심 재료 몇 개만 스티커 그림 있고 나머지는 그냥 써. 어지러워." (전상숙 님)
     · 양념·기름·물·향채(간장·고추장·고춧가루·설탕·마늘·대파·양파·후추·소금·식용유·물 …)는
       그림 없이 글씨만 쓴다 → NEVER
     · 레시피마다 핵심 주재료 2~4개만 그림을 붙인다 → plan()
     · 안드로이드에서 □로 깨지던 글자(⬜ 등)는 쓰지 않는다. 두부는 인라인 그림(SVG). */

  /* 두부 — 이모지 대신 그림이라 어느 기기에서도 깨지지 않는다 */
  var TOFU = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<path d="M12 3.2l8.9 4.5L12 12.2 3.1 7.7z" fill="#FFFDF4" stroke="#B0722A" stroke-width="2.2" stroke-linejoin="round"/>' +
    '<path d="M3.1 7.7v8.2L12 20.4v-8.2z" fill="#F6DFA6" stroke="#B0722A" stroke-width="2.2" stroke-linejoin="round"/>' +
    '<path d="M20.9 7.7v8.2L12 20.4v-8.2z" fill="#FCEFC5" stroke="#B0722A" stroke-width="2.2" stroke-linejoin="round"/>' +
    '<path d="M8.2 5.9l3.8 1.9" stroke="#4E9B3E" stroke-width="2.4" stroke-linecap="round"/>' +
    '</svg>';

  /* 그림을 절대 붙이지 않는 말 — 양념·조미료·향채·기름·물 */
  var NEVER = /새우젓|액젓|젓갈|참치액|굴소스|간장|고추장|된장|쌈장|춘장|고춧가루|청양고추|건고추|꽈리고추|고추|마늘|대파|쪽파|실파|부추|파슬리|양파|당근|생강|후추|소금|설탕|물엿|꿀|맛술|미림|청주|요리주|와인|식용유|참기름|들기름|올리브유|카놀라유|포도씨유|기름|멸치|다시마|통깨|깨|견과|땅콩|버터|치즈|우유|생크림|크림|밀가루|전분|빵가루|카레가루|김가루|케첩|마요|소스|스프/;
  /* 물·육수는 '나물'·'콩나물' 속 '물'과 구분해서 거른다 */
  var WATER_RE = /(^|[\s(])물($|[\s)])|찬물|끓는 ?물|따뜻한 ?물|미지근한 ?물|얼음물|얼음|국물|육수/;

  /* 핵심 주재료 → 그림 (앞에서부터 먼저 맞는 규칙) */
  var CORE = [
    [/묵은지|김치|깍두기|열무|시래기|우거지/, '🥬'],
    [/돼지|앞다리|목살|삼겹|등심|등뼈|갈비|불백|차돌|사태|양지|다짐육|머릿고기|제육|족발|돈육/, '🥩'],
    [/소고기|쇠고기|한우|우삼겹/, '🥩'],
    [/닭|영계|치킨/, '🍗'],
    [/오리/, '🦆'],
    [/오징어|쭈꾸미|낙지|한치|문어/, '🦑'],
    [/새우|맛살|꽃게|대게/, '🦐'],
    [/어묵|오뎅/, '🍢'],
    [/두부|비지|묵/, TOFU],
    [/달걀|계란|반숙란|메추리알/, '🥚'],
    [/떡/, '🍡'],
    [/당면|면|국수|라면|우동|소면|쫄면|수제비|칼국수/, '🍜'],
    [/밥/, '🍚'],
    [/감자/, '🥔'],
    [/고구마/, '🍠'],
    [/스팸|햄|소시지|베이컨/, '🥓'],
    [/순대/, '🌭'],
    [/만두/, '🥟'],
    [/바지락|조개|홍합|전복|굴/, '🐚'],
    [/고등어|갈치|동태|황태|명태|조기|연어|삼치|꽁치|임연수|참치|생선|해물/, '🐟'],
    [/버섯/, '🍄'],
    [/가지/, '🍆'],
    [/애호박|호박|오이/, '🥒'],
    [/콩나물|시금치|고사리|취나물|나물/, '🥬']
  ];

  function icon(name) {
    var n = String(name || '');
    if (!n) return '';
    var probe = n.replace(/콩나물|숙주나물|나물/g, '');   // '나물' 속 '물'은 물이 아니다
    if (NEVER.test(probe) || WATER_RE.test(probe)) return '';   // 양념·기름·물은 그림 없이 글씨만
    for (var i = 0; i < CORE.length; i++) {
      if (CORE[i][0].test(n)) return CORE[i][1];
    }
    return '';
  }

  /* 한 레시피에서 그림을 붙일 핵심 재료 (최대 4개) — 재료 칸과 조리 순서가 같은 그림을 쓴다 */
  function plan(recipe) {
    var main = (recipe && recipe.ingredients && recipe.ingredients.main) || [];
    var out = {}, used = 0;
    for (var i = 0; i < main.length && used < 4; i++) {
      var n = String((main[i] && main[i].n) || '');
      if (!n || out[n]) continue;
      var ic = icon(n);
      if (!ic) continue;
      out[n] = ic; used++;
    }
    return out;
  }

  /* ── 재료 이름의 다른 부름(문장에 쓰인 말) ────────────────── */
  var SYN = [
    [/김치|묵은지/, ['김치', '묵은지', '배추김치']],
    [/돼지|앞다리|목살|삼겹|다짐육|등심|사태|양지|갈비|불고기용/, ['돼지고기', '고기', '앞다리살', '목살', '삼겹살', '다짐육', '등심']],
    [/소고기|쇠고기|한우/, ['소고기', '쇠고기', '고기']],
    [/닭|영계/, ['닭', '닭고기', '닭다리살']],
    [/달걀|계란/, ['달걀', '계란']],
    [/간장/, ['간장']],
    [/대파|쪽파|실파/, ['대파', '쪽파', '실파']],
    [/마늘/, ['마늘']],
    [/양파/, ['양파']],
    [/설탕/, ['설탕']],
    [/물엿/, ['물엿']],
    [/맛술|미림|청주/, ['맛술', '미림']],
    [/참기름|들기름/, ['참기름']],
    [/고춧가루/, ['고춧가루']],
    [/고추장/, ['고추장']],
    [/된장/, ['된장']],
    [/두부/, ['두부']],
    [/어묵/, ['어묵']],
    [/떡/, ['떡', '떡볶이떡']],
    [/멸치/, ['멸치', '잔멸치']],
    [/미역/, ['미역', '건미역']],
    [/버섯/, ['버섯']],
    [/새우젓/, ['새우젓']],
    [/깨/, ['깨']],
    [/식용유|올리브유|포도씨유|카놀라유|^기름$/, ['기름', '식용유']],
    [/후추/, ['후추', '후춧가루']]
  ];
  var PREFIX = ['다진', '삶은', '익은', '국물용', '볶음탕용', '불고기용', '국거리', '채썬', '다짐', '잘게', '통'];

  function keysFor(x) {
    var n = String((x && x.n) || '');
    var out = [];
    var add = function (k) { if (k && out.indexOf(k) < 0) out.push(k); };
    add(n);
    var flat = n.replace(/[()]/g, ' ').replace(/(다진|삶은|익은|잘 익은|국물용|볶음탕용|불고기용|국거리|채썬|다짐|잘게|얇게|큼직하게|통)/g, ' ').replace(/\s+/g, ' ').trim();
    add(flat);
    flat.split(' ').forEach(add);
    SYN.forEach(function (p) { if (p[0].test(n)) p[1].forEach(add); });
    return out;
  }

  function escRe(s) { return String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }

  /* 재료 이름 뒤에 바로 붙을 수 있는 말(조사·띄어쓰기·숫자·문장부호) */
  var TAIL = /^(?:$|[\s0-9()·,.]|으로|에서|부터|까지|처럼|보다|을|를|이|가|은|는|과|와|도|만|에|의|로|으|께|랑|나|라)/;

  function matchOk(text, i, key) {
    var after = text.slice(i + key.length);
    if (!TAIL.test(after)) return false;                 // '달걀물', '김치볶음' 같은 합성어 속은 건너뛴다
    var before = i > 0 ? text.charAt(i - 1) : '';
    if (key.length < 2 && before && /[가-힣]/.test(before)) return false;  // '국물' 속 '물' 같은 경우
    return true;
  }

  function findKey(text, key) {
    if (!key) return -1;
    var at = text.indexOf(key);
    while (at > -1) {
      if (matchOk(text, at, key)) return at;
      at = text.indexOf(key, at + 1);
    }
    return -1;
  }

  /* 문장에서 이 재료를 가리키는 가장 앞선 자리 (이미 양이 적혀 있으면 그 숫자를 갈아 끼운다) */
  var UNITS_RE = ['큰술', '작은술', '개', '모', '대', '쪽', '장', '마리', '봉', '캔', '알', '토막', '뿌리', '컵', '팩', '공기', '줌', '줄기', 'ml', 'mL', 'g', 'L'];
  var UNIT_ALT = UNITS_RE.slice().sort(function (a, b) { return b.length - a.length; }).join('|');
  function inlineQty(text, at, x) {
    // '물 2컵', '양파 1/2개'처럼 문장에 이미 양이 적혀 있으면 그 숫자만 인분에 맞게 바꿔 쓴다
    var m = new RegExp('^\\s*([0-9]+(?:\\.[0-9]+)?|[0-9]+\\s*\\/\\s*[0-9]+)\\s*(' + UNIT_ALT + ')').exec(text.slice(at));
    if (!m) return null;
    if (String(x.u || '') !== m[2]) return null;
    return { len: m[0].length };
  }

  function locate(text, x) {
    var best = null;
    keysFor(x).forEach(function (k) {
      var i = findKey(text, k);
      if (i < 0) return;
      if (!best || i < best.i || (i === best.i && k.length > best.key.length)) {
        best = { i: i, key: k, inline: inlineQty(text, i + k.length, x) };
      }
    });
    return best;
  }

  function clean(n) { return String(n || '').replace(/\s*\([^)]*\)/g, ''); }

  /* 물은 '붓다·넣다·끓이다' 같은 말이 뒤따를 때만 양을 적는다(헹구기·데치기·갈아 주기 물 제외) */
  var WATER = /^물/;
  var WATER_USE = /(붓|부어|넣|끼얹|끓|졸|자작|우려|풀어|만들)/;
  var WATER_RINSE = /(데치|데친|헹구|헹궈|씻|불리|불린|불립|삶)/;

  /* 문장에 적힌 말을 살리되, '간장'→'진간장', '김치'→'묵은지'처럼 짧은 차이면 정식 이름으로 */
  function displayName(x, key) {
    var raw = String(x.n || '');
    var p = /\(([^)]*)\)/.exec(raw);
    if (p && p[1].indexOf(key) > -1) return key;      // 물(육수) 속 '육수'
    var n = clean(raw);
    if (n.length - key.length <= 2) return n;          // 김치 → 묵은지, 간장 → 진간장
    return key;
  }

  /* 받침 확인 — 양 뒤의 조사를 양에 맞춰 고친다(2큰술를 → 2큰술을) */
  function hasJong(ch) {
    var c = String(ch || '').charCodeAt(0);
    if (c >= 0xAC00 && c <= 0xD7A3) return (c - 0xAC00) % 28 !== 0;
    return true;   // g·ml 같은 영문 단위는 받침 있는 것으로 본다(300g을)
  }
  function lastJong(ch) {
    var c = String(ch || '').charCodeAt(0);
    return c >= 0xAC00 && c <= 0xD7A3 ? (c - 0xAC00) % 28 : -1;
  }
  var PART_RE = /^(으로|부터|까지|처럼|보다|을|를|이|가|은|는|과|와|도|에|의|로)/;
  function fixParticle(p, qtyStr) {
    var last = qtyStr.charAt(qtyStr.length - 1);
    var jong = hasJong(last);
    if (p === '을' || p === '를') return jong ? '을' : '를';
    if (p === '이' || p === '가') return jong ? '이' : '가';
    if (p === '은' || p === '는') return jong ? '은' : '는';
    if (p === '과' || p === '와') return jong ? '과' : '와';
    if (p === '로' || p === '으로') return (!jong || lastJong(last) === 8) ? '로' : '으로';
    return p;
  }

  function chip(x, base, servings, qtyText, planMap) {
    var ic = (planMap && planMap[x.n]) || '';
    return (ic ? '<i class="si" aria-hidden="true">' + ic + '</i>' : '') +
      esc(clean(x.n)) + ' <b class="qv">' + esc(qtyText(x, base, servings)) + '</b>';
  }

  /* '양념을 미리 섞어' 같은 뭉뚱그린 말을 찾는다 */
  function findSauceWord(text) {
    var re = /양념장|양념/g, m;
    while ((m = re.exec(text))) {
      var before = m.index > 0 ? text.charAt(m.index - 1) : '';
      var after = text.charAt(m.index + m[0].length);
      if (before && /[가-힣]/.test(before)) continue;                 // 다른 낱말에 붙은 경우
      if (after && !/[\s을를과와이가은는의에·,.)]/.test(after)) continue; // 양념한·양념재료 등
      if (/^\s*재료/.test(text.slice(m.index + m[0].length, m.index + m[0].length + 4))) continue;
      return { i: m.index, word: m[0] };
    }
    return null;
  }

  /* ── 한 단계 문장 → 재료 양이 들어간 HTML ────────────────────
     recipe, step, servings, seen(앞 단계까지 양을 적은 재료), qtyText(앱의 수량 포맷터) */
  function render(recipe, step, servings, seen, qtyText) {
    var base = recipe.baseServings || 2;
    var text = String((step && step.desc) || '');
    seen = seen || {};
    var main = (recipe.ingredients && recipe.ingredients.main) || [];
    var sauce = (recipe.ingredients && recipe.ingredients.sauce) || [];
    var all = main.concat(sauce);
    var planMap = plan(recipe);     // 이 레시피에서 그림을 붙일 핵심 재료만
    var edits = [];
    var seenBefore = {};
    Object.keys(seen).forEach(function (k) { seenBefore[k] = true; });
    var sauceSeenBefore = sauce.some(function (x) { return seenBefore[x.n]; });
    var sauceInSentence = false;

    function overlaps(a, b) { return a.i < b.i + b.len && b.i < a.i + a.len; }

    /* 1) 문장에 나온 재료 자리 찾기 */
    var cands = [];
    all.forEach(function (x) {
      if (seen[x.n]) return;
      var hit = locate(text, x);
      if (!hit) return;
      if (sauce.indexOf(x) > -1) sauceInSentence = true;
      cands.push({ i: hit.i, len: hit.key.length, x: x, key: hit.key, inline: hit.inline });
    });
    cands.sort(function (a, b) { return a.i - b.i || b.len - a.len; });

    var taken = [];
    cands.forEach(function (c) {
      for (var k = 0; k < taken.length; k++) if (overlaps(c, taken[k])) return;
      if (WATER.test(clean(c.x.n))) {
        var win = text.slice(c.i + c.len, c.i + c.len + 22);
        if (WATER_RINSE.test(win)) return;                              // 데치기·헹구기용 물은 그대로
        if (!c.inline && !WATER_USE.test(win)) return;
      }
      taken.push(c);
      var q = qtyText(c.x, base, servings);
      seen[c.x.n] = true;
      if (c.inline) {
        // 문장에 이미 적힌 양(물 2컵)을 인분에 맞는 양으로 바꾼다
        edits.push({ i: c.i + c.len, len: c.inline.len, html: ' <b class="qv">' + esc(q) + '</b>' });
        return;
      }
      var ed = {
        i: c.i, len: c.len,
        html: (planMap[c.x.n] ? '<i class="si" aria-hidden="true">' + planMap[c.x.n] + '</i>' : '') +
          esc(displayName(c.x, c.key)) + ' <b class="qv">' + esc(q) + '</b>'
      };
      // 바로 뒤에 조사가 붙어 있으면 양에 맞게 고친다 (밀가루를 → 밀가루 2큰술을)
      var rest = text.slice(c.i + c.len);
      var pm = PART_RE.exec(rest);
      if (pm) {
        var fixed = fixParticle(pm[1], q);
        if (fixed !== pm[1]) {
          ed.len += pm[1].length;
          ed.html += esc(fixed);
        }
      }
      edits.push(ed);
    });

    /* 2) '양념'이라고만 적힌 단계 — 양념 재료와 양을 괄호로 펼친다 */
    var sw = findSauceWord(text);
    if (sw && sauce.length && !seen.__sauce && !sauceSeenBefore && !sauceInSentence) {
      var rest = sauce.filter(function (x) { return !seen[x.n]; });
      if (rest.length) {
        var html = esc(sw.word) + '(<span class="sauce-in">' + rest.map(function (x) {
          return '<span class="sw">' + chip(x, base, servings, qtyText, planMap) + '</span>';
        }).join(', ') + '</span>)';
        var e = { i: sw.i, len: sw.word.length, html: html };
        var clash = false;
        for (var k = 0; k < edits.length; k++) if (overlaps(e, edits[k])) clash = true;
        if (!clash) {
          edits.push(e);
          rest.forEach(function (x) { seen[x.n] = true; });
          seen.__sauce = true;
        }
      }
    }

    /* 3) 원문 순서대로 이어 붙이기(원문 글자는 그대로, 재료 양만 덧붙임) */
    edits.sort(function (a, b) { return a.i - b.i; });
    var out = '', pos = 0;
    edits.forEach(function (e) {
      if (e.i < pos) return;
      out += esc(text.slice(pos, e.i)) + e.html;
      pos = e.i + e.len;
    });
    out += esc(text.slice(pos));
    return out;
  }

  global.StepInline = { render: render, icon: icon, plan: plan };
})(typeof window !== 'undefined' ? window : globalThis);
