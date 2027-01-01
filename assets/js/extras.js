/* ══════════════════════════════════════════════════════════════
   삼둥3합 · extras.js — v2.7.0 (2026-12-01)
   전상숙 님의 5가지 지시를 담은 새 기능 모음
     ① 홈 버튼 한 줄 (공유하기 · 방송채널 · 소통하기 · AI 척척요리사)
        + 홈 심플화(채널별 가로 카드) + 어느 화면에서든 뜨는 플로팅 AI 챗봇
     ② 삼둥이 이모티콘 32종 (이모티콘 반응·프로필·챗봇 아바타)
     ③ 레시피 다운로드 — 한 장 인포그래픽(Canvas) 미리보기 + PNG 저장
   app.js 의 내부 함수는 window.S3HAP 로 받아 쓴다.
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var S = window.S3HAP || {};
  var RECIPES = S.RECIPES || [];
  var CH = ((window.S3_CHANNELS || {}).channels || []);
  var esc = function (s) { return S.esc ? S.esc(s) : String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); };
  var store = S.store || {};

  /* ── 이모티콘 32종 (시트 2장에서 잘라 낸 파일) ─────────────── */
  var EMO = [
    ['e01', '좋아!!'], ['e02', '아하하하~'], ['e03', '최고!!'], ['e04', '너무 좋아~'],
    ['e05', '냠냠!!'], ['e06', '뭐라고?!'], ['e07', '사랑해~'], ['e08', '잘자~'],
    ['e09', '열공!!'], ['e10', '뭐지?'], ['e11', '화이팅!!'], ['e12', '대박!!'],
    ['e13', '다녀올게~!'], ['e14', '죄송해요..'], ['e15', '잘했어!!'], ['e16', '또 만나요~'],
    ['e17', '화이팅!!'], ['e18', '아하하하~'], ['e19', '너무 좋아~'], ['e20', '알려줘!!'],
    ['e21', '냠냠!!'], ['e22', '쭉~'], ['e23', '졸려~'], ['e24', '뭐라고?!'],
    ['e25', '할 수 있어!!'], ['e26', '으앙~~!!'], ['e27', '아~그래!!'], ['e28', '휴식중~'],
    ['e29', '생일 축하해!!'], ['e30', '미안해요~'], ['e31', '지금 갈게!!'], ['e32', '잘자~']
  ];
  var EMO_URL = 'assets/images/emoji/';
  var TRIO = EMO_URL + 'e01.webp';     // 세 사람 다정한 한 컷 (앱 대표 아바타)
  var BOY = EMO_URL + 'e11.webp';      // 남자아이 (챗봇)

  /* ── 상태 ───────────────────────────────────────────────── */
  var X = {
    chQ: '', chSec: 'home', courseSeed: 0, course: null,
    talkFilter: '전체', talkShowAll: false, chatOpen: false,
    menuSel: null, houseEdit: false, uiPicked: null
  };

  function data() {
    if (!store.pins) store.pins = [];
    if (!store.house) store.house = null;
    if (!store.talk) store.talk = seedTalk();
    if (!store.chat) store.chat = [];
    if (!store.menuSel) store.menuSel = [];
    return store;
  }
  function save() { if (S.saveStore) S.saveStore(); }
  function toast(m) { if (S.toast) S.toast(m); }
  /* v2.7.1 · 모달도 뒤로가기 한 칸 — app.js 의 겹침 화면 관리자에게 알린다 */
  function ovOpen(name, closeFn) { if (S.ovOpen) S.ovOpen(name, closeFn); }
  function ovClose(name) { if (S.ovClose) S.ovClose(name); }
  /* v2.9.7 · 2026-12-21 — 시트 위 레시피를 열 때 시트 기록에 표시를 남기고, 돌아오면 그 기록 위에 다시 올린다 */
  function ovKeepState(key, val) { if (S.ovKeepState) S.ovKeepState(key, val); }
  function ovAdopt(name, closeFn) { if (S.ovAdopt) S.ovAdopt(name, closeFn); }

  /* ── 사진 저장소 (기기 안 · localStorage 별도 키) ───────────── */
  var PK = 's3hap.photos.v1';
  function photos() {
    try { return JSON.parse(localStorage.getItem(PK) || '[]'); } catch (e) { return []; }
  }
  function savePhotos(list) {
    try {
      localStorage.setItem(PK, JSON.stringify(list.slice(0, 12)));
      return true;
    } catch (e) { toast('사진 저장 공간이 가득 찼어요. 오래된 사진을 지워 주세요.'); return false; }
  }
  function shrinkImage(file, maxSide, q, cb) {
    var fr = new FileReader();
    fr.onload = function () {
      var im = new Image();
      im.onload = function () {
        var w = im.width, h = im.height, s = Math.min(1, maxSide / Math.max(w, h));
        var c = document.createElement('canvas');
        c.width = Math.round(w * s); c.height = Math.round(h * s);
        var g = c.getContext('2d');
        g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
        g.drawImage(im, 0, 0, c.width, c.height);
        cb(c.toDataURL('image/jpeg', q));
      };
      im.onerror = function () { toast('사진을 읽지 못했어요'); };
      im.src = fr.result;
    };
    fr.onerror = function () { toast('사진을 읽지 못했어요'); };
    fr.readAsDataURL(file);
  }

  /* ── 채널 도우미 ─────────────────────────────────────────── */
  var CHMAP = {};
  CH.forEach(function (c) { CHMAP[c.id] = c; });
  function chOf(id) { return CHMAP[id] || null; }
  function chCount(c) {
    if (c._n != null) return c._n;
    c._n = (c.ids || []).length;
    return c._n;
  }
  function chRecipes(c) {
    var out = [];
    (c.ids || []).forEach(function (id) {
      var r = S.byId ? S.byId(id) : null;
      if (r) out.push(r);
    });
    return out;
  }
  function chInitial(c) { return (c.name || '?').replace(/^\[|\]$/g, '').charAt(0); }
  function chAva(c, size) {
    var st = 'style="--c:' + (c.color || '#F1592A') + '"';
    var cls = 'x-ava' + (size ? ' x-ava--' + size : '');
    if (c.img) return '<span class="' + cls + ' x-ava--img" ' + st + '><img src="' + esc(c.img) + '" alt="" loading="lazy" /></span>';
    return '<span class="' + cls + '" ' + st + '><b>' + esc(chInitial(c)) + '</b></span>';
  }
  function pinned() {
    data();
    if (!store.pins.length) store.pins = ['pyeon', 'chuchu', 'ttakdaki'];
    return store.pins.filter(function (id) { return !!chOf(id); });
  }
  function isPinned(id) { return pinned().indexOf(id) > -1; }
  function togglePin(id) {
    data();
    var p = pinned().slice();
    var i = p.indexOf(id);
    if (i > -1) p.splice(i, 1);
    else {
      if (p.length >= 8) { toast('홈에 고정은 8곳까지예요. 하나를 빼고 담아 주세요.'); return; }
      p.push(id);
    }
    store.pins = p;
    save();
    toast(i > -1 ? '홈 고정을 해제했어요' : '홈에 고정했어요');
    if (S.route) S.route(true);
  }

  /* ═════════════════════════════════════════════════════════
     ① 홈 — 버튼 한 줄 · 채널 칩 · 채널별 가로 카드
     ═════════════════════════════════════════════════════════ */
  var IC = {
    share: '<svg viewBox="0 0 24 24"><path d="M12 15.5V4.5"/><path d="M8.2 8.3 12 4.5l3.8 3.8"/><path d="M5.5 13.5v4.6a1.4 1.4 0 0 0 1.4 1.4h10.2a1.4 1.4 0 0 0 1.4-1.4v-4.6"/></svg>',
    tv: '<svg viewBox="0 0 24 24"><rect x="3.2" y="5" width="17.6" height="12.4" rx="2.4"/><path d="m9.6 9.2 5 2.6-5 2.6z"/><path d="M8.5 20.4h7"/></svg>',
    talk: '<svg viewBox="0 0 24 24"><path d="M4.2 6.6A2.4 2.4 0 0 1 6.6 4.2h10.8a2.4 2.4 0 0 1 2.4 2.4v6.6a2.4 2.4 0 0 1-2.4 2.4H10l-4.2 3.2v-3.2H6.6a2.4 2.4 0 0 1-2.4-2.4z"/><path d="M8.4 9h7.2M8.4 12h4.4"/></svg>',
    ai: '<svg viewBox="0 0 24 24"><path d="M12 3.2l1.7 4.6 4.6 1.7-4.6 1.7L12 15.8l-1.7-4.6L5.7 9.5l4.6-1.7z"/><path d="M17.6 15.2l.8 2.1 2.1.8-2.1.8-.8 2.1-.8-2.1-2.1-.8 2.1-.8z"/></svg>',
    send: '<svg viewBox="0 0 24 24"><path d="M4.5 12 20 5l-6.5 15-2.3-6.2z"/><path d="M11.2 13.8 20 5"/></svg>',
    pin: '<svg viewBox="0 0 24 24"><path d="M9 4.5h6l-.6 4.2 3 3.3H6.6l3-3.3z"/><path d="M12 12v7.5"/></svg>',
    down: '<svg viewBox="0 0 24 24"><path d="M12 4.5v11"/><path d="m7.5 11 4.5 4.5L16.5 11"/><path d="M5 19.5h14"/></svg>',
    camera: '<svg viewBox="0 0 24 24"><path d="M4.2 8.6h3l1.4-2h6.8l1.4 2h3v9.2a1.4 1.4 0 0 1-1.4 1.4H5.6a1.4 1.4 0 0 1-1.4-1.4z"/><circle cx="12" cy="13.2" r="3.1"/></svg>',
    copy: '<svg viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M15 6.5V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h1.5"/></svg>',
    code: '<svg viewBox="0 0 24 24"><path d="m8.5 8-4 4 4 4"/><path d="m15.5 8 4 4-4 4"/></svg>',
    home: '<svg viewBox="0 0 24 24"><path d="M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/></svg>',
    grid: '<svg viewBox="0 0 24 24"><rect x="3.6" y="3.6" width="7" height="7" rx="2"/><rect x="13.4" y="3.6" width="7" height="7" rx="2"/><rect x="3.6" y="13.4" width="7" height="7" rx="2"/><rect x="13.4" y="13.4" width="7" height="7" rx="2"/></svg>',
    heart: '<svg viewBox="0 0 24 24"><path d="M12 20.2S4.4 15.6 4.4 10.6A4.4 4.4 0 0 1 12 7.8a4.4 4.4 0 0 1 7.6 2.8c0 5-7.6 9.6-7.6 9.6Z"/></svg>',
    plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg>',
    back: '<svg viewBox="0 0 24 24"><path d="M15 5.5 8.5 12 15 18.5"/></svg>',
    trash: '<svg viewBox="0 0 24 24"><path d="M5.5 7h13M9.5 7V5.5h5V7M7 7l.8 12h8.4L17 7"/></svg>',
    spark: '<svg viewBox="0 0 24 24"><path d="M12 3.5 13.9 9l5.6 1.9-5.6 1.9L12 18.5l-1.9-5.7L4.5 10.9 10.1 9 12 3.5Z"/></svg>',
    clock: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v4.2l2.6 1.6"/></svg>',
    play: '<svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg>',
    search: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.4"/><path d="m16 16 4 4"/></svg>',
    arrow: '<svg viewBox="0 0 24 24"><path d="M9 5.5 15.5 12 9 18.5"/></svg>'
  };

  function actionRow() {
    var acts = [
      { h: '#share', c: 'share', n: '공유하기', s: '친구·가족', ico: IC.share },
      { h: '#channels', c: 'ch', n: '방송채널', s: (CH.length || 22) + '곳', ico: IC.tv },
      { h: '#talk', c: 'talk', n: '소통하기', s: '수다방', ico: IC.talk },
      { h: '#ai', c: 'ai', n: 'AI 척척요리사', s: '코스 추천', ico: IC.ai }
    ];
    return '<nav class="x-acts" aria-label="오늘의 바로가기">' + acts.map(function (a) {
      return '<a class="x-act x-act--' + a.c + '" href="' + a.h + '">' +
        '<span class="x-act__i">' + a.ico + '</span>' +
        '<b>' + a.n + '</b><i>' + a.s + '</i></a>';
    }).join('') + '</nav>';
  }

  function chipAvatar(c) {
    if (c.img) return '<span class="x-chip__ava x-chip__ava--img"><img src="' + esc(c.img) + '" alt="" loading="lazy" /></span>';
    return '<span class="x-chip__ava" style="background:' + (c.color || '#F1592A') + '"><b>' + esc(chInitial(c)) + '</b></span>';
  }

  function channelChips() {
    var pins = pinned();
    var chips = '<a class="x-chip is-on" href="#home"><span class="x-chip__ava x-chip__ava--all">' + IC.grid + '</span><em>전체</em></a>';
    chips += pins.map(function (id) {
      var c = chOf(id);
      return '<a class="x-chip" href="#ch/' + c.id + '">' + chipAvatar(c) + '<em>' + esc(shortName(c.name)) + '</em></a>';
    }).join('');
    chips += '<a class="x-chip x-chip--more" href="#channels"><span class="x-chip__ava x-chip__ava--more">' + IC.plus + '</span><em>채널 관리</em></a>';
    return '<div class="x-chips" aria-label="방송·채널 바로가기">' + chips + '</div>';
  }
  function shortName(n) {
    return String(n).replace(/\s*(Cook & Eat|simple cooking|Choi JuBu|one meal a day|table diary|10K Recipe|C\.E\.P\.P|Gom's Easy Baking|SpoonB|W TABLE|delicious day|Juns Bistro|Recipes for daughters).*$/, '').trim();
  }

  function ccard(r) {
    var d = S.popTitle ? S.popTitle(r) : { hook: r.name, dish: '' };
    return '<a class="x-ccard" href="#r/' + r.id + '">' +
      '<span class="x-ccard__img"><img src="' + esc(r.image) + '" alt="' + esc(r.name) + '" loading="lazy" decoding="async" /></span>' +
      '<span class="x-ccard__n">' + esc(d.dish || r.name) + '</span>' +
      '<span class="x-ccard__m">' + r.time + '분 · ' + esc(r.difficulty) + '</span></a>';
  }

  function channelRow(c, max, listIn) {
    var list = listIn || chRecipes(c);
    if (!list.length) return '';
    var n = max || 10;
    return '<section class="x-chrow">' +
      '<div class="x-chrow__h"><a class="x-chrow__who" href="#ch/' + c.id + '">' + chAva(c, 'xs') +
        '<b>' + esc(c.name) + '</b><i>레시피 ' + list.length + '개</i></a>' +
        '<a class="x-chrow__all" href="#ch/' + c.id + '">전체 ' + IC.back + '</a></div>' +
      '<div class="x-chrow__rail">' + list.slice(0, n).map(ccard).join('') + '</div>' +
      '</section>';
  }

  function homeBlocks(forHome) {
    /* 버튼 한 줄은 actionRow() 가 따로 그린다. 여기서는 채널 칩 + 채널별 가로 카드만. */
    if (!forHome) return '';
    var pins = pinned();
    var seen = {};
    var rows = pins.map(function (id) {
      var c = chOf(id);
      if (!c) return '';
      /* 두 줄에 같은 요리가 겹쳐 보이지 않게, 앞 줄에 나온 요리는 다음 줄에서 건너뛴다 */
      var all = chRecipes(c);
      var fresh = all.filter(function (r) { return !seen[r.id]; });
      fresh.forEach(function (r) { seen[r.id] = 1; });
      /* 새 요리를 앞에, 모자라면 같은 채널의 다른 요리로 채운다 */
      var rest = all.filter(function (r) { return fresh.indexOf(r) === -1; });
      return channelRow(c, 10, fresh.concat(rest).slice(0, 10)) || '';
    }).join('');
    return channelChips() + rows;
  }

  /* ═════════════════════════════════════════════════════════
     ② 방송·채널 (목록 · 홈 고정 · 채널별 레시피)
     ═════════════════════════════════════════════════════════ */
  function chAvaRow(c, right) {
    return '<li class="x-chitem">' +
      '<a class="x-chitem__l" href="' + (chCount(c) ? '#ch/' + c.id : esc(c.url || '#')) + '"' + (chCount(c) ? '' : ' target="_blank" rel="noopener noreferrer"') + '>' +
        chAva(c) +
        '<span class="x-chitem__t"><b>' + esc(c.name) + '</b>' +
        '<i>' + (chCount(c) ? '레시피 ' + chCount(c) + '개' : '유튜브에서 보기') + (c.sub ? ' · ' + esc(c.sub) : '') + '</i></span>' +
      '</a>' + right + '</li>';
  }

  /* ═════════════════════════════════════════════════════════
     ② 방송채널 — 유튜브·틱톡처럼 보는 영상 화면 (v2.7.1)
        · v2.7.0에서 홈에 있던 채널 칩·채널별 영상 줄을 이 화면으로 옮겼다
        · 카드 = 16:9 영상 썸네일 + 재생 버튼 + 요리명 + 채널·난이도
        · 카드를 누르면 앱 안 레시피(원본영상·조리법)로 바로 들어간다
     ═════════════════════════════════════════════════════════ */
  function vcard(r, chName) {
    return '<a class="x-vcard" href="#r/' + r.id + '" aria-label="' + esc(r.name) + ' 레시피와 원본영상 열기">' +
      '<span class="x-vcard__th">' +
        '<img src="' + esc(r.image) + '" alt="" loading="lazy" decoding="async" />' +
        '<span class="x-vcard__play" aria-hidden="true">' + IC.play + '</span>' +
        '<span class="x-vcard__len">' + (r.time || '') + '분</span>' +
      '</span>' +
      '<b class="x-vcard__t">' + esc(r.name) + '</b>' +
      '<span class="x-vcard__m">' + esc(chName) + (r.difficulty ? ' · ' + esc(r.difficulty) : '') + '</span>' +
    '</a>';
  }

  /* 채널 화면에서는 그 채널의 진짜 유튜브 영상이 있는 요리를 먼저 보여 준다 */
  function chVideoFirst(c, list) {
    var key = ({ chuchu: 'chuchu', eonam: 'eonam', ttakdaki: 'ttakdaki', okjubu: 'okjubu', pyeon: 'eonam' })[c.id];
    if (!key) return list;
    var a = [], b = [];
    list.forEach(function (r) {
      var v = (r.videos || {})[key];
      (v && v.type === 'video' ? a : b).push(r);
    });
    return a.concat(b);
  }

  function vrail(c, max) {
    var list = chVideoFirst(c, chRecipes(c));
    if (!list.length) return '';
    var n = max || 12;
    return '<section class="x-vsec">' +
      '<a class="x-vhead" href="#ch/' + c.id + '">' + chAva(c, 'xs') +
        '<span class="x-vhead__t"><b>' + esc(shortName(c.name)) + '</b><i>영상 ' + list.length + '개</i></span>' +
        '<span class="x-vhead__all">전체' + IC.back + '</span></a>' +
      '<div class="x-vrail">' + list.slice(0, n).map(function (r) { return vcard(r, shortName(c.name)); }).join('') +
        (list.length > n ? '<a class="x-vcard x-vcard--more" href="#ch/' + c.id + '"><span class="x-vcard__more">' + IC.play + '<b>' + list.length + '개</b><i>모두 보기</i></span></a>' : '') +
      '</div>' +
    '</section>';
  }

  function chTopBar(title, count) {
    return '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button>' +
      '<h1>' + title + '</h1>' + (count ? '<span class="x-top__n">' + count + '</span>' : '') + '</div>';
  }

  function viewChannels() {
    data();
    var q = X.chQ.trim().toLowerCase();
    var list = CH.filter(function (c) { return !q || c.name.toLowerCase().indexOf(q) > -1 || (c.sub || '').toLowerCase().indexOf(q) > -1; });
    var pins = pinned().map(chOf).filter(Boolean);
    var rest = list.filter(function (c) { return !isPinned(c.id) && chCount(c); });
    var chips = '<a class="x-chip is-on" href="#channels"><span class="x-chip__ava x-chip__ava--all">' + IC.grid + '</span><em>전체</em></a>' +
      pins.map(function (c) { return '<a class="x-chip" href="#ch/' + c.id + '">' + chipAvatar(c) + '<em>' + esc(shortName(c.name)) + '</em></a>'; }).join('') +
      '<a class="x-chip x-chip--more" href="#chlist"><span class="x-chip__ava x-chip__ava--more">' + IC.plus + '</span><em>채널 관리</em></a>';

    return '<div class="page x-page">' +
      chTopBar('방송채널', CH.length + '곳') +
      '<div class="search x-search" id="xChSearch">' + IC.search +
        '<input id="xChQ" type="search" inputmode="search" autocomplete="off" placeholder="채널 ' + CH.length + '곳 이름으로 찾기" value="' + esc(X.chQ) + '" aria-label="채널 이름 검색" />' +
        '<button class="search__clear" type="button" data-act="x-ch-clear" aria-label="검색어 지우기">' + IC.close + '</button></div>' +
      '<div class="x-chips">' + chips + '</div>' +

      (q
        ? '<section class="x-vsec"><div class="x-vhead x-vhead--plain"><span class="x-vhead__t"><b>‘' + esc(X.chQ) + '’ 검색 결과 ' + list.length + '곳</b></span></div>' +
          '<ul class="x-chlist">' + (list.length ? list.map(function (c) {
            return chAvaRow(c, chCount(c)
              ? '<a class="x-pin x-pin--go" href="#ch/' + c.id + '">영상 보기' + IC.play + '</a>'
              : '<a class="x-pin x-pin--go" href="' + esc(c.url || '#') + '" target="_blank" rel="noopener noreferrer">유튜브' + IC.play + '</a>');
          }).join('') : '<li class="x-note">해당하는 채널이 없어요.</li>') + '</ul></section>'
        : (pins.map(function (c) { return vrail(c, 12); }).join('') +
          (rest.length ? '<div class="x-vsub">다른 채널 영상 <i>' + rest.length + '곳</i></div>' + rest.map(function (c) { return vrail(c, 8); }).join('') : ''))) +

      '<a class="x-vmore" href="#chlist"><span class="x-vmore__i">' + IC.grid + '</span>' +
        '<span class="x-vmore__t"><b>채널 관리</b><i>홈에 세울 채널 고르기 · 지금 ' + pins.length + '곳 / 8곳</i></span>' + IC.arrow + '</a>' +
      '<p class="x-note x-note--foot">채널 이름·로고·영상은 각 채널과 제작자의 것입니다. 삼둥3합은 어느 채널과도 제휴 관계가 없는 비공식 앱이며, 영상은 복제·재업로드하지 않고 카드를 누르면 앱 안 조리법과 원본영상으로 이어집니다.</p>' +
      '</div>';
  }

  /* 채널 관리 — 홈에 고정할 채널 고르기 (v2.7.0의 방송·채널 목록 그대로) */
  function viewChannelList() {
    data();
    var q = X.chQ.trim().toLowerCase();
    var list = CH.filter(function (c) { return !q || c.name.toLowerCase().indexOf(q) > -1 || (c.sub || '').toLowerCase().indexOf(q) > -1; });
    var pins = pinned().map(chOf).filter(Boolean);
    var rest = list.filter(function (c) { return !isPinned(c.id) && chCount(c); });
    var linkOnly = list.filter(function (c) { return !chCount(c); });

    var pinChips = '<a class="x-chip" href="#channels"><span class="x-chip__ava x-chip__ava--all">' + IC.grid + '</span><em>영상 보기</em></a>' +
      pins.map(function (c) { return '<a class="x-chip" href="#ch/' + c.id + '">' + chipAvatar(c) + '<em>' + esc(shortName(c.name)) + '</em></a>'; }).join('');

    return '<div class="page x-page">' +
      chTopBar('채널 관리', CH.length + '곳') +
      '<div class="search x-search" id="xChSearch">' + IC.search +
        '<input id="xChQ" type="search" inputmode="search" autocomplete="off" placeholder="채널 ' + CH.length + '곳 이름으로 찾기" value="' + esc(X.chQ) + '" aria-label="채널 이름 검색" />' +
        '<button class="search__clear" type="button" data-act="x-ch-clear" aria-label="검색어 지우기">' + IC.close + '</button></div>' +

      (q ? '' :
      '<section class="x-sec x-sec--home">' +
        '<div class="x-sec__h"><span class="x-sec__ico">' + IC.home + '</span><b>홈 화면</b><i>방송채널을 홈에 세워 두면 한 번에 들어가요</i></div>' +
        '<div class="x-chips x-chips--flat">' + pinChips + '</div>' +
      '</section>') +

      (q ? '<section class="x-sec"><div class="x-sec__h"><b>‘' + esc(X.chQ) + '’ 검색 결과 ' + list.length + '곳</b></div>' +
        '<ul class="x-chlist">' + (list.length ? list.map(function (c) {
          return chAvaRow(c, chCount(c)
            ? '<button class="x-pin' + (isPinned(c.id) ? ' is-on' : '') + '" type="button" data-act="x-pin" data-id="' + c.id + '">' + IC.pin + (isPinned(c.id) ? '고정 해제' : '홈에 고정') + '</button>'
            : '<a class="x-pin x-pin--go" href="' + esc(c.url) + '" target="_blank" rel="noopener noreferrer">유튜브' + IC.play + '</a>');
        }).join('') : '<li class="x-note">해당하는 채널이 없어요.</li>') + '</ul></section>' : '') +

      (q ? '' :
      '<section class="x-sec">' +
        '<div class="x-sec__h"><b>홈에 고정한 곳 ' + pins.length + ' / 8</b>' +
          (pins.length >= 8 ? '<i>가득 찼어요. 하나를 빼면 다른 채널을 담을 수 있어요.</i>' : '<i>최대 8곳</i>') + '</div>' +
        (pins.length ? '<ul class="x-chlist">' + pins.map(function (c) {
          return chAvaRow(c, '<button class="x-pin is-on" type="button" data-act="x-pin" data-id="' + c.id + '">' + IC.pin + '고정 해제</button>');
        }).join('') + '</ul>' : '<p class="x-note">아직 고정한 채널이 없어요. 아래에서 담아 보세요.</p>') +
      '</section>') +

      (q ? '' :
      '<section class="x-sec">' +
        '<div class="x-sec__h"><b>나머지 ' + rest.length + '곳</b><i>레시피가 있는 방송·채널</i></div>' +
        '<ul class="x-chlist">' + (rest.length ? rest.map(function (c) {
          return chAvaRow(c, '<button class="x-pin" type="button" data-act="x-pin" data-id="' + c.id + '">' + IC.pin + '홈에 고정</button>');
        }).join('') : '<li class="x-note">해당하는 채널이 없어요.</li>') + '</ul>' +
      '</section>') +

      (linkOnly.length && !q ? '<section class="x-sec">' +
        '<div class="x-sec__h"><b>유튜브에서 더 보기</b><i>앱에 정리한 영상은 아직 없고, 채널로 바로 갑니다</i></div>' +
        '<ul class="x-chlist">' + linkOnly.map(function (c) {
          return chAvaRow(c, '<a class="x-pin x-pin--go" href="' + esc(c.url) + '" target="_blank" rel="noopener noreferrer">유튜브' + IC.play + '</a>');
        }).join('') + '</ul></section>' : '') +

      '<p class="x-note x-note--foot">채널 이름·로고·영상은 각 채널과 제작자의 것입니다. 삼둥3합은 어느 채널과도 제휴 관계가 없는 비공식 앱입니다.</p>' +
      '</div>';
  }

  /* 채널 한 곳 — 유튜브 채널 화면처럼: 채널 머리 + 16:9 영상 그리드 */
  function viewChannel(id) {
    data();
    var c = chOf(id);
    if (!c) return viewChannels();
    var list = chRecipes(c);
    var on = isPinned(c.id);
    var others = CH.filter(function (x) { return x.id !== c.id && chCount(x); }).slice(0, 6);
    return '<div class="page x-page">' +
      chTopBar(esc(shortName(c.name))) +
      '<section class="x-chbanner" style="--c:' + (c.color || '#F1592A') + '">' +
        chAva(c, 'lg') +
        '<div class="x-chbanner__t"><b>' + esc(c.name) + '</b><i>' + esc(c.sub || '유튜브 채널') + '</i>' +
          '<span>영상 <b>' + list.length + '</b>개</span></div>' +
        '<div class="x-chbanner__b">' +
          '<button class="x-pin' + (on ? ' is-on' : '') + '" type="button" data-act="x-pin" data-id="' + c.id + '">' + IC.pin + (on ? '고정 해제' : '홈에 고정') + '</button>' +
          (c.url ? '<a class="x-pin x-pin--go" href="' + esc(c.url) + '" target="_blank" rel="noopener noreferrer">유튜브 채널' + IC.play + '</a>' : '') +
        '</div>' +
      '</section>' +
      (list.length
        ? '<div class="x-vgrid">' + list.map(function (r) { return vcard(r, shortName(c.name)); }).join('') + '</div>' +
          '<p class="x-note">카드를 누르면 앱 안 조리법과 그 채널의 원본영상으로 이어집니다. 영상은 각 제작자의 것이고 앱은 복제·재업로드하지 않습니다.</p>'
        : '<div class="x-empty"><img src="' + TRIO + '" alt="" /><p>앱에 정리한 이 채널 영상은 아직 없어요.</p>' +
          (c.url ? '<a class="x-btn" href="' + esc(c.url) + '" target="_blank" rel="noopener noreferrer">유튜브에서 보기</a>' : '') + '</div>') +
      (others.length ? '<div class="x-vsub">다른 채널도 보기</div><div class="x-chips x-chips--flat">' +
        others.map(function (x) { return '<a class="x-chip" href="#ch/' + x.id + '">' + chipAvatar(x) + '<em>' + esc(shortName(x.name)) + '</em></a>'; }).join('') + '</div>' : '') +
      '</div>';
  }

  /* ═════════════════════════════════════════════════════════
     ③ 공유하기 — 우리 집 · 사진 · 식단 · 가족·친구 톡
     ═════════════════════════════════════════════════════════ */
  function houseCode() {
    data();
    if (!store.house) {
      var code = '';
      var abc = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
      for (var i = 0; i < 6; i++) code += abc.charAt(Math.floor(Math.random() * abc.length));
      store.house = { name: '우리 집', me: '나', code: code, members: [] };
      save();
    }
    return store.house;
  }
  function baseUrl() { return location.origin + location.pathname; }
  /* Share recipients must never receive a Capacitor localhost URL. */
  var RECIPE_SHARE_ROOT = 'https://g898598-cyber.github.io/samdung-3hap/';
  function recipeShareLinks(r, servings, kind) {
    var u = new URL('recipe-share.html', RECIPE_SHARE_ROOT);
    u.searchParams.set('id', r.id);
    u.searchParams.set('servings', String(servings || r.baseServings || 2));
    if (kind === 'photo') u.searchParams.set('kind', 'photo');
    var isPub = !!(S.byId && !S.byId(r.id) && S.pubById && S.pubById(r.id));
    if (isPub) u.searchParams.set('source', 'public');
    var viewer = u.href;
    u.searchParams.set('open', '1');
    /* 2026-12-27 · 누르면 바로 앱의 그 레시피로 들어가는 주소 (#r/<id>, 공개 레시피는 #p/<id>) */
    var direct = RECIPE_SHARE_ROOT + (isPub ? '#p/' : '#r/') + encodeURIComponent(r.id);
    return { viewer: viewer, app: u.href, direct: direct };
  }
  function ogUrl() { return location.origin + location.pathname.replace(/[^/]*$/, '') + 'assets/images/og-share.png?v=2911'; }

  function menuPayload() {
    var h = houseCode();
    var sel = X.menuSel || store.menuSel || [];
    var ids = sel.length ? sel : (store.fav || []).slice(0, 8);
    return { n: h.me || '나', h: h.name, ids: ids, t: Date.now() };
  }
  function menuLink() {
    var p = menuPayload();
    return baseUrl() + '#menu/' + encodeURIComponent(btoa(unescape(encodeURIComponent(JSON.stringify(p)))));
  }

  /* 2026-12-24 · 공유하기 통일 — 3대 앱 공용 공유 시트(assets/js/share.js · BDShare)
     카톡 피드 카드(이미지 + 문구 + [버튼])로 보내고, 버튼을 누르면 앱의 해당 화면이 열린다.
     opts: { link, buttonTitle, cardTitle, desc, sheetTitle, sub } */
  function shareText(text, title, opts) {
    opts = opts || {};
    var link = opts.link || baseUrl();
    if (!window.BDShare) {
      if (navigator.share) {
        navigator.share({ title: title || '삼둥3합', text: text }).catch(function () { });
        return true;
      }
      copyText(text, '카톡에 붙여넣을 수 있게 복사했어요');
      return false;
    }
    window.BDShare.open({
      title: opts.sheetTitle || '공유하기',
      sub: opts.sub || (title || '삼둥3합'),
      accent: '#F1592A',
      link: link,
      card: {
        title: opts.cardTitle || title || '삼둥3합',
        description: opts.desc || text,
        link: link,
        buttonTitle: opts.buttonTitle || '삼둥3합 열기',
        imageUrl: ogUrl()
      },
      photoLabel: '문구·링크 보내기',
      photoSub: '휴대폰 공유창(카톡·문자·SNS)으로 보내요',
      photoTitle: title || '삼둥3합',
      /* 2026-12-27 · 사진·문구를 보낼 때도 앱 주소가 빠지지 않게(문구에 이미 있으면 그대로) */
      photoText: text + (text.indexOf(link) >= 0 ? '' : '\n' + link),
      toast: toast
    });
    return true;
  }
  function copyText(t, okMsg) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(t).then(function () { toast(okMsg || '복사했어요'); })
        .catch(function () { fallbackCopy(t, okMsg); });
    } else fallbackCopy(t, okMsg);
  }
  function fallbackCopy(t, okMsg) {
    try {
      var ta = document.createElement('textarea');
      ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select(); document.execCommand('copy');
      document.body.removeChild(ta); toast(okMsg || '복사했어요');
    } catch (e) { toast('복사할 수 없는 환경이에요'); }
  }

  function viewShare() {
    var h = houseCode();
    var sel = (X.menuSel || store.menuSel || []);
    var fav = (store.fav || []).map(function (id) { return S.byId(id); }).filter(Boolean);
    var pool = fav.length ? fav : RECIPES.slice(0, 12);
    var ph = photos();

    var members = '<li class="x-member"><span class="x-member__a x-member__a--me">' + esc((h.me || '나').charAt(0)) + '</span>' +
      '<span class="x-member__t"><b>' + esc(h.me || '나') + '</b><i>나 · 이 기기</i></span></li>' +
      (h.members || []).map(function (m) {
        return '<li class="x-member"><span class="x-member__a">' + esc(String(m.name || '?').charAt(0)) + '</span>' +
          '<span class="x-member__t"><b>' + esc(m.name) + '</b><i>초대 코드로 들어옴</i></span></li>';
      }).join('');

    return '<div class="page x-page">' +
      '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button>' +
        '<h1>공유하기</h1><span class="x-top__n">친구 · 가족</span></div>' +

      '<section class="x-house">' +
        '<div class="x-house__top"><img src="' + TRIO + '" alt="" class="x-house__trio" />' +
          '<div class="x-house__t"><b>' + esc(h.name) + '</b><i>식단·장보기·음식 사진을 같이 봐요</i></div>' +
          '<button class="x-house__edit" type="button" data-act="x-house-edit">이름 바꾸기</button></div>' +
        '<div class="x-house__code"><span>초대 코드</span><b>' + esc(h.code) + '</b>' +
          '<button type="button" data-act="x-copy" data-what="code">' + IC.copy + '복사</button></div>' +
        '<div class="x-house__acts">' +
          '<button class="x-btn x-btn--main" type="button" data-act="x-invite">' + IC.share + '공유하기</button>' +
          '<button class="x-btn" type="button" data-act="x-copy" data-what="link">' + IC.code + '초대 링크</button>' +
        '</div>' +
        '<ul class="x-members">' + members + '</ul>' +
        '<p class="x-hint">초대 링크를 받은 사람이 링크를 열면 이 집의 식단이 보여요. 코드를 넣고 들어와도 같은 화면이 열립니다.</p>' +
      '</section>' +

      '<section class="x-sec">' +
        '<div class="x-sec__h"><b>내 음식 사진</b><i>' + ph.length + ' / 12장 · 이 기기에 저장</i></div>' +
        '<div class="x-photoacts"><button class="x-btn x-btn--main" type="button" data-act="x-photo-add">' + IC.camera + '사진 올리기</button>' +
          '<span class="x-hint">요리한 사진을 올려 두고 카톡으로 자랑해 보세요.</span></div>' +
        (ph.length ? '<div class="x-photos">' + ph.map(function (p, i) {
          return '<figure class="x-photo"><img src="' + p.src + '" alt="' + esc(p.note || '내 음식 사진') + '" />' +
            '<figcaption>' + esc(p.note || '') + '</figcaption>' +
            '<div class="x-photo__b"><button type="button" data-act="x-photo-share" data-i="' + i + '">' + IC.share + '공유하기</button>' +
            '<button type="button" data-act="x-photo-del" data-i="' + i + '" aria-label="사진 지우기">' + IC.trash + '</button></div></figure>';
        }).join('') + '</div>' : '<p class="x-note">아직 올린 사진이 없어요. 첫 사진을 올려 보세요.</p>') +
      '</section>' +

      '<section class="x-sec">' +
        '<div class="x-sec__h"><b>이번 주 식단 공유</b><i>' + (fav.length ? '찜한 요리 ' + fav.length + '개' : '추천 요리 12개') + '</i></div>' +
        '<ul class="x-menulist">' + pool.map(function (r) {
          var on = sel.indexOf(r.id) > -1;
          return '<li class="x-meni"><button type="button" data-act="x-menu-pick" data-id="' + r.id + '" class="x-meni__b' + (on ? ' is-on' : '') + '">' +
            '<img src="' + esc(r.image) + '" alt="" loading="lazy" />' +
            '<span><b>' + esc(r.name) + '</b><i>' + r.time + '분 · ' + esc(r.category) + '</i></span>' +
            '<em>' + (on ? '담김' : '담기') + '</em></button></li>';
        }).join('') + '</ul>' +
        '<div class="x-house__acts">' +
          '<button class="x-btn x-btn--main" type="button" data-act="x-menu-share">' + IC.share + '공유하기</button>' +
          '<button class="x-btn" type="button" data-act="x-menu-link">' + IC.copy + '식단 링크 복사</button>' +
        '</div>' +
        '<p class="x-hint">고른 요리 ' + (sel.length || Math.min(8, (store.fav || []).length || 8)) + '개가 링크에 담겨요. 받은 사람은 링크만 열면 같은 식단을 보고 장보기 목록에 담을 수 있어요.</p>' +
      '</section>' +

      '<section class="x-sec">' +
        '<div class="x-sec__h"><b>가족·친구 톡</b><i>' + (store.chat || []).length + '개 메시지</i></div>' +
        '<div class="x-chatlog" id="xChatLog">' + ((store.chat || []).length ? (store.chat || []).map(function (m) {
          return '<div class="x-msg' + (m.me ? ' is-me' : '') + '"><span class="x-msg__a">' +
            (m.emo ? '<img src="' + EMO_URL + m.emo + '.webp" alt="" />' : esc(String(m.who || '가족').charAt(0))) + '</span>' +
            '<div class="x-msg__b"><b>' + esc(m.who || '나') + '</b><p>' + esc(m.text) + '</p>' +
            '<span class="x-msg__t">' + ago(m.t) + '<button type="button" class="x-msg__share" data-act="x-chat-share" data-i="' + (store.chat || []).indexOf(m) + '">공유하기</button></span></div></div>';
        }).join('') : '<p class="x-note">첫 인사를 남겨 보세요. 가족·친구에게 카톡으로 보낼 수도 있어요.</p>') + '</div>' +
        '<div class="x-sendbar"><input id="xChatIn" type="text" placeholder="가족·친구에게 한마디" aria-label="메시지" maxlength="200" />' +
          '<button type="button" data-act="x-chat-send" aria-label="보내기">' + IC.send + '</button></div>' +
        '<p class="x-hint">이 대화는 이 기기에 저장돼요. 보낸 메시지의 <b>카톡</b>을 누르면 가족·친구와 실제로 나눌 수 있어요.</p>' +
      '</section>' +
      '<div class="x-foot"><a href="#home">홈으로</a></div>' +
      '</div>';
  }

  function ago(t) {
    var d = Math.max(0, Date.now() - (t || 0));
    if (d < 60000) return '방금';
    if (d < 3600000) return Math.floor(d / 60000) + '분 전';
    if (d < 86400000) return Math.floor(d / 3600000) + '시간 전';
    return Math.floor(d / 86400000) + '일 전';
  }

  function viewMenu(enc) {
    var p = null;
    try { p = JSON.parse(decodeURIComponent(escape(atob(decodeURIComponent(enc))))); } catch (e) { p = null; }
    if (!p) return '<div class="page"><p class="x-note">식단 링크를 읽지 못했어요. 다시 받아 주세요.</p></div>';
    var list = (p.ids || []).map(function (id) { return S.byId(id); }).filter(Boolean);
    return '<div class="page x-page">' +
      '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button><h1>받은 식단</h1></div>' +
      '<section class="x-house x-house--recv">' +
        '<img src="' + TRIO + '" alt="" class="x-house__trio" />' +
        '<b class="x-recvt">' + esc(p.n || '친구') + ' 님이 보낸 ' + esc(p.h || '우리 집') + ' 식단</b>' +
        '<i class="x-recvs">요리 ' + list.length + '가지 · ' + new Date(p.t || Date.now()).toLocaleDateString('ko-KR') + '</i>' +
        '<div class="x-house__acts">' +
          '<button class="x-btn x-btn--main" type="button" data-act="x-menu-shop">장보기 목록에 담기</button>' +
          '<button class="x-btn" type="button" data-act="x-menu-again">내 식단으로 저장</button>' +
        '</div>' +
      '</section>' +
      '<div class="grid x-grid" id="xMenuGrid">' + list.map(function (r) { return S.cardHTML(r); }).join('') + '</div>' +
      '</div>';
  }

  /* 식단 링크를 받은 사람이 장보기 목록에 담는다 */
  function menuShopAll() {
    var ids = ((X.menuView && X.menuView.ids) || []);
    var n = 0;
    ids.forEach(function (id) {
      var r = S.byId(id);
      if (r && S.addToShop) { S.addToShop(r); n++; }
    });
    toast(n + '개 요리 재료를 장보기 목록에 담았어요');
  }

  /* ═════════════════════════════════════════════════════════
     ④ 소통하기 — 글·사진·댓글·공감·이모티콘
     ═════════════════════════════════════════════════════════ */
  var TALK_CATS = ['자랑', '고민', '질문', '수다'];
  function seedTalk() {
    var t = Date.now();
    return [
      { id: 'seed1', cat: '수다', who: '삼둥3합', emo: 'e01', text: '여기는 삼둥이네 수다방이에요. 오늘 만든 요리 자랑, 요리 고민, 장보기 질문 무엇이든 좋아요. 사진도 올려 주세요!', img: '', t: t - 3600000 * 5, like: 12, byMe: false, react: { e01: 5, e12: 2 }, comments: [{ who: '삼둥3합', text: '이모티콘도 눌러서 남길 수 있어요 :)', t: t - 3600000 * 4 }] },
      { id: 'seed2', cat: '질문', who: '삼둥3합', emo: 'e10', text: '처음 하시는 분들께 — 위쪽 검색창에 재료 이름(예: 두부)을 넣으면 그 재료로 만드는 요리가 나와요. AI 척척요리사한테 "두부로 뭐 해?" 물어봐도 됩니다.', img: '', t: t - 3600000 * 26, like: 8, byMe: false, react: { e03: 3 }, comments: [] }
    ];
  }

  function viewTalk() {
    data();
    var list = (store.talk || []).slice().sort(function (a, b) { return (b.t || 0) - (a.t || 0); });
    if (X.talkFilter !== '전체') list = list.filter(function (p) { return p.cat === X.talkFilter; });
    var chips = ['전체'].concat(TALK_CATS).map(function (c) {
      return '<button class="x-fchip' + (X.talkFilter === c ? ' is-on' : '') + '" type="button" data-act="x-talk-filter" data-cat="' + c + '">' + c + '</button>';
    }).join('');

    return '<div class="page x-page">' +
      '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button>' +
        '<h1>소통하기</h1><span class="x-top__n">수다방</span></div>' +
      '<section class="x-talkhead">' +
        '<img src="' + TRIO + '" alt="" />' +
        '<div><b>삼둥이네 부엌 수다방</b><i>사진 자랑 · 요리 고민 · 질문 · 수다</i></div>' +
        '<button class="x-btn x-btn--main x-btn--sm" type="button" data-act="x-talk-new">글쓰기</button>' +
      '</section>' +
      '<div class="x-fchips">' + chips + '</div>' +
      '<div class="x-posts">' + (list.length ? list.map(function (p, i) { return postHTML(p, i); }).join('') : '<p class="x-note">아직 글이 없어요. 첫 글을 남겨 보세요.</p>') + '</div>' +
      '<p class="x-note x-note--foot">이 수다방은 이 기기에 저장돼요. 자랑하고 싶은 글은 <b>카톡</b>으로 보내 친구와 나눌 수 있어요.</p>' +
      '</div>';
  }

  function postHTML(p) {
    var emo = p.emo || 'e01';
    var reacts = p.react || {};
    var reactBar = Object.keys(reacts).map(function (k) {
      var e = EMO.filter(function (x) { return x[0] === k; })[0] || ['e01', ''];
      return '<span class="x-re">' + '<img src="' + EMO_URL + k + '.webp" alt="' + esc(e[1]) + '" title="' + esc(e[1]) + '" />' + reacts[k] + '</span>';
    }).join('');
    return '<article class="x-post" data-id="' + esc(p.id) + '">' +
      '<header class="x-post__h"><span class="x-post__a"><img src="' + EMO_URL + emo + '.webp" alt="" /></span>' +
        '<span class="x-post__w"><b>' + esc(p.who || '나') + '</b><i>' + ago(p.t) + (p.cat ? ' · ' + esc(p.cat) : '') + '</i></span>' +
        (p.byMe ? '<button class="x-post__del" type="button" data-act="x-post-del" data-id="' + esc(p.id) + '" aria-label="글 지우기">' + IC.trash + '</button>' : '') +
      '</header>' +
      '<p class="x-post__t">' + esc(p.text).replace(/\n/g, '<br>') + '</p>' +
      (p.img ? '<figure class="x-post__img"><img src="' + p.img + '" alt="올린 음식 사진" loading="lazy" /></figure>' : '') +
      (reactBar ? '<div class="x-reacts">' + reactBar + '</div>' : '') +
      '<div class="x-post__b">' +
        '<button type="button" class="x-lk' + (p.liked ? ' is-on' : '') + '" data-act="x-like" data-id="' + esc(p.id) + '">' + IC.heart + '공감 ' + (p.like || 0) + '</button>' +
        '<button type="button" class="x-lk" data-act="x-react" data-id="' + esc(p.id) + '">' + IC.spark + '이모티콘</button>' +
        '<button type="button" class="x-lk" data-act="x-post-share" data-id="' + esc(p.id) + '">' + IC.share + '카톡</button>' +
        '<button type="button" class="x-lk" data-act="x-comment" data-id="' + esc(p.id) + '">' + IC.talk + '댓글 ' + ((p.comments || []).length) + '</button>' +
      '</div>' +
      ((p.comments || []).length ? '<ul class="x-cmts">' + p.comments.map(function (c) {
        return '<li><b>' + esc(c.who || '나') + '</b> ' + esc(c.text) + '</li>';
      }).join('') + '</ul>' : '') +
      '</article>';
  }

  function talkFind(id) {
    return (store.talk || []).filter(function (p) { return p.id === id; })[0];
  }

  /* ═════════════════════════════════════════════════════════
     ⑤ AI 척척요리사 — 상황·기분·장소·특별한 날 → 풀코스
     ═════════════════════════════════════════════════════════ */
  var SITU = [
    { k: '비', l: '비 오는 날', note: '뜨끈한 국물에 바삭한 전이 생각나는 날' },
    { k: '손님', l: '손님 초대', note: '한 상 차려도 부끄럽지 않은 메뉴' },
    { k: '생일', l: '아이 생일', note: '아이가 좋아하는 달콤한 마무리까지' },
    { k: '다이어트', l: '다이어트', note: '기름 적게, 채소 든든하게' },
    { k: '퇴근', l: '피곤한 퇴근길', note: '30분 안에 끝나는 한 그릇' },
    { k: '매운', l: '매운 게 땡겨', note: '스트레스 풀리는 얼큰한 맛' },
    { k: '야식', l: '야식', note: '늦은 밤 부담 없이' },
    { k: '도시락', l: '도시락', note: '식어도 맛있는 반찬' },
    { k: '집들이', l: '집들이', note: '여럿이 나눠 먹기 좋은 상' },
    { k: '혼밥', l: '혼밥', note: '한 그릇으로 든든하게' },
    { k: '기분', l: '기분 전환', note: '색다른 한 접시' },
    { k: '간단', l: '시간 없어', note: '20분 안에 후딱' }
  ];
  var PLACE = [
    { k: '집', l: '우리 집', note: '' },
    { k: '자취', l: '자취방', note: '' },
    { k: '캠핑', l: '캠핑·나들이', note: '' },
    { k: '직장', l: '직장·학교', note: '' }
  ];
  var DAYS = [
    { k: '', l: '보통 날' },
    { k: '생일', l: '생일' },
    { k: '기념일', l: '기념일' },
    { k: '명절', l: '명절' },
    { k: '크리스마스', l: '크리스마스' }
  ];

  function has(r, re) { return re.test(hayOf(r)); }
  function hayOf(r) {
    if (r._h) return r._h;
    var ing = [].concat((r.ingredients && r.ingredients.main) || [], (r.ingredients && r.ingredients.sauce) || []).map(function (x) { return x.n; }).join(' ');
    r._h = [r.name, r.tagline, r.intro, r.category, (r.cats || []).join(' '), (r.party || []).join(' '), ing, (r.tipPoints || []).join(' ')].join(' ').toLowerCase();
    return r._h;
  }
  var SPICY = /(매운|얼큰|청양|고춧가루|불닭|마라|짬뽕|떡볶이|닭발|제육|쭈꾸미|낙곱새)/;

  function intentScore(r, ctx) {
    var s = 0;
    var name = r.name + ' ' + (r.cats || []).join(' ') + ' ' + r.category;
    ctx.forEach(function (k) {
      if (k === '비') { if (/(국|찌개|탕|전|수제비|칼국수|우동|만둣국)/.test(name)) s += 6; }
      if (k === '손님') { if ((r.cats || []).indexOf('메인요리') > -1) s += 5; if (r.time >= 30) s += 3; if (/갈비|찜|스테이크|탕수육|전골|보쌈|수육/.test(name)) s += 4; }
      if (k === '생일') { if (/케이크|디저트|파티|생일|쿠키|푸딩/.test(name)) s += 6; }
      if (k === '다이어트') { if (/샐러드|나물|무침|구이|찜|닭가슴|두부|채소|숙회/.test(name)) s += 5; if (SPICY.test(name)) s -= 2; if (/튀김|치킨|돈가스|볶음밥/.test(name)) s -= 3; }
      if (k === '퇴근' || k === '간단') { if (r.time <= 20) s += 6; else if (r.time <= 30) s += 3; else s -= 3; }
      if (k === '매운') { if (SPICY.test(name)) s += 6; }
      if (k === '야식') { if (/(면|분식|볶음밥|치킨|떡볶이|라면|전)/.test(name)) s += 5; if (r.time <= 25) s += 2; }
      if (k === '도시락') { if ((r.cats || []).indexOf('반찬') > -1) s += 4; if (/조림|볶음|전|장아찌|멸치|어묵/.test(name)) s += 3; }
      if (k === '집들이') { if (r.time >= 30) s += 2; if (/전골|찜|탕수육|잡채|불고기|갈비/.test(name)) s += 4; }
      if (k === '혼밥') { if (/(밥|면|덮밥|김밥|죽)/.test(name)) s += 5; }
      if (k === '기분') { if (/카레|파스타|마라|새로운|이국/.test(name)) s += 3; }
      if (k === '자취') { if (r.time <= 20) s += 3; if (/라면|계란|밥|참치|스팸/.test(name)) s += 3; }
      if (k === '캠핑') { if (/구이|불판|버터|캠핑|바비큐|삼겹/.test(name)) s += 5; }
      if (k === '직장') { if (/김밥|도시락|샌드위치|주먹밥/.test(name)) s += 5; }
      if (k === '생일' || k === '기념일' || k === '크리스마스') { if (new RegExp(k).test(name)) s += 4; }
      if (k === '명절') { if (/잡채|갈비|전|나물|송편|약과|떡국/.test(name)) s += 4; }
    });
    return s + ((r.rank || 99) < 30 ? 1 : 0);
  }

  function pickFrom(pool, ctx, seed) {
    var scored = pool.map(function (r) { return { r: r, s: intentScore(r, ctx) }; })
      .sort(function (a, b) { return b.s - a.s || (a.r.rank || 99) - (b.r.rank || 99); });
    var top = scored.slice(0, Math.min(9, scored.length)).map(function (x) { return x.r; });
    if (!top.length) return null;
    return top[Math.abs(seed) % top.length];
  }

  /* 첫 분류(대표 분류)로 고른다 — 명절·파티 음식은 '디저트'가 두 번째로 붙어 있어서
     그것만 보면 장조림·미역국이 디저트로 뽑힌다. */
  function primaryIn(r, list) { return list.indexOf((r.cats || [])[0]) > -1; }
  function buildCourse(ctx) {
    var mains = RECIPES.filter(function (r) { return primaryIn(r, ['메인요리']); });
    if (!mains.length) mains = RECIPES.filter(function (r) { return (r.cats || []).indexOf('메인요리') > -1; });
    if (!mains.length) mains = RECIPES.filter(function (r) { return primaryIn(r, ['밥', '면']); });
    var sides = RECIPES.filter(function (r) { return primaryIn(r, ['국', '찌개', '반찬']); });
    var dess = RECIPES.filter(function (r) { return primaryIn(r, ['디저트', '베이커리']); });
    if (!dess.length) dess = RECIPES.filter(function (r) { return (r.cats || []).indexOf('디저트') > -1; });
    var seed = X.courseSeed;
    var main = pickFrom(mains, ctx, seed * 3 + 1);
    var side = pickFrom(sides.filter(function (r) { return !main || r.id !== main.id; }), ctx, seed * 5 + 2);
    var dess2 = pickFrom(dess.filter(function (r) { return (!main || r.id !== main.id) && (!side || r.id !== side.id); }), ctx, seed * 7 + 3);
    return { main: main, side: side, dessert: dess2 };
  }

  function courseCard(label, r, why) {
    if (!r) return '';
    return '<a class="x-course__i" href="#r/' + r.id + '">' +
      '<img src="' + esc(r.image) + '" alt="' + esc(r.name) + '" loading="lazy" />' +
      '<span class="x-course__b"><em>' + label + '</em><b>' + esc(r.name) + '</b>' +
        '<i>' + r.time + '분 · ' + esc(r.difficulty) + (why ? ' · ' + esc(why) : '') + '</i></span>' +
      '<span class="x-course__go">' + IC.back + '</span></a>';
  }

  function viewAI() {
    var c = X.course;
    var chipGroup = function (title, items, key) {
      return '<div class="x-aig"><b>' + title + '</b><div class="x-fchips">' + items.map(function (it) {
        var on = (X.uiPicked || {})[key] === it.k;
        return '<button class="x-fchip' + (on ? ' is-on' : '') + '" type="button" data-act="x-ai-pick" data-k="' + it.k + '" data-g="' + key + '">' + esc(it.l) + '</button>';
      }).join('') + '</div></div>';
    };
    return '<div class="page x-page">' +
      '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button><h1>AI 척척요리사</h1></div>' +
      '<section class="x-aihead">' +
        '<img src="' + BOY + '" alt="" />' +
        '<div><b>오늘 상황만 알려주세요</b><i>메인 요리 → 반찬·국 → 디저트까지 한 번에 골라 드려요</i></div>' +
      '</section>' +
      chipGroup('오늘 기분 · 상황', SITU, 'situ') +
      chipGroup('있는 곳', PLACE, 'place') +
      chipGroup('특별한 날', DAYS, 'day') +
      '<div class="x-aiact"><button class="x-btn x-btn--main x-btn--wide" type="button" data-act="x-ai-go">' + IC.spark + '코스 추천받기</button></div>' +
      (c ? '<section class="x-course">' +
        '<div class="x-course__h"><b>오늘의 추천 코스</b><i>' + esc(c.note || '') + '</i></div>' +
        courseCard('메인', c.main, '') + courseCard('반찬·국', c.side, '') + courseCard('디저트', c.dessert, '') +
        '<div class="x-course__b2"><button class="x-btn" type="button" data-act="x-ai-again">다른 코스 보기</button>' +
          '<button class="x-btn" type="button" data-act="x-ai-save">찜에 담기</button></div>' +
        '<p class="x-hint">레시피는 앱에 정리된 실제 레시피예요. 카드를 누르면 재료·조리 순서로 바로 갑니다.</p>' +
      '</section>' : '') +
      '<section class="x-aichat"><b>말로 물어봐도 돼요</b>' +
        '<p>“두부로 뭐 해?”, “고추장 대신 뭐 넣어?”, “10분 안에 되는 거”처럼 물어보세요. 오른쪽 아래 삼둥이 버튼을 어느 화면에서든 누를 수 있어요.</p>' +
        '<div class="x-quick">' + ['두부로 뭐 해?', '고추장 대신?', '10분 요리', '아이 반찬'].map(function (q) {
          return '<button type="button" data-act="x-ask" data-q="' + esc(q) + '">' + esc(q) + '</button>';
        }).join('') + '</div>' +
      '</section>' +
      '</div>';
  }

  /* ── 챗봇 두뇌 (규칙 기반 · 앱 데이터 매칭) ───────────────── */
  var SUBS = [
    ['고추장', '된장 2/3 + 고춧가루 1/2큰술 + 물엿 조금'],
    ['된장', '고추장 1/2 + 간장 1큰술 (된장 특유의 구수함은 줄어요)'],
    ['설탕', '올리고당·꿀·배즙 (1큰술 = 꿀 2/3큰술)'],
    ['맛술', '소주 1큰술 + 설탕 1/2작은술, 또는 청주·미림'],
    ['미림', '청주·맛술, 없으면 물 1큰술 + 설탕 조금'],
    ['참기름', '들기름·식용유 + 참깨 조금'],
    ['대파', '쪽파·양파 (향은 쪽파가 가까워요)'],
    ['양파', '대파·양배추 (단맛은 설탕 조금으로)'],
    ['다진 마늘', '마늘가루 1/2작은술 = 다진 마늘 1큰술'],
    ['진간장', '양조간장·국간장 (국간장은 짜서 양을 줄이세요)'],
    ['굴소스', '진간장 1큰술 + 설탕 1/2작은술'],
    ['두부', '순두부·유부 (찌개엔 순두부가 잘 어울려요)'],
    ['닭고기', '돼지고기 (익는 시간이 짧아요)'],
    ['돼지고기', '닭다리살 (기름이 적어 담백해요)'],
    ['우유', '두유·생크림 + 물'],
    ['버터', '마가린·식용유 (향은 덜해요)'],
    ['생크림', '우유 2/3 + 버터 1/3'],
    ['빵가루', '부순 라면·크래커'],
    ['전분', '밀가루·찹쌀가루'],
    ['고춧가루', '청양고추 다진 것 (색은 덜 나요)'],
    ['청양고추', '고춧가루 1작은술'],
    ['식초', '레몬즙·유자청'],
    ['후춧가루', '통후추 간 것'],
    ['모차렐라', '슬라이스 치즈'],
    ['부추', '쪽파·파슬리']
  ];
  var ING_INDEX = null;
  function buildIngIndex() {
    if (ING_INDEX) return ING_INDEX;
    ING_INDEX = {};
    RECIPES.forEach(function (r) {
      [].concat((r.ingredients && r.ingredients.main) || [], (r.ingredients && r.ingredients.sauce) || [])
        .forEach(function (x) {
          var n = String(x.n || '').replace(/\s+/g, ' ').trim();
          if (!n || n.length < 2) return;
          (ING_INDEX[n] = ING_INDEX[n] || []).push(r.id);
        });
    });
    return ING_INDEX;
  }

  function findRecipesByName(q) {
    var s = q.toLowerCase();
    return RECIPES.filter(function (r) {
      return r.name.toLowerCase().indexOf(s) > -1 || (r.aka || '').toLowerCase().indexOf(s) > -1 || (r.dish || '').toLowerCase().indexOf(s) > -1;
    }).slice(0, 4);
  }

  function aiAnswer(q) {
    var text = String(q || '').trim();
    var low = text.replace(/\s+/g, ' ');
    if (!text) return { text: '무엇이든 물어보세요. 재료 이름만 넣어도 요리를 찾아 드려요.', recs: [] };

    /* 1) 레시피 이름 직접 */
    var byName = RECIPES.filter(function (r) {
      var nm = r.name.replace(/\s+/g, '');
      return low.replace(/\s+/g, '').indexOf((r.dish || '').replace(/\s+/g, '')) > -1 && (r.dish || '').length >= 2;
    }).slice(0, 3);
    if (byName.length) {
      return { text: '‘' + byName[0].name + '’ 레시피예요. 아래 카드를 눌러 재료와 순서를 보세요.', recs: byName };
    }

    /* 2) 재료 대체 */
    var sub = null;
    SUBS.forEach(function (pair) {
      if (!sub && low.indexOf(pair[0]) > -1 && /(대신|대체|없|빼|바꿔|안 ?들|모자)/.test(low)) sub = pair;
    });
    if (sub) {
      var alt = sub[1].split('·')[0].trim();
      var recs = RECIPES.filter(function (r) { return hayOf(r).indexOf(alt.split(' ')[0]) > -1; }).slice(0, 3);
      return {
        text: sub[0] + ' 대신은 ' + sub[1] + ' 로 하시면 됩니다. 같은 요리를 다른 재료로 만드는 레시피도 골라 봤어요.',
        recs: recs
      };
    }

    /* 3) 시간 */
    var tm = low.match(/(\d{1,3})\s*분/);
    if (tm) {
      var max = Math.min(180, Math.max(5, parseInt(tm[1], 10)));
      var fast = RECIPES.filter(function (r) { return r.time <= max; }).sort(function (a, b) { return a.time - b.time; }).slice(0, 4);
      return { text: max + '분 안에 끝나는 요리 ' + fast.length + '가지를 골랐어요.', recs: fast };
    }

    /* 4) 재료로 찾기 */
    var idx = buildIngIndex();
    var hitNames = Object.keys(idx).filter(function (n) { return low.indexOf(n) > -1; })
      .sort(function (a, b) { return b.length - a.length; });
    if (hitNames.length) {
      var score = {};
      hitNames.forEach(function (n) {
        idx[n].forEach(function (id) { score[id] = (score[id] || 0) + 1; });
      });
      var ids = Object.keys(score).sort(function (a, b) { return score[b] - score[a]; }).slice(0, 10);
      var recs2 = ids.map(function (id) { return S.byId(id); }).filter(Boolean);
      var mainRecs = recs2.filter(function (r) { return (r.cats || []).indexOf('메인요리') > -1 || (r.cats || []).indexOf('반찬') > -1; });
      var pick = (mainRecs.length ? mainRecs : recs2).slice(0, 3);
      return {
        text: '“' + hitNames.slice(0, 3).join(', ') + '” 로 만들 수 있는 요리예요. ' + (pick[0] ? '‘' + pick[0].name + '’부터 보세요.' : ''),
        recs: pick
      };
    }

    /* 5) 상황·기분 */
    var ctx = SITU.filter(function (s) { return low.indexOf(s.l.replace(/\s/g, '')) > -1 || low.indexOf(s.k) > -1; }).map(function (s) { return s.k; });
    if (ctx.length) {
      var c2 = buildCourse(ctx);
      return { text: '‘' + (SITU.filter(function (s) { return s.k === ctx[0]; })[0] || {}).l + '’ 이라면 이 코스가 좋아요.', recs: [c2.main, c2.side, c2.dessert].filter(Boolean) };
    }

    /* 6) 무엇이든 추천 */
    var seed = Math.floor(Math.random() * 40);
    var m = pickFrom(RECIPES.filter(function (r) { return (r.cats || []).indexOf('메인요리') > -1; }), [], seed);
    var fallback = findRecipesByName(low) || [];
    return {
      text: '제가 아직 그 말은 잘 못 알아들어요. 재료(두부·감자·닭)나 요리 이름으로 물어봐 주세요. 우선 오늘은 이 요리 어때요?',
      recs: [m].concat(fallback).filter(Boolean).slice(0, 3)
    };
  }

  /* ── 챗 시트 ────────────────────────────────────────────── */
  function chatSheet() {
    var el = document.getElementById('xChatSheet');
    if (el) return el;
    var wrap = document.createElement('div');
    wrap.className = 'sheet x-chatsheet';
    wrap.id = 'xChatSheet';
    wrap.hidden = true;
    wrap.innerHTML =
      '<div class="sheet__panel x-chatpanel" role="dialog" aria-modal="true" aria-labelledby="xChatTitle">' +
        '<div class="sheet__grip"></div>' +
        '<div class="x-chatpanel__h"><img src="' + BOY + '" alt="" /><div><b id="xChatTitle">AI 척척요리사</b><i>재료·대체·추천 무엇이든</i></div>' +
          '<button class="x-round" type="button" data-act="x-chat-close" aria-label="닫기">' + IC.close + '</button></div>' +
        '<div class="x-chatpanel__log" id="xChatLog2"></div>' +
        '<div class="x-quick x-quick--chat">' + ['두부로 뭐 해?', '고추장 대신?', '10분 요리', '비 오는 날'].map(function (q) {
          return '<button type="button" data-act="x-ask" data-q="' + esc(q) + '">' + esc(q) + '</button>';
        }).join('') + '</div>' +
        '<div class="x-sendbar"><input id="xChatInput2" type="text" placeholder="예) 감자랑 두부 있어" aria-label="요리 질문" maxlength="120" />' +
          '<button type="button" data-act="x-chat-send2" aria-label="보내기">' + IC.send + '</button></div>' +
      '</div>';
    document.body.appendChild(wrap);
    return wrap;
  }
  function openChat(prefill) {
    var el = chatSheet();
    el.hidden = false;
    X.chatOpen = true;
    ovOpen('chat', closeChat);
    renderChat();
    if (prefill) { askAI(prefill); }
    setTimeout(function () { var i = document.getElementById('xChatInput2'); if (i && !prefill) i.focus(); }, 120);
  }
  function closeChat(silent) {
    var el = document.getElementById('xChatSheet');
    if (el) el.hidden = true;
    X.chatOpen = false;
    if (!silent) ovClose('chat');
  }
  /* v2.9.7 · 2026-12-21 — 챗 시트 위 레시피를 보고 뒤로가기로 돌아왔을 때: 이미 돌아와 있는 기록 위에 챗 시트를 다시 띄운다 */
  function reopenChat() {
    if (X.chatOpen) return;
    var el = chatSheet();
    el.hidden = false;
    X.chatOpen = true;
    ovAdopt('chat', closeChat);
    renderChat();
  }
  function renderChat() {
    var log = document.getElementById('xChatLog2');
    if (!log) return;
    var msgs = store.chatAi = store.chatAi || [];
    if (!msgs.length) {
      log.innerHTML = '<div class="x-msg"><span class="x-msg__a"><img src="' + BOY + '" alt="" /></span>' +
        '<div class="x-msg__b"><b>척척요리사</b><p>안녕하세요! 오늘 뭐가 고민이에요?<br>“감자랑 두부 있어”, “고추장 대신 뭐 넣어?”, “10분 요리”처럼 물어보세요.</p></div></div>';
    } else {
      log.innerHTML = msgs.map(function (m) {
        if (m.me) return '<div class="x-msg is-me"><span class="x-msg__a">나</span><div class="x-msg__b"><b>나</b><p>' + esc(m.text) + '</p></div></div>';
        return '<div class="x-msg"><span class="x-msg__a"><img src="' + BOY + '" alt="" /></span>' +
          '<div class="x-msg__b"><b>척척요리사</b><p>' + esc(m.text).replace(/\n/g, '<br>') + '</p>' +
          (m.recs && m.recs.length ? '<div class="x-chatrecs">' + m.recs.map(function (id) {
            var r = S.byId(id); if (!r) return '';
            return '<a href="#r/' + r.id + '" data-act="x-close-chat"><img src="' + esc(r.image) + '" alt="" /><span><b>' + esc(r.name) + '</b><i>' + r.time + '분</i></span></a>';
          }).join('') + '</div>' : '') +
          '</div></div>';
      }).join('');
    }
    log.scrollTop = log.scrollHeight;
  }
  function askAI(q) {
    var msgs = store.chatAi = store.chatAi || [];
    msgs.push({ me: true, text: q, t: Date.now() });
    var a = aiAnswer(q);
    msgs.push({ text: a.text, recs: (a.recs || []).map(function (r) { return r.id; }), t: Date.now() });
    if (msgs.length > 40) store.chatAi = msgs = msgs.slice(-40);
    save();
    if (!X.chatOpen) openChat();
    else renderChat();
  }

  /* ═════════════════════════════════════════════════════════
     ⑥ 레시피 다운로드 — 한 장 인포그래픽 (Canvas → PNG)
     ═════════════════════════════════════════════════════════ */
  var FONTS_READY = false;
  function ensureFonts() {
    if (FONTS_READY) return Promise.resolve();
    if (!document.fonts || !window.FontFace) { FONTS_READY = true; return Promise.resolve(); }
    var defs = [
      ['S3Jua', 'assets/fonts/jua-400.woff2', '400'],
      ['S3Bold', 'assets/fonts/Pretendard-Bold.woff2', '700'],
      ['S3Reg', 'assets/fonts/Pretendard-Regular.woff2', '400'],
      ['S3Light', 'assets/fonts/Pretendard-Light.woff2', '300'],
      ['S3Gaegu', 'assets/fonts/gaegu-400.woff2', '400'],
      ['S3Semi', 'assets/fonts/Pretendard-SemiBold.woff2', '600'],
      ['S3Gowun', 'assets/fonts/gowun-dodum-400.woff2', '400']
    ];
    return Promise.all(defs.map(function (d) {
      try {
        var f = new FontFace(d[0], 'url("' + d[1] + '")', { weight: d[2] });
        return f.load().then(function (l) { document.fonts.add(l); }).catch(function () { });
      } catch (e) { return Promise.resolve(); }
    })).then(function () { FONTS_READY = true; });
  }
  function ff(jua, weight) {
    return jua ? '"S3Jua", "Jua", sans-serif' : '"' + weight + '", "Pretendard", "Malgun Gothic", sans-serif';
  }
  function roundRect(g, x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }
  function wrapText(g, text, maxW, maxLines) {
    var words = String(text || '').split(/(\s+)/);
    var lines = [], cur = '';
    for (var i = 0; i < words.length; i++) {
      var t = cur + words[i];
      if (g.measureText(t).width > maxW && cur.trim()) {
        lines.push(cur.trim());
        cur = words[i].replace(/^\s+/, '');
        if (maxLines && lines.length === maxLines) { cur = ''; break; }
      } else cur = t;
    }
    if (cur.trim() && (!maxLines || lines.length < maxLines)) lines.push(cur.trim());
    if (maxLines && lines.length === maxLines) {
      // 마지막 줄이 넘치면 말줄임
      var last = lines[lines.length - 1];
      while (g.measureText(last + '…').width > maxW && last.length > 1) last = last.slice(0, -1);
      lines[lines.length - 1] = last + (text.length > last.length ? '…' : '');
    }
    return lines;
  }
  function loadImg(src) {
    return new Promise(function (res) {
      var im = new Image();
      im.onload = function () { res(im); };
      im.onerror = function () { res(null); };
      im.src = src;
    });
  }

  function imgOf(r) {
    if (r.image) return r.image;
    try { if (S.pubPhoto) return S.pubPhoto(r).src; } catch (e) { }
    return 'assets/images/jeyuk.jpg';
  }

  function ingLines(r) {
    var out = [];
    var base = r.baseServings || 2;
    var sv = (S.state && S.state.servings && S.state.servings[r.id]) || base;
    if (r.ingredients && r.ingredients.main) {
      r.ingredients.main.forEach(function (x) {
        out.push([x.n, S.qtyText ? S.qtyText(x, base, sv) : (x.q || '') + (x.u || '')]);
      });
      (r.ingredients.sauce || []).forEach(function (x) {
        out.push([x.n, S.qtyText ? S.qtyText(x, base, sv) : (x.q || '') + (x.u || ''), true]);
      });
    } else if (Array.isArray(r.ingredients)) {
      r.ingredients.forEach(function (t) {
        var m = String(t).match(/^(.+?)\s+([\d].*|[약간|조금|적당량].*)$/);
        if (m) out.push([m[1].trim(), m[2].trim()]);
        else out.push([String(t), '']);
      });
    }
    return { items: out, servings: sv };
  }
  function stepList(r) {
    if (!r.steps) return [];
    return r.steps.map(function (s) {
      if (typeof s === 'string') return { t: '', d: s };
      return { t: s.title || '', d: s.desc || '' };
    });
  }
  function tipOf(r) {
    if (r.tipPoints && r.tipPoints.length) return r.tipPoints[0];
    if (r.tip) return r.tip;
    if (r.tips) {
      var k = r.tips.chuchu || r.tips.eonam || r.tips.ttakdaki || '';
      if (k) return k;
    }
    if (r.handling) return r.handling;
    return '재료는 먹기 직전에 손질하고, 간은 마지막에 맞추면 실패가 적어요.';
  }

  /* ── v5 · 3인 통합 한 장 레시피 그리기 (1080 디자인 · 2배 저장) ─────
     화면(DOM)과 같은 model() 을 써서 카드 문안·색·빨간 강조가 똑같다. */
  var CARD = window.S3CH || {};
  var INK = CARD.INK || '#0D0D0D';
  var RED = CARD.RED || '#DC2626';
  var ACC = CARD.ACC || [{ ac: '#C2410C', tint: '#FFF2E8', deep: '#9A3412' },
                       { ac: '#047857', tint: '#E7F7EF', deep: '#065F46' },
                       { ac: '#1E40AF', tint: '#EAF2FE', deep: '#1E3A8A' }];
  var F_TITLE = '400 %spx "S3Jua", "Jua", sans-serif';
  var F_BODY = '700 %spx "S3Gowun", "Gowun", "Pretendard", sans-serif';
  var F_LABEL = '800 %spx "S3Semi", "Pretendard", sans-serif';

  function fTitle(px) { return F_TITLE.replace('%s', px); }
  function fBody(px) { return F_BODY.replace('%s', px); }
  function fLabel(px) { return F_LABEL.replace('%s', px); }

  /* 글자 런 → 낱말 토큰 (색 유지) */
  function toTokens(runs) {
    var out = [];
    (runs || []).forEach(function (r) {
      String(r.t == null ? '' : r.t).split(/(\s+)/).forEach(function (piece) {
        if (!piece) return;
        if (/^\s+$/.test(piece)) { out.push({ w: piece, color: r.color, space: true }); return; }
        /* '고추장·고춧가루·설탕' 처럼 긴 나열은 '·' 뒤에서 줄을 바꿀 수 있게 쪼갠다 */
        var parts = piece.split(/(?<=·)/);
        parts.forEach(function (pt) {
          if (pt) out.push({ w: pt, color: r.color, space: false });
        });
      });
    });
    /* 줄바꿈이 '·' 뒤에서 일어나 점만 줄 끝에 남지 않게, 점은 다음 낱말에 붙인다 */
    for (var i = 0; i < out.length; i++) {
      if (!out[i].space && out[i].w === '·') {
        for (var j = i + 1; j < out.length; j++) {
          if (out[j].space) continue;
          out[j] = { w: out[i].w.replace(/\s+$/, '') + ' ' + out[j].w, color: out[j].color, space: false };
          out.splice(i, 1);
          i--;
          break;
        }
      }
    }
    return out;
  }

  /* 런을 폭에 맞춰 그리고(또는 재고) 높이를 돌려준다 */
  function flowRuns(g, runs, x, y, maxW, lineH, draw) {
    var tokens = toTokens(runs), cx = 0, line = 0, started = false;
    tokens.forEach(function (tk) {
      var tw = g.measureText(tk.w).width;
      if (tk.space) {
        if (started) cx += tw;
        return;
      }
      if (cx + tw > maxW && started) { line++; cx = 0; started = false; }
      if (tw > maxW) {  // 낱말 하나가 줄보다 길면 글자 단위로
        var buf = '';
        String(tk.w).split('').forEach(function (ch) {
          var bw = g.measureText(buf + ch).width;
          if (cx + bw > maxW && started) {
            if (draw) { g.fillStyle = tk.color; g.fillText(buf, x + cx - g.measureText(buf).width, y + line * lineH); }
            line++; cx = 0; started = false; buf = ch;
          } else buf += ch;
        });
        if (buf) {
          if (draw) { g.fillStyle = tk.color; g.fillText(buf, x + cx, y + line * lineH); }
          cx += g.measureText(buf).width; started = true;
        }
        return;
      }
      if (draw) { g.fillStyle = tk.color; g.fillText(tk.w, x + cx, y + line * lineH); }
      cx += tw; started = true;
    });
    return (line + 1) * lineH;
  }

  /* 재료 한 줄 흐름 — 항목은 중간에서 끊지 않는다 */
  function flowAtoms(g, atoms, x, y, maxW, lineH, draw) {
    var cx = 0, line = 0, gap = 18;
    atoms.forEach(function (a) {
      var w = a.w;
      if (cx > 0 && cx + w > maxW) { line++; cx = 0; }
      if (draw) {
        g.fillStyle = a.color; g.fillText(a.name, x + cx, y + line * lineH);
        var nw = g.measureText(a.name + ' ').width;
        g.fillStyle = a.qcolor; g.fillText(a.qty, x + cx + nw, y + line * lineH);
      }
      if (draw && a.sep) { g.fillStyle = '#C9B394'; g.fillText('·', x + cx + w - 6, y + line * lineH); }
      cx += w + gap;
    });
    return (line + 1) * lineH;
  }

  function runsOf(text, keys, baseColor) {
    return (CARD.segs ? CARD.segs(text, keys) : [{ t: text, hl: false }]).map(function (s) {
      return { t: s.t, color: s.hl ? RED : baseColor };
    });
  }

  /* ── v4 · 한 장 레시피 PNG (1080 디자인 · 2배 저장) — 2026-12-21 확정 ──────
     화면(chefcard.js)과 같은 model() 을 써서 문안·색·숫자 빨강·괄호 회색이 똑같다.
     흰 카드 1장 안에 재료 · 양념 · 조리 순서 딱 3칸. 조리 순서는 GowunDodum 중간 굵기. */
  function buildCard(r) {
    var sv = (S.state && S.state.servings && S.state.servings[r.id]) || r.baseServings || 2;
    var m = CARD.model ? CARD.model(r, sv) : null;
    if (!m) return Promise.resolve(null);
    var W = 1080, PAD = 44, INNER = W - PAD * 2;
    var RED2 = '#CD2D2D', NOTE2 = '#9CA3AF', ORANGE = '#C2410C', HEAD = '#C9481C', INK2 = '#15130F';
    function fT(px) { return '400 ' + px + 'px "S3Jua", "Jua", sans-serif'; }
    function fP(px, w) {
      var name = (w === 300) ? '"S3Light"' : ((w && w >= 700) ? '"S3Bold"' : ((w && w >= 600) ? '"S3Semi"' : '"S3Reg"'));
      return (w || 700) + ' ' + px + 'px ' + name + ', "Pretendard", "Malgun Gothic", sans-serif';
    }
    function fG(px) { return '400 ' + px + 'px "S3Gaegu", "Gaegu", "Gowun", "Pretendard", sans-serif'; }
    var NUM_RE = /(\d+\/\d+|\d+(?:\.\d+)?(?:\s*[~∼-]\s*\d+(?:\.\d+)?)?)/g;

    function segsFor(text, size, noteSize, font, stroke, baseColor) {
      var out = [], parts = String(text == null ? '' : text).split(/(\([^)]*\))/);
      parts.forEach(function (pt) {
        if (!pt) return;
        if (pt.charAt(0) === '(' && pt.charAt(pt.length - 1) === ')') {
          out.push({ t: pt, color: NOTE2, font: fP(noteSize, 500), stroke: false });
          return;
        }
        var last = 0, mm; NUM_RE.lastIndex = 0;
        while ((mm = NUM_RE.exec(pt))) {
          if (mm.index > last) out.push({ t: pt.slice(last, mm.index), color: baseColor || INK2, font: font(size), stroke: stroke });
          out.push({ t: mm[0], color: RED2, font: font(size), stroke: stroke });
          last = mm.index + mm[0].length;
        }
        if (last < pt.length) out.push({ t: pt.slice(last), color: baseColor || INK2, font: font(size), stroke: stroke });
      });
      return out;
    }

    function stepChunks(text, size, noteSize) {
      var chunks = [], parts = String(text || '').split(/(\s+)/);
      parts.forEach(function (pt) {
        if (!pt) return;
        if (/^\s+$/.test(pt)) { chunks.push({ space: true, w: Math.max(7, size * 0.28) }); return; }
        chunks.push({ segs: segsFor(pt, size, noteSize, fG, false, INK2) });
      });
      return chunks;
    }

    function ingChunks(items, size, noteSize) {
      var chunks = [], sp = size * 0.3;
      items.forEach(function (it, idx) {
        if (idx) chunks.push({ segs: [{ t: '·', color: '#B9B3AA', font: fP(size, 500) }], pre: sp, post: sp });
        String(it.n || '').split(/\s+/).forEach(function (w, wi) {
          if (w) chunks.push({ segs: [{ t: w, color: INK2, font: fP(size, 300) }], pre: wi ? sp : 0 });
        });
        if (it.num || it.unit) {
          var sg = [], compact = CARD.compactQty && CARD.compactQty(it);
          if (compact) sg = segsFor(compact, size, noteSize, function(px){return fP(px,300);}, false, INK2);
          else {
            if (it.num) sg.push({ t: it.num, color: RED2, font: fP(size, 300) });
            if (it.unit) sg.push({ t: it.unit, color: INK2, font: fP(size, 300) });
          }
          chunks.push({ segs: sg, pre: size * 0.34 });
        }
        if (it.note) chunks.push({ segs: [{ t: '(' + it.note + ')', color: NOTE2, font: fP(noteSize, 500) }], pre: size * 0.06 });
      });
      return chunks;
    }

    function chunkW(g, ch) {
      var w = 0;
      (ch.segs || []).forEach(function (s) { g.font = s.font; w += g.measureText(s.t).width; });
      ch.w = w; return w;
    }

    function flowChunks(g, chunks, x, y, maxW, lineH, draw) {
      var cx = 0, line = 0, started = false;
      chunks.forEach(function (ch) {
        if (ch.space) { if (started) cx += ch.w || 8; return; }
        var w = chunkW(g, ch);
        var pre = (ch.pre != null) ? ch.pre : (started ? 8 : 0);
        if (started && cx + pre + w > maxW) { line++; cx = 0; pre = 0; started = false; }
        if (!started) { pre = 0; started = true; }
        var px = x + cx + pre;
        if (draw) {
          var off = 0;
          ch.segs.forEach(function (s) {
            g.font = s.font; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
            if (s.stroke) { g.strokeStyle = s.color; g.lineWidth = 0.5; g.lineJoin = 'round'; g.strokeText(s.t, px + off, y + line * lineH); }
            g.fillStyle = s.color; g.fillText(s.t, px + off, y + line * lineH);
            off += g.measureText(s.t).width;
          });
        }
        cx += pre + w + (ch.post || 0);
      });
      return (line + 1) * lineH;
    }

    var mc = document.createElement('canvas').getContext('2d');
    var H = 0, ING_SIZE = 29, ING_NOTE = 18, ING_LH = 39;
    var STEP_SIZE = 35, STEP_NOTE = 19, STEP_LH = 42, STEP_GAP = 7;
    var HEAD_SIZE = 33, PADX = 34;

    function drawSheet(g, draw) {
      var y = 0;
      if (draw) { g.fillStyle = '#F7F6F2'; g.fillRect(0, 0, W, H); }
      g.textAlign = 'left'; g.textBaseline = 'alphabetic';

      /* ── 헤더 ── */
      var phR = 76, phX = W - PAD - phR, phCY = 44 + phR;
      var top = 44;
      var dishSize = 74, maxW = W - PAD * 2 - (phR * 2 + 26);
      g.font = fT(dishSize);
      while (dishSize > 44 && g.measureText(String(m.title)).width + 250 > maxW) { dishSize -= 4; g.font = fT(dishSize); }
      var baseY = top + 64;
      g.font = fT(64); var bW = g.measureText('삼둥3합').width;
      g.font = fT(40); var dW = g.measureText(' · ').width;
      if (draw) {
        g.font = fT(64); g.fillStyle = '#1A1713'; g.fillText('삼둥3합', PAD, baseY);
        g.font = fT(40); g.fillStyle = '#C7AB8A'; g.fillText(' · ', PAD + bW, baseY - 4);
        g.font = fT(dishSize); g.fillStyle = ORANGE; g.fillText(String(m.title), PAD + bW + dW, baseY);
        g.font = fP(27, 600); g.fillStyle = '#7C756C';
        g.fillText(m.sub, PAD + 2, baseY + 44);
      }
      if (draw && m.photo) {
        g.save();
        g.beginPath(); g.arc(phX, phCY, phR, 0, Math.PI * 2); g.clip();
        if (buildCard._img) {
          var im = buildCard._img;
          var sc = Math.max((phR * 2) / im.width, (phR * 2) / im.height);
          var dw = im.width * sc, dh = im.height * sc;
          g.drawImage(im, phX - dw / 2, phCY - dh / 2, dw, dh);
        } else { g.fillStyle = '#F2E3D2'; g.fillRect(phX - phR, phCY - phR, phR * 2, phR * 2); }
        g.restore();
        g.beginPath(); g.arc(phX, phCY, phR, 0, Math.PI * 2); g.fillStyle = '#F2E3D2'; g.fill();
        if (buildCard._img) {
          g.save(); g.beginPath(); g.arc(phX, phCY, phR, 0, Math.PI * 2); g.clip();
          g.drawImage(buildCard._img, phX - dw / 2, phCY - dh / 2, dw, dh); g.restore();
        }
      } else if (draw) {
        g.beginPath(); g.arc(phX, phCY, phR, 0, Math.PI * 2); g.fillStyle = '#F2E3D2'; g.fill();
      }
      y = Math.max(baseY + 70, phCY + phR + 10) + 24;
      var cardTop = y;

      /* 승인된 두 열 재료/양념, 선택 분리, 번호만 있는 순서와 TOP2·3 포인트. */
      var ix = PAD + PADX, iw = INNER - PADX * 2, half = (iw - 36) / 2;
      var l = CARD.layout ? CARD.layout(m) : {ing:m.ing,sauce:m.sauce,optional:[]};
      var points = CARD.rankPoints ? CARD.rankPoints(r) : [];
      var lc = ingChunks(l.ing, ING_SIZE, ING_NOTE), rc = ingChunks(l.sauce, ING_SIZE, ING_NOTE);
      var oc = ingChunks(l.optional, ING_SIZE, ING_NOTE);
      var cy = cardTop + 24, ingY = cy + HEAD_SIZE + 12;
      var lh = lc.length ? flowChunks(g,lc,ix,ingY+ING_SIZE,half,ING_LH,false) : ING_LH;
      var rh = rc.length ? flowChunks(g,rc,ix+half+36,ingY+ING_SIZE,half,ING_LH,false) : ING_LH;
      var ingEnd = ingY + Math.max(lh,rh);
      var optY = ingEnd+8, optH=oc.length?flowChunks(g,oc,ix+100,optY+ING_SIZE,iw-100,ING_LH,false)+12:0;
      var stepHead = optY+optH+8, stepY=stepHead+HEAD_SIZE+15;
      var sy=stepY;
      m.steps.forEach(function(st,i){sy+=flowChunks(g,stepChunks(st.t,STEP_SIZE,STEP_NOTE),ix+48,sy+STEP_SIZE,iw-48,STEP_LH,false)+(i<m.steps.length-1?STEP_GAP:0);});
      var ptY=sy+12, ptH=0;
      if(points.length){
        ptH=HEAD_SIZE+14;
        points.forEach(function(t){ptH+=flowChunks(g,stepChunks(t,29,19),ix+42,ptY+ptH+29,iw-52,38,false)+5;});
        ptH+=10;
      }
      var measureY=ptY+ptH+18;
      var cardH=measureY-cardTop+42;
      if(draw){
        roundRect(g,PAD,cardTop,INNER,cardH,26);g.fillStyle='#FFFFFF';g.fill();g.strokeStyle='#E9E4DB';g.lineWidth=2;g.stroke();
        function label(t,x,y){g.font=fP(HEAD_SIZE,700);g.fillStyle=HEAD;g.fillText(t,x,y+HEAD_SIZE);}
        label('재료',ix,cy);label('양념',ix+half+36,cy);
        g.strokeStyle='#E9E4DB';g.lineWidth=2;g.beginPath();g.moveTo(ix+half+18,cy);g.lineTo(ix+half+18,ingEnd);g.stroke();
        if(lc.length) flowChunks(g,lc,ix,ingY+ING_SIZE,half,ING_LH,true);else {g.font=fP(ING_SIZE,300);g.fillStyle='#756D64';g.fillText('없음',ix,ingY+ING_SIZE);}
        if(rc.length) flowChunks(g,rc,ix+half+36,ingY+ING_SIZE,half,ING_LH,true);else {g.font=fP(ING_SIZE,300);g.fillStyle='#756D64';g.fillText('없음',ix+half+36,ingY+ING_SIZE);}
        if(oc.length){g.font=fP(24,600);g.fillStyle='#504A43';g.fillText('선택',ix,optY+ING_SIZE);flowChunks(g,oc,ix+100,optY+ING_SIZE,iw-100,ING_LH,true);}
        label('조리 순서',ix,stepHead);sy=stepY;
        m.steps.forEach(function(st,i){g.font=fP(31,600);g.fillStyle='#D24A1E';g.fillText((i+1)+'.',ix,sy+STEP_SIZE);sy+=flowChunks(g,stepChunks(st.t,STEP_SIZE,STEP_NOTE),ix+48,sy+STEP_SIZE,iw-48,STEP_LH,true)+STEP_GAP;});
        if(points.length){roundRect(g,ix-8,ptY,iw+16,ptH,14);g.fillStyle='#FCF2E6';g.fill();label('3합포인트',ix+5,ptY+3);var py=ptY+HEAD_SIZE+14;
          points.forEach(function(t){g.font=fP(25,600);g.fillStyle=HEAD;g.fillText('·',ix+12,py+29);py+=flowChunks(g,stepChunks(t,29,19),ix+42,py+29,iw-52,38,true)+5;});}
        g.font=fP(23,400);g.fillStyle='#666';g.fillText('종이컵 1컵=180ml · 1T=15ml · 1t=5ml',ix,measureY+23);
      }

      y = cardTop + cardH + 32;
      if (draw) {
        g.font = fP(22, 500); g.fillStyle = '#8E8880'; g.textBaseline = 'alphabetic';
        g.fillText('삼둥3합 한 장 레시피', PAD + 2, y);
      }
      y += 34;
      return y;
    }

    return loadImg(imgOf(r)).then(function (im) {
      buildCard._img = im;
      H = Math.ceil(drawSheet(mc, false)) + 2;
      var cv = document.createElement('canvas');
      var SC = 2;
      cv.width = W * SC; cv.height = H * SC;
      var g = cv.getContext('2d');
      g.scale(SC, SC);
      drawSheet(g, true);
      return cv;
    });
  }

  function openDownload(r) {
    var sheet = document.getElementById('xDlSheet');
    if (!sheet) {
      sheet = document.createElement('div');
      sheet.className = 'sheet x-dlsheet';
      sheet.id = 'xDlSheet';
      sheet.hidden = true;
      sheet.innerHTML = '<div class="sheet__panel x-dlpanel" role="dialog" aria-modal="true" aria-labelledby="xDlTitle">' +
        '<div class="sheet__grip"></div>' +
        '<div class="x-dlpanel__h"><div><b id="xDlTitle">레시피 한 장</b><i>인포그래픽으로 저장해 두세요</i></div>' +
          '<button class="x-round" type="button" data-act="x-dl-close" aria-label="닫기">' + IC.close + '</button></div>' +
        '<div class="x-dlpanel__prev" id="xDlPrev"><p class="x-note">만드는 중…</p></div>' +
        '<div class="x-dlpanel__acts">' +
          '<button class="x-btn x-btn--main" type="button" data-act="x-dl-save">' + IC.down + 'PNG로 저장</button>' +
          '<button class="x-btn" type="button" data-act="x-dl-share">' + IC.share + '공유하기</button>' +
        '</div>' +
        '<p class="x-hint">저장한 이미지는 갤러리(다운로드 폴더)에 들어가요. 카톡·인쇄·레시피 북 어디에나 쓸 수 있어요.</p>' +
        '</div>';
      document.body.appendChild(sheet);
    }
    sheet.hidden = false;
    ovOpen('dl', closeDownload);
    var prev = document.getElementById('xDlPrev');
    prev.innerHTML = '<p class="x-note">한 장 레시피를 만드는 중…</p>';
    X.dlCanvas = null;
    X.dlRecipe = r;
    X.dlServings = (S.state && S.state.servings && S.state.servings[r.id]) || r.baseServings || 2;
    var token = X.dlToken = (X.dlToken || 0) + 1;
    document.getElementById('xDlTitle').textContent = (r.shortName || r.name) + ' 한 장';
    ensureFonts().then(function () { return buildCard(r); }).then(function (cv) {
      if (token !== X.dlToken) return;
      X.dlCanvas = cv;
      prev.innerHTML = '';
      var im = document.createElement('img');
      im.alt = r.name + ' 한 장 레시피';
      im.src = cv.toDataURL('image/png');
      prev.appendChild(im);
    }).catch(function (e) {
      if (token === X.dlToken) prev.innerHTML = '<p class="x-note">이미지를 만들지 못했어요. 잠시 뒤 다시 눌러 주세요.</p>';
    });
  }
  /* v2.7.1 · 레시피 저장(한 장 인포그래픽) 화면 닫기 — 뒤로가기 기록도 함께 정리 */
  function closeDownload() {
    var s2 = document.getElementById('xDlSheet');
    if (s2) s2.hidden = true;
    ovClose('dl');
  }
  function dlName(r) { return '삼둥3합_' + String(r.dish || r.name).replace(/[^\w가-힣]+/g, '') + '_레시피.png'; }
  function saveCanvas() {
    if (!X.dlCanvas) { toast('아직 만드는 중이에요'); return; }
    var a = document.createElement('a');
    a.download = dlName(X.dlRecipe);
    a.href = X.dlCanvas.toDataURL('image/png');
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    toast('레시피 이미지를 저장했어요');
  }
  /* 2026-12-24 · 레시피 한 장 [카톡으로 보내기] — 3대 앱 공용 공유 시트(BDShare)
     카톡 피드 카드: 한 장 레시피 이미지 + 문구 + [레시피 보러가기] 버튼(누르면 이 레시피가 앱으로 열림) */
  function shareCanvas() {
    if (!X.dlCanvas) { toast('아직 만드는 중이에요'); return; }
    var r = X.dlRecipe;
    var cv = X.dlCanvas;
    var rname = r.name || r.shortName || '레시피';
    var links = recipeShareLinks(r, X.dlServings, 'card');
    var link = links.direct;
    function getFile() {
      return new Promise(function (ok, no) {
        try {
          if (cv.toBlob) {
            cv.toBlob(function (b) { if (b) ok(new File([b], dlName(r), { type: 'image/png' })); else no(new Error('blob')); }, 'image/png');
          } else {
            ok(new File([cv.toDataURL('image/png')], dlName(r), { type: 'image/png' }));
          }
        } catch (e) { no(e); }
      });
    }
    if (!window.BDShare) { saveCanvas(); return; }
    window.BDShare.open({
      title: '레시피 공유하기',
      sub: rname + ' 한 장 레시피 · 삼둥3합',
      accent: '#F1592A',
      link: link,
      card: {
        title: rname + ' 한 장 레시피',
        description: (r.time ? r.time + '분 · ' : '') + (r.category ? r.category + ' · ' : '') + '삼둥3합 한 장 비법 레시피',
        link: link,
        buttonLink: link,
        buttonTitle: '삼둥3합 레시피 보기',
        imageUrl: RECIPE_SHARE_ROOT + 'assets/images/og-share.png?v=2911'
      },
      getFile: getFile,
      onSave: function () { saveCanvas(); return true; },
      saveLabel: 'PNG로 저장',
      saveSub: '한 장 레시피 이미지를 저장해요',
      photoLabel: '한 장 레시피 보내기',
      photoSub: '휴대폰 공유창(카톡·문자·인스타)에 이미지로 보내요',
      photoTitle: rname + ' 한 장 레시피',
      photoText: rname + ' 레시피예요 · ' + link,
      toast: toast
    });
  }

  /* 상세 하단 큰 버튼 — '최저가 구매' 자리를 '레시피 다운로드'로 */
  function downloadBtn(r) {
    return '<div class="bigacts" role="group" aria-label="레시피 저장">' +
      '<button class="bigbtn bigbtn--dl" type="button" data-act="x-dl" data-id="' + r.id + '">' +
        '<span class="bigbtn__ico">' + IC.down + '</span>' +
        '<span class="bigbtn__txt"><b>레시피 다운로드</b><span>한 장 인포그래픽으로 저장</span></span>' +
        '<span class="bigbtn__art"><img class="stk stk--bob" src="' + EMO_URL + 'e15.webp" alt="잘했어!" loading="lazy" /></span>' +
      '</button></div>';
  }

  /* ═════════════════════════════════════════════════════════
     라우팅 · 이벤트
     ═════════════════════════════════════════════════════════ */
  var ROUTES = /^(share|channels|chlist|ch\/|talk|ai|menu\/|house\/)/;
  function handles(h) { return ROUTES.test(h); }
  function titleOf(h) {
    if (h === 'share') return '공유하기 · 삼둥3합';
    if (h === 'channels') return '방송채널 · 삼둥3합';
    if (h === 'chlist') return '채널 관리 · 삼둥3합';
    if (h === 'talk') return '소통하기 · 삼둥3합';
    if (h === 'ai') return 'AI 척척요리사 · 삼둥3합';
    if (h.indexOf('ch/') === 0) {
      var c = chOf(h.slice(3));
      return (c ? c.name : '채널') + ' · 삼둥3합';
    }
    if (h.indexOf('menu/') === 0) return '받은 식단 · 삼둥3합';
    if (h.indexOf('house/') === 0) return '초대 · 삼둥3합';
    return '삼둥3합';
  }
  function view(h) {
    if (h === 'share') return viewShare();
    if (h === 'channels') return viewChannels();
    if (h === 'chlist') return viewChannelList();
    if (h === 'talk') return viewTalk();
    if (h === 'ai') return viewAI();
    if (h.indexOf('ch/') === 0) return viewChannel(h.slice(3));
    if (h.indexOf('menu/') === 0) {
      X.menuView = null;
      try { X.menuView = JSON.parse(decodeURIComponent(escape(atob(decodeURIComponent(h.slice(5)))))); } catch (e) { }
      return viewMenu(h.slice(5));
    }
    if (h.indexOf('house/') === 0) return viewHouse(h);
    return '';
  }
  function viewHouse(h) {
    var parts = h.split('/');
    var code = parts[1] || '';
    var nm = parts[2] ? decodeURIComponent(parts[2]) : '친구';
    return '<div class="page x-page">' +
      '<div class="x-top"><button class="x-round" type="button" data-act="back" aria-label="뒤로">' + IC.back + '</button><h1>초대</h1></div>' +
      '<section class="x-house x-house--recv">' +
        '<img src="' + TRIO + '" alt="" class="x-house__trio" />' +
        '<b class="x-recvt">' + esc(nm) + ' 님의 우리 집에 초대받았어요</b>' +
        '<i class="x-recvs">초대 코드 ' + esc(code) + ' · 식단과 장보기 목록을 같이 봐요</i>' +
        '<div class="x-house__acts"><button class="x-btn x-btn--main" type="button" data-act="x-house-join" data-code="' + esc(code) + '" data-name="' + esc(nm) + '">초대 수락</button>' +
        '<a class="x-btn" href="#home">그냥 둘러볼게요</a></div>' +
        '<p class="x-hint">수락하면 이 기기의 우리 집에 초대한 사람 이름이 남아요. 식단은 공유 링크로 주고받습니다.</p>' +
      '</section></div>';
  }

  /* 챗 FAB — v2.9.5 · 대표님 지시(#60418 ③): '화이팅 AI' → '코스 추천 bot' */
  function mountFab() {
    if (document.getElementById('xAiFab')) return;
    var b = document.createElement('button');
    b.id = 'xAiFab';
    b.className = 'x-fab';
    b.type = 'button';
    b.setAttribute('aria-label', '코스 추천 — 오늘 상황에 맞춰 메인·반찬·디저트를 골라 드려요');
    b.innerHTML = '<span class="x-fab__pulse" aria-hidden="true"></span>' +
      '<span class="x-fab__lb" aria-hidden="true">코스 추천</span>' +
      '<span class="x-fab__ph" aria-hidden="true"><img src="' + BOY + '" alt="" /></span>' +
      '<b>bot</b>';
    b.addEventListener('click', function () {
      if ((location.hash || '') === '#ai') { openChat(); return; }
      /* 2026-12-27 · 대표님 핀셋 지침(#93567) — 다른 화면과 같은 기록 규칙(한 칸 push)으로 #ai 를 연다.
         location.hash 로 바로 바꾸면 상태가 없는 기록 칸이 생겨 뒤로가기가 #ai 안에서만 맴돌았다. */
      if (S.setHash && S.route && S.pushNav) { S.setHash('#ai'); S.route(); S.pushNav(); }
      else { location.hash = '#ai'; }
    });
    document.body.appendChild(b);
  }

  function onRoute() {
    mountFab();
    if (X.calOpen) closeCalendar(true);
    var h = (location.hash || '#home').slice(1);
    if (h === 'channels' || h === 'chlist') bindChSearch();
    if (h === 'share') bindChatInput();
    if (h === 'talk') bindTalk();
    /* v2.9.7 · 2026-12-21 — 화면이 바뀔 때 챗 시트는 history 를 건드리지 않고 조용히 닫는다(달력과 같게)
       레시피로 넘어갈 때 챗 기록을 남겨 두고 뒤로가기로 다시 열기 위해서다. */
    if (X.chatOpen) { closeChat(true); if (S.ovDrop) S.ovDrop('chat'); }
  }
  function bindChSearch() {
    var i = document.getElementById('xChQ');
    if (!i || i.dataset.bound) return;
    i.dataset.bound = '1';
    var t = null;
    i.addEventListener('input', function () {
      X.chQ = i.value;
      clearTimeout(t);
      t = setTimeout(function () { if (S.route) S.route(true); }, 220);
    });
  }
  function bindChatInput() {
    var i = document.getElementById('xChatIn');
    if (!i || i.dataset.bound) return;
    i.dataset.bound = '1';
    i.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); sendFamily(); } });
  }
  function bindTalk() {
    var f = document.querySelector('.x-post__img img');
    if (f) f.setAttribute('loading', 'lazy');
  }

  function sendFamily() {
    var i = document.getElementById('xChatIn');
    if (!i) return;
    var v = i.value.trim();
    if (!v) { toast('메시지를 적어 주세요'); return; }
    var h = houseCode();
    (store.chat = store.chat || []).push({ me: true, who: h.me || '나', text: v, t: Date.now() });
    i.value = '';
    save();
    if (S.route) S.route(true);
    toast('대화에 남겼어요 · 카톡으로도 보낼 수 있어요');
  }

  /* ── 클릭 처리 ─────────────────────────────────────────── */
  document.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target.closest('[data-act]') : null;
    if (!el) return;
    var act = el.dataset.act;
    if (act.indexOf('x-') !== 0) return;

    if (act === 'x-pin') { e.preventDefault(); togglePin(el.dataset.id); return; }
    if (act === 'x-ch-clear') {
      X.chQ = ''; var q = document.getElementById('xChQ'); if (q) q.value = '';
      if (S.route) S.route(true); return;
    }
    if (act === 'x-house-edit') {
      var h0 = houseCode();
      var v = window.prompt('우리 집 이름을 적어 주세요', h0.name || '우리 집');
      if (v == null) return;
      var v2 = window.prompt('내 이름(가족에게 보일 이름)을 적어 주세요', h0.me || '나');
      if (v2 == null) return;
      h0.name = v.trim() || '우리 집';
      h0.me = v2.trim() || '나';
      save(); if (S.route) S.route(true); toast('우리 집 이름을 바꿨어요'); return;
    }
    if (act === 'x-copy') {
      var h1 = houseCode();
      if (el.dataset.what === 'code') copyText(h1.code, '초대 코드 ' + h1.code + ' 를 복사했어요');
      else copyText(baseUrl() + '#house/' + h1.code + '/' + encodeURIComponent(h1.me || '나'), '초대 링크를 복사했어요');
      return;
    }
    if (act === 'x-invite') {
      var h2 = houseCode();
      var link = baseUrl() + '#house/' + h2.code + '/' + encodeURIComponent(h2.me || '나');
      shareText(h2.me + ' 님의 ' + h2.name + '에 초대합니다!\n아래 링크를 열면 식단과 장보기 목록이 보여요.\n' + link + '\n초대 코드: ' + h2.code, h2.name + ' 초대', {
        link: link, buttonTitle: '우리 집 식단 보기',
        cardTitle: h2.me + ' 님의 ' + h2.name + '에 초대합니다',
        desc: '버튼을 누르면 식단과 장보기 목록이 열려요 · 초대 코드 ' + h2.code,
        sub: '우리 집 초대 · 코드 ' + h2.code
      });
      return;
    }
    if (act === 'x-photo-add') { pickPhoto(); return; }
    if (act === 'x-photo-share') {
      var ph = photos()[Number(el.dataset.i)];
      if (!ph) return;
      shareImage(ph.src, '오늘 만든 요리예요 · 삼둥3합');
      return;
    }
    if (act === 'x-photo-del') {
      var list = photos();
      var i0 = Number(el.dataset.i);
      if (!list[i0]) return;
      if (!window.confirm('이 사진을 지울까요?')) return;
      list.splice(i0, 1); savePhotos(list);
      if (S.route) S.route(true); toast('사진을 지웠어요'); return;
    }
    if (act === 'x-menu-pick') {
      var id = el.dataset.id;
      store.menuSel = store.menuSel || [];
      var k = store.menuSel.indexOf(id);
      if (k > -1) store.menuSel.splice(k, 1); else store.menuSel.push(id);
      X.menuSel = store.menuSel;
      save(); if (S.route) S.route(true); return;
    }
    if (act === 'x-menu-link') {
      copyText(menuLink(), '식단 링크를 복사했어요 · 카톡에 붙여넣으세요'); return;
    }
    if (act === 'x-menu-share') {
      var p = menuPayload();
      var names = p.ids.map(function (id) { var r = S.byId(id); return r ? '- ' + r.name : ''; }).filter(Boolean).join('\n');
      shareText(p.n + ' 님의 ' + p.h + ' 식단이에요!\n\n' + names + '\n\n링크를 열면 레시피와 장보기 목록이 보여요.\n' + menuLink(), p.h + ' 식단', {
        link: menuLink(), buttonTitle: '오늘 식단 보기',
        cardTitle: p.n + ' 님의 ' + p.h + ' 식단',
        desc: names.replace(/\n/g, ', ') + ' — 버튼을 누르면 같은 식단이 열려요',
        sub: '이번 주 식단 · 요리 ' + p.ids.length + '가지'
      });
      return;
    }
    if (act === 'x-menu-shop') { menuShopAll(); return; }
    if (act === 'x-menu-again') {
      var p2 = X.menuView || {};
      store.menuSel = (p2.ids || []).slice();
      save(); toast('내 식단으로 저장했어요'); return;
    }
    if (act === 'x-chat-send') { sendFamily(); return; }
    if (act === 'x-chat-share') {
      var mm = (store.chat || [])[Number(el.dataset.i)];
      if (mm) shareText(mm.who + ': ' + mm.text + '\n\n— ' + houseCode().name + ' (삼둥3합)', houseCode().name);
      return;
    }
    if (act === 'x-talk-filter') {
      X.talkFilter = el.dataset.cat;
      if (S.route) S.route(true); return;
    }
    if (act === 'x-talk-new') { openCompose(); return; }
    if (act === 'x-like') {
      var p3 = talkFind(el.dataset.id);
      if (!p3) return;
      p3.liked = !p3.liked;
      p3.like = (p3.like || 0) + (p3.liked ? 1 : -1);
      save(); if (S.route) S.route(true); return;
    }
    if (act === 'x-react') { openEmojiPicker(el.dataset.id); return; }
    if (act === 'x-post-share') {
      var p4 = talkFind(el.dataset.id);
      if (p4) shareText(p4.text + '\n\n— 삼둥3합 수다방 · ' + baseUrl(), '삼둥3합 수다방');
      return;
    }
    if (act === 'x-post-del') {
      if (!window.confirm('이 글을 지울까요?')) return;
      store.talk = (store.talk || []).filter(function (p) { return p.id !== el.dataset.id; });
      save(); if (S.route) S.route(true); return;
    }
    if (act === 'x-comment') { openComment(el.dataset.id); return; }
    if (act === 'x-ai-pick') {
      X.uiPicked = X.uiPicked || {};
      var g0 = el.dataset.g, k0 = el.dataset.k;
      if (X.uiPicked[g0] === k0) delete X.uiPicked[g0]; else X.uiPicked[g0] = k0;
      if (S.route) S.route(true); return;
    }
    if (act === 'x-ai-go' || act === 'x-ai-again') {
      var ctx = [];
      var u = X.uiPicked || {};
      ['situ', 'place', 'day'].forEach(function (kk) { if (u[kk]) ctx.push(u[kk]); });
      if (act === 'x-ai-again') { X.courseSeed += 1; }
      if (!ctx.length) { toast('상황이나 기분을 하나 골라 주세요'); X.courseSeed += 1; }
      var c3 = buildCourse(ctx.length ? ctx : ['집']);
      c3.note = ctx.map(function (k) {
        var f = SITU.filter(function (s) { return s.k === k; })[0] || PLACE.filter(function (s) { return s.k === k; })[0] || DAYS.filter(function (s) { return s.k === k; })[0];
        return f ? f.l : k;
      }).join(' · ');
      X.course = c3;
      if (S.route) S.route(true);
      setTimeout(function () {
        var box = document.querySelector('.x-course');
        if (box) window.scrollTo({ top: box.getBoundingClientRect().top + window.scrollY - 70, behavior: 'smooth' });
      }, 60);
      return;
    }
    if (act === 'x-ai-save') {
      var cc = X.course || {};
      [cc.main, cc.side, cc.dessert].forEach(function (r) {
        if (r && (store.fav || []).indexOf(r.id) === -1) store.fav.push(r.id);
      });
      save(); toast('추천 코스를 찜에 담았어요'); return;
    }
    if (act === 'x-ask') { askAI(el.dataset.q || ''); e.preventDefault(); return; }
    if (act === 'x-chat-close') { closeChat(); return; }
    if (act === 'x-close-chat') {
      /* 채팅 카드로 레시피를 열 때 — 앱의 주소 규칙(setHash + 기록)으로 옮긴다 */
      e.preventDefault();
      var href = el.getAttribute('href') || '';
      if (href.indexOf('#') === 0 && S.setHash && S.route) {
        /* v2.9.7 · 2026-12-21 — 대표님 지시 "뒤로 백하면 항상 왔던 길로"
           채팅 시트 기록 한 칸은 그대로 남겨 두고(chat: 1), 레시피 화면을 새 한 칸으로 쌓는다.
           뒤로가기로 돌아오면 보던 챗 시트가 다시 열린다. */
        ovKeepState('chat', 1);
        ovKeepState('bh', location.hash || '#ai');   /* 2026-12-27 · 돌아올 때 되돌릴 주소(#ai) — setHash 가 이 기록의 주소를 레시피로 바꿔 버리기 때문 */
        S.setHash(href);
        S.route();
        if (S.ovDrop) S.ovDrop('chat');
        closeChat(true);
        if (S.pushNav) S.pushNav();
      } else {
        closeChat();
      }
      return;
    }
    if (act === 'x-chat-send2') {
      var i2 = document.getElementById('xChatInput2');
      var v2 = i2 ? i2.value.trim() : '';
      if (!v2) { toast('질문을 적어 주세요'); return; }
      i2.value = '';
      askAI(v2); return;
    }
    if (act === 'x-dl') {
      e.preventDefault();
      var rr = S.byId(el.dataset.id) || (S.pubById ? S.pubById(el.dataset.id) : null);
      if (rr) openDownload(rr);
      else toast('레시피를 찾지 못했어요');
      return;
    }
    if (act === 'x-recipe-share') {
      e.preventDefault();
      var rr2 = S.byId(el.dataset.id) || (S.pubById ? S.pubById(el.dataset.id) : null);
      if (rr2) shareRecipe(rr2);
      else toast('레시피를 찾지 못했어요');
      return;
    }
    if (act === 'x-dl-close') { closeDownload(); return; }
    if (act === 'x-dl-save') { saveCanvas(); return; }
    if (act === 'x-dl-share') { shareCanvas(); return; }
    if (act === 'x-cal-open') { openCalendar(); return; }
    if (act === 'x-cal-close') { closeCalendar(); return; }
    if (act === 'x-cal-prev') { X.calM--; if (X.calM < 0) { X.calM = 11; X.calY--; } var ndp = new Date(X.calY, X.calM + 1, 0).getDate(); if (X.calSel > ndp) X.calSel = ndp; renderCalendar(); return; }
    if (act === 'x-cal-next') { X.calM++; if (X.calM > 11) { X.calM = 0; X.calY++; } var ndn = new Date(X.calY, X.calM + 1, 0).getDate(); if (X.calSel > ndn) X.calSel = ndn; renderCalendar(); return; }
    if (act === 'x-cal-day') { X.calSel = Number(el.dataset.day) || X.calSel; renderCalendar(); return; }
    if (act === 'x-cal-today') { var d0 = new Date(); X.calY = d0.getFullYear(); X.calM = d0.getMonth(); X.calSel = d0.getDate(); renderCalendar(); return; }
    if (act === 'x-cal-dish') {
      var ridc = el.dataset.id;
      if (!ridc || !S.byId || !S.byId(ridc)) return;
      /* v2.9.7 · 2026-12-21 — 대표님 지시: 달력에서 요리를 열고 뒤로가기 → 달력(그 달 그대로)으로
         달력 기록 한 칸에 '그 달'을 적어 두고, 레시피 화면은 새 한 칸으로 쌓는다. */
      var cst = { y: X.calY, m: X.calM, sel: X.calSel };
      closeCalendar(true);
      if (S.ovDrop) S.ovDrop('cal');
      ovKeepState('cal', cst);
      ovKeepState('bh', location.hash || '#home');   /* 2026-12-27 · 돌아올 때 되돌릴 주소(달력을 열었던 화면) */
      if (S.setHash) S.setHash('#r/' + ridc);
      if (S.route) S.route();
      if (S.pushNav) S.pushNav();
      return;
    }
    if (act === 'x-house-join') {
      var hh = houseCode();
      hh.members = hh.members || [];
      if (!hh.members.some(function (m) { return m.name === el.dataset.name; })) {
        hh.members.push({ name: el.dataset.name, code: el.dataset.code, t: Date.now() });
      }
      save();
      if (S.route) S.route('');
      if (S.setHash) S.setHash('#share');
      if (S.route) S.route();
      toast('우리 집에 초대를 받았어요'); return;
    }
  }, false);

  /* ── 사진 선택·공유 ─────────────────────────────────────── */
  function pickPhoto() {
    var inp = document.getElementById('xPhotoInput');
    if (!inp) {
      inp = document.createElement('input');
      inp.type = 'file';
      inp.accept = 'image/*';
      inp.id = 'xPhotoInput';
      inp.style.display = 'none';
      document.body.appendChild(inp);
      inp.addEventListener('change', function () {
        var f = inp.files && inp.files[0];
        inp.value = '';
        if (!f) return;
        shrinkImage(f, 800, 0.7, function (url) {
          var list = photos();
          list.unshift({ src: url, t: Date.now(), note: '' });
          if (savePhotos(list)) {
            toast('사진을 올렸어요');
            if (S.route) S.route(true);
          }
        });
      });
    }
    inp.click();
  }
  /* 2026-12-24 · 레시피 상세 [공유하기] (3합 비법 버튼 자리) — 3대 앱 공용 공유 시트(BDShare)
     카톡 노란 버튼 → 이 레시피 카드(사진+문구+[레시피 보러가기] 버튼 → 누르면 앱의 이 레시피가 열림) · 사진 보내기 · 링크 복사 · 사진 저장 */
  function shareRecipe(r) {
    var rname = r.name || r.shortName || '레시피';
    var links = recipeShareLinks(r, (S.state && S.state.servings && S.state.servings[r.id]), 'photo');
    var link = links.direct;
    var img = '';
    try { img = r.image ? new URL(r.image, location.href).href : ''; } catch (e) { img = ''; }
    var desc = (r.time ? r.time + '분 · ' : '') + (r.category ? r.category + ' · ' : '') + '삼둥3합 한 끼 레시피';
    if (!window.BDShare) {
      shareText(rname + ' 레시피예요 · 삼둥3합\n' + link, rname, { link: link, buttonTitle: '레시피 보러가기' });
      return;
    }
    function getFile() {
      if (!img) return Promise.resolve(null);
      return fetch(img).then(function (res) { if (!res.ok) throw new Error('img'); return res.blob(); })
        .then(function (b) { return new File([b], '삼둥3합_' + String(r.id) + '.jpg', { type: b.type || 'image/jpeg' }); });
    }
    window.BDShare.open({
      title: '레시피 공유하기',
      sub: rname + ' · 삼둥3합',
      accent: '#F1592A',
      link: link,
      card: { title: rname + ' · 삼둥3합', description: desc, link: link, buttonLink: link, buttonTitle: '삼둥3합 레시피 보기', imageUrl: r.image ? new URL(r.image, RECIPE_SHARE_ROOT).href : RECIPE_SHARE_ROOT + 'assets/images/og-share.png?v=2911' },
      getFile: getFile,
      saveName: '삼둥3합_' + String(r.id) + '_레시피.jpg',
      saveLabel: '사진 저장',
      saveSub: '요리 사진을 다운로드에 저장해요',
      photoLabel: '사진으로 보내기',
      photoSub: '휴대폰 공유창(카톡·문자·인스타)에 요리 사진으로 보내요',
      photoTitle: rname + ' · 삼둥3합',
      photoText: rname + ' 레시피예요 · ' + link,
      toast: toast
    });
  }
  function shareImage(src, text) {
    if (window.BDShare) {
      window.BDShare.open({
        title: '공유하기',
        sub: '내가 만든 요리 사진 · 삼둥3합',
        accent: '#F1592A',
        link: baseUrl(),
        card: {
          title: '오늘 만든 요리예요 · 삼둥3합',
          description: text || '오늘 만든 요리 사진',
          link: baseUrl(),
          buttonTitle: '삼둥3합 열기',
          imageUrl: ogUrl()
        },
        getFile: function () {
          return fetch(src).then(function (r) { return r.blob(); }).then(function (b) {
            return new File([b], '삼둥3합-요리.jpg', { type: b.type || 'image/jpeg' });
          });
        },
        photoLabel: '사진으로 보내기',
        photoSub: '휴대폰 공유창(카톡·문자·인스타)에 사진으로 보내요',
        photoTitle: '오늘 만든 요리예요 · 삼둥3합',
        photoText: (text || '오늘 만든 요리예요 · 삼둥3합') + '\n' + baseUrl(),
        toast: toast
      });
      return;
    }
    function run(dataUrl) {
      fetch(dataUrl).then(function (r) { return r.blob(); }).then(function (b) {
        var f = new File([b], '삼둥3합-요리.jpg', { type: 'image/jpeg' });
        if (navigator.canShare && navigator.canShare({ files: [f] })) {
          navigator.share({ files: [f], text: text }).catch(function () { });
        } else {
          var a = document.createElement('a');
          a.href = dataUrl; a.download = '삼둥3합-요리.jpg';
          document.body.appendChild(a); a.click(); document.body.removeChild(a);
          toast('사진을 저장했어요 · 카톡에 붙여넣으세요');
        }
      }).catch(function () { toast('공유할 수 없는 환경이에요'); });
    }
    if (src.charAt(0) === 'd') run(src);
    else fetch(src).then(function (r) { return r.blob(); }).then(function (b) {
      var fr = new FileReader();
      fr.onload = function () { run(fr.result); };
      fr.readAsDataURL(b);
    }).catch(function () { toast('사진을 읽지 못했어요'); });
  }

  /* ── 글쓰기 시트 ────────────────────────────────────────── */
  function sheetBox(id, html) {
    ovOpen('box:' + id, function () { closeBox(id); });
    var s = document.getElementById(id);
    if (s) { s.hidden = false; var b = s.querySelector('.x-sheetbody'); if (b) b.innerHTML = html; return s; }
    s = document.createElement('div');
    s.className = 'sheet x-sheet';
    s.id = id;
    s.hidden = false;
    s.innerHTML = '<div class="sheet__panel x-sheetpanel" role="dialog" aria-modal="true">' +
      '<div class="sheet__grip"></div><div class="x-sheetbody">' + html + '</div></div>';
    document.body.appendChild(s);
    return s;
  }
  function closeBox(id) {
    var s = document.getElementById(id);
    if (s) s.hidden = true;
    ovClose('box:' + id);
  }

  var PENDING_IMG = '';
  function openCompose() {
    PENDING_IMG = '';
    var html =
      '<div class="x-sheethead"><b>수다방에 글쓰기</b><button class="x-round" type="button" data-act="x-sheet-close" data-id="xCompose" aria-label="닫기">' + IC.close + '</button></div>' +
      '<div class="x-fchips x-catpick">' + TALK_CATS.map(function (c, i) {
        return '<button class="x-fchip' + (i === 0 ? ' is-on' : '') + '" type="button" data-act="x-cat" data-cat="' + c + '">' + c + '</button>';
      }).join('') + '</div>' +
      '<textarea id="xComposeText" rows="4" maxlength="500" placeholder="오늘 만든 요리, 요리 고민, 궁금한 점을 적어 주세요."></textarea>' +
      '<div class="x-compose__img" id="xComposeImg"></div>' +
      '<div class="x-compose__acts"><button class="x-btn" type="button" data-act="x-compose-photo">' + IC.camera + '사진</button>' +
        '<button class="x-btn x-btn--main" type="button" data-act="x-compose-post">올리기</button></div>' +
      '<p class="x-hint">글은 이 기기에 저장돼요. 자랑하고 싶으면 글의 <b>카톡</b> 버튼으로 보내세요.</p>';
    var s = sheetBox('xCompose', html);
    var t = document.getElementById('xComposeText');
    if (t) setTimeout(function () { t.focus(); }, 150);
    return s;
  }
  function openEmojiPicker(pid) {
    var html = '<div class="x-sheethead"><b>삼둥이 이모티콘</b><button class="x-round" type="button" data-act="x-sheet-close" data-id="xEmoji" aria-label="닫기">' + IC.close + '</button></div>' +
      '<div class="x-emopick">' + EMO.map(function (e) {
        return '<button type="button" data-act="x-emo" data-e="' + e[0] + '" data-p="' + pid + '" aria-label="' + esc(e[1]) + '"><img src="' + EMO_URL + e[0] + '.webp" alt="' + esc(e[1]) + '" loading="lazy" /></button>';
      }).join('') + '</div>';
    sheetBox('xEmoji', html);
  }
  function openComment(pid) {
    var p = talkFind(pid);
    var list = (p && p.comments) || [];
    var html = '<div class="x-sheethead"><b>댓글 ' + list.length + '</b><button class="x-round" type="button" data-act="x-sheet-close" data-id="xCmt" aria-label="닫기">' + IC.close + '</button></div>' +
      '<ul class="x-cmts x-cmts--box">' + (list.length ? list.map(function (c) { return '<li><b>' + esc(c.who || '나') + '</b> ' + esc(c.text) + '</li>'; }).join('') : '<li class="x-note">첫 댓글을 남겨 보세요.</li>') + '</ul>' +
      '<div class="x-sendbar"><input id="xCmtIn" type="text" maxlength="200" placeholder="댓글 남기기" aria-label="댓글" />' +
        '<button type="button" data-act="x-cmt-send" data-p="' + pid + '" aria-label="보내기">' + IC.send + '</button></div>';
    var s = sheetBox('xCmt', html);
    var i = document.getElementById('xCmtIn');
    if (i) {
      i.dataset.p = pid;
      i.onkeydown = function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); addComment(pid); } };
      setTimeout(function () { i.focus(); }, 150);
    }
    return s;
  }
  function addComment(pid) {
    var i = document.getElementById('xCmtIn');
    var v = i ? i.value.trim() : '';
    if (!v) return;
    var p = talkFind(pid);
    if (!p) return;
    (p.comments = p.comments || []).push({ who: (houseCode().me || '나'), text: v, t: Date.now() });
    save();
    i.value = '';
    openComment(pid);
    if (S.route) S.route(true);
    toast('댓글을 남겼어요');
  }

  /* 시트 안 버튼 처리 */
  document.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target.closest('[data-act]') : null;
    if (!el) return;
    var a = el.dataset.act;
    if (a === 'x-sheet-close') { closeBox(el.dataset.id); return; }
    if (a === 'x-cat') {
      el.parentNode.querySelectorAll('.x-fchip').forEach(function (b) { b.classList.remove('is-on'); });
      el.classList.add('is-on');
      return;
    }
    if (a === 'x-compose-photo') {
      var inp = document.getElementById('xComposeFile');
      if (!inp) {
        inp = document.createElement('input');
        inp.type = 'file'; inp.accept = 'image/*'; inp.id = 'xComposeFile'; inp.style.display = 'none';
        document.body.appendChild(inp);
        inp.addEventListener('change', function () {
          var f = inp.files && inp.files[0];
          inp.value = '';
          if (!f) return;
          shrinkImage(f, 900, 0.72, function (url) {
            PENDING_IMG = url;
            var box = document.getElementById('xComposeImg');
            if (box) box.innerHTML = '<img src="' + url + '" alt="올릴 사진" /><button type="button" data-act="x-compose-del">' + IC.close + '</button>';
          });
        });
      }
      inp.click(); return;
    }
    if (a === 'x-compose-del') {
      PENDING_IMG = '';
      var b2 = document.getElementById('xComposeImg'); if (b2) b2.innerHTML = '';
      return;
    }
    if (a === 'x-compose-post') {
      var t = document.getElementById('xComposeText');
      var v = t ? t.value.trim() : '';
      if (!v && !PENDING_IMG) { toast('글을 적거나 사진을 올려 주세요'); return; }
      var catEl = document.querySelector('.x-catpick .x-fchip.is-on');
      var h = houseCode();
      var emoPick = (X.composeEmo || 'e01');
      (store.talk = store.talk || []).unshift({
        id: 'p' + Date.now(), cat: catEl ? catEl.dataset.cat : '수다',
        who: h.me || '나', emo: emoPick, text: v, img: PENDING_IMG || '',
        t: Date.now(), like: 0, byMe: true, react: {}, comments: []
      });
      save();
      PENDING_IMG = '';
      closeBox('xCompose');
      if (S.route) S.route(true);
      toast('수다방에 올렸어요');
      return;
    }
    if (a === 'x-emo') {
      var p = talkFind(el.dataset.p);
      if (p) {
        p.react = p.react || {};
        p.react[el.dataset.e] = (p.react[el.dataset.e] || 0) + 1;
        save();
        closeBox('xEmoji');
        if (S.route) S.route(true);
        toast('이모티콘을 남겼어요');
      }
      return;
    }
    if (a === 'x-cmt-send') { addComment(el.dataset.p); return; }
  }, false);

  /* ESC 로 시트 닫기 */
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    closeChat();
    if (X.calOpen) closeCalendar();
    ['xDlSheet', 'xCompose', 'xEmoji', 'xCmt'].forEach(closeBox);
  });

  /* ── ⑦ 오늘의 요리 달력 — 한 달 가정식 식단표 (v2.9.7 · 2026-12-21) ──── */
  var CAL_W = ['일', '월', '화', '수', '목', '금', '토'];
  function calInit() {
    var d=new Date(),monthKey=d.getFullYear()+'-'+d.getMonth();
    if(X.calY==null || (X.calHomeMonth && X.calHomeMonth!==monthKey)){
      X.calY=d.getFullYear(); X.calM=d.getMonth(); X.calSel=d.getDate();
    }
    X.calHomeMonth=monthKey;
  }
  /* v2.9.8 · 2026-12-21 — 달마다 제철·명절 식단(mealPlan.months) + 그 날 명절상(holidays/annual) */
  function calMeal(y, m, dd) {
    if (S.mealForDate) return S.mealForDate(new Date(y, m, dd));
    var ds = (S.DATA && S.DATA.mealPlan && S.DATA.mealPlan.days) || [];
    return ds.length ? ds[(dd - 1) % ds.length] : null;
  }
  function calTheme(m) {
    var mp = S.DATA && S.DATA.mealPlan;
    return (mp && mp.themes && mp.themes[String(m + 1)]) || '';
  }
  function calRow(obj) {
    if (!obj) return '';
    var t = obj.t || '';
    if (obj.id && S.byId && S.byId(obj.id)) return '<button class="x-cal__dish" type="button" data-act="x-cal-dish" data-id="' + esc(obj.id) + '">' + esc(t) + '</button>';
    return '<span class="x-cal__dish is-plain">' + esc(t) + '</span>';
  }
  /* 승인받은 흰색 한달 달력: 달력 7열, 2주 단위 구분, 식재료 큰글자. */
  var CAL_SUFFIX = ['짜글이','냉국','된장찌개','김치찌개','된장국','장조림','찌개','볶음탕','볶음','불고기','갈비찜','스테이크','주물럭','겉절이','나물','무침','조림','장아찌','전골','통닭','구이','김치','디저트','치킨','죽','국','탕','찜','전','딥','트리'];
  function calName(t) {
    if(t.length<=4) return '<span class="x-cal__name">'+esc(t)+'</span>';
    var head='',tail='';
    for(var i=0;i<CAL_SUFFIX.length;i++){
      var suffix=CAL_SUFFIX[i];
      if(t.endsWith(suffix)&&t.length>suffix.length&&t.length-suffix.length<=4&&suffix.length<=4){head=t.slice(0,-suffix.length);tail=suffix;break;}
    }
    if(!head){var split=Math.ceil(t.length/2);head=t.slice(0,split);tail=t.slice(split);}
    return '<span class="x-cal__name">'+esc(head)+'</span><small class="x-cal__suffix">'+esc(tail)+'</small>';
  }
  function renderCalendar() {
    calInit();
    var sheet=document.getElementById('xCalSheet');
    if(!sheet)return;
    var y=X.calY,m=X.calM,today=new Date(),isThisMonth=today.getFullYear()===y&&today.getMonth()===m;
    var first=new Date(y,m,1).getDay(),nd=new Date(y,m+1,0).getDate(),weeks=Math.ceil((first+nd)/7);
    var cells=[];
    for(var i=0;i<first;i++)cells.push('<span class="x-cal__c is-empty" aria-hidden="true"></span>');
    for(var dd=1;dd<=nd;dd++){
      var meal=calMeal(y,m,dd),dow=new Date(y,m,dd).getDay();
      var cls='x-cal__c'+(isThisMonth&&dd===today.getDate()?' is-today':'')+(dow===0?' is-sun':dow===6?' is-sat':'');
      var hol=meal&&meal.holiday?'<i class="x-cal__hol">'+esc(meal.holiday)+'</i>':'';
      var alld=[];
      if(meal){
        if(meal.guk)alld.push({o:meal.guk,k:'g'});
        if(meal.main)alld.push({o:meal.main,k:'m'});
        (meal.banchan||[]).forEach(function(x){alld.push({o:x,k:'b'});});
      }
      var inner=alld.map(function(it){
        var o=it.o,t=o.t||'';
        if(o.id&&S.byId&&S.byId(o.id))return '<button class="x-cal__d is-'+it.k+'" type="button" data-act="x-cal-dish" data-id="'+esc(o.id)+'" aria-label="'+esc(t)+' 레시피 열기">'+calName(t)+'</button>';
        return '<span class="x-cal__d is-'+it.k+' is-plain">'+calName(t)+'</span>';
      }).join('');
      cells.push('<div class="'+cls+'" role="group" aria-label="'+(m+1)+'월 '+dd+'일'+(meal&&meal.holiday?' '+esc(meal.holiday):'')+' 식단"><div class="x-cal__datehead"><b>'+dd+'</b>'+hol+'</div>'+inner+'</div>');
    }
    while(cells.length<weeks*7)cells.push('<span class="x-cal__c is-empty" aria-hidden="true"></span>');
    var groups='';
    for(var wk=0;wk<weeks;wk+=2){
      var count=Math.min(2,weeks-wk), title=(wk+1)+(count===2?'–'+(wk+2):'')+'주차';
      groups+='<section class="x-cal__month-group" style="--rows:'+count+'"><h3 class="x-cal__group-label">'+title+'</h3>'+
        (wk===0?'<div class="x-cal__wk">'+CAL_W.map(function(w,i){return '<span'+(i===0?' class="is-sun"':i===6?' class="is-sat"':'')+'>'+w+'</span>';}).join('')+'</div>':'')+
        '<div class="x-cal__grid" style="grid-template-rows:repeat('+count+',minmax(0,1fr))">'+cells.slice(wk*7,(wk+count)*7).join('')+'</div></section>';
      if(wk===0&&weeks>2)groups+='<div class="x-cal__badge x-cal__month-badge" role="note"><span aria-hidden="true">!</span>음식을 누르면 레시피가 나와요</div>';
    }
    var specials=S.seasonSpecials?S.seasonSpecials(m+1):[];
    var seasonal=specials.length?'<section class="x-cal__season"><div class="x-cal__season-head"><h3>'+(m+1)+'월 특별 음식</h3><span>'+(m===11?'크리스마스 추천':'이달의 제철·절기')+'</span></div><div class="x-cal__season-grid">'+specials.map(function(o){
      return '<button type="button" class="x-cal__season-card" data-act="x-cal-dish" data-id="'+esc(o.id)+'" aria-label="'+esc(o.t)+' 레시피 열기"><img src="'+esc(o.image)+'" alt=""><b>'+esc(o.t)+'</b></button>';
    }).join('')+'</div></section>':'';
    sheet.classList.add('x-cal-wrap--month');
    sheet.innerHTML='<div class="x-cal x-cal--month" style="--weeks:'+weeks+'" data-weeks="'+weeks+'" role="dialog" aria-modal="true" aria-labelledby="xCalTitle">'+
      '<div class="x-cal__top"><button class="x-cal__x" type="button" data-act="x-cal-close" aria-label="닫기">'+IC.close+'</button><h2 id="xCalTitle">'+y+'. '+(m+1)+'월 가정식 식단표</h2><div class="x-cal__nav"><button type="button" data-act="x-cal-prev" aria-label="이전 달">‹</button><button type="button" data-act="x-cal-next" aria-label="다음 달">›</button></div></div>'+
      groups+seasonal+(isThisMonth?'':'<button class="x-cal__today" type="button" data-act="x-cal-today">오늘로 돌아가기</button>')+'</div>';
    sheet.scrollTop=0;
  }
  function openCalendar(opts) {
    var sheet = document.getElementById('xCalSheet');
    if (!sheet) {
      sheet = document.createElement('div');
      sheet.id = 'xCalSheet'; sheet.className = 'x-cal-wrap'; sheet.hidden = true;
      document.body.appendChild(sheet);
      sheet.addEventListener('click', function (e) { if (e.target === sheet) closeCalendar(); });
    }
    if (opts && opts.restore && opts.cal) {
      /* v2.9.7 · 2026-12-21 — 레시피에서 '뒤로' 돌아왔다: 보던 달·선택 그대로 다시 띄운다 */
      X.calY = opts.cal.y; X.calM = opts.cal.m; X.calSel = opts.cal.sel;
    } else {
      calInit();
    }
    renderCalendar();
    sheet.hidden = false;
    X.calOpen = true;
    if (opts && opts.restore) ovAdopt('cal', closeCalendar);
    else ovOpen('cal', closeCalendar);
  }
  function closeCalendar(silent) {
    var el = document.getElementById('xCalSheet');
    if (el) el.hidden = true;
    X.calOpen = false;
    if (!silent) ovClose('cal');
  }

  /* 공개 API */
  window.S3X = {
    handles: handles, view: view, title: titleOf, onRoute: onRoute,
    actionRow: actionRow, homeBlocks: homeBlocks, downloadBtn: downloadBtn,
    openChat: openChat, reopenChat: reopenChat, isPinned: isPinned, channels: CH, openCalendar: openCalendar,
    _ing: ingLines, _build: buildCard,
    renderShareCard: function (r) { return ensureFonts().then(function () { return buildCard(r); }); }
  };

  /* Dedicated read-only share viewer uses the same high-res recipe renderer, not app UI. */
  if (window.S3_SHARE_VIEWER) return;
  /* 첫 화면에서 바로 쓸 수 있게 준비 */
  data();
  /* app.js 는 이 파일보다 먼저 실행되므로, 새 화면 주소로 바로 들어온 경우 한 번 더 그린다 */
  (function () {
    var h = (location.hash || '').slice(1);
    if (h && handles(h) && window.S3HAP && window.S3HAP.route) {
      window.S3HAP.route();
    }
  })();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountFab);
  else mountFab();
})();
