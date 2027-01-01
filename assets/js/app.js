/* ══════════════════════════════════════════════════════════════
   삼둥3합 · app.js  (v2.7.3)
   집밥 레시피 큐레이션 앱 — 공개 영상으로 만든 비공식 레시피 모음
   (채널 이름은 원본 영상을 가리키는 용도로만 쓰고, 사진·로고는 쓰지 않는다)
   + 공개 레시피 아카이브(식약처 조리식품 레시피 DB) + 없는 요리 영상 바로찾기
   + v1.2: 외국 요리 한국어 번역, 상세 화면 원스크린(스크롤 없이 한눈에)
   ══════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  const DATA = window.APP_DATA || { meta: {}, people: {}, recipes: [] };
  const SNACK_WRAP = {"id":"chicken-snack-wrap","name":"치킨스낵랩","dish":"치킨스낵랩","aka":"치킨 스낵랩 치킨랩 또띠아랩","category":"간식","cats":["간식"],"tagline":"5개 기준","intro":"","rank":99999,"baseServings":5,"image":"assets/images/chicken-snack-wrap-recipe.png","recipeSheet":true,"recipeAlt":"치킨스낵랩, 5개 기준. 재료: 치킨텐더 5개, 또띠아 5장, 양상추 1/4통, 토마토 1개, 양파 1/2개, 슬라이스치즈 5장. 소스: 계량스푼 1T=15ml, 마요네즈 3T, 허니머스타드 2T, 홀그레인머스타드 1T, 알룰로스 1T. 1. 치킨텐더를 에어프라이어에 바삭하게 굽는다. 2. 양파는 채썰어 찬물에 10분 담가 매운맛을 빼고 물기를 제거한다. 3. 토마토는 얇게 썬다. 4. 소스 재료를 모두 섞어 소스를 만든다. 5. 또띠아를 살짝 구워 따뜻하게 데운다. 6. 또띠아에 소스를 바르고 양상추, 양파, 토마토, 치킨텐더, 슬라이스치즈를 올린다. 7. 양옆을 접어 돌돌 말아주면 완성!","ingredients":{"main":[{"n":"치킨텐더","q":5,"u":"개"},{"n":"또띠아","q":5,"u":"장"},{"n":"양상추","q":0.25,"u":"통"},{"n":"토마토","q":1,"u":"개"},{"n":"양파","q":0.5,"u":"개"},{"n":"슬라이스치즈","q":5,"u":"장"}],"sauce":[{"n":"마요네즈","q":3,"u":"큰술"},{"n":"허니머스타드","q":2,"u":"큰술"},{"n":"홀그레인머스타드","q":1,"u":"큰술"},{"n":"알룰로스","q":1,"u":"큰술"}]},"steps":[{"title":"치킨텐더를 에어프라이어에 바삭하게 굽는다.","desc":"치킨텐더를 에어프라이어에 바삭하게 굽는다.","timer":null},{"title":"양파는 채썰어 찬물에 10분 담가 매운맛을 빼고 물기를 제거한다.","desc":"양파는 채썰어 찬물에 10분 담가 매운맛을 빼고 물기를 제거한다.","timer":600},{"title":"토마토는 얇게 썬다.","desc":"토마토는 얇게 썬다.","timer":null},{"title":"소스 재료를 모두 섞어 소스를 만든다.","desc":"소스 재료를 모두 섞어 소스를 만든다.","timer":null},{"title":"또띠아를 살짝 구워 따뜻하게 데운다.","desc":"또띠아를 살짝 구워 따뜻하게 데운다.","timer":null},{"title":"또띠아에 소스를 바르고 양상추, 양파, 토마토, 치킨텐더, 슬라이스치즈를 올린다.","desc":"또띠아에 소스를 바르고 양상추, 양파, 토마토, 치킨텐더, 슬라이스치즈를 올린다.","timer":null},{"title":"양옆을 접어 돌돌 말아주면 완성!","desc":"양옆을 접어 돌돌 말아주면 완성!","timer":null}]};
  const RECIPES = (DATA.recipes || []).concat(SNACK_WRAP);
  /* v2.3.0 · 상위 요리 '조리 과정' 짧은 영상(무음 자동재생 MP4) — tools/build_cook_videos.py 가 만든다 */
  const COOK = (DATA.cookVideos && DATA.cookVideos.items) || {};
  const PERSON_ORDER = ['chuchu', 'eonam', 'ttakdaki'];   // 공식 3합
  const REF_ORDER = ['okjubu'];                            // 참고 영상(공식 아님)
  let CFG = window.__AFFILIATE__ || { items: {}, disclosure: '', tv: {}, program: {} };

  /* v2.6.2 카테고리 순서 — 윗줄 6개 · 아랫줄 6개 (6열 × 2줄)
     전상숙 님 지시(실제 화면 60069)대로 1 메인요리 · 2 밥 · 3 국 · 4 찌개 · 5 반찬 · 6 면 /
     7 비법소스 · 8 김치 · 9 디저트 · 10 베이커리 · 11 세계요리 · 12 꿀팁.
     v2.6.3 · 8번 '파티' 자리를 '김치'로 바꾸고, 파티 음식은 전부 디저트로 옮겼다. */
  const CATS_MAIN = [
    { id: '메인요리', label: '메인요리' },
    { id: '밥', label: '밥' },
    { id: '국', label: '국' },
    { id: '찌개', label: '찌개' },
    { id: '반찬', label: '반찬' },
    { id: '면', label: '면' }
  ];
  const CATS_SUB = [
    { id: '샐러드', label: '샐러드' },
    { id: '비법소스', label: '비법소스' },
    { id: '김치', label: '김치' },
    { id: '디저트', label: '디저트' },
    { id: '베이커리', label: '베이커리' },
    { id: '세계요리', label: '세계요리' },
    { id: '꿀팁', label: '꿀팁' }
  ];
  const CATS = CATS_MAIN.concat(CATS_SUB, { id: '간식', label: '간식' });
  /* v2.6.3 · 디저트 안의 소분류 — 명절·성탄 음식 (레시피의 party 값으로 거른다) */
  const DESSERT_SUBS = [
    { id: '설', label: '설 음식' },
    { id: '추석', label: '추석 음식' },
    { id: '크리스마스', label: '크리스마스 음식' }
  ];
  // 세계 요리는 '작게' — 큰 탭으로 세우지 않고 보조 칩으로만
  const WORLD = [
    { id: '중식', label: '중식' },
    { id: '일식', label: '일식' },
    { id: '양식', label: '양식' },
    { id: '기타', label: '기타' }
  ];
  /* v2.1.0 · 정렬 네 가지 — 칩을 누르면 아래 시트에서 고른다 */
  const SORTS = ['추천 순', '최신 순', '시간 짧은 순', '가나다 순'];
  const SORT_HINT = {
    '추천 순': '많이 찾는 요리부터',
    '최신 순': '새로 넣은 요리부터',
    '시간 짧은 순': '빨리 끝나는 요리부터',
    '가나다 순': '이름 순서대로'
  };

  /* ── 고지 문구 (한 곳에서 관리) ─────────────────────────── */
  const NOTICE = {
    short: '공개 영상을 정리한 비공식 앱 · 각 채널과 제휴 관계 없음',
    full: '본 앱은 앱에 소개한 요리 채널 · 방송사와 제휴하거나 공식 승인을 받은 앱이 아닙니다. 공개된 유튜브 영상과 공개 자료를 정리해 안내하는 비공식 큐레이션 앱이며, 채널 이름 · 영상의 권리는 각 채널과 제작자에게 있습니다. 앱은 채널 프로필 사진 · 로고를 쓰지 않고 글자로만 채널을 가리킵니다.',
    tip: '재료 비율과 순서는 공개된 영상에서 다룬 방식을 참고해 재구성한 것이며, 원작자의 공식 레시피와 다를 수 있습니다.',
    shopPic: '상품 사진은 상품을 알아보기 쉽게 만든 연출 이미지이며, 실제 상품과 다를 수 있습니다.'
  };

  /* ── 아이콘 ─────────────────────────────────────────────── */
  const I = {
    search: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="m6 6 12 12M18 6 6 18"/></svg>',
    clock: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v4.2l2.6 1.6"/></svg>',
    heart: '<svg viewBox="0 0 24 24"><path d="M12 20.2S4.4 15.6 4.4 10.6A4.4 4.4 0 0 1 12 7.8a4.4 4.4 0 0 1 7.6 2.8c0 5-7.6 9.6-7.6 9.6Z"/></svg>',
    spark: '<svg viewBox="0 0 24 24"><path d="M12 3.5 13.9 9l5.6 1.9-5.6 1.9L12 18.5l-1.9-5.7L4.5 10.9 10.1 9 12 3.5Z"/></svg>',
    arrow: '<svg viewBox="0 0 24 24"><path d="M5 12h13M13 6.5 18.5 12 13 17.5"/></svg>',
    back: '<svg viewBox="0 0 24 24"><path d="M15 5.5 8.5 12 15 18.5"/></svg>',
    plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
    minus: '<svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg>',
    cart: '<svg viewBox="0 0 24 24"><path d="M6 8h12l-1.2 11.2a1 1 0 0 1-1 .8H8.2a1 1 0 0 1-1-.8L6 8Z"/><path d="M9.2 8V6.6a2.8 2.8 0 0 1 5.6 0V8"/></svg>',
    timer: '<svg viewBox="0 0 24 24"><circle cx="12" cy="13" r="7"/><path d="M12 9.5V13l2.4 1.5M9.5 3h5"/></svg>',
    play: '<svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg>',
    leaf: '<svg viewBox="0 0 24 24"><path d="M5 19c0-7 4.5-12 14-13 0 8.5-5 13-12 13"/><path d="M9 15c1.8-2.4 4-4 7-5"/></svg>',
    check: '<svg viewBox="0 0 24 24"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
    trash: '<svg viewBox="0 0 24 24"><path d="M5.5 7h13M9.5 7V5.5h5V7M7 7l.8 12h8.4L17 7"/></svg>',
    copy: '<svg viewBox="0 0 24 24"><rect x="9" y="9" width="11" height="11" rx="2"/><path d="M15 6.5V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h1.5"/></svg>',
    pot: '<svg viewBox="0 0 24 24"><path d="M4 10h16v5a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z"/><path d="M3 10h18M8 6.5c0-1 1-1.4 1-2.5M12 6.5c0-1 1-1.4 1-2.5M16 6.5c0-1 1-1.4 1-2.5"/></svg>',
    bag: '<svg viewBox="0 0 24 24"><path d="M6 8h12l-1 12H7L6 8Z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg>',
    tag: '<svg viewBox="0 0 24 24"><path d="M4 11.4V5.6A1.6 1.6 0 0 1 5.6 4h5.8c.4 0 .8.2 1.1.5l6.9 6.9a1.6 1.6 0 0 1 0 2.2l-5.6 5.6a1.6 1.6 0 0 1-2.2 0L4.5 12.5A1.6 1.6 0 0 1 4 11.4Z"/><circle cx="8.7" cy="8.7" r="1.35"/></svg>',
    grid: '<svg viewBox="0 0 24 24"><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg>',
    meat: '<svg viewBox="0 0 24 24"><path d="M15.5 4.5a5 5 0 0 1 3.9 8.1c-1.6 2-4.9 2.4-6.7 2.2l-3 3a2.5 2.5 0 0 1-3.5-3.5l3-3c-.2-1.8.2-5.1 2.2-6.7a5 5 0 0 1 4.1.9Z"/><circle cx="16.5" cy="9" r="1.4"/></svg>',
    bowl: '<svg viewBox="0 0 24 24"><path d="M4 11h16a8 8 0 0 1-8 8 8 8 0 0 1-8-8Z"/><path d="M4 11a8 8 0 0 1 16 0"/><path d="M9 4.5c0 1-.8 1.4-.8 2.2M13 4.5c0 1-.8 1.4-.8 2.2"/></svg>',
    /* 2026-12-24 · 홈 첫 버튼 '전체' → '샐러드' (다른 버튼과 같은 계열의 라인 아이콘) */
    salad: '<svg viewBox="0 0 24 24"><path d="M4 11.5h16a8 8 0 0 1-16 0Z"/><path d="M8.2 10.8c-.7-2.3.2-4.3 2.5-5.6 1 1.8.8 4.1-.9 5.6"/><path d="M12.6 10.6c.3-2.3 1.8-3.9 4.1-4.2.3 2.1-1.2 4-3.6 4.5"/><circle cx="12" cy="15" r="1.1"/></svg>',
    noodle: '<svg viewBox="0 0 24 24"><path d="M4 11h16a8 8 0 0 1-8 8 8 8 0 0 1-8-8Z"/><path d="M8 11V7.5M12 11V6.5M16 11V7.5"/></svg>',
    rice: '<svg viewBox="0 0 24 24"><path d="M4 12h16a8 8 0 0 1-8 8 8 8 0 0 1-8-8Z"/><path d="M7.5 12c0-3 2-5 4.5-5s4.5 2 4.5 5"/><path d="M12 3.5v1.5"/></svg>',
    plate: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/></svg>',
    globe: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M4 12h16M12 4c2.2 2.2 3.3 5 3.3 8S14.2 17.8 12 20c-2.2-2.2-3.3-5-3.3-8S9.8 6.2 12 4Z"/></svg>',
    empty: '<svg viewBox="0 0 24 24"><path d="M4 9h16v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2z"/><path d="M4 9a8 8 0 0 1 16 0"/><path d="M9 4v2M15 4v2"/></svg>',
    kimchi: '<svg viewBox="0 0 24 24"><path d="M5.5 9.5h13l-1.1 9.2a2 2 0 0 1-2 1.8H8.6a2 2 0 0 1-2-1.8z"/><path d="M5.5 9.5c0-2 2.9-3.6 6.5-3.6s6.5 1.6 6.5 3.6"/><path d="M9 12.6c1.4-1.1 2.6-1.1 4 0 1.4 1.1 2.6 1.1 3.6.2M9.4 16.4c1.4-1.1 2.6-1.1 4 0"/></svg>',
    cake: '<svg viewBox="0 0 24 24"><path d="M4.5 13.5h15v5.5a1 1 0 0 1-1 1h-13a1 1 0 0 1-1-1z"/><path d="M4.5 13.5c1.8 1.6 3.2 1.6 5 0 1.8 1.6 3.2 1.6 5 0 1.8 1.6 3.2 1.6 5 0"/><path d="M12 9.5v4M12 4.5v2.2"/></svg>',
    sauce: '<svg viewBox="0 0 24 24"><path d="M9 4.5h6v3l1.6 3.2a5 5 0 0 1 .4 2V19a1.5 1.5 0 0 1-1.5 1.5h-7A1.5 1.5 0 0 1 7 19v-6.3a5 5 0 0 1 .4-2L9 7.5z"/><path d="M8.2 13.2h7.6"/></svg>',
    party: '<svg viewBox="0 0 24 24"><path d="M4 20l5.5-14 8.5 8.5z"/><path d="M14.5 4.5c1-1.2 2.4-1.6 3.6-1 1.2.6 1.7 2 1.3 3.4"/><path d="M18.2 10.5l2.3-.2M16.5 7.8l1.7-1.6"/></svg>',
    bakery: '<svg viewBox="0 0 24 24"><path d="M4 12c0-3 2.7-5.5 8-5.5s8 2.5 8 5.5-3.6 4-8 4-8-1-8-4z"/><path d="M8.5 12v4.5M12 12v4.8M15.5 12v4.5"/><path d="M4 16.5c0 2 3.6 3 8 3s8-1 8-3"/></svg>',
    tip: '<svg viewBox="0 0 24 24"><path d="M12 3.5a6 6 0 0 1 3.6 10.9c-.6.5-.9 1.1-.9 1.8v.8h-5.4v-.8c0-.7-.3-1.3-.9-1.8A6 6 0 0 1 12 3.5Z"/><path d="M9.8 20.5h4.4"/></svg>',
    short: '<svg viewBox="0 0 24 24"><rect x="6.5" y="2.8" width="11" height="18.4" rx="3"/><path d="M10.5 8.6v6.8l5-3.4z"/></svg>',

    /* v2.7.7 · 상세 상단 '다운로드' 버튼 (한 장 레시피 저장) */
    down: '<svg viewBox="0 0 24 24"><path d="M12 4.2v10.4"/><path d="m7.6 10.6 4.4 4.4 4.4-4.4"/><path d="M5 19.4h14"/></svg>',
    /* 2026-12-24 · 상세 2번째 버튼 '공유하기' (3합 비법 버튼 자리) — 점 3개 연결 공유 스티커 */
    share: '<svg viewBox="0 0 24 24"><circle cx="18" cy="5" r="2.6"/><circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="19" r="2.6"/><path d="M8.35 10.7l7.3-4.4M8.35 13.3l7.3 4.4"/></svg>'
  };
  const CAT_ICON = {
    '전체': I.plate, '세계요리': I.globe, '메인요리': I.meat, '국': I.pot, '밥': I.rice, '반찬': I.bowl,
    '디저트': I.cake, '찌개': I.pot, '면': I.noodle, '비법소스': I.sauce, '김치': I.kimchi,
    '베이커리': I.bakery, '꿀팁': I.tip,
    '고기': I.meat, '국·찌개': I.pot, '면·분식': I.noodle, '밥·덮밥·간식': I.rice
  };

  /* ══ v2.7.1 · 겹쳐 열리는 화면(모달·시트)의 뒤로가기 통일 ══════════
     전상숙 님 지시(#16199) — "모든 화면은 보고 나서 뒤로가기를 누르면 한 칸만 닫혀야 하고,
     앱 밖으로 나가 버리면 안 된다. 레시피 저장 화면에서도 나가 버렸다."
     · 모달을 열 때마다 history 한 칸을 쌓는다(pushState).
     · 뒤로가기(popstate)는 그 한 칸을 되돌리며 '맨 위 모달 하나만' 닫는다.
     · X·배경·ESC 로 닫을 때도 history.back() 으로 그 한 칸을 함께 지워 기록이 꼬이지 않는다. */
  const OV = [];
  let ovByCode = false;
  let ovQuiet = false;   /* route() 때문에 어쩔 수 없이 닫을 때는 history 를 건드리지 않는다 */
  function ovOpen(name, closeFn) {
    for (let i = 0; i < OV.length; i++) if (OV[i].name === name) return;
    OV.push({ name: name, close: closeFn });
    try { history.pushState({ s3: 'ov', n: OV.length }, '', location.href); } catch (e) { }
  }
  function ovClose(name) {
    let i = -1;
    for (let k = OV.length - 1; k >= 0; k--) { if (OV[k].name === name) { i = k; break; } }
    if (i < 0) return;
    const wasTop = (i === OV.length - 1);
    OV.splice(i, 1);
    if (wasTop && !ovQuiet && history.state && history.state.s3 === 'ov') {
      ovByCode = true;
      try { history.back(); } catch (e) { ovByCode = false; }
    }
  }
  function ovIsOpen(name) {
    for (let i = 0; i < OV.length; i++) if (OV[i].name === name) return true;
    return false;
  }
  function ovCloseAll() {
    while (OV.length) {
      const top = OV.pop();
      try { top.close(); } catch (e) { }
    }
  }
  function ovNames() { const a = []; OV.forEach(function (o) { a.push(o.name); }); return a; }
  /* 모달 안에서 다른 화면으로 넘어갈 때(예: 챗봇 카드 → 레시피)
     지금 모달 기록을 '화면' 기록으로 바꿔 두면 뒤로가기 한 칸이 어긋나지 않는다. */
  function ovDrop(name) {
    for (let k = OV.length - 1; k >= 0; k--) if (OV[k].name === name) { OV.splice(k, 1); break; }
  }
  function ovMarkScreen() {
    if (history.state && history.state.s3 === 'ov') {
      try { history.replaceState({ s3: 'st', st: snap() }, '', location.href); } catch (e) { }
    }
  }
  /* v2.9.7 · 2026-12-21 대표님 지시 — "뒤로 백하면 항상 왔던 길로"
     달력·챗 시트 위에서 레시피를 열면, 그 시트의 기록 한 칸은 그대로 남겨 두고
     어떤 시트였는지(달력은 그 달, 챗은 대화)를 기록에 적어 둔다. 레시피 화면은 새 한 칸으로 쌓는다.
     뒤로가기(popstate)로 그 기록에 돌아오면 시트를 그 상태 그대로 다시 띄운다. */
  function ovKeepState(key, val) {
    if (!history.state || history.state.s3 !== 'ov') return;
    const st = Object.assign({}, history.state);
    st[key] = val;
    try { history.replaceState(st, '', location.href); } catch (e) { }
  }
  /* 이미 돌아온 시트 기록 위에 겹침 스택만 다시 올린다 — history 는 새로 쌓지 않는다 */
  function ovAdopt(name, closeFn) {
    for (let i = 0; i < OV.length; i++) if (OV[i].name === name) return;
    OV.push({ name: name, close: closeFn });
  }

  /* ── 저장소 ─────────────────────────────────────────────── */
  const KEY = 's3hap.v1';
  const store = { fav: [], recent: [], shop: [], memo: '', scale: 'normal', bgm: '' };
  // 장보기 → 쌈둥하우스 인포크링크(식재료 모음). 앱·PWA 어디서나 같은 주소로 연다.
  const SHOP_URL = 'https://link.inpock.co.kr/pstk3';
  function loadStore() {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) Object.assign(store, JSON.parse(raw));
    } catch (e) { }
    if (!Array.isArray(store.fav)) store.fav = [];
    if (!Array.isArray(store.recent)) store.recent = [];
    if (!Array.isArray(store.shop)) store.shop = [];
    if (typeof store.bgm !== 'string') store.bgm = '';
  }
  let saveTimer = null;
  function saveStore() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () {
      try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { }
    }, 120);
  }

  /* ── 공개 레시피 아카이브(지연 로드) ─────────────────────── */
  const PUB = { loaded: false, loading: false, recipes: [], meta: null, error: false };
  /* v2.4.1 · 공개 레시피 사진표 (data/pub_photos.json). 없으면 분류 대표 사진으로 대신한다. */
  const PUBPH = { loaded: false, map: {}, approx: {} };
  const PUB_PAGE = 24;
  function loadPublic() {
    if (PUB.loaded || PUB.loading) return;
    PUB.loading = true;
    fetch('data/public_recipes.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.recipes) { PUB.error = true; PUB.loading = false; return; }
        PUB.recipes = d.recipes;
        PUB.meta = d.meta;
        PUB.loaded = true;
        PUB.loading = false;
        route(true);
        loadPubPhotos();
      })
      .catch(function () { PUB.error = true; PUB.loading = false; });
  }
  /* v2.4.1 · 공개 레시피 완성 사진표 — tools/pub_photos.py 가 만든다 */
  function loadPubPhotos() {
    if (PUBPH.loaded) return;
    PUBPH.loaded = true;
    fetch('data/pub_photos.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.map) return;
        PUBPH.map = d.map;
        (d.approx || []).forEach(function (id) { PUBPH.approx[id] = 1; });
        if (location.hash.indexOf('#p/') === 0) route(true);
      })
      .catch(function () { });
  }
  function pubById(id) {
    for (let i = 0; i < PUB.recipes.length; i++) if (PUB.recipes[i].id === id) return PUB.recipes[i];
    return null;
  }
  function pubCountry(r) {
    return r.country === '동남아·기타' ? '기타' : r.country;
  }
  function pubCount(country) {
    return PUB.recipes.filter(function (r) { return pubCountry(r) === country; }).length;
  }

  /* ── 상태 ───────────────────────────────────────────────── */
  const state = {
    q: '',
    cat: '전체',
    party: null,
    fast: false,
    sort: '추천 순',
    world: null,        // null=한식 중심, '중식'|'일식'|'양식'|'기타'
    theme: null,        // v2.9.11 · 홈 상황별 가로 테마 줄 필터 ('fast'|'lunch'|'soup')
    page: 1,
    spage: 1,
    detailId: null,
    servings: {}
  };

  const $ = function (sel, root) { return (root || document).querySelector(sel); };
  const $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  const esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  };
  const byId = function (id) {
    for (let i = 0; i < RECIPES.length; i++) if (RECIPES[i].id === id) return RECIPES[i];
    return null;
  };

  /* ── 수량 계산 ──────────────────────────────────────────── */
  // 0.33개, 66.67g 같은 지저분한 소수 대신 단위에 맞춰 깔끔하게 보여 준다.
  const COUNT_UNITS = ['개', '모', '대', '쪽', '장', '마리', '봉', '캔', '알', '토막', '뿌리', '컵', '인분', '줄기', '팩', 'L', '공기', '줌'];
  const FRACTIONS = [[0.25, '1/4'], [1 / 3, '1/3'], [0.5, '1/2'], [2 / 3, '2/3'], [0.75, '3/4']];

  function fmtQty(v, unit) {
    const u = unit || '';
    if (u === 'g' || u === 'ml' || u === 'mL') {
      const n = v >= 100 ? Math.round(v / 10) * 10 : Math.max(5, Math.round(v / 5) * 5);
      return n + u;
    }
    if (u === '큰술' || u === '작은술') {
      const n = Math.round(v * 2) / 2;              // 0.5 단위
      if (n < 0.5) return '약간';
      // 큰술 → T, 작은술 → t (레시피 표기 그대로, 짧게)
      return (Number.isInteger(n) ? n : n.toFixed(1)) + (u === '큰술' ? 'T' : 't');
    }
    if (COUNT_UNITS.indexOf(u) > -1) {
      if (Math.abs(v - Math.round(v)) < 0.08) return Math.round(v) + u;
      let best = FRACTIONS[0], diff = 9;
      FRACTIONS.forEach(function (f) {
        const d = Math.abs(v - f[0]);
        if (d < diff) { diff = d; best = f; }
      });
      if (Math.abs(v - 1) < 0.1) return '1' + u;
      return best[1] + u;
    }
    // 그 밖의 단위(줌·공기·L 등)는 수치 뒤에 단위를 붙인다
    if (Math.abs(v - Math.round(v)) < 0.08) return String(Math.round(v)) + u;
    return String(Math.round(v * 10) / 10) + u;
  }

  function qtyText(item, base, servings) {
    if (item.verifiedQuantity && window.S3CH && window.S3CH.verifiedQty) {
      const q = window.S3CH.verifiedQty(item, base, servings);
      return q.num + q.unit;
    }
    if (item.q == null) return item.u || '약간';
    const v = servings === base ? item.q : item.q * servings / base;
    const out = fmtQty(v, item.u);
    if (out === '약간') return '약간';
    return out;
  }

  /* ── 검색 ───────────────────────────────────────────────── */
  function tokens() {
    return state.q.trim().toLowerCase().split(/[\s,]+/).filter(Boolean);
  }
  function haystack(r) {
    const ing = [].concat(r.ingredients.main || [], r.ingredients.sauce || []).map(function (x) { return x.n; }).join(' ');
    return (r.name + ' ' + (r.aka || '') + ' ' + r.tagline + ' ' + r.intro + ' ' + r.category + ' ' + (r.cats || []).join(' ') + ' ' + (r.party || []).join(' ') + ' ' + ing).toLowerCase();
  }
  function pubHay(r) {
    return (r.name + ' ' + (r.kind || '') + ' ' + (r.method || '') + ' ' + (r.ingredients || []).join(' ') + ' ' + (r.tags || []).join(' ')).toLowerCase();
  }
  function listRecipes() {
    const tk = tokens();
    /* v2.9.11 · 홈 상황별 가로 테마 줄에서 들어온 목록 (검색 중에는 테마를 풀고 전체에서 찾는다) */
    let themeOrder = null;
    if (state.theme && !tk.length) {
      const th = themeById(state.theme);
      if (th) {
        themeOrder = {};
        themeRecipes(th).forEach(function (r, i) { themeOrder[r.id] = i; });
      }
    }
    let out = RECIPES.filter(function (r) {
      if (themeOrder && themeOrder[r.id] === undefined) return false;
      if (state.cat !== '전체' && (r.cats || []).indexOf(state.cat) === -1) return false;
      if (r === SNACK_WRAP && state.cat === '전체' && tk.length === 1 && tk[0] === '치킨') return false;
      if (state.cat === '디저트' && state.party && (r.party || []).indexOf(state.party) === -1) return false;
      if (state.fast && r.time > 20) return false;
      if (tk.length) {
        const hay = haystack(r);
        for (let i = 0; i < tk.length; i++) if (hay.indexOf(tk[i]) === -1) return false;
      }
      return true;
    });
    if (tk.length) {
      out = out.map(function (r) {
        const hay = haystack(r);
        let score = 0;
        tk.forEach(function (t) {
          if (r.name.toLowerCase().indexOf(t) > -1) score += 3;
          else if (r.aka && r.aka.toLowerCase().indexOf(t) > -1) score += 2;
          if (hay.indexOf(t) > -1) score += 1;
        });
        return { r: r, s: score };
      }).sort(function (a, b) { return b.s - a.s || a.r.rank - b.r.rank; }).map(function (x) { return x.r; });
    } else if (state.sort === '시간 짧은 순') {
      out = out.slice().sort(function (a, b) { return a.time - b.time || a.rank - b.rank; });
    } else if (state.sort === '최신 순') {
      /* v2.1.0 · 최신순 — 새로 넣은 레시피가 맨 위.
         레시피를 넣을 때마다 rank 를 크게 매겨 왔으므로 rank 가 큰 쪽이 나중에 들어온 요리다.
         (인스타 릴스 6종·바이럴 신메뉴처럼 최근에 추가한 것이 가장 위에 온다) */
      out = out.slice().sort(function (a, b) {
        return (b.rank || 0) - (a.rank || 0) || String(a.name).localeCompare(String(b.name), 'ko');
      });
    } else if (state.sort === '가나다 순') {
      out = out.slice().sort(function (a, b) { return a.name.localeCompare(b.name, 'ko'); });
    } else {
      out = out.slice().sort(function (a, b) {
        /* v2.9.11 · 테마 목록은 가로 테마 줄과 같은 순서(시안 앞줄 → 추천 순)로 */
        if (themeOrder) return themeOrder[a.id] - themeOrder[b.id];
        /* v2.6.3 · 디저트 '전체' 에서는 진짜 디저트(디저트가 첫 분류)를 먼저,
           명절·파티 음식(잡채·갈비찜처럼 다른 분류에서 온 요리)은 뒤에 둔다. */
        if (state.cat === '디저트') {
          const sa = (a.cats || [])[0] === '디저트' ? 0 : 1;
          const sb = (b.cats || [])[0] === '디저트' ? 0 : 1;
          if (sa !== sb) return sa - sb;
        }
        return a.rank - b.rank;
      });
    }
    return out;
  }
  function searchPublic(limit) {
    const tk = tokens();
    if (!tk.length || !PUB.loaded) return [];
    const out = [];
    for (let i = 0; i < PUB.recipes.length; i++) {
      const r = PUB.recipes[i];
      const hay = pubHay(r);
      let ok = true, score = 0;
      for (let j = 0; j < tk.length; j++) {
        const at = hay.indexOf(tk[j]);
        if (at === -1) { ok = false; break; }
        if (r.name.toLowerCase().indexOf(tk[j]) > -1) score += 3;
      }
      if (ok) out.push({ r: r, s: score });
      if (out.length > 400) break;
    }
    return out.sort(function (a, b) { return b.s - a.s; }).slice(0, limit || 60).map(function (x) { return x.r; });
  }
  // 공개 레시피를 카테고리 낱말로 대강 묶어 3합 레시피 아래에 이어 보여 준다
  var CAT_HINT = {
    '고기': /(고기|닭|돼지|소고기|쇠고기|삼겹|갈비|불고기|치킨|스테이크|함박|탕수육|까스|볶음)/,
    '국·찌개': /(국|찌개|탕|스프|수프|전골|샤브)/,
    '반찬': /(나물|무침|조림|볶음|장아찌|젓갈|전$|구이|찜)/,
    '면·분식': /(면|국수|떡|라면|파스타|냉면|만두|우동|칼국수)/,
    '밥·덮밥·간식': /(밥|덮밥|볶음밥|죽|김밥|전|토스트|샌드위치|팬케이크)/,
    '메인요리': /(고기|닭|돼지|소고기|갈비|불고기|치킨|스테이크|함박|탕수육|까스|볶음|구이|조림|찜|오리|생선|연어|갈치|조기|삼치|참치|새우|해물|곱창|닭발|폭립|동파육)/,
    '면': /(면|국수|라면|파스타|우동|냉면|칼국수|수제비|쫄면|라볶이|짜장|스파게티)/,
    '국': /(국|탕|스프|수프|전골|샤브)/,
    '밥': /(밥|덮밥|볶음밥|죽|김밥)/,
    '찌개': /(찌개|전골)/,
    '디저트': /(케이크|쿠키|빵|타르트|푸딩|디저트|파이|도넛|아이스크림|화채|떡|약과)/,
    '베이커리': /(빵|쿠키|스콘|타르트|파이|도넛|마들렌|케이크)/,
    '비법소스': /(소스|양념|장|간장|드레싱)/,
    '샐러드': /(샐러드|보울)/,
    '김치': /(김치|겉절이|깍두기|동치미|물김치|갓김치|파김치)/
  };
  function pubHayText(r) {
    return [r.name, (r.ingredients || []).join(' '), r.kind || '', r.method || '', (r.tags || []).join(' ')].join(' ').toLowerCase();
  }
  function publicByCat(cat, page, per) {
    const re = CAT_HINT[cat];
    const arr = PUB.recipes.filter(function (r) {
      if (!re) return true;
      return re.test(pubHayText(r));
    });
    const end = (page || 1) * (per || PUB_PAGE);
    return { items: arr.slice(0, end), total: arr.length };
  }
  function allCount() {
    return RECIPES.length + (PUB.loaded ? PUB.recipes.length : 0);
  }

  function publicList(country, page, per) {
    const arr = PUB.recipes.filter(function (r) { return pubCountry(r) === country; });
    const end = (page || 1) * (per || PUB_PAGE);
    // '더 보기'는 누적: 앞 페이지를 그대로 두고 아래에 이어 붙인다
    return { items: arr.slice(0, end), total: arr.length };
  }
  /* v2.5.0 · 세계요리 = 한식이 아닌 공개 레시피(중식·일식·양식·동남아) */
  function publicWorld(page, per) {
    const arr = PUB.recipes.filter(function (r) { return pubCountry(r) !== '한식'; });
    const end = (page || 1) * (per || PUB_PAGE);
    return { items: arr.slice(0, end), total: arr.length };
  }
  // 3합 레시피에 없는 요리인지 (이름이 겹치지 않으면 '영상으로 바로' 카드를 띄운다)
  function nameHit() {
    const q = state.q.trim().toLowerCase();
    if (!q) return true;
    return RECIPES.some(function (r) { return r.name.toLowerCase().indexOf(q) > -1 || (r.aka || '').toLowerCase().indexOf(q) > -1; });
  }

  /* ── 공통 조각 ──────────────────────────────────────────── */
  /* v1.7 · 카드 제목을 사진 위 POP 배너로 (윗줄=후킹 꾸밈말 크게, 아랫줄=요리명 작게) */
  function popTitle(r) {
    /* v2.5.0 · 레시피마다 정해 둔 바이럴 별명(hook) + 요리명 배지 */
    if (r.hook) return { hook: String(r.hook), dish: String(r.dish || '') };
    const name = String(r.name || '').trim();
    const aka = String(r.aka || '').split(/\s+/).filter(Boolean);
    let dish = '';
    for (let i = 0; i < aka.length; i++) {
      if (aka[i].length >= 2 && name.indexOf(aka[i]) > -1) { dish = aka[i]; break; }
    }
    if (!dish) {
      // aka 가 없으면 이름의 마지막 낱말을 요리명으로 본다 (예: '불향 제육볶음' → '제육볶음')
      const w = name.replace(/[!?~]+$/g, '').split(/\s+/);
      if (w.length > 1) dish = w[w.length - 1];
    }
    let hook = name;
    if (dish && name.indexOf(dish) > -1) {
      hook = name.replace(dish, ' ').replace(/[!?~·,\-|]+\s*$/g, '').replace(/^[\s!?~·,]+/g, '').replace(/\s+/g, ' ').trim();
    }
    if (!hook) hook = r.tagline || '';
    if (!dish) { hook = name; }
    return { hook: hook, dish: dish };
  }

  /* v2.7.1 · 3열 컴팩트 카드 — 사진 + 요리명 + 시간·난이도 (사진 위 큰 글씨 오버레이 없음)
     전상숙 님이 가리킨 3열 카드와 같은 형태. 찜 하트는 우상단에 작게. */
  function cardHTML(r, sauce) {
    const on = store.fav.indexOf(r.id) > -1;
    const pt = popTitle(r);
    /* 제목: 짧은 요리명은 그대로, 긴 후킹 이름은 요리명(dish)만 — 3열 카드에서 두 줄 안에 들어오게 */
    const title = (String(r.name).length <= 13 ? r.name : (pt.dish || r.name));
    /* v2.9.5 · 비법소스(#60418 ⑤) — 사진 위에 어떤 소스인지 썸네일처럼 굵게.
       list.map(cardHTML) 처럼 두 번째 인자로 인덱스가 들어오는 자리가 있어
       '=== true' 로만 켜도록 한다. */
    const isSauce = sauce === true;
    const over = isSauce ? (pt.dish || title) : '';
    return (
      '<div class="card' + (isSauce ? ' card--sauce' : '') + '">' +
        '<a class="card__img' + (isSauce ? ' card__img--sauce' : '') + '" href="#r/' + r.id + '" aria-label="' + esc(r.name) + ' 레시피 열기">' +
          '<img src="' + r.image + '" alt="' + esc(r.name) + '" loading="lazy" decoding="async" />' +
          (over ? '<span class="sauce__nm">' + esc(over) + '</span>' : '') +
        '</a>' +
        '<button class="card__fav' + (on ? ' is-on' : '') + '" type="button" data-act="fav" data-id="' + r.id + '" aria-label="' + esc(r.name) + ' 찜하기" aria-pressed="' + on + '">' + I.heart + '</button>' +
        '<a class="card__body" href="#r/' + r.id + '">' +
          '<b class="card__name">' + esc(title) + '</b>' +
          '<span class="card__meta">' + (r.recipeSheet ? esc(r.tagline) : r.time + '분 <i>·</i> ' + esc(r.difficulty)) + '</span>' +
        '</a>' +
      '</div>'
    );
  }

  function emptyHTML(title, sub) {
    return '<div class="empty">' + I.empty + '<p>' + esc(title) + '</p><span>' + esc(sub) + '</span></div>';
  }

  // 공개 레시피는 사진 없이 작은 타일 + 한 줄 목록으로 (가볍고 빠르게)
  function pubRow(r) {
    const ch = (r.name || '?').trim().charAt(0);
    const tone = (r.country === '한식' ? 'han' : r.country === '중식' ? 'cn' : r.country === '일식' ? 'jp' : r.country === '양식' ? 'eu' : 'etc');
    const bits = [];
    if (r.kind) bits.push(r.kind);
    if (r.method) bits.push(r.method);
    if (r.kcal) bits.push(String(r.kcal).replace(/[^0-9.]/g, '') + 'kcal');
    return '<a class="prow" href="#p/' + r.id + '">' +
      '<span class="prow__tile is-' + tone + '">' + esc(ch) + '</span>' +
      '<span class="prow__body"><strong>' + esc(r.name) + '</strong><em>' + esc(bits.join(' · ')) + '</em></span>' +
      '<span class="prow__go">' + I.arrow + '</span></a>';
  }

  /* 검색 결과가 없을 때 — 채널·사람 이름 없이 원본영상만 안내한다 */
  const WATCH_LABEL = ['원본 영상 ①', '원본 영상 ②', '원본 영상 ③'];
  function watchCard(q, compact) {
    const rows = PERSON_ORDER.map(function (k, i) {
      return '<a class="video-row" href="' + esc(searchUrl(k, q)) + '" target="_blank" rel="noopener noreferrer">' +
        '<span class="video-row__ava" style="background:#6E6A63">' + (i + 1) + '</span>' +
        '<span class="video-row__body"><span class="video-row__who">' + WATCH_LABEL[i] + '<span class="badge">유튜브 검색</span></span>' +
        '<span class="video-row__title">‘' + esc(q) + '’ 영상 바로 보기</span></span>' +
        '<span class="video-row__play">' + I.play + '</span></a>';
    }).join('');
    const tv = CFG.tv || {};
    const tvRow = tv.url ? '<a class="video-row" href="' + esc(tv.url) + '" target="_blank" rel="noopener noreferrer">' +
      '<span class="video-row__ava" style="background:#E5342B">' + esc((tv.name || '삼둥3합').charAt(0)) + '</span>' +
      '<span class="video-row__body"><span class="video-row__who">' + esc(tv.name || '삼둥3합') + '<span class="badge">채널</span></span>' +
      '<span class="video-row__title">' + esc(tv.name || '삼둥3합') + '에서 요리 영상 보기</span></span>' +
      '<span class="video-row__play">' + I.play + '</span></a>' : '';
    return '<div class="watchcard' + (compact ? ' watchcard--compact' : '') + '">' +
      '<div class="watchcard__head"><span class="watchcard__ico">' + I.play + '</span>' +
        '<div><strong>‘' + esc(q) + '’ 원본영상 바로 보기</strong>' +
        '<em>없는 요리도 유튜브에서 바로 찾아 드려요</em></div></div>' +
      '<div class="videos">' + rows + tvRow + '</div>' +
      '<p class="note-line">검색 결과가 새 창에서 열립니다. 영상이 없으면 그 채널의 다른 요리를 보여 줍니다.</p>' +
      '</div>';
  }

  function watchStrip(q) {
    const chips = PERSON_ORDER.map(function (k, i) {
      return '<a class="wlink" href="' + esc(searchUrl(k, q)) + '" target="_blank" rel="noopener noreferrer" style="--c:#6E6A63">' +
        '<i></i>' + WATCH_LABEL[i] + I.arrow + '</a>';
    }).join('');
    return '<div class="watchstrip"><p>' + I.play + '‘' + esc(q) + '’ 원본 영상으로 바로 보기</p><div class="wlinks">' + chips + '</div></div>';
  }

  function searchUrl(person, q) {
    if (person === 'eonam') return 'https://www.youtube.com/results?search_query=' + encodeURIComponent(q + ' 레시피');
    if (person === 'chuchu') return 'https://www.youtube.com/@chuchu_cook/search?query=' + encodeURIComponent(q);
    if (person === 'ttakdaki') return 'https://www.youtube.com/@1mincook/search?query=' + encodeURIComponent(q);
    return 'https://www.youtube.com/results?search_query=' + encodeURIComponent(q + ' 레시피');
  }

  /* ── 화면: 둘러보기 ─────────────────────────────────────── */
  /* ── 세쌍둥이 캐릭터 (직접 그린 그림 느낌으로 배치) ──────── */
  /* 요리 성격에 맞는 세쌍둥이 이모티콘 (v1.7 · 20종) */
  function stickerFor(r) {
    if (!r) return 's16';
    const ing = (r.ingredients && (r.ingredients.main || []).concat(r.ingredients.sauce || []).map(function (x) { return x.n || ''; }).join(' ')) || '';
    const all = [r.name, r.tagline, r.category, ing, r.intro].join(' ');
    if (/떡볶이|마라|매운|청양|닭볶음탕|불닭|짬뽕|고추장/.test(all)) return 's04';
    if (/치킨|닭|통닭|허니콤보/.test(all)) return 's05';
    if (/볶음|볶기|볶아|철판|구이|팬/.test(all)) return 's06';
    if (/찌개|탕|국|사골|육개장|스프/.test(all)) return 's07';
    if (/국수|면|라면|파스타|우동|냉면|칼국수/.test(all)) return 's08';
    if (/밥|덮밥|김밥|죽/.test(all)) return 's02';
    return 's16';
  }

  /* 세쌍둥이 3명을 각각 다른 박자로 움직이게 (한 장 통째로 흔들지 않는다) */
  function trioLayers(set, cls) {
    // 한 그림을 잘라 흔들면 팔·어깨가 찢어져 보인다 → 한 장 그대로, 아주 살짝만.
    // 세쌍둥이가 다정하게 붙어 있는 한 컷 (자르지 않는다 → 찢어짐·잔상 없음)
    const src = (set === 'b1') ? 'assets/images/stickers/b1.webp' : 'assets/images/stickers/b1.webp';
    return '<span class="trio3 ' + (cls || '') + '"><img class="stk" src="' + src + '" alt="" loading="lazy" /></span>';
  }

  /* v1.7.1 · 상세 하단 큰 버튼 (각각 따로 배치 가능)
     c6 = 대박!!, c7 = 특가다!! — 새 시트 누끼(글씨 제거·잔상 0) */
  function bigBtnVideo() {
    return '<div class="bigacts" role="group" aria-label="원본영상 바로 가기">' +
      '<button class="bigbtn bigbtn--video" type="button" data-act="jump" data-to="secVideos" data-open="1">' +
        '<span class="bigbtn__txt"><b>원본영상</b><span>영상 4개 모아 보기</span></span>' +
        '<span class="bigbtn__art"><img class="stk stk--bob" src="assets/images/stickers/c6.webp" alt="대박!" loading="lazy" /></span>' +
      '</button></div>';
  }
  function bigBtnShop() {
    return '<div class="bigacts" role="group" aria-label="최저가 구매 바로 가기">' +
      '<button class="bigbtn bigbtn--shop" type="button" data-act="jump" data-to="secShop">' +
        '<span class="bigbtn__txt"><b>최저가 구매</b><span>추천 상품 4개 보기</span></span>' +
        '<span class="bigbtn__art"><img class="stk stk--wiggle" src="assets/images/stickers/c7.webp" alt="특가다!" loading="lazy" /></span>' +
      '</button></div>';
  }
  function bigActions(r, videoCount) { return bigBtnShop() + bigBtnVideo(); }

  function trioBanner(kind, r) {
    if (kind === 'home') {
      return '<div class="trio trio--home">' +
        '<div class="trio__copy"><p class="trio__eyebrow">세쌍둥이의 부엌</p><strong>오늘 뭐 먹지?</strong>' +
        '<p class="trio__sub">공개된 집밥 비법에서 골라 보세요</p></div>' +
        '<div class="trio__pic"><img class="stk" src="assets/images/stickers/b2.webp" alt="세쌍둥이가 다정하게 웃고 있는 그림" loading="lazy" /></div>' +
        '</div>';
    }
    if (kind === 'detail') {
      return '<div class="trio trio--eatsign">' +
        trioLayers(/떡볶이|마라|매운|청양|불닭|짬뽕|고추장/ .test([r && r.name, r && r.tagline].join(' ')) ? 's04' : 's05') +
        '<div class="trio__copy"><strong>맛있게 먹자!</strong><p class="trio__sub">오늘 한 끼, 수고했어요.</p></div>' +
        '</div>';
    }
    const filled = kind === 'shop-filled';
    return '<div class="trio trio--shop">' +
      '<div class="trio__copy"><strong>' + (filled ? '장보기 완료!' : '장보러 가 볼까요?') + '</strong>' +
      '<p class="trio__sub">' + (filled ? '장바구니 들고 세쌍둥이가<br>기다리고 있어요.' : '레시피에서 재료를 담으면<br>여기에 차꼭차꼭 모여요.') + '</p></div>' +
      trioLayers('s13') +
      '</div>';
  }

  /* ── 주방 꿀팁 카드 (음식이 아니라 요령 모음) ───────────── */
  const TIPS = DATA.tips || [];
  /* v2.4.0 · 꿀팁도 다른 카테고리처럼 2열 썸네일 카드 → 누르면 그 꿀팁 카드뉴스가 열린다 */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  /* v2.9.5 · 대표님 지시(#60418 ④) — 썸네일 위 검정 필름(어두운 그라데이션)을 모두 걷어냈다.
     사진은 밝고 쨍하게 그대로 보이고, 꿀팁 이름은 사진 아래 깨끗한 흰 영역에 적는다. */
  function tipsGrid() {
    if (!TIPS.length) return '<p class="note-line">꿀팁을 불러오는 중이에요.</p>';
    const cards = TIPS.map(function (t, i) {
      const title = String(t.title || '');
      return '<div class="card card--tip">' +
        '<button class="card__img tip__ph" type="button" data-act="tipcard" data-i="' + i + '" aria-label="' + esc(title) + ' 꿀팁 열기">' +
          '<img src="' + esc(t.image || 'assets/images/jeyuk.jpg') + '" alt="" loading="lazy" decoding="async" />' +
          '<span class="tip__no" aria-hidden="true">' + pad2(i + 1) + '</span>' +
        '</button>' +
        '<div class="tip__b">' +
          '<span class="tip__tag">' + esc(t.tag || '꿀팁') + '</span>' +
          '<b class="tip__t">' + esc(title) + '</b>' +
          (t.sub ? '<p class="tip__s">' + esc(t.sub) + '</p>' : '') +
        '</div>' +
      '</div>';
    }).join('');
    return '<div class="grid">' + cards + '</div>' +
      '<p class="note-line">카드를 누르면 요령이 순서대로 펼쳐집니다. 꿀팁은 여러 요리 영상에서 공통으로 쓰는 방법을 정리한 것입니다. 기름·불은 약하게 시작하세요.</p>';
  }

  /* 카드뉴스 좌우 넘김 표시(점) — 스크롤에 맞춰 현재 장을 밝힌다 */
  function bindTipsNews() {
    const box = $('[data-cn]');
    if (!box) return;
    const rail = box.querySelector('.cn__rail');
    const dots = box.querySelectorAll('.cn__dots i');
    if (!rail) return;
    let raf = 0;
    rail.addEventListener('scroll', function () {
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0;
        const card = rail.querySelector('.cn__card');
        if (!card) return;
        const step = card.offsetWidth + 10;
        const i = Math.max(0, Math.min(dots.length - 1, Math.round(rail.scrollLeft / step)));
        dots.forEach(function (d, k) { d.classList.toggle('is-on', k === i); });
      });
    }, { passive: true });
  }

  /* ── 화면: 홈 (v3 · 프로페셔널 심플 시안) ─────────────────────
     2026-12-09 전상숙 님 확정 시안(삼둥3합_프로홈_시안_v1.png) 반영:
       흰 바탕 · 모노 라인 아이콘 · 가로 카테고리 탭 · 4칸 빠른 메뉴 ·
       '오늘의 추천' 히어로 카드 · 3열 그리드.
     '집밥 비법 채널' 박스와 채널·사람 이름은 홈에서 완전히 뺐다(저작권·상표권 안전).
     검색 · 카테고리 필터 · 찜 · 장보기 · 내 레시피는 그대로 동작한다. */
  /* v2.9.7 · 2026-12-21 대표님 확정 — 홈 카테고리 6열 × 2줄(12개) 슬림 버튼 그리드.
     윗줄(중요 요리): 전체 · 메인요리 · 반찬 · 밥 · 국 · 찌개
     아랫줄(기타):    면 · 김치 · 디저트 · 세계요리 · 비법소스 · 주방꿀팁
     가로 카테고리 탭을 이 그리드 하나로 합쳤다. 클릭 동작(data-act="cat")은 그대로.
     대표님 지시(#76012) — 알록달록 스티커 대신 낮은 높이의 심플한 버튼,
     얇은 회색 테두리 + 작은 라인 아이콘, 선택된 버튼만 주황 포인트. */
  const IC_JJIGAE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 11.5h15v3.5a4 4 0 0 1-4 4h-7a4 4 0 0 1-4-4z"/><path d="M3.5 11.5h17"/><circle cx="9" cy="7.6" r="1"/><circle cx="14" cy="6.4" r="1"/></svg>';
  /* 2026-12-24 · 대표님 #89030 — 맨 앞 '전체' 버튼을 '샐러드' 버튼으로 바꾼다.
     (전체로 돌아가기는 아래 탭 홈 · 뒤로가기 그대로 동작한다.) */
  const BIG_BTNS = [
    { cat: '샐러드', label: '샐러드', ico: I.salad },
    { cat: '메인요리', label: '메인요리', ico: I.meat },
    { cat: '반찬', label: '반찬', ico: I.bowl },
    { cat: '밥', label: '밥', ico: I.rice },
    { cat: '국', label: '국', ico: I.pot },
    { cat: '찌개', label: '찌개', ico: IC_JJIGAE },
    { cat: '면', label: '면', ico: I.noodle },
    { cat: '김치', label: '김치', ico: I.kimchi },
    { cat: '디저트', label: '디저트', ico: I.cake },
    { cat: '세계요리', label: '세계요리', ico: I.globe },
    { cat: '비법소스', label: '비법소스', ico: I.sauce },
    { cat: '꿀팁', label: '주방꿀팁', ico: I.tip }
  ];
  /* '전체'는 버튼은 없지만 기본 홈 상태이므로 그리드 카테고리로 함께 둔다(기본 홈에서 가로 탭 숨김 유지) */
  const BIG_CATS = ['전체'].concat(BIG_BTNS.map(function (b) { return b.cat; }));
  const WEEKDAY = ['일', '월', '화', '수', '목', '금', '토'];

  function todayKor() {
    const d = new Date();
    return (d.getMonth() + 1) + '월 ' + d.getDate() + '일 ' + WEEKDAY[d.getDay()] + '요일';
  }

  function bigRow() {
    const cur = state.cat || '전체';
    const one = function (b) {
      const on = cur === b.cat;
      return '<button class="pcat' + (on ? ' is-on' : '') + '" type="button" data-act="cat" data-cat="' + esc(b.cat) + '" aria-label="' + esc(b.label) + ' 레시피" aria-pressed="' + on + '">' +
        '<span class="pcat__i" aria-hidden="true">' + b.ico + '</span>' +
        '<span class="pcat__l">' + esc(b.label) + '</span></button>';
    };
    return '<nav class="pcats" aria-label="카테고리">' + BIG_BTNS.map(one).join('') + '</nav>';
  }

  /* 검증된 메뉴 TOP3가 모두 있을 때에만 노출한다. 부분 조사/검색결과는 기존 표시를 유지한다.
     원본 URL은 검증된 ID의 watch 주소로 통일하고, 집계 날짜·조회수·검증 출처를 보존한다. */
  function verifiedTopThree(r) {
    const raw = r && r.verifiedTop3;
    if (!Array.isArray(raw) || raw.length !== 3) return null;
    const review = r.verifiedReview || {};
    const recipeReady = review.status === 'recipe_ready' && review.releaseBasis === 'content-first-user-approved-2026-12-29';
    const ids = new Set(), authors = new Set();
    const rows = raw.map(function (v, i) {
      if (!v || v.rank !== i + 1 || !/^[A-Za-z0-9_-]{11}$/.test(v.videoId || '') ||
          typeof v.title !== 'string' || !v.title.trim() || typeof v.author !== 'string' || !v.author.trim() ||
          !Number.isInteger(v.views) || v.views < 0 || !/^\d{4}-\d{2}-\d{2}(?:T|$)/.test(v.checkedAt || '') ||
          !Number.isFinite(Date.parse(v.checkedAt)) || !/^https:\/\//i.test(v.sourceUrl || '') || (!recipeReady && !Number.isFinite(Date.parse(v.playbackCheckedAt))) || !/^https:\/\//i.test(v.recipeEvidenceUrl || '')) return null;
      const author = String(v.creatorId || v.author).trim().replace(/\s+/g, '').toLowerCase();
      if (ids.has(v.videoId) || authors.has(author) || (i && raw[i - 1] && raw[i - 1].views < v.views)) return null;
      ids.add(v.videoId); authors.add(author);
      return { rank: i + 1, videoId: v.videoId, title: v.title, author: v.author, views: v.views,
        checkedAt: v.checkedAt, sourceUrl: v.sourceUrl, sec: Number.isFinite(v.durationSeconds) && v.durationSeconds > 0 ? v.durationSeconds : null,
        url: 'https://www.youtube.com/watch?v=' + v.videoId, type: 'yt', embeddable: v.playableInEmbed === true || Number.isFinite(Date.parse(v.playbackCheckedAt)), playbackConfirmed: Number.isFinite(Date.parse(v.playbackCheckedAt)) };
    });
    return rows.every(Boolean) ? rows : null;
  }

  function mainRecipeVideo(r) {
    const ranked = verifiedTopThree(r);
    return ranked ? ranked[0] : r.short;
  }

  /* 그 요리의 실제 유튜브 영상 주소 (없으면 채널 검색으로) */
  function ytUrlOf(r) {
    const ranked = verifiedTopThree(r);
    if (ranked) return ranked[0].url;
    const V = r.videos || {};
    const order = PERSON_ORDER.concat(REF_ORDER);
    for (let i = 0; i < order.length; i++) {
      const v = V[order[i]];
      if (v && v.url) return v.url;
    }
    return searchUrl(PERSON_ORDER[0], r.name);
  }

  /* v2.9.8 · 2026-12-21 대표님 지시(#77814) — 오늘의 요리 달력
     · 달(1~12월)마다 제철·명절 식단이 따로 있고, 설날·추석·복날·동지 같은 날은
       mealPlan.holidays(그 해 날짜) / mealPlan.annual(양력 고정일)의 명절상이 우선이다. */
  function pad2(n) { return n < 10 ? '0' + n : '' + n; }
  /* 한 끼 식품군 다양성 계획: 2021 한국인을 위한 식생활지침 참고.
     정확한 영양소/나트륨 계산이나 하루 전체 충족을 보장하지 않음. */
  const balancedMainPools={fish:['godeungeo-gui','samchi-gui','galchi-gui','jogi-gui','tuna-steak','honey-butter-salmon','garlic-butter-shrimp'],red:['bossam','sobulgogi','buchae-sal-steak','dwaeji-bulbaek','dwaeji-galbi-jjim','galbi-jjim'],poultry:['jjimdak','dakgalbi','maneul-tongdak','dakbokkeumtang','jamaica-chicken'],bean:['dubu-jorim','dubu-jjageuli'],egg:['gyeran-jjim','gyeranmari']};
  const balancedSoupMild=['kongnamul-guk','miyeokguk','gamja-guk','bukeo-guk','geundae-guk','baechu-guk','bajirak-guk','honghap-tang','miyeok-oi-naengguk','gyeran-guk','sogogi-muguk','dakgomtang'];
  const balancedSoupSeason=[['baechu-guk','bukeo-guk','honghap-tang','ugeoji-guk'],['baechu-guk','sigeumchi-doenjangguk','bukeo-guk','honghap-tang'],['naengi-doenjangguk','kongnamul-guk','geundae-guk','bajirak-guk'],['naengi-doenjangguk','geundae-guk','bajirak-guk','miyeokguk'],['auk-guk','hobak-doenjangguk','geundae-guk','miyeokguk'],['hobak-doenjangguk','geundae-guk','miyeok-oi-naengguk','kongnamul-guk'],['miyeok-oi-naengguk','jaecheop-guk','kongnamul-guk','gamja-guk'],['miyeok-oi-naengguk','jaecheop-guk','kongnamul-guk','geundae-guk'],['auk-guk','gamja-guk','kongnamul-guk','miyeokguk'],['siraegi-guk','baechu-guk','bukeo-guk','miyeokguk'],['siraegi-guk','baechu-guk','ugeoji-guk','bukeo-guk'],['baechu-guk','bukeo-guk','honghap-tang','ugeoji-guk']];
  const balancedVeg1=['sigeumchi-namul','kongnamul-muchim','gosari-namul','gaji-bokkeum','hobak-bokkeum','oi-muchim','mu-saengchae','gamjachae-bokkeum','garlic-stem-bokkeum'];
  const balancedVeg2=['miyeokjulgi-bokkeum','yeongeun-jorim','ueong-jorim','gamja-jorim','kongjaban','bomdong-geotjeori','baechu-geotjeori','albaeji-geotjeori','baek-kimchi','dongchimi','nabak-kimchi','yeolmu-kimchi','buchu-geotjeori','oi-sobagi'];
  const balancedVegSeason=[['sigeumchi-namul','mu-saengchae','ueong-jorim','yeongeun-jorim','bomdong-geotjeori','dongchimi'],['sigeumchi-namul','mu-saengchae','ueong-jorim','yeongeun-jorim','bomdong-geotjeori','dongchimi'],['sigeumchi-namul','gosari-namul','kongnamul-muchim','bomdong-geotjeori','nabak-kimchi'],['gosari-namul','garlic-stem-bokkeum','kongnamul-muchim','oi-muchim','buchu-geotjeori'],['garlic-stem-bokkeum','gosari-namul','hobak-bokkeum','oi-muchim','buchu-geotjeori'],['gamjachae-bokkeum','oi-muchim','hobak-bokkeum','gaji-bokkeum','yeolmu-kimchi'],['gamjachae-bokkeum','oi-muchim','hobak-bokkeum','gaji-bokkeum','oi-sobagi','yeolmu-kimchi'],['gaji-bokkeum','hobak-bokkeum','oi-muchim','gamjachae-bokkeum','oi-sobagi','yeolmu-kimchi'],['gaji-bokkeum','hobak-bokkeum','mu-saengchae','yeongeun-jorim','albaeji-geotjeori'],['mu-saengchae','sigeumchi-namul','ueong-jorim','yeongeun-jorim','baechu-geotjeori'],['mu-saengchae','sigeumchi-namul','ueong-jorim','yeongeun-jorim','baechu-geotjeori'],['sigeumchi-namul','mu-saengchae','ueong-jorim','yeongeun-jorim','baek-kimchi','dongchimi']];
  const balancedHighSaltMain=new Set(['dubu-jjageuli','dubu-jorim','sobulgogi','dwaeji-bulbaek','dwaeji-galbi-jjim','galbi-jjim','jjimdak','dakgalbi','dakbokkeumtang']);
  const balancedSaltyVeg=new Set(['yeongeun-jorim','ueong-jorim','gamja-jorim','kongjaban','bomdong-geotjeori','baechu-geotjeori','albaeji-geotjeori','baek-kimchi','dongchimi','nabak-kimchi','yeolmu-kimchi','buchu-geotjeori','oi-sobagi']);
  const balancedRecipes=Object.fromEntries((DATA.recipes||[]).map(r=>[r.id,r]));
  const balancedCache=new Map();
  function balancedDateKey(d){return d.getFullYear()+'-'+pad2(d.getMonth()+1)+'-'+pad2(d.getDate());}
  function balancedHoliday(d){const mp=DATA.mealPlan||{},k=balancedDateKey(d),h=(mp.holidays||{})[k]||(mp.annual||{})[k.slice(5)];return h&&(h.guk||h.main)?h:null;}
  function balancedGroup(id){for(const g of Object.keys(balancedMainPools))if(balancedMainPools[g].includes(id))return g;if(['roast-chicken','samgyetang'].includes(id))return 'poultry';if(['bulgogi-jeongol','la-galbi','hambak-steak','tteokgalbi','dwaeji-duruchigi'].includes(id))return 'red';if(['jjukkumi-bokkeum','ojingeo-bokkeum'].includes(id))return 'fish';return null;}
  function balancedWeek(start){
    const wk=balancedDateKey(start);if(balancedCache.has(wk))return balancedCache.get(wk);
    const days=Array.from({length:7},(_,i)=>new Date(start.getFullYear(),start.getMonth(),start.getDate()+i,12));
    const hols=days.map(balancedHoliday),plan=new Map(),used=new Set(),quota={fish:2,red:2,poultry:1,bean:1,egg:1};
    for(const h of hols)if(h){[h.guk,h.main,...(h.banchan||[])].forEach(x=>{if(x&&x.id)used.add(x.id)});const g=balancedGroup(h.main&&h.main.id);if(g)quota[g]--;}
    const seed=Math.floor(Date.UTC(start.getFullYear(),start.getMonth(),start.getDate())/86400000/7),pattern=['fish','red','poultry','bean','fish','red','egg'],at=(seed%7+7)%7,rotated=pattern.slice(at).concat(pattern.slice(0,at)),free=7-hols.filter(Boolean).length;
    let ordered=rotated.filter(g=>{if(quota[g]>0){quota[g]--;return true}return false});while(ordered.length<free)ordered.push(['bean','fish','poultry','egg','red'][ordered.length%5]);ordered=ordered.slice(0,free);
    function take(preferred,backup,offset,avoid){const valid=list=>[...new Set(list)].filter(id=>balancedRecipes[id]&&!used.has(id));let candidates=valid(preferred).filter(id=>!avoid||!avoid(id));if(!candidates.length)candidates=valid(backup).filter(id=>!avoid||!avoid(id));if(!candidates.length)candidates=valid([...preferred,...backup]);if(!candidates.length)return null;const id=candidates[((seed+offset)%candidates.length+candidates.length)%candidates.length],r=balancedRecipes[id];used.add(id);return {t:id==='dubu-jjageuli'?'두부짜글이':r.dish||r.name,id};}
    let slot=0;
    days.forEach((day,i)=>{const h=hols[i],month=day.getMonth(),mp=DATA.mealPlan||{};if(h){plan.set(balancedDateKey(day),{bap:h.bap||null,guk:h.guk||null,main:h.main||null,banchan:h.banchan||[],holiday:h.name||''});return;}
    const g=ordered[slot++],main=take(balancedMainPools[g],Object.values(balancedMainPools).flat(),i*3),salty=balancedHighSaltMain.has(main&&main.id),soups=balancedSoupSeason[month];
    const seasonOK=id=>id!=='miyeok-oi-naengguk'||(month>=5&&month<=8);
    const mild=balancedSoupMild.filter(seasonOK);
    const preferred=(salty?soups.filter(id=>mild.includes(id)):soups).filter(seasonOK);
    const guk=take(preferred,mild,i*5,id=>(g==='egg'&&id==='gyeran-guk')||(g==='fish'&&['bukeo-guk','bajirak-guk','honghap-tang','jaecheop-guk'].includes(id))||(g==='red'&&id==='sogogi-muguk')||(g==='poultry'&&id==='dakgomtang'));
    const veg=balancedVegSeason[month],b1=take(veg.filter(id=>balancedVeg1.includes(id)),balancedVeg1,i*7),b2=take(veg.filter(id=>balancedVeg2.includes(id)),balancedVeg2,i*9,salty?id=>balancedSaltyVeg.has(id):null);
    plan.set(balancedDateKey(day),{d:day.getDate(),bap:{t:'잡곡밥'},guk,main,banchan:[b1,b2].filter(Boolean),theme:(mp.themes||{})[String(month+1)]||''});});
    if(balancedCache.size>100)balancedCache.delete(balancedCache.keys().next().value);balancedCache.set(wk,plan);return plan;
  }
  function mealForDate(d){const start=new Date(d.getFullYear(),d.getMonth(),d.getDate()-d.getDay(),12);return balancedWeek(start).get(balancedDateKey(d))||null;}
  /* ══ v2.9.10 · 2026-12-22 대표님 #81501 확정 — 홈 A안(나란히 카드형)
     왼쪽 '오늘의 추천' 자리 → '💬 해봤어요! 한 줄 후기' 카드
     오른쪽 → '오늘의 요리 달력' (2px 베이지 테두리 나란히)
     · 실제 등록된 한 줄 후기(localStorage s3hap.reviews.v1)가 있으면 최신 3줄,
       없으면 가짜 예시 후기 없이 따뜻한 빈 상태 안내만 보여 준다.
     · 지금은 이 기기 localStorage 에만 저장한다(서버·Firebase 연결 없음).
       나중에 서버를 붙일 때는 rvLoad / rvSave 두 함수만 바꾸면
       홈 카드·상세 목록·작성 모달이 그대로 이어진다. ══ */
  const RV_KEY = 's3hap.reviews.v1';
  const MM_KEY = 's3hap.memos.v1';
  function rvLoad() {
    try { const a = JSON.parse(localStorage.getItem(RV_KEY) || '[]'); return Array.isArray(a) ? a : []; }
    catch (e) { return []; }
  }
  /* 저장 실패(용량 초과) 시 오래된 후기 사진부터 비우고 다시 시도한다 */
  function rvSave(list) {
    try { localStorage.setItem(RV_KEY, JSON.stringify(list)); return true; }
    catch (e) {
      for (let i = list.length - 1; i >= 0; i--) {
        if (list[i].img) {
          list[i].img = '';
          try { localStorage.setItem(RV_KEY, JSON.stringify(list)); return true; } catch (e2) { }
        }
      }
      return false;
    }
  }
  function mmLoad() {
    try { const o = JSON.parse(localStorage.getItem(MM_KEY) || '{}'); return (o && typeof o === 'object') ? o : {}; }
    catch (e) { return {}; }
  }
  function mmGet(rid) { const m = mmLoad(); return String(m[rid] || ''); }
  function mmSave(rid, text) {
    const m = mmLoad();
    if (text && text.trim()) m[rid] = text; else delete m[rid];
    try { localStorage.setItem(MM_KEY, JSON.stringify(m)); return true; } catch (e) { return false; }
  }
  function rvWho() { return (store.house && store.house.me) || '나'; }
  function rvAgo(t) {
    const s = Math.max(0, Math.floor((Date.now() - (t || 0)) / 1000));
    if (s < 60) return '방금';
    if (s < 3600) return Math.floor(s / 60) + '분 전';
    if (s < 86400) return Math.floor(s / 3600) + '시간 전';
    if (s < 86400 * 7) return Math.floor(s / 86400) + '일 전';
    const d = new Date(t || 0);
    return (d.getMonth() + 1) + '월 ' + d.getDate() + '일';
  }
  function homeReviews() {
    const d = new Date();
    const meal = mealForDate(d);
    const dtxt = todayKor() + (meal && meal.holiday ? ' · ' + meal.holiday : '');
    const all = rvLoad().sort(function (a, b) { return (b.t || 0) - (a.t || 0); });
    const top = all.slice(0, 3);
    let inner = '';
    if (top.length) {
      inner = '<ul class="rv-list">' + top.map(function (rv) {
        return '<li>' +
          '<span class="rv-li__t"><b class="rv-li__d">' + esc(rv.rname || '요리') + '</b>' +
            '<i class="rv-li__a">' + esc(rv.who || '나') + ' · ' + esc(rvAgo(rv.t)) + '</i></span>' +
          '<span class="rv-li__q">“' + esc(rv.text || '') + '”</span>' +
        '</li>';
      }).join('') + '</ul>';
    } else {
      inner = '<div class="rv-empty">' +
        '<span class="rv-empty__ico" aria-hidden="true">💬</span>' +
        '<p class="rv-empty__t">첫 번째 한 줄 후기를<br>남겨 보세요!</p>' +
        '<p class="rv-empty__s">해 본 요리 느낌을 한 줄로 남기면 여기에 모여요</p>' +
      '</div>';
    }
    let rows = '';
    if (meal) {
      const ban = (meal.banchan || []).map(function (b) { return b.t; }).join(' · ');
      rows = [['국', meal.guk && meal.guk.t], ['메인', meal.main && meal.main.t], ['반찬', ban]]
        .map(function (kv) {
          return '<span class="calcard__row"><em>' + kv[0] + '</em><span>' + esc(kv[1] || '') + '</span></span>';
        }).join('');
    }
    return '<section class="phe" aria-label="해봤어요! 한 줄 후기">' +
      '<div class="phe__head rv-head">' +
        '<span class="rv-head__t">💬 해봤어요! <em>한 줄 후기</em></span>' +
        '<span class="rv-head__d">' + esc(dtxt) + '</span>' +
      '</div>' +
      '<div class="phe2">' +
        '<div class="rv-card rv-rev" aria-label="해봤어요! 한 줄 후기">' +
          inner +
          '<button class="rv-write" type="button" data-act="rv-open">✏️ 글·사진 남기기 +</button>' +
        '</div>' +
        '<button class="calcard rv-cal" type="button" data-act="x-cal-open" aria-label="오늘의 요리 달력 — ' + (d.getMonth() + 1) + '월 한 달 식단표 보기">' +
          '<span class="calcard__top"><b>오늘의 요리 달력</b><i>' + (d.getMonth() + 1) + '월 ' + d.getDate() + '일 ' + WEEKDAY[d.getDay()] + '요일</i></span>' +
          '<span class="calcard__list">' + rows + '</span>' +
          '<span class="calcard__more">한 달 식단표 보기 <u>›</u></span>' +
        '</button>' +
      '</div>' +
      '<p class="phe__hint">💬 레시피마다 한 줄 후기 · 🔒 나만 보는 요리 메모도 함께</p>' +
    '</section>';
  }

  /* ══ v2.9.11 · 2026-12-22 대표님 [#82528] 최종 승인 — 홈 상황별 가로 테마 줄 3줄
     확정 시안: downloads/삼둥3합_홈_테마줄_시안_20261222.png 그대로
     · 위치: 💬 해봤어요! 한 줄 후기 + 오늘의 요리 달력 바로 아래, .filterbar 바로 위
     · 실제 data.js 자체 레시피·사진만 (타사 로고·광고 0건)
     · 카드 → #r/<id> 상세 · 우상단 ♥ → 기존 찜(data-act="fav") · 레시피 N개 › → 테마 필터 목록 ══ */
  const HOME_THEMES = [
    { id: 'fast', ico: '⏱️', title: '10분 뚝딱 한 끼',
      match: function (r) {
        return (r.time || 99) <= 10 && (r.cats || []).some(function (c) {
          return c === '밥' || c === '면' || c === '국' || c === '메인요리';
        });
      },
      lead: ['tuna-mayo-deopbap', 'spam-mayo', 'ganjang-gyeranbap', 'bibim-myeon', 'gyeran-guk', 'jjajang-ramyeon'],
      ing: { 'tuna-mayo-deopbap': '참치캔·오이', 'spam-mayo': '스팸·계란', 'ganjang-gyeranbap': '달걀·버터', 'bibim-myeon': '오이·달걀', 'gyeran-guk': '달걀·대파', 'jjajang-ramyeon': '양파·달걀' } },
    { id: 'lunch', ico: '🍱', title: '들고 나가는 도시락',
      ids: ['gimbap', 'tuna-jumeokbap', 'club-sandwich', 'gilgeori-toast', 'gyeranmari', 'eomuk-bokkeum', 'sausage-bokkeum', 'burrito', 'vienna-roll'],
      ing: { 'gimbap': '김·계란', 'tuna-jumeokbap': '참치캔·김가루', 'club-sandwich': '식빵·닭가슴살', 'gilgeori-toast': '식빵·달걀', 'gyeranmari': '달걀·당근', 'eomuk-bokkeum': '어묵·양파', 'burrito': '토르티야·소고기' } },
    { id: 'soup', ico: '🍲', title: '뜨끈한 국·찌개',
      match: function (r) {
        return (r.cats || []).some(function (c) { return c === '국' || c === '찌개'; });
      },
      lead: ['kimchi-jjigae', 'sundubu-jjigae', 'doenjang-jjigae', 'budae-jjigae', 'miyeokguk', 'tteokguk'],
      ing: { 'kimchi-jjigae': '묵은지·두부', 'sundubu-jjigae': '순두부·바지락', 'doenjang-jjigae': '두부·애호박', 'budae-jjigae': '스팸·김치', 'miyeokguk': '미역·소고기', 'tteokguk': '가래떡·소고기' } }
  ];
  function themeById(id) {
    for (let i = 0; i < HOME_THEMES.length; i++) if (HOME_THEMES[i].id === id) return HOME_THEMES[i];
    return null;
  }
  function themeRecipes(th) {
    if (!th) return [];
    if (th.ids) return th.ids.map(function (id) { return byId(id); }).filter(Boolean);
    const all = RECIPES.filter(th.match);
    /* 시안의 앞줄 카드(lead)를 먼저, 나머지는 추천 순(rank)대로 */
    const lead = (th.lead || []).map(function (id) { return byId(id); }).filter(function (r) { return r && all.indexOf(r) > -1; });
    const rest = all.filter(function (r) { return lead.indexOf(r) === -1; }).sort(function (a, b) { return (a.rank || 0) - (b.rank || 0); });
    return lead.concat(rest);
  }
  /* 카드 둘째 줄의 핵심 재료 2개 — 실제 ingredients.main 이름에서만 뽑는다 */
  const THEME_SKIP_ING = ['물', '온수', '찬물', '얼음', '뜨거운 물', '소금', '굵은소금', '설탕', '후추', '식용유', '깨', '통깨', '참기름', '밥', '김가루', '다시마', '멸치', '육수', '사골육수', '밀가루'];
  function themeIngText(r) {
    const out = [];
    const main = (r.ingredients && r.ingredients.main) || [];
    for (let i = 0; i < main.length && out.length < 2; i++) {
      let n = String(main[i].n || '').replace(/\(.*?\)/g, '').trim();
      if (!n || THEME_SKIP_ING.indexOf(n) > -1) continue;
      n = n.replace(/^(삶은|데친|다진|썬|불린|구운|익힌|손질)\s*/, '');
      const w = n.split(/\s+/);
      if (w.length > 1 && w[0].length >= 2 && ['돼지', '소', '닭', '한우'].indexOf(w[0]) === -1) n = w[0];
      if (!n || THEME_SKIP_ING.indexOf(n) > -1 || out.indexOf(n) > -1) continue;
      out.push(n);
    }
    return out.join('·');
  }
  function themeCardHTML(r, th) {
    const on = store.fav.indexOf(r.id) > -1;
    const nm = String(r.dish || r.name || '');
    const ing = (th.ing && th.ing[r.id]) || themeIngText(r) || r.difficulty || '';
    return '<div class="x-tcard">' +
      '<a class="x-tcard__img" href="#r/' + r.id + '" aria-label="' + esc(r.name) + ' 레시피 열기">' +
        '<img src="' + r.image + '" alt="' + esc(nm) + '" loading="lazy" decoding="async" />' +
      '</a>' +
      '<button class="x-tcard__fav' + (on ? ' is-on' : '') + '" type="button" data-act="fav" data-id="' + r.id + '" aria-label="' + esc(r.name) + ' 찜하기" aria-pressed="' + on + '">' + I.heart + '</button>' +
      '<a class="x-tcard__body" href="#r/' + r.id + '">' +
        '<span class="x-tcard__n">' + esc(nm) + '</span>' +
        '<span class="x-tcard__m"><em>' + esc(r.time) + '분</em> · ' + esc(ing) + '</span>' +
      '</a>' +
    '</div>';
  }
  /* 사용자 승인 2026-12-24: 달력 바로 아래 월별 특별음식 4개, 기존 레시피에 연결. */
  const MONTH_SPECIALS = {
    1:['tteokguk','galbi-jjim','modum-jeon','dongchimi'],
    2:['tteok-manduguk','japchae','sigeumchi-namul','bomdong-geotjeori'],
    3:['naengi-doenjangguk','bomdong-geotjeori','bajirak-guk','strawberry-cake'],
    4:['jjukkumi-bokkeum','naengi-doenjangguk','bibimbap','haemul-pajeon'],
    5:['galbi-jjim','japchae','gimbap','strawberry-cake'],
    6:['kong-guksu','miyeok-oi-naengguk','oi-sobagi','gaji-bokkeum'],
    7:['samgyetang','mul-naengmyeon','kong-guksu','yeolmu-guksu'],
    8:['jangeo-deopbap','samgyetang','yeolmu-guksu','oi-muchim'],
    9:['songpyeon','modum-jeon','galbi-jjim','japchae'],
    10:['beoseot-sotbap','beoseot-jjigae','hobakjuk','galchi-gui'],
    11:['gimjang-kimchi','bossam','dongchimi','honghap-tang'],
    12:['roast-chicken','cream-wreath-dip','red-lace-cups','cucumber-tree-skewers']
  };
  const DEC_SPECIAL_LABEL = {'roast-chicken':'로스트치킨','cream-wreath-dip':'크림치즈 딥','red-lace-cups':'딸기 디저트','cucumber-tree-skewers':'오이 트리'};
  function seasonSpecials(month) {
    return (MONTH_SPECIALS[month] || []).map(function(id){
      const rec = byId(id);
      if (!rec) return null;
      return {id:id,t:month===12?DEC_SPECIAL_LABEL[id]:(rec.dish||rec.name),
        time:rec.time, image:month===12?'assets/images/season-dec-'+id+'.webp':rec.image};
    }).filter(Boolean);
  }
  function seasonHomeHTML(month) {
    const items=seasonSpecials(month);
    if (!items.length) return '';
    return '<section class="x-season-home" data-season-month="'+month+'" aria-label="'+month+'월의 특별 음식">'+
      '<div class="x-season-home__head"><h2>'+month+'월의 특별 음식</h2><span>'+(month===12?'크리스마스 추천':'이달의 제철·절기')+'</span></div>'+
      '<div class="x-season-home__grid">'+items.map(function(item){
        return '<a class="x-season-home__card" href="#r/'+esc(item.id)+'" aria-label="'+esc(item.t)+' 레시피 열기"><span class="x-season-home__photo"><img src="'+esc(item.image)+'" alt="'+esc(item.t)+'" loading="lazy" decoding="async"></span><strong>'+esc(item.t)+'</strong><small>'+esc(item.time)+'분</small></a>';
      }).join('')+'</div></section>';
  }
  function refreshHomeSeason() {
    const el=document.querySelector('.x-season-home[data-season-month]');
    const month=new Date().getMonth()+1;
    if (el && Number(el.dataset.seasonMonth)!==month) el.outerHTML=seasonHomeHTML(month);
  }
  function homeThemes() {
    return '<section class="x-themes" aria-label="상황별 가로 테마">' + seasonHomeHTML(new Date().getMonth()+1) + HOME_THEMES.map(function (th) {
      const arr = themeRecipes(th);
      if (!arr.length) return '';
      return '<div class="x-theme" data-theme="' + th.id + '">' +
        '<div class="x-theme__head">' +
          '<h2 class="x-theme__t"><span class="xi" aria-hidden="true">' + th.ico + '</span>' + esc(th.title) + '</h2>' +
          '<button class="x-theme__more" type="button" data-act="theme" data-theme="' + th.id + '" aria-label="' + esc(th.title) + ' 레시피 ' + arr.length + '개 모아 보기">레시피 <b>' + arr.length + '개</b> <span class="ar" aria-hidden="true">›</span></button>' +
        '</div>' +
        '<div class="x-theme__rail" aria-label="' + esc(th.title) + ' 레시피">' + arr.map(function (r) { return themeCardHTML(r, th); }).join('') + '</div>' +
      '</div>';
    }).join('') + '</section>';
  }

  function viewHome() {
    const list = listRecipes();
    const tk = tokens();
    const isDefault = !tk.length && !state.world && !state.theme;
    const plainHome = isDefault && (!state.cat || state.cat === '전체');
    const showHero = plainHome;

    /* 가로 카테고리 탭(작은 버튼) — 전체 + 12개 (손가락으로 옆으로 넘긴다)
       v2.9.5 · 홈 기본 화면에서는 큰 버튼으로 올린 3개(꿀팁·세계요리·메인요리)를 빼고,
       큰 버튼 바로 밑에 서는 반찬·디저트를 앞에 둔다. 카테고리 화면에서는 원래대로 전부. */
    const tabBtn = function (id, label) {
      const on = (state.cat || '전체') === id;
      return '<button class="ptab' + (on ? ' is-on' : '') + '" type="button" data-act="cat" data-cat="' + esc(id) + '" aria-pressed="' + on + '">' + esc(label) + '</button>';
    };
    /* v2.9.7 · 홈에서는 가로 탭을 6×2 스티커 그리드 하나로 합쳤다.
       그리드에 없는 카테고리(베이커리·간식)로 들어온 때만 탭을 보여 준다. */
    const plainNow = !tk.length && !state.world;
    const inGrid = BIG_CATS.indexOf(state.cat || '전체') > -1;
    const tabs = (plainNow && inGrid) ? '' : ('<nav class="ptabs" aria-label="카테고리">' + tabBtn('전체', '전체') +
      CATS.map(function (c) { return tabBtn(c.id, c.label); }).join('') + '</nav>');

    /* v2.6.3 · 디저트 안의 소분류 칩 — 전체 · 설 음식 · 추석 음식 · 크리스마스 음식 */
    const dessertAll = RECIPES.filter(function (r) { return (r.cats || []).indexOf('디저트') > -1; }).length;
    const dessertChips = '<button class="pchip' + (!state.party ? ' is-on' : '') + '" type="button" data-act="party" data-party="">전체<i>' + dessertAll + '</i></button>' +
      DESSERT_SUBS.map(function (p) {
        const n = RECIPES.filter(function (r) { return (r.cats || []).indexOf('디저트') > -1 && (r.party || []).indexOf(p.id) > -1; }).length;
        return '<button class="pchip' + (state.party === p.id ? ' is-on' : '') + '" type="button" data-act="party" data-party="' + esc(p.id) + '">' + esc(p.label) + '<i>' + n + '</i></button>';
      }).join('');

    const worldChips = WORLD.map(function (w) {
      const n = PUB.loaded ? pubCount(w.id) : '';
      return '<button class="wchip' + (state.world === w.id ? ' is-on' : '') + '" type="button" data-act="world" data-world="' + esc(w.id) + '">' +
        esc(w.label) + (n !== '' ? '<i>' + n + '</i>' : '') + '</button>';
    }).join('');

    let body = '';
    if (state.world) {
      const page = state.page || 1;
      const pl = publicList(state.world === '기타' ? '동남아·기타' : state.world, page);
      body = '<button class="backchip" type="button" data-act="world" data-world="">' + I.back + '세계요리 전체로 돌아가기</button>' +
        '<div class="wchips wchips--top">' + worldChips + '</div>' +
        '<div class="publist">' + (PUB.loaded ? pl.items.map(pubRow).join('') : loadingRow()) + '</div>' +
        (PUB.loaded && pl.total > page * PUB_PAGE ? '<button class="pmore" type="button" data-act="more">더 보기 <span>' + Math.min(pl.total, page * PUB_PAGE) + ' / ' + pl.total + '</span></button>' : '');
    } else if (tk.length) {
      const pubs = searchPublic(state.spage * 30);
      const shownPub = pubs.slice(0, state.spage * 30);
      body = (list.length === 0 ? watchCard(state.q.trim(), false) : '') +
        '<div class="section-head"><h2>3합 레시피</h2><span class="count">' + list.length + '개</span></div>' +
        (list.length ? '<div class="grid grid--3">' + list.map(cardHTML).join('') + '</div>' : '<p class="note-line">3합 레시피에는 없어요. 아래 공개 레시피에서 찾아보세요.</p>') +
        '<div class="section-head"><h2>공개 레시피</h2><span class="count">' + (PUB.loaded ? shownPub.length : '') + '개</span></div>' +
        (PUB.loaded ? (shownPub.length ? '<div class="publist">' + shownPub.map(pubRow).join('') + '</div>' : '<p class="note-line">공개 레시피에서도 찾지 못했어요. 위 ‘원본영상 바로 보기’로 유튜브에서 확인해 보세요.</p>')
          : loadingRow()) +
        (PUB.loaded && shownPub.length >= state.spage * 30 ? '<button class="pmore" type="button" data-act="smore">공개 레시피 더 보기</button>' : '') +
        (!nameHit() && list.length ? watchStrip(state.q.trim()) : '') +
        (PUB.loaded && !shownPub.length && !list.length ? '<div class="emptyacts"><button type="button" data-act="clear-q">전체 레시피 보기</button><button type="button" data-act="chicken">🍗 치킨 인기 요리</button></div>' : '');
    } else if (state.cat === '간식') {
      body = list.length ? '<div class="grid grid--3">' + list.map(cardHTML).join('') + '</div>' : emptyHTML('조건에 맞는 간식이 없어요', '필터를 풀어 보세요');
    } else if (state.cat === '꿀팁') {
      body = tipsGrid();
    } else {
      const page = state.page || 1;
      const isCat = state.cat && state.cat !== '전체';
      const isWorldCat = state.cat === '세계요리';
      const pl = isWorldCat ? publicWorld(page) : (isCat ? publicByCat(state.cat, page) : publicList('한식', page));
      const gridList = list;
      const sauceCat = (state.cat === '비법소스');
      body =
        '' +
        (gridList.length ? '<div class="grid grid--3">' + gridList.map(function (r) { return cardHTML(r, sauceCat); }).join('') + '</div>'
          : emptyHTML('조건에 맞는 요리가 없어요', '필터를 풀거나 다른 재료로 검색해 보세요') +
            '<div class="emptyacts"><button type="button" data-act="reset-filters">전체 레시피 보기</button><button type="button" data-act="chicken">🍗 치킨 인기 요리</button></div>') +
        '<div class="arch-head"><div><h2>' + (isWorldCat ? '세계요리 공개 레시피' : (isCat ? esc(state.cat) + ' 공개 레시피' : '한식 공개 레시피')) + '</h2>' +
          '<p>' + (isWorldCat ? '중식·일식·양식·동남아 요리를 한곳에 · ' : '식약처 조리식품 레시피 DB에서 가져온 ') + (PUB.loaded ? pl.total.toLocaleString() + '개' : '약 1,000개') + '</p></div>' +
          '<span class="arch-badge">공개 데이터</span></div>' +
        '<div class="publist">' + (PUB.loaded ? pl.items.map(pubRow).join('') : loadingRow()) + '</div>' +
        (PUB.loaded && pl.total > page * PUB_PAGE ? '<button class="pmore" type="button" data-act="more">더 보기 <span>' + Math.min(pl.total, page * PUB_PAGE) + ' / ' + pl.total + '</span></button>' : '') +
        '<div class="worldbox"><p class="worldbox__t">' + I.globe + (isWorldCat ? '나라별로 골라 보기' : '세계요리도 있어요') + ' <em>중식·일식·양식·기타</em></p><div class="wchips">' + worldChips + '</div></div>';
    }

    /* 기본 화면 제목 줄 — 시안의 '지금 많이 찾는 집밥' + 개수 */
    const thNow = state.theme ? themeById(state.theme) : null;
    const barTitle = state.world
      ? esc(state.world) + ' <span>' + (PUB.loaded ? pubCount(state.world === '기타' ? '동남아·기타' : state.world) : '') + '</span>'
      : (tk.length ? '검색 결과 <span>' + (list.length + (PUB.loaded ? searchPublic(60).length : 0)) + '</span>'
        : (thNow
          ? thNow.ico + ' ' + esc(thNow.title) + ' <span>' + list.length + '개</span>'
          : ((state.cat && state.cat !== '전체')
            ? esc(state.cat) + (state.party ? ' · ' + esc((DESSERT_SUBS.filter(function (x) { return x.id === state.party; })[0] || {}).label || state.party) : '') + ' <span>' + (state.cat === '꿀팁' ? TIPS.length + '가지 요령' : list.length) + '</span>'
            : '지금 많이 찾는 집밥 <span>' + allCount().toLocaleString() + '개</span>')));

    return '' +
      '<div class="page page--pro">' +
        '<div class="search' + (state.q ? ' is-filled' : '') + '" id="searchBox">' +
          I.search +
          '<input id="q" type="search" inputmode="search" autocomplete="off" placeholder="요리·재료를 검색해 보세요" value="' + esc(state.q) + '" aria-label="요리명·재료 검색" />' +
          '<button class="search__clear" type="button" data-act="clear-q" aria-label="검색어 지우기">' + I.close + '</button>' +
        '</div>' +
        (plainNow ? bigRow() : '') +
        tabs +
        (showHero ? homeReviews() : '') +
        (showHero ? homeThemes() : '') +
        (isDefault && state.cat === '디저트' ? '<div class="pchips">' + dessertChips + '</div>' : '') +
        '<div class="filterbar">' +
          '<h2 class="filterbar__title">' + barTitle + '</h2>' +
          '<div class="filters">' +
            (thNow ? '<button class="chip chip--theme is-on" type="button" data-act="theme-clear" aria-label="' + esc(thNow.title) + ' 테마 풀고 전체 보기">' + thNow.ico + ' ' + esc(thNow.title) + ' ✕</button>' : '') +
            (!state.world && !tk.length && state.cat !== '꿀팁' ? '<button class="chip chip--chicken" type="button" data-act="chicken">🍗 치킨</button>' : '') +
            (!state.world && !tk.length && state.cat !== '꿀팁' ? '<button class="chip' + (state.fast ? ' is-on' : '') + '" type="button" data-act="fast" aria-pressed="' + state.fast + '">' + I.clock + '20분 이내</button>' : '') +
            (!state.world && !tk.length && state.cat !== '꿀팁' ? '<button class="chip chip--select" type="button" data-act="sort">' + esc(state.sort) + '</button>' : '') +
          '</div>' +
        '</div>' +
        '<div id="resultArea">' + body + '</div>' +
        (isDefault ? '<div class="plinks"><a href="#share">공유하기</a><i>·</i><a href="#channels">방송채널</a><i>·</i><a href="#talk">소통방</a></div>' : '') +
      '</div>' +
      '<div class="foot">' +
        '<p>' + esc(DATA.meta.subtitle || '') + ' · v' + esc(DATA.meta.version || '') + '</p>' +
        '<p class="footnote">' + NOTICE.short + '</p>' +
        '<p class="footlinks"><a href="#about">소개 · 사진 출처</a><i>·</i><a href="privacy.html" rel="noopener">개인정보처리방침</a></p>' +
      '</div>';
  }

  function loadingRow() {
    return '<div class="publoading">' + I.clock + '<span>공개 레시피를 불러오는 중…</span></div>';
  }

  /* ── 화면: 요리 종류 ────────────────────────────────────── */
  function viewTypes() {
    const picks = { '세계요리': 'malatang', '메인요리': 'jeyuk', '국': 'miyeokguk', '밥': 'bibimbap', '반찬': 'dubu-jorim', '샐러드': 'salad-chicken-cobb',
      '디저트': 'dubai-cookie', '찌개': 'kimchi-jjigae', '면': 'janchi-guksu', '비법소스': 'magic-soy', '김치': 'po-gi-kimchi',
      '베이커리': 'garlic-baguette', '꿀팁': 'jeyuk', '간식': SNACK_WRAP.id };
    const cards = CATS.filter(function (c) { return c.id !== '전체' && c.id !== '꿀팁'; }).map(function (c) {
      const r = byId(picks[c.id]) || RECIPES[0];
      const n = RECIPES.filter(function (x) { return (x.cats || []).indexOf(c.id) > -1; }).length;
      return '<a class="type-card" href="#home" data-act="cat" data-cat="' + esc(c.id) + '">' +
        '<img src="' + r.image + '" alt="" loading="lazy" />' +
        '<span class="type-card__txt"><strong>' + esc(c.label) + '</strong><span>레시피 ' + n + '개</span></span>' +
        '<span class="type-card__go">' + I.arrow + '</span></a>';
    }).join('');
    const tipCard = '<a class="type-card type-card--tip" href="#home" data-act="cat" data-cat="꿀팁">' +
      '<span class="type-card__tipico" aria-hidden="true">' + I.tip + '</span>' +
      '<span class="type-card__txt"><strong>주방 꿀팁</strong><span>' + TIPS.length + '가지 요령</span></span>' +
      '<span class="type-card__go">' + I.arrow + '</span></a>';

    const worldRows = WORLD.map(function (w) {
      const n = PUB.loaded ? pubCount(w.id) : '';
      return '<button class="wrow" type="button" data-act="world" data-world="' + esc(w.id) + '">' +
        '<span class="wrow__name">' + esc(w.label) + '</span><span class="wrow__n">' + (n !== '' ? n.toLocaleString() : '') + '</span>' + I.arrow + '</button>';
    }).join('');

    return '<div class="page">' +
      '<div class="types-hero"><h1>요리 종류</h1><p>오늘 기분에 맞는 한 그릇부터 골라 보세요.<br>' + '공개 영상의 비법이 메뉴마다 들어 있습니다.</p></div>' +
      '<div class="section-head"><h2>집밥 카테고리</h2><span class="count">' + RECIPES.length + '개 레시피</span></div>' +
      cards + tipCard +
      '<div class="section-head"><h2>시간으로 찾기</h2></div>' +
      '<div class="quick">' +
        '<button type="button" data-act="time" data-max="15"><strong>15분</strong><span>초간단</span></button>' +
        '<button type="button" data-act="time" data-max="20"><strong>20분</strong><span>퇴근 후</span></button>' +
        '<button type="button" data-act="time" data-max="45"><strong>45분</strong><span>주말 한 끼</span></button>' +
      '</div>' +
      '<div class="worldsmall"><h3>' + I.globe + '세계요리 나라별로 보기</h3><div class="wrows">' + worldRows + '</div></div>' +
      '<div class="foot"><p>레시피의 팁은 공개된 영상의 방식을 참고해 재구성한 것입니다.<br>정확한 원본은 레시피의 ‘원본영상보기’에서 확인하세요.</p></div>' +
    '</div>';
  }

  /* ── 화면: 장보기 ───────────────────────────────────────── */
  function shopLinkBanner() {
    const n = SHOP_TOTAL ? SHOP_TOTAL + '개 전체 보기' : '전체 보기';
    return '<a class="shop-link" href="' + SHOP_URL + '" target="_blank" rel="noopener noreferrer" data-ext="1" aria-label="쌈둥하우스 인포크링크 ' + n + '(새 창)">' +
      '<span class="shop-link__ico" aria-hidden="true">🛒</span>' +
      '<span class="shop-link__txt"><b>쌈둥하우스 ' + n + '</b><span>인포크링크 · 식재료부터 살림템까지</span></span>' +
      '<span class="shop-link__go" aria-hidden="true">' + I.arrow + '</span></a>';
  }

  /* ── 장보기 탭: 한 줄 4칸 바둑판 상품관 (v1.7) ─────────────── */
  const SHOW = CFG.showcase || null;
  const SHOP_TOTAL = (SHOW && SHOW.totalCount) || 58;
  function won(n) { return Number(n).toLocaleString('ko-KR'); }

  /* v2.1.1 · 장보기 탭 아래 '조리도구' 줄 (레시피 추천 상품과 같은 카드) */
  function toolShowcase() {
    const T = SHOW && SHOW.tools;
    if (!T || !T.items || !T.items.length) return '';
    return '<section class="pshow pshow--tools" aria-label="' + esc(T.title || '조리도구') + '">' +
      '<div class="pshow__head"><h2>' + esc(T.title || '조리도구') + '</h2><span>' + T.items.length + '개</span></div>' +
      (T.subtitle ? '<p class="pshow__sub">' + esc(T.subtitle) + '</p>' : '') +
      '<p class="pshow__ad">' + esc(SHOW.disclosure || CFG.disclosure || '') + '</p>' +
      '<div class="pquad-grid">' + T.items.map(shopCard).join('') + '</div>' +
      (T.note ? '<p class="pshow__note">' + esc(T.note) + '</p>' : '') +
    '</section>';
  }

  function shopShowcase() {
    if (!SHOW || !SHOW.items || !SHOW.items.length) return '';
    const cards = SHOW.items.map(shopCard).join('');
    return '<section class="pshow" aria-label="' + esc(SHOW.title || '장보기 특가') + '">' +
      '<div class="pshow__head"><h2>' + esc(SHOW.title || '장보기 특가') + '</h2><span>' + SHOW.items.length + '개 · 한 줄 4칸</span></div>' +
      (SHOW.subtitle ? '<p class="pshow__sub">' + esc(SHOW.subtitle) + '</p>' : '') +
      '<p class="pshow__ad">' + esc(SHOW.disclosure || CFG.disclosure || '') + '</p>' +
      '<div class="pquad-grid">' + cards + '</div>' +
      (SHOW.priceNote ? '<p class="pshow__note">' + esc(SHOW.priceNote) + '</p>' : '') +
      '<p class="pshow__note">' + NOTICE.shopPic + '</p>' +
    '</section>';
  }

  /* 상품 카드 1개 (사진 + 이름 2줄 + 가격) */
  function shopCard(it) {
    const price = (it.price === null || it.price === undefined || it.price === '') ?
      '<span class="pquad__ask">가격 보기 ›</span>' :
      '<span class="pquad__p">' + won(it.price) + '<em>원</em></span>';
    const th = it.photo ?
      '<img src="' + esc(it.photo) + '" alt="" loading="lazy" decoding="async" />' :
      '<i class="pquad__ico" aria-hidden="true">' + esc(it.emoji || '🛒') + '</i>';
    return '<a class="pquad" href="' + esc(it.url) + '" target="_blank" rel="noopener noreferrer nofollow sponsored" data-ext="1"' +
      ' aria-label="' + esc(it.name + (it.price ? ' ' + won(it.price) + '원' : '') + ' — 네이버 제휴 링크(새 창)') + '">' +
      '<span class="pquad__th">' + th + '</span>' +
      '<span class="pquad__n">' + esc(it.name) + '</span>' + price + '</a>';
  }

  /* ── v2.1.1 · 레시피마다 다른 '추천 상품' 4칸 ────────────────────
     전상숙 님 지시: 식재료만 나열하지 말고 **조리도구 2~3개 + 식재료 1~2개**.
     요리마다 조리법(볶기·끓이기·굽기·찌기·튀기기…)과 카테고리를 읽어
     그 요리에 실제로 필요한 팬·냄비·도구를 고르고, 재료는 1~2개만 붙인다.
     같은 상품이 모든 레시피에 반복되지 않도록, 점수가 같은 후보는 레시피 id 로
     순서를 흔들어(해시) 요리마다 조합이 달라지게 한다. */
  const TOOLS = (SHOW && SHOW.tools && SHOW.tools.items) || [];
  const CAT_TOOLS = {
    '메인요리': ['t02', 't11', 't03'],
    '국': ['t04', 't09', 't14'],
    '밥': ['t03', 't02', 't10'],
    '반찬': ['t03', 't13', 't18'],
    '찌개': ['t01', 't09', 't12'],
    '디저트': ['t15', 't16', 't21'],
    '비법소스': ['t15', 't17', 't16'],
    '김치': ['t15', 't18', 't13'],
    '베이커리': ['t08', 't19', 't20'],
    '면·분식': ['t04', 't09', 't14'],
    '고기': ['t02', 't23', 't11'],
    '샐러드': ['t15', 't13', 't11'],
    '음료': ['t15', 't16', 't17']
  };
  const METHOD_TOOLS = {
    '볶기': ['t02', 't11'], '끓이기': ['t04', 't09'], '굽기': ['t03', 't23'],
    '찌기': ['t06', 't05'], '튀기기': ['t24', 't03'], '무치기': ['t15', 't16'],
    '삶기': ['t04', 't14'], '조리기': ['t02', 't01'], '데치기': ['t04', 't14']
  };
  function hashStr(str) {
    let h = 2166136261;
    str = String(str || '');
    for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return h;
  }
  function recipeHay(r) {
    const ing = Array.isArray(r.ingredients)
      ? r.ingredients.join(' ')
      : ((r.ingredients && (r.ingredients.main || []).concat(r.ingredients.sauce || [])) || [])
        .map(function (x) { return (x.n || '') + ' ' + (x.q || ''); }).join(' ');
    const st = (r.steps || []).map(function (x) {
      return typeof x === 'string' ? x : ((x.title || '') + ' ' + (x.desc || ''));
    }).join(' ');
    const all = [r.name, r.tagline, r.aka, r.category, (r.cats || []).join(' '), r.kind, r.method,
      r.country, ing, st, r.tip, r.intro || '', (r.tags || []).join(' ')].join(' ').toLowerCase();
    /* 재료는 '재료 이름'에서만 고른다 — 카테고리 낱말(디저트·간식)로 엉뚱한 상품이 걸리지 않게 */
    const ingOnly = [r.name, r.tagline, r.aka, ing].join(' ').toLowerCase();
    return { all: all, ing: ingOnly };
  }
  function pickTools(r, txt, want) {
    if (!TOOLS.length) return [];
    const cat = (r.cats && r.cats[0]) || r.category || r.kind || '';
    const base = CAT_TOOLS[cat] || ['t03', 't09', 't16'];
    const meth = METHOD_TOOLS[r.method] || [];
    const nameHay = String((r.name || '') + ' ' + (r.aka || '')).toLowerCase();
    const NAME_SKIP = { '기름': 1, '오일': 1, '식용유': 1, '양념': 1, '소스': 1, '재료': 1,
      '고기': 1, '면': 1, '밥': 1, '김': 1, '계란': 1, '채소': 1, '야채': 1, '과일': 1,
      '빵': 1, '국': 1, '탕': 1, '구이': 1, '볶음': 1, '무침': 1 };
    const seed = hashStr(r.id || r.name);
    const scored = TOOLS.map(function (it, idx) {
      let sc = 0;
      (it.tags || []).forEach(function (t) {
        if (!t) return;
        const k = t.toLowerCase();
        if (txt.indexOf(k) > -1) sc += k.length > 1 ? 2 : 1;
        if (k.length > 1 && !NAME_SKIP[t] && nameHay.indexOf(k) > -1) sc += 3;   /* 요리 이름에 있는 도구를 먼저 */
      });
      const bi = base.indexOf(it.id);
      if (bi > -1) sc += 5 - bi;           /* 카테고리 기본 도구 */
      if (meth.indexOf(it.id) > -1) sc += 3; /* 조리법(볶기·끓이기…) 도구 */
      /* 같은 점수면 레시피마다 순서가 달라지게 */
      const jitter = ((seed >>> (idx % 24)) & 7) / 20;
      return { it: it, sc: sc + jitter, raw: sc };
    });
    scored.sort(function (a, b) { return b.sc - a.sc; });
    const out = [];
    /* 1) 먼저 카테고리·조리법에 맞는 도구를 채운다 */
    scored.forEach(function (x) {
      if (out.length >= want) return;
      if (x.raw >= 5 && out.indexOf(x.it) === -1) out.push(x.it);
    });
    /* 2) 모자라면 카테고리 기본 도구로 채운다 */
    base.forEach(function (id) {
      if (out.length >= want) return;
      const it = TOOLS.filter(function (t) { return t.id === id; })[0];
      if (it && out.indexOf(it) === -1) out.push(it);
    });
    /* 3) 그래도 모자라면 점수 순으로 */
    scored.forEach(function (x) {
      if (out.length >= want) return;
      if (out.indexOf(x.it) === -1) out.push(x.it);
    });
    return out.slice(0, want);
  }
  function pickIngredients(r, txt, want) {
    if (!SHOW || !SHOW.items || !want) return [];
    const seed = hashStr(r.name || r.id);
    const scored = SHOW.items.filter(function (it) { return it.kind !== '살림'; }).map(function (it, idx) {
      let sc = 0;
      (it.tags || []).forEach(function (t) {
        if (t && t.length > 1 && txt.indexOf(t) > -1) sc += 2;
      });
      return { it: it, sc: sc + (((seed >>> (idx % 20)) & 7) / 20) };
    }).filter(function (x) { return x.sc >= 2; });
    scored.sort(function (a, b) { return b.sc - a.sc; });
    const out = scored.slice(0, want).map(function (x) { return x.it; });
    if (out.length < want) {
      /* 그래도 없으면 그 카테고리에 어울리는 인기 상품으로 */
      const cat0 = (r.cats && r.cats[0]) || r.category || r.kind || '';
      const FALL = {
        '디저트': ['p14', 'p22', 'p05'], '베이커리': ['p14', 'p22', 'p05'],
        '국': ['p07', 'p01', 'p04'], '찌개': ['p07', 'p01', 'p02'],
        '비법소스': ['p01', 'p03', 'p02'], '김치': ['p03', 'p04', 'p02']
      }[cat0] || ['p01', 'p03', 'p04', 'p02'];
      FALL.forEach(function (id) {
        if (out.length >= want) return;
        const it = SHOW.items.filter(function (t) { return t.id === id; })[0];
        if (it && out.indexOf(it) === -1) out.push(it);
      });
    }
    return out;
  }
  function shopForRecipe(r) {
    if (!SHOW || !SHOW.items) return [];
    const hay = recipeHay(r);
    /* 도구 3 + 재료 1 이 기본, 재료가 뚜렷한 요리(재료 2개가 세게 걸릴 때)는 도구 2 + 재료 2 */
    const strong = SHOW.items.filter(function (it) {
      if (it.kind === '살림') return false;
      return (it.tags || []).some(function (t) { return t && t.length > 1 && hay.ing.indexOf(t) > -1; });
    });
    const twoIng = strong.length >= 2 && (hashStr(r.id || r.name) % 3 === 0);
    const tools = pickTools(r, hay.all, twoIng ? 2 : 3);
    let ings = pickIngredients(r, hay.ing, 4 - tools.length);
    if (!ings.length) ings = pickIngredients(r, hay.all, 4 - tools.length);
    return tools.concat(ings).slice(0, 4);
  }

  function recipeShopSec(r) {
    const items = shopForRecipe(r);
    if (!items.length) return '';
    return '<div class="dsec dsec--shoprec" id="secShop">' +
      '<div class="dsec__h dsec__h--shop"><h2><span class="lowtag">최저가</span>🛒 이 요리에 꼭 필요한 추천 상품</h2><span>조리도구 · 식재료</span></div>' +
      '<p class="pshow__ad">' + esc((SHOW && SHOW.disclosure) || CFG.disclosure || '') + '</p>' +
      '<div class="pquad-grid">' + items.map(shopCard).join('') + '</div>' +
      (SHOW && SHOW.priceNote ? '<p class="pshow__note">' + esc(SHOW.priceNote) + '</p>' : '') +
      '<p class="pshow__note">' + NOTICE.shopPic + '</p>' +
      '<a class="shoprec__more" href="#shop">장보기 특가 ' + ((SHOW && SHOW.items.length) || 0) + '개 전체 보기 ' + I.arrow + '</a>' +
      '</div>';
  }

  function viewShop() {
    const items = store.shop;
    if (!items.length) {
      return '<div class="page"><div class="shop-head"><h1>장보기</h1><p>레시피에서 담은 재료가 여기에 모입니다.</p></div>' +
        shopShowcase() +
        toolShowcase() +
        shopLinkBanner() +
        trioBanner('shop-empty') +
        emptyHTML('장보기 목록이 비어 있어요', '레시피 상세의 ‘재료 장보기 목록에 담기’를 눌러 보세요') + '</div>';
    }
    const groups = {};
    items.forEach(function (it) { (groups[it.recipeName] = groups[it.recipeName] || []).push(it); });
    const doneN = items.filter(function (i) { return i.done; }).length;
    const groupHTML = Object.keys(groups).map(function (name) {
      const rows = groups[name].map(function (it) {
        return '<div class="shop-item' + (it.done ? ' is-done' : '') + '">' +
          '<button class="shop-check" type="button" data-act="shop-toggle" data-key="' + esc(it.key) + '" aria-label="' + esc(it.name) + ' 체크" aria-pressed="' + it.done + '">' + I.check + '</button>' +
          '<span class="shop-item__name">' + esc(it.name) + '</span>' +
          '<span class="shop-item__qty' + (it.sauce ? ' is-sauce' : '') + '">' + esc(it.qty) + '</span>' +
          '<button class="shop-del" type="button" data-act="shop-del" data-key="' + esc(it.key) + '" aria-label="' + esc(it.name) + ' 삭제">' + I.trash + '</button>' +
        '</div>';
      }).join('');
      return '<div class="shop-group"><div class="shop-group__head">' + I.bag + '<strong>' + esc(name) + '</strong><span>' + groups[name].length + '개</span></div>' + rows + '</div>';
    }).join('');

    return '<div class="page">' +
      '<div class="shop-head"><h1>장보기</h1><p>' + items.length + '개 담음 · ' + doneN + '개 완료</p></div>' +
      shopShowcase() +
      toolShowcase() +
      shopLinkBanner() +
      trioBanner('shop-filled') +
      groupHTML +
      '<div class="shop-bar">' +
        '<button type="button" data-act="copy-shop">목록 복사</button>' +
        '<button type="button" class="primary" data-act="clear-done">완료 항목 지우기</button>' +
      '</div>' +
    '</div>';
  }

  /* ── 화면: 내 레시피 ────────────────────────────────────── */
  function viewMy() {
    const favs = store.fav.map(byId).filter(Boolean);
    const recent = store.recent.map(byId).filter(Boolean).slice(0, 6);
    const mini = function (r) {
      return '<a class="mini" href="#r/' + r.id + '">' +
        '<img src="' + r.image + '" alt="" loading="lazy" />' +
        '<span class="mini__txt"><strong>' + esc(r.name) + '</strong><span>' + esc(r.tagline) + ' · ' + r.time + '분</span></span>' +
        '<span class="mini__arrow">' + I.arrow + '</span></a>';
    };
    return '<div class="page">' +
      '<div class="my-head"><h1>내 레시피</h1><p>찜한 요리와 최근에 본 요리, 나만의 메모.</p></div>' +
      '<div class="section-head"><h2>찜한 레시피</h2><span class="count">' + favs.length + '개</span></div>' +
      (favs.length ? '<div class="grid">' + favs.map(cardHTML).join('') + '</div>' : emptyHTML('아직 찜한 요리가 없어요', '카드의 하트를 눌러 모아 보세요')) +
      '<div class="section-head"><h2>최근 본 레시피</h2><span class="count">' + recent.length + '개</span></div>' +
      (recent.length ? '<div class="mini-list">' + recent.map(mini).join('') + '</div>' : emptyHTML('최근 본 요리가 없어요', '레시피를 열면 자동으로 기록됩니다')) +
      '<div class="section-head"><h2>내 메모</h2></div>' +
      '<textarea class="memo" id="memo" placeholder="이번 주 장보기, 아이들이 좋아한 요리, 조절한 양념 비율을 적어 두세요.">' + esc(store.memo) + '</textarea>' +
      '<p class="memo-hint" id="memoHint">자동 저장</p>' +
      '<div class="foot"><p>삼둥3합 v' + esc(DATA.meta.version || '1.1.0') + ' · 레시피 ' + RECIPES.length + '선' + (PUB.loaded ? ' + 공개 ' + PUB.recipes.length.toLocaleString() + '선' : '') + '</p>' +
        '<p class="footlinks"><a href="#about">소개 · 사진 출처</a><i>·</i><a href="privacy.html" rel="noopener">개인정보처리방침</a></p></div>' +
    '</div>';
  }

  /* ── 상세 화면 공용 조각 (v1.2 · 원스크린) ─────────────────── */
  // 재료 문자열 안의 수량만 곱한다. (공개 레시피: "올리브오일 1큰술" 같은 문자열)
  function scaleText(txt, f) {
    if (!f || f === 1) return txt;
    return String(txt).replace(/(\d+\s*\/\s*\d+|\d+(?:\.\d+)?)/g, function (m) {
      if (m.indexOf('/') > -1) {
        const p = m.split('/');
        const v = Number(p[0]) / Number(p[1]) * f;
        if (Math.abs(v - Math.round(v)) < 0.06) return String(Math.round(v));
        const fr = [[0.25, '1/4'], [1 / 3, '1/3'], [0.5, '1/2'], [2 / 3, '2/3'], [0.75, '3/4']];
        for (let i = 0; i < fr.length; i++) if (Math.abs(v - fr[i][0]) < 0.06) return fr[i][1];
        return String(Math.round(v * 10) / 10);
      }
      const v = Number(m) * f;
      if (Math.abs(v - Math.round(v)) < 0.06) return String(Math.round(v));
      const fr = [[0.25, '1/4'], [1 / 3, '1/3'], [0.5, '1/2'], [2 / 3, '2/3'], [0.75, '3/4']];
      for (let i = 0; i < fr.length; i++) if (Math.abs(v - fr[i][0]) < 0.06) return fr[i][1];
      return String(Math.round(v * 10) / 10);
    });
  }

  function servPill(r, servings, mini) {
    const base = r.baseServings || 2;
    return '<div class="servpill' + (mini ? ' servpill--mini' : '') + '" role="group" aria-label="인분 조절">' +
      '<button type="button" data-act="serv" data-d="-1" aria-label="인분 줄이기"' + (servings <= 1 ? ' disabled' : '') + '>' + I.minus + '</button>' +
      '<span class="servpill__val"><b>' + servings + '</b>인분</span>' +
      '<button type="button" data-act="serv" data-d="1" aria-label="인분 늘리기"' + (servings >= 8 ? ' disabled' : '') + '>' + I.plus + '</button>' +
      '</div>';
  }

  function compactTop(r, servings, on, sub, moveServings) {
    return '<div class="dtop">' +
      '<button class="circle-btn" type="button" data-act="back" aria-label="뒤로">' + I.back + '</button>' +
      (r.image ? '<img class="dthumb" src="' + r.image + '" alt="" />' : '') +
      '<div class="dtop__t"><h1>' + esc(r.name) + '</h1><p>' + esc(sub || '') + '</p></div>' +
      (moveServings ? '' : servPill(r, servings, true)) +
      '<button class="circle-btn' + (on ? ' is-on' : '') + '" type="button" data-act="fav" data-id="' + r.id + '" aria-label="찜하기" aria-pressed="' + on + '">' + I.heart + '</button>' +
      '</div>';
  }

  function scaleGuide() {
    return '<p class="dguide">손으로 적은 재료와 양 — 인분을 바꾸면 양이 함께 바뀝니다.</p>';
  }

  /* 재료 그림 아이콘은 step-inline.js 한 곳에서 관리한다 (v1.7.10 · 핵심 재료만) */
  function ingIcon(name) { return (window.StepInline ? window.StepInline.icon(name) : ''); }

  /* ── 화면: 레시피 상세(3합) ─────────────────────────────── */
  /* 사진 출처(자유 이용 사진은 저작자·라이선스 표시) */
  function photoLine(r, short) {
    const p = r.photo;
    if (!p) return '';
    if (p.source === '자체 제작') return '<p class="photo-cr">사진 · 삼둥3합 제작</p>';
    if (p.source === 'AI 생성 이미지') return '<p class="photo-cr">사진 · AI 생성 이미지 (삼둥3합)</p>';
    const who = p.artist ? esc(p.artist) : 'Wikimedia Commons';
    const lic = p.license ? ' · ' + esc(p.license) : '';
    return '<p class="photo-cr">사진 · ' + (p.page ? '<a href="' + esc(p.page) + '" target="_blank" rel="noopener noreferrer">' + who + '</a>' : who) + lic + (short ? '' : ' (' + esc(p.source || 'Wikimedia Commons') + ')') + '</p>';
  }

  function photoCreditText(r) {
    const p = r.photo || {};
    if (!p.source) return '';
    if (p.source === '자체 제작') return '삼둥3합 제작(직접 촬영·제작)';
    if (p.source === 'AI 생성 이미지') return 'AI 생성 이미지 · 삼둥3합 제작';
    return (p.artist || 'Wikimedia Commons') + (p.license ? ' · ' + p.license : '') + ' · ' + p.source;
  }

  /* ── v2.7.7 · 한 장 레시피 카드 ─────────────────────────────
     전상숙 님(2026-12-05) — "요리 화면이 보기가 힘들어 가독성이 떨어져.
     차라리 레시피 다운로드에 한 장으로 보기가 훨씬 좋아. 재료에 양만 빨간색으로
     표기하는 것만 넣어서 다운로드에 나오는 것으로 전부 교체해줘."
     · 영상·버튼 바로 아래에 인포그래픽 한 장(제목·칩·실사 사진·재료·만드는 순서)
     · 재료의 양(숫자+단위)만 빨간색 / 글씨는 크게, 줄 간격은 좁게
     · 중간중간 삼둥이 캐릭터(앱 안 공식 이모티콘) */
  const OCR_STK_A = 'assets/images/emoji/e05.webp';   /* 냠냠 */
  const OCR_STK_B = 'assets/images/emoji/e03.webp';   /* 최고 */
  const OCR_UNIT = 'kg|mL|ml|cc|L|g|컵|큰술|작은술|티스푼|스푼|개|쪽|대|장|모|줌|알|마리|통|봉|캔|팩|조각|인분|T|t';

  /* 공개 레시피처럼 한 줄로 된 재료·순서 글에서 양(숫자+단위)만 빨갛게 */
  function redQty(t) {
    const re = new RegExp('([0-9][0-9,]*(?:[.][0-9]+)?(?:[ ]*[~∼-][ ]*[0-9][0-9,]*(?:[.][0-9]+)?)?[ ]*(?:' + OCR_UNIT + '))(?![가-힣])', 'g');
    return esc(t).replace(re, function (m) { return '<b class="ocr__q">' + m + '</b>'; });
  }

  function oneCard(o) {
    const chips = (o.chips || []).filter(Boolean).map(function (c) { return '<span>' + esc(c) + '</span>'; }).join('');
    const ing = (o.ing || []).map(function (x) {
      return '<li class="ocr__ig' + (x.sauce ? ' is-sauce' : '') + '">' +
        '<span class="ocr__nm">' + (x.html != null ? x.html : esc(x.n)) + '</span>' +
        (x.q ? '<b class="ocr__q">' + esc(x.q) + '</b>' : '') + '</li>';
    }).join('');
    const wide = o.ingWide ? ' ocr__ing--wide' : '';
    return '<section class="ocr" id="secCard" aria-label="한 장 레시피">' +
      '<div class="ocr__band"><b>삼둥3합</b><em>한 장 레시피</em></div>' +
      '<div class="ocr__pad">' +
        '<h2 class="ocr__title">' + esc(o.title) + '</h2>' +
        (o.tagline ? '<p class="ocr__tagline">' + esc(o.tagline) + '</p>' : '') +
        (chips ? '<div class="ocr__chips">' + chips + '</div>' : '') +
        '<figure class="ocr__fig' + (o.photo ? '' : ' is-empty') + '">' +
          (o.photo ? '<img class="ocr__img" src="' + esc(o.photo) + '" alt="' + esc(o.title) + ' 완성 사진" decoding="async" />' : '') +
          (o.photoBadge ? '<span class="ocr__badge">' + esc(o.photoBadge) + '</span>' : '') +
          '<img class="ocr__stk ocr__stk--a" src="' + OCR_STK_A + '" alt="" aria-hidden="true" loading="lazy" />' +
        '</figure>' +
        '<div class="ocr__h"><h3>재료</h3><span>' + esc(o.ingNote || '') + '</span></div>' +
        (ing ? '<ul class="ocr__ing' + wide + '">' + ing + '</ul>' : '<p class="ocr__none">재료 정보가 없어요</p>') +
        (o.addBtn || '') +
        '<div class="ocr__h ocr__h--step"><h3>만드는 순서</h3><span>' + esc(o.stepNote || '') + '</span>' +
          '<img class="ocr__stk ocr__stk--b" src="' + OCR_STK_B + '" alt="" aria-hidden="true" loading="lazy" /></div>' +
        (o.steps ? '<ol class="ocr__steps">' + o.steps + '</ol>' : '') +
      '</div>' +
    '</section>';
  }

  function viewDetail(r) {
    const on = store.fav.indexOf(r.id) > -1;
    if (r.recipeSheet) {
      return '<div class="detail detail--one">' +
        '<div class="dtop"><button class="circle-btn" type="button" data-act="back" aria-label="뒤로">' + I.back + '</button>' +
        '<div class="dtop__t"><h1>' + esc(r.name) + '</h1><p>간식 · ' + esc(r.tagline) + '</p></div>' +
        '<button class="circle-btn' + (on ? ' is-on' : '') + '" type="button" data-act="fav" data-id="' + esc(r.id) + '" aria-label="찜하기" aria-pressed="' + on + '">' + I.heart + '</button></div>' +
        '<img src="' + esc(r.image) + '" alt="' + esc(r.recipeAlt) + '" width="941" height="1672" style="display:block;width:100%;height:auto" decoding="async" />' +
        '</div>';
    }
    const base = r.baseServings || 2;
    const servings = state.servings[r.id] || base;
    const NOS = ['①', '②', '③'];

    /* v1.7.10 · 그림은 핵심 주재료 2~4개에만. 양념·기름·물은 글씨만 */
    const ingIcons = (window.StepInline && window.StepInline.plan) ? window.StepInline.plan(r) : {};
    const ingChip = function (x, sauce, ic) {
      return '<span class="ingc' + (sauce ? ' ingc--sauce' : '') + '">' +
        (ic ? '<i class="ingi" aria-hidden="true">' + ic + '</i>' : '') +
        '<span class="ingt">' + esc(x.n) + '</span>' +
        '<b>' + esc(qtyText(x, base, servings)) + '</b></span>';
    };
    const allIng = [].concat(r.ingredients.main || [], r.ingredients.sauce || []);

    // 조리 순서 문장 안에 재료와 인분 양을 직접 넣는다(스티커 박스 없음)
    const stepSeen = {};
    const inl = window.StepInline;
    /* v2.7.7 · 한 장 카드의 '만드는 순서' — 번호 하나에 제목·설명을 붙여 세로로 촘촘하게.
       시계를 누르면 타이머(기존 기능 그대로) */
    const steps = (r.steps || []).map(function (s, i) {
      const body = inl ? inl.render(r, s, servings, stepSeen, qtyText) : esc(s.desc);
      return '<li class="ocr__step" data-act="step">' +
        '<span class="ocr__num">' + (i + 1) + '</span>' +
        '<div class="ocr__sb">' +
          '<p class="ocr__st"><b>' + esc(s.title) + '</b>' +
            (s.timer ? '<button class="ocr__tmr" type="button" data-act="timer" data-sec="' + s.timer + '" data-step="' + esc(r.name + ' · ' + s.title) + '" aria-label="' + fmtDur(s.timer) + ' 타이머">' + I.timer + fmtDur(s.timer) + '</button>' : '') +
          '</p>' +
          '<p class="ocr__sd">' + body + '</p>' +
        '</div>' +
        '</li>';
    }).join('');

    /* v3 · 원본영상 카드 — 채널·사람 이름 없이 '원본 영상 ①·②·③ + 참고 영상'만.
       링크는 그대로 그 영상으로 간다(기능 유지). */
    const ranked = verifiedTopThree(r);
    /* TOP1은 상단 메인 영상에서 볼 수 있어 중복하지 않는다. 아래에는 TOP2 · TOP3만. */
    const rankedCards = ranked ? ranked.slice(1).map(function (v) {
      if (/^[A-Za-z0-9_-]{11}$/.test(v.videoId || '')) {
        return '<a class="vch__card vch__card--thumb" href="' + esc(v.url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(v.author + ' 원본 영상 보기') + '">' +
          '<span class="vch__poster"><img src="https://i.ytimg.com/vi/' + esc(v.videoId) + '/hqdefault.jpg" alt="' + esc(v.author + ' ' + r.name + ' 원본 영상 썸네일') + '" loading="lazy" decoding="async">' +
          '<span class="vch__poster-play" aria-hidden="true">' + I.play + '</span></span>' +
          '<span class="vch__author">' + esc(v.author) + '</span></a>';
      }
      const label = '원본 영상 TOP' + v.rank;
      const time = v.sec ? fmtDur(v.sec) : '';
      return '<a class="vch__card" href="' + esc(v.url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(label + ' ' + v.author + ' 열기') + '">' +
        '<span class="vch__top">' +
          '<span class="vch__logo vch__logo--badge" aria-hidden="true" style="display:flex;align-items:center;justify-content:center;background:#C2410C;color:#fff;font-weight:800;font-size:13px;letter-spacing:-.5px">' + v.rank + '</span>' +
          '<span class="vch__who"><b>' + esc(label) + '</b><i>' + esc(time || '유튜브') + '</i></span>' +
          '<span class="vch__play">' + I.play + '</span>' +
        '</span>' +
        '<span class="vch__title">' + esc(v.author) + ' · 원본 보기</span>' +
      '</a>';
    }).join('') : '';
    const chCards = ranked ? rankedCards : '<div class="vch__pending">원본 영상 확인 중</div><div class="vch__pending">원본 영상 확인 중</div>';
    /* 기존 후보 링크와 검색 데이터는 보존하고, 순위 미확인 시 원본으로 표시하지 않는다. */
    const legacyVideoCandidates = PERSON_ORDER.concat(REF_ORDER).map(function (k, i) {
      const v = (r.videos || {})[k];
      const isRef = k === 'okjubu';
      const isSearch = !v || v.type !== 'video';
      const url = v && v.url ? v.url : searchUrl(k, r.name);
      const label = isRef ? '참고 영상' : '원본 영상 ' + NOS[i];
      const time = (v && v.sec) ? fmtDur(v.sec) : '';
      return '<a class="vch__card' + (isRef ? ' vch__card--ref' : '') + '" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + label + ' 열기">' +
        '<span class="vch__top">' +
          '<span class="vch__logo vch__logo--badge" aria-hidden="true" style="display:flex;align-items:center;justify-content:center;background:' + (isRef ? '#6E6A63' : '#C2410C') + ';color:#fff;font-weight:800;font-size:13px;letter-spacing:-.5px">' + (isRef ? '참' : (i + 1)) + '</span>' +
          '<span class="vch__who"><b>' + label + '</b><i>' + (isSearch ? '유튜브 검색' : esc(time || '유튜브')) + '</i></span>' +
          '<span class="vch__play' + (isSearch ? ' vch__play--search' : '') + '">' + (isSearch ? I.search : I.play) + '</span>' +
        '</span>' +
        '<span class="vch__title">‘' + esc(r.name) + '’ 영상 ' + (isSearch ? '찾기' : '보기') + '</span>' +
        (isRef ? '<span class="vch__badge">참고 영상</span>' : (isSearch ? '<span class="vch__badge vch__badge--on">채널 검색</span>' : '')) +
      '</a>';
    }).join('');

    const buyIds = (r.tools || []).concat(r.shopping || []);
    const buyRows = buyIds.map(function (id) {
      const it = (CFG.items || {})[id];
      if (!it) return '';
      return '<a class="buy-row" href="' + esc(it.url) + '" target="_blank" rel="noopener noreferrer nofollow sponsored">' +
        '<span class="buy-row__ico">' + (it.type === '도구' ? I.pot : I.bag) + '</span>' +
        '<span class="buy-row__txt"><strong>' + esc(it.label) + '</strong><span>' + esc(it.type) + ' · 네이버 쇼핑</span></span>' +
        '<span class="buy-row__go">최저가</span></a>';
    }).join('');
    const tv = CFG.tv || {};
    const tvRow = tv.url ? '<a class="buy-row" href="' + esc(tv.url) + '" target="_blank" rel="noopener noreferrer">' +
      '<span class="buy-row__ico">' + I.play + '</span>' +
      '<span class="buy-row__txt"><strong>' + esc(tv.name || '삼둥3합') + '에서 보기</strong><span>이 요리 영상 모아 보기</span></span>' +
      '<span class="buy-row__go is-tv">보기</span></a>' : '';

    const videoCount = PERSON_ORDER.concat(REF_ORDER).filter(function (k) { return (r.videos || {})[k]; }).length;

    /* v2.6.2 · 아래에 있던 '0:56 짧은 영상으로 보기' 배너는 없앴다.
       그 영상이 이제 위쪽 메인 영상 자리에서 바로 재생되므로, 배너를 지워
       재료·조리 설명이 한 화면 위로 더 올라온다. */

    /* v2.1.0 · 미리보기에 쓸 핵심 조리 단계 (최대 4개) */
    const pvd = (r.steps || []).filter(function (st) { return st && st.title; }).slice(0, 4);

    /* ── v2.6.2 · 상단 메인 영상 = 그 요리의 실제 영상 ─────────────
       전에는 상위 요리에 붙은 스톡 클립(제육볶음인데 기름 튀는 장면)이 나와
       '무관한 영상' 문제가 있었다. 이제는 그 요리로 정리해 둔 실제 유튜브 영상을
       상단 자리에서 음소거 자동재생하고(우하단 '소리'로 소리 켜기), 영상이 없는
       요리는 완성 사진을 단계 자막과 함께 움직인다. */
    function heroMedia(rr, _pv) {
      const sh = mainRecipeVideo(rr);
      if (sh && sh.rank === 1 && !sh.embeddable) {
        return '<div class="hmedia hmedia--pv" data-kind="link">' +
          (rr.image ? '<img class="hmedia__poster" src="' + esc(rr.image) + '" alt="' + esc(rr.name) + ' 완성 사진" />' : '') +
          '<span class="hmedia__vg" aria-hidden="true"></span><span class="hmedia__src"><em>TOP1</em></span>' +
          '<span class="hmedia__go" aria-hidden="true">' + I.play + '</span>' +
          '<a class="hmedia__hit" href="' + esc(sh.url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(rr.name) + ' TOP1 유튜브 원본 보기"></a></div>';
      }
      if (sh && sh.type !== 'ig' && sh.videoId) {
        const origin = location.protocol.indexOf('http') === 0 ? location.origin : '';
        const qs = 'autoplay=1&mute=1&loop=1&playlist=' + sh.videoId +
          '&playsinline=1&rel=0&modestbranding=1&iv_load_policy=3&controls=0&disablekb=1&fs=0&enablejsapi=1' +
          (origin ? '&origin=' + encodeURIComponent(origin) : '');
        return '<div class="hmedia hmedia--yt" data-hero data-kind="yt" data-vid="' + esc(sh.videoId) + '">' +
          '<iframe class="hmedia__frame" src="https://www.youtube.com/embed/' + esc(sh.videoId) + '?' + qs + '"' +
            ' title="' + esc(sh.title || rr.name) + '" tabindex="-1" aria-hidden="true"' +
            ' allow="autoplay; encrypted-media; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin"></iframe>' +
          '<span class="hmedia__vg" aria-hidden="true"></span>' +
          (rr.image ? '<img class="hmedia__poster" src="' + esc(rr.image) + '" alt="' + esc(rr.name) + ' 영상" />' : '') +
          '<span class="hmedia__src"><em>' + (sh.rank === 1 ? 'TOP1' : '영상') + '</em>' + (sh.sec ? '<i>' + fmtDur(sh.sec) + '</i>' : '') + '</span>' +
          '<span class="hmedia__hint" aria-hidden="true">' + I.play + '눌러서 영상 보기</span>' +
          '<button class="hmedia__snd" type="button" data-act="hero-sound" aria-pressed="false" aria-label="영상 소리 켜기">' +
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5h3.6L12 6v12l-4.4-3.5H4z"/><path d="M15.4 9.2a4 4 0 0 1 0 5.6"/></svg><b>소리</b></button>' +
          '<button class="hmedia__hit" type="button" data-act="short" aria-label="' + esc(rr.name) + ' 영상 크게 보기"></button>' +
        '</div>';
      }
      const sts = pvd;
      return '<div class="hmedia hmedia--pv hmedia--dyn" data-hero data-kind="dyn">' +
        (rr.image ? '<img class="hmedia__poster" src="' + esc(rr.image) + '" alt="' + esc(rr.name) + ' 완성 사진" />' : '<span class="hmedia__noimg">' + I.pot + '</span>') +
        '<span class="hmedia__sweep" aria-hidden="true"></span>' +
        '<span class="hmedia__vg" aria-hidden="true"></span>' +
        (sts.length ? '<span class="hmedia__bars" aria-hidden="true">' + sts.map(function () { return '<i><b></b></i>'; }).join('') + '</span>' : '') +
        (sts.length ? '<span class="hmedia__cap">' + sts.map(function (st, i) {
          return '<i class="hmedia__step' + (i === 0 ? ' is-on' : '') + '"><em>' + (i + 1) + '</em><b>' + esc(st.title) + '</b>' + (st.timer ? '<u>' + fmtDur(st.timer) + '</u>' : '') + '</i>';
        }).join('') + '</span>' : '') +
        '<span class="hmedia__go" aria-hidden="true">' + I.play + '</span>' +
        '<button class="hmedia__hit" type="button" data-act="preview" aria-label="조리 미리보기 열기"></button>' +
      '</div>';
    }

    /* v2.1.0 · 광고 없는 미리보기에 쓸 핵심 조리 3단계 */
    const pv = (r.steps || []).filter(function (st) { return st && st.title; }).slice(0, 3);

    /* v2.3.0 · 상단 미디어 = 그 요리의 실제 영상.
         · 실제 유튜브 영상이 있으면: 상단에서 바로 음소거 자동재생 (우하단 '소리')
         · 없으면: 사진 한 장이 아니라 1.8초마다 단계가 바뀌며 줌·크롭·슬라이드로 움직인다 */
    const heroVideo = mainRecipeVideo(r);
    const hasHeroVid = !!(heroVideo && heroVideo.type !== 'ig' && heroVideo.videoId);
    return '<div class="detail detail--one detail--compact-master">' +
      compactTop(r, servings, on, r.time + '분 · ' + r.difficulty + ' · ' + r.category, true) +

      '<div class="dtop2">' +
        '<div class="dtop2__pic">' +
          heroMedia(r, pv) +
          /* 영상이 올라간 칸은 사진 출처 줄을 빼서 자막과 겹치지 않게 한다(출처는 아래 '소개·사진 출처'에 그대로 남는다) */
          (COOK[r.id] || hasHeroVid ? '' : photoLine(r, true)) +
        '</div>' +
        '<div class="dtop2__acts" role="group" aria-label="빠른 실행">' +
          '<button class="dact dact--video" type="button" data-act="add-shop" data-id="' + esc(r.id) + '">' +
            '<span class="dact__ico">' + I.bag + '</span><b>장보기</b></button>' +
          /* 2026-12-24 승인 · 기존 색상을 유지하고 중복 기능을 상단으로 모음. */
          '<button class="dact dact--share" type="button" data-act="x-dl" data-id="' + esc(r.id) + '">' +
            '<span class="dact__ico">' + I.share + '</span><b>공유/저장</b></button>' +
          '<button class="dact dact--shop dact--dl" type="button" data-act="tip-sheet" data-id="' + esc(r.id) + '">' +
            '<span class="dact__ico">' + I.tip + '</span><b>3합포인트</b></button>' +
          '<a class="dact dact--deal" href="' + SHOP_URL + '" target="_blank" rel="noopener sponsored nofollow" aria-label="쌈둥하우스 인포크링크에서 최저가로 장보기">' +
            '<span class="dact__ico">' + I.tag + '</span><b>최저가</b></a>' +
        '</div>' +
      '</div>' +

      /* v3 · 무이름 안전판 한 장 레시피 — 비법 ①·②·③ + 조리 순서.
         다운로드(PNG)도 같은 카드로 저장된다(chefcard.js model 공유). */
      (window.S3CH ? window.S3CH.sheetHTML(r, servings, qtyText, servPill(r, servings, false)) : '') +
      (r.handling ? '<div class="dsec dsec--handling"><div class="handling">' + I.leaf + '<p><b>손질 팁</b>' + esc(r.handling) + '</p></div></div>' : '') +

      recipeShopSec(r) +

      /* v1.7.1 · 원본영상: 4명 채널 버튼 카드를 펼쳐서 (중복 얇은 줄 없음) */
      '<section class="dsec dsec--videos" id="secVideos">' +
        '<div class="dsec__h"><h2>원본영상</h2><span>' + (ranked ? '영상을 눌러 보세요' : '원본 확인 중') + '</span></div>' +
        '<div class="vch">' + chCards + '</div>' +
        (ranked && ranked.some(function(v){return !v.playbackConfirmed;}) ? '<p class="note-line">확인한 원본 후보 내 조회수 순위 · 실제 재생은 추가 검수 중입니다.</p>' : '') +
        '<p class="note-line">카드를 누르면 그 영상의 공식 유튜브로 이동합니다. 영상의 권리는 각 제작자에게 있으며, 이 앱은 각 채널과 제휴 관계가 없습니다.</p>' +
      '</section>' +

      /* 소개 · 사진 출처 — 아주 작은 한 줄 링크 (큰 버튼과 겹치지 않게) */
      '<details class="dmore2" id="secAbout">' + '<summary>' + I.pot + '<span>소개 · 사진 출처</span>' + I.arrow + '</summary><div class="dpanel dpanel--flat">' +
        '<p class="legalnote">' + NOTICE.full + '</p>' +
        (r.intro ? '<p class="dintro" style="margin-top:8px">' + esc(r.intro) + '</p>' : '') +
        '<div class="srcline"><p>' + NOTICE.tip + '</p></div>' +
        (buyRows || tvRow ? '<div class="buy-list" style="margin-top:12px">' + tvRow + buyRows + '</div><p class="disclosure">' + esc(CFG.disclosure || '') + '</p>' : '') +
        ((COOK[r.id]) ? '<div class="srcline"><p>조리 과정 영상 · Pexels 무료 라이선스 클립 4컷을 조리 순서대로 6~7초로 편집 (삼둥3합) · <a href="https://www.pexels.com/license/" target="_blank" rel="noopener noreferrer">Pexels 라이선스</a></p></div>' : '') +
        '<div class="srcline"><p>사진 · ' + esc(photoCreditText(r)) + '</p>' +
        '<p>출처 · 삼둥3합</p></div>' +
        '<div class="legallinks"><a href="#about">사진 출처 · 저작권 전체 보기 ' + I.arrow + '</a>' +
        '<a href="privacy.html" rel="noopener">개인정보처리방침</a></div>' +
      '</div></details>' +

      memoReviewBlock(r) +
      '<div class="foot"><p>삼둥3합 · 집밥 한 끼</p></div>' +
    '</div>';
  }

  /* ══ v2.9.10 · 2026-12-22 대표님 #81501 확정 — 레시피 상세 맨 아래 2칸
     · 🔒 나만 보는 요리 메모 (레시피별 자동 저장 localStorage · 다른 사람에게 안 보임)
     · 💬 해봤어요! 한 줄 후기 (한 줄만 써도 OK · 사진 선택 · 홈 카드에도 바로 반영)
     시안 정본: work/s3hap_home_preview/20261222_rank3/preview_memo.png (rv_memo.css) ══ */
  function memoReviewBlock(r) {
    const rid = String(r.id || '');
    if (!rid) return '';
    const name = String(r.name || r.dish || '');
    const img = r.image || (pubPhoto(r).src || '');
    const memo = mmGet(rid);
    const mine = rvLoad().filter(function (x) { return x.rid === rid; })
      .sort(function (a, b) { return (b.t || 0) - (a.t || 0); });
    const feed = mine.length ? mine.map(function (rv) {
      return '<div class="memo-feed__item">' +
        (rv.img ? '<img class="memo-feed__img" src="' + esc(rv.img) + '" alt="후기 사진" loading="lazy" />' : '') +
        '<b>' + esc(rv.who || '나') + '</b>' +
        '<span class="memo-feed__tx">' + esc(rv.rname || name) + (rv.text ? ' · ' + esc(rv.text) : '') + '</span>' +
        '<i>' + esc(rvAgo(rv.t)) + '</i></div>';
    }).join('') : '<p class="memo-feed__none">아직 이 요리에 남긴 한 줄 후기가 없어요. 첫 후기를 남겨 보세요!</p>';
    return '<section class="memo-card" id="rvMemoCard" aria-label="나만 보는 요리 메모와 한 줄 후기">' +
      '<div class="memo-head">' +
        '<div class="memo-recipe">' +
          (img ? '<img src="' + esc(img) + '" alt="' + esc(name) + '" loading="lazy" />' : '') +
          '<div><b>' + esc(name) + '</b><i>이 요리에만 따로 남겨요 · 나만 보는 메모</i></div>' +
        '</div>' +
      '</div>' +
      '<div class="memo-grid">' +
        '<section class="memo-cell">' +
          '<div class="memo-cell__t"><span class="ic" aria-hidden="true">🔒</span><b>나만 보는 요리 메모</b><i>나만 봐요 · 마음 편히 적어 두세요</i></div>' +
          '<div class="memo-box">' +
            '<textarea id="rvMemo" data-rid="' + esc(rid) + '" rows="2" maxlength="400" aria-label="나만 보는 요리 메모" placeholder="예: 간장 반 스푼 줄이니 딱! 다음엔 5분 덜 끓이기">' + esc(memo) + '</textarea>' +
            '<span class="saved' + (memo ? ' is-on' : '') + '" id="rvMemoSaved">' + (memo ? '저장됨 ✓' : '자동 저장') + '</span>' +
          '</div>' +
          '<p class="memo-help">내 입맛 팁을 레시피마다 따로 적어 둘 수 있어요. 다른 사람에게는 보이지 않아요.</p>' +
        '</section>' +
        '<section class="memo-cell">' +
          '<div class="memo-cell__t"><span class="ic" aria-hidden="true">💬</span><b>해봤어요! 한 줄 후기</b><i>사진 없이 한 줄만 OK · 사진은 선택</i></div>' +
          '<div class="memo-feed" id="rvFeed">' + feed + '</div>' +
          '<div class="memo-input">' +
            '<input id="rvOne" type="text" maxlength="80" autocomplete="off" placeholder="한 줄 후기 — 예: 애들이 두 그릇 먹었어요 👍" aria-label="한 줄 후기" />' +
            '<div class="memo-input__acts">' +
              '<button class="memo-photo" type="button" data-act="rv-photo-inline" data-rid="' + esc(rid) + '">📷 사진 추가 <small>선택</small></button>' +
              '<span id="rvInlinePrev"></span>' +
              '<button class="memo-send" type="button" data-act="rv-send" data-rid="' + esc(rid) + '">올리기</button>' +
            '</div>' +
          '</div>' +
          '<p class="memo-help">한 줄만 써도 충분해요. 사진은 있으면 좋고, 없어도 OK!</p>' +
        '</section>' +
      '</div>' +
      '<p class="memo-foot"><b>💬 한 줄 후기</b>는 홈 ‘해봤어요!’에 바로 올라가고 · <b>🔒 요리 메모</b>는 나만 봐요</p>' +
    '</section>';
  }

  /* ── 한 줄 후기 작성 모달 (홈 ‘✏️ 글·사진 남기기 +’) ─────────── */
  const RV_PENDING = { img: '' };   /* 모달에서 고른 사진 */
  const RV_INLINE = { img: '', rid: '' };   /* 상세 인라인 입력에서 고른 사진 */
  function rvShrink(file, cb) {
    const fr = new FileReader();
    fr.onload = function () {
      const im = new Image();
      im.onload = function () {
        const w = im.width, h = im.height, sc = Math.min(1, 720 / Math.max(w, h));
        const c = document.createElement('canvas');
        c.width = Math.round(w * sc); c.height = Math.round(h * sc);
        const g = c.getContext('2d');
        g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
        g.drawImage(im, 0, 0, c.width, c.height);
        cb(c.toDataURL('image/jpeg', 0.68));
      };
      im.onerror = function () { toast('사진을 읽지 못했어요'); };
      im.src = fr.result;
    };
    fr.onerror = function () { toast('사진을 읽지 못했어요'); };
    fr.readAsDataURL(file);
  }
  function rvRenderPhoto(kind) {
    if (kind === 'inline') {
      const box = document.getElementById('rvInlinePrev');
      if (box) box.innerHTML = RV_INLINE.img ?
        '<span class="rv-prev"><img src="' + esc(RV_INLINE.img) + '" alt="후기 사진" /><button type="button" data-act="rv-photo-del" data-kind="inline" aria-label="사진 빼기">✕</button></span>' : '';
    } else {
      const box = document.getElementById('rvPhotoPrev');
      if (box) box.innerHTML = RV_PENDING.img ?
        '<span class="rv-prev"><img src="' + esc(RV_PENDING.img) + '" alt="후기 사진" /><button type="button" data-act="rv-photo-del" data-kind="sheet" aria-label="사진 빼기">✕</button></span>' : '';
    }
  }
  function rvAskPhoto(kind, rid) {
    let inp = document.getElementById('rvFileInput');
    if (!inp) {
      inp = document.createElement('input');
      inp.type = 'file'; inp.accept = 'image/*'; inp.id = 'rvFileInput';
      inp.style.display = 'none';
      document.body.appendChild(inp);
      inp.addEventListener('change', function () {
        const f = inp.files && inp.files[0];
        inp.value = '';
        if (!f) return;
        const k = inp.dataset.kind || 'sheet';
        rvShrink(f, function (url) {
          if (k === 'inline') { RV_INLINE.img = url; RV_INLINE.rid = inp.dataset.rid || ''; }
          else RV_PENDING.img = url;
          rvRenderPhoto(k);
        });
      });
    }
    inp.dataset.kind = kind;
    inp.dataset.rid = rid || '';
    inp.click();
  }
  function rvSheetEl() {
    let sheet = document.getElementById('rvSheet');
    if (sheet) return sheet;
    sheet = document.createElement('div');
    sheet.className = 'sheet rv-sheet';
    sheet.id = 'rvSheet';
    sheet.hidden = true;
    const opts = RECIPES.slice().sort(function (a, b) {
      return String(a.name || '').localeCompare(String(b.name || ''), 'ko');
    }).map(function (r) {
      return '<option value="' + esc(r.id) + '">' + esc(r.name) + '</option>';
    }).join('');
    sheet.innerHTML = '<div class="sheet__panel rv-panel" role="dialog" aria-modal="true" aria-labelledby="rvSheetT">' +
      '<div class="sheet__grip"></div>' +
      '<div class="rv-panel__h">' +
        '<div><b id="rvSheetT">💬 해봤어요! 한 줄 후기</b><i>해 본 요리, 한 줄이면 충분해요</i></div>' +
        '<button class="rv-x" type="button" data-act="rv-close" aria-label="닫기">' + I.close + '</button>' +
      '</div>' +
      '<label class="rv-field"><span>어떤 요리였나요? <em>필수</em></span>' +
        '<select id="rvRecipe"><option value="">요리를 골라 주세요</option>' + opts + '</select></label>' +
      '<label class="rv-field"><span>한 줄 후기 <em>필수</em></span>' +
        '<input id="rvText" type="text" maxlength="80" autocomplete="off" placeholder="예: 간장 반 스푼 줄이니 딱!" /></label>' +
      '<div class="rv-field"><span>사진 <em>선택</em></span>' +
        '<div class="rv-photo-row"><button class="rv-photo" type="button" data-act="rv-photo">📷 사진 추가</button>' +
        '<div class="rv-photo-prev" id="rvPhotoPrev"></div></div></div>' +
      '<button class="rv-submit" type="button" data-act="rv-save">올리기</button>' +
      '<p class="rv-note">한 줄 후기는 지금 이 기기에만 저장돼요.</p>' +
    '</div>';
    document.body.appendChild(sheet);
    sheet.addEventListener('click', function (e) { if (e.target === sheet) closeReviewSheet(); });
    return sheet;
  }
  function openReviewSheet(rid) {
    const sheet = rvSheetEl();
    RV_PENDING.img = '';
    rvRenderPhoto('sheet');
    const sel = document.getElementById('rvRecipe');
    const txt = document.getElementById('rvText');
    if (rid) {
      const r = byId(rid) || (PUB.loaded ? pubById(rid) : null);
      if (r && !sel.querySelector('option[value="' + rid + '"]')) {
        const o = document.createElement('option');
        o.value = rid; o.textContent = r.name; sel.appendChild(o);
      }
      sel.value = rid;
    } else sel.value = '';
    if (txt) txt.value = '';
    sheet.hidden = false;
    ovOpen('rv', closeReviewSheet);
    setTimeout(function () { if (txt) txt.focus(); }, 60);
  }
  function closeReviewSheet() {
    const s = document.getElementById('rvSheet');
    if (s) s.hidden = true;
    ovClose('rv');
  }
  function rvAdd(rid, text, img) {
    const r = byId(rid) || (PUB.loaded ? pubById(rid) : null);
    if (!r) { toast('요리를 찾지 못했어요'); return false; }
    const list = rvLoad();
    list.unshift({ id: 'rv' + Date.now(), rid: r.id, rname: (r.dish || r.name), text: text, img: img || '', who: rvWho(), t: Date.now() });
    if (list.length > 200) list.length = 200;
    if (!rvSave(list)) { toast('후기를 저장하지 못했어요. 기기 저장 공간을 확인해 주세요'); return false; }
    return true;
  }
  function rvSubmitSheet() {
    const sel = document.getElementById('rvRecipe');
    const txt = document.getElementById('rvText');
    const rid = sel ? sel.value : '';
    const v = txt ? txt.value.trim() : '';
    if (!rid) { toast('어떤 요리였는지 골라 주세요'); if (sel) sel.focus(); return; }
    if (!v) { toast('한 줄 후기를 적어 주세요'); if (txt) txt.focus(); return; }
    if (!rvAdd(rid, v.slice(0, 80), RV_PENDING.img)) return;
    RV_PENDING.img = '';
    closeReviewSheet();
    route(true);
    toast('한 줄 후기를 남겼어요');
  }
  function rvSubmitInline(rid) {
    const inp = document.getElementById('rvOne');
    const v = inp ? inp.value.trim() : '';
    if (!rid) return;
    if (!v) { toast('한 줄 후기를 적어 주세요'); if (inp) inp.focus(); return; }
    const img = (RV_INLINE.rid === rid) ? RV_INLINE.img : '';
    if (!rvAdd(rid, v.slice(0, 80), img)) return;
    RV_INLINE.img = ''; RV_INLINE.rid = '';
    route(true);
    toast('한 줄 후기를 남겼어요');
  }

  /* ── 화면: 공개 레시피 상세 (v1.2 · 원스크린 + 한국어 번역) ── */
  /* v2.4.1 · 상단을 좌우 반반으로 — 왼쪽 완성 사진 / 오른쪽 재료(작게, 한눈에) */
  const PUB_FALLBACK = { '반찬': 'sigeumchi-namul', '고기': 'jeyuk', '밥·덮밥·간식': 'bibimbap', '국·찌개': 'doenjang-jjigae' };

  function pubPhoto(r) {
    const slug = (PUBPH.map && PUBPH.map[r.id]) || PUB_FALLBACK[r.category] || 'bibimbap';
    return { src: 'assets/images/' + slug + '.jpg', exact: !!(PUBPH.map && PUBPH.map[r.id]) && !PUBPH.approx[r.id] };
  }

  /* 요리에 어울리는 세쌍둥이 그림 — 작게 한 컷만 (사진 갈래에 맞춰) */
  const CHIBI = {
    't05_a.png': ['crispy-chicken', 'yangnyeom-chicken', 'ganjang-chicken', 'maneul-tongdak', 'dakgangjeong',
      'kkanpunggi', 'cheese-buldak', 'dakgalbi', 'dakbokkeumtang', 'jjimdak', 'saewoo-bokkeumbap'],
    's08.png': ['bibimbap', 'curry-rice', 'omurice', 'kimchi-bokkeumbap', 'jeyuk-deopbap', 'tuna-kimchi-rice',
      'ganjang-egg-rice', 'tuna-mayo-deopbap', 'spam-mayo', 'chicken-mayo', 'gyudon', 'janchi-guksu', 'kalguksu',
      'bibim-guksu', 'bibim-naengmyeon', 'mul-naengmyeon', 'tteokbokki', 'rabokki', 'yaki-udon'],
    's13.png': ['doenjang-jjigae', 'sundubu-jjigae', 'kimchi-jjigae', 'budae-jjigae', 'miyeokguk', 'galbitang',
      'samgyetang', 'yukgaejang', 'gamjatang', 'dongtae-jjigae', 'cheonggukjang', 'biji-jjigae', 'tteokguk',
      'sundaeguk', 'galbi-jjim'],
    's07.png': ['strawberry-cake', 'lemon-tart', 'marshmallow-cookie', 'cup-tiramisu', 'hotteok', 'yakgwa',
      'bungeoppang', 'croffle', 'scone', 'egg-tart', 'dubai-cookie', 'souffle-pancake', 'yogurt-cheesecake',
      'songpyeon', 'red-lace-cups', 'strawberry-santa']
  };
  function pubChibi(r) {
    const slug = (pubPhoto(r).src || '').replace(/^assets\/images\//, '').replace(/\.jpg$/, '');
    const keys = Object.keys(CHIBI);
    for (let i = 0; i < keys.length; i++) if (CHIBI[keys[i]].indexOf(slug) > -1) return keys[i];
    return 's15.png';
  }

  function pubHead(r, servings, f) {
    const ing = (r.ingredients || []).map(function (x) { return scaleText(x, f); });
    const ph = pubPhoto(r);
    return '<div class="phead">' +
      '<figure class="phead__pic">' +
        '<img class="phead__img" src="' + ph.src + '" alt="' + esc(r.name) + ' 완성 사진" decoding="async" ' +
          'onerror="this.parentNode.classList.add(&quot;is-noimg&quot;);this.remove()" />' +
        '<span class="phead__noimg">' + I.pot + '<em>사진 준비 중</em></span>' +
        '<span class="phead__tag' + (ph.exact ? '' : ' is-ref') + '">' + (ph.exact ? '완성 사진' : '참고 사진') + '</span>' +
        '<span class="phead__chibi"><img src="assets/images/stickers/' + pubChibi(r) + '" alt="삼둥이 캐릭터" loading="lazy" /></span>' +
      '</figure>' +
      '<div class="phead__ing">' +
        '<p class="phead__h"><img src="assets/images/stickers/s18.png" alt="" loading="lazy" />재료<em>' + servings + '인분</em></p>' +
        '<ul class="phead__list">' +
          (ing.length
            ? ing.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('')
            : '<li class="is-empty">원문에 재료가 비어 있어요</li>') +
        '</ul>' +
        '<span class="phead__more" aria-hidden="true">아래로 더<svg viewBox="0 0 24 24"><path d="M6 9.5 12 15.5 18 9.5"/></svg></span>' +
        '<span class="phead__foot">' + (ing.length ? '재료 ' + ing.length + '가지 ·' : '') + ' 인분을 바꾸면 수량도 바뀌어요</span>' +
      '</div>' +
    '</div>';
  }

  function viewPubDetail(r) {
    const base = 2;
    const servings = state.servings[r.id] || base;
    const f = servings / base;
    const nut = [];
    if (r.kcal) nut.push('열량 ' + esc(r.kcal) + 'kcal');
    if (r.na) nut.push('나트륨 ' + esc(r.na) + 'mg');
    if (r.kind) nut.push(esc(r.kind));
    if (r.method) nut.push(esc(r.method));

    const ing = (r.ingredients || []).map(function (x) {
      const t = scaleText(x, f);
      const sauce = /양념|소스|간장|고추장|설탕|식초|소금|후추|기름|맛술|식용유|올리브 ?오일|참기름|버터|마요|케첩/.test(t);
      return '<span class="ingc' + (sauce ? ' ingc--sauce' : '') + '">' + esc(t) + '</span>';
    }).join('');

    const steps = (r.steps || []).map(function (s, i) {
      return '<li class="ocr__step" data-act="step"><span class="ocr__num">' + (i + 1) + '</span><div class="ocr__sb"><p class="ocr__sd">' + redQty(s) + '</p></div></li>';
    }).join('');

    return '<div class="detail detail--one detail--pub">' +
      compactTop(r, servings, false, (r.country === '동남아·기타' ? '기타' : r.country) + ' · 공개 레시피' + (nut.length ? ' · ' + nut.join(' · ') : '')) +
      (r.nameEn ? '<p class="dorig">원문 · ' + esc(r.nameEn) + '</p>' : '') +

      oneCard({
        title: r.name,
        chips: [r.country === '동남아·기타' ? '기타' : r.country, r.kind, r.method, r.kcal ? r.kcal + 'kcal' : '', servings + '인분'],
        photo: pubPhoto(r).src,
        photoBadge: pubPhoto(r).exact ? '완성 사진' : '참고 사진',
        ingNote: servings + '인분 기준 · ' + (r.ingredients || []).length + '가지 · ' + (/TheMealDB/.test(r.source || '') ? '한국어 번역' : '원문 표기'),
        ingWide: true,
        ing: (r.ingredients || []).map(function (x) { return { html: redQty(scaleText(x, f)) }; }),
        stepNote: (r.steps || []).length + '단계',
        steps: steps
      }) +

      '<details class="dmore"><summary>원문 출처 · 더 보기</summary><div class="dpanel">' +
        '<div class="srcline"><p>출처 · ' + esc(r.source) + '</p>' +
        '<a href="' + esc(r.sourceUrl) + '" target="_blank" rel="noopener noreferrer">원문 보기' + I.arrow + '</a>' +
        '<p class="note-line">공개 데이터를 한국어로 옮긴 레시피입니다. 원문에는 사진·3합 팁이 없어, 위 사진은 삼둥3합이 같은 이름·같은 갈래의 요리 사진 중에서 고른 것입니다(실제 완성 모습과 다를 수 있어요).</p></div>' +
      '</div></details>' +

      (window.S3X ? window.S3X.downloadBtn(r) : '') +
      recipeShopSec(r) +
      memoReviewBlock(r) +
      ((r.steps || []).length > 12 ? '' : '<div class="foot"><p>삼둥3합 · 공개 레시피(한국어 번역)</p></div>') +
    '</div>';
  }

  /* ── 렌더 ───────────────────────────────────────────────── */
  /* ── 화면: 소개 · 저작권 · 고지 ────────────────────── */
  function viewAbout() {
    const C = window.S3HAP_CREDITS || { photos: [], fonts: [] };
    const photos = C.photos || [];
    const selfMade = photos.filter(function (p) { return p.source === '자체 제작'; }).length;
    const aiMade = photos.filter(function (p) { return p.source === 'AI 생성 이미지'; }).length;
    /* 2026-12-24 · 샐러드 20종은 Pexels 무료 라이선스 사진 */
    const pexelsMade = photos.filter(function (p) { return p.source === 'Pexels'; }).length;
    const credits = C.byLicense || {};
    /* v2.7.3 · CC 라이선스는 ①저작자 ②라이선스명 ③라이선스 원문 링크 ④변경 사실 표시를 요구한다 */
    const LIC_URL = {
      'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/deed.ko',
      'Public domain': 'https://creativecommons.org/publicdomain/mark/1.0/deed.ko',
      'CC BY 2.0': 'https://creativecommons.org/licenses/by/2.0/deed.ko',
      'CC BY 3.0': 'https://creativecommons.org/licenses/by/3.0/deed.ko',
      'CC BY 4.0': 'https://creativecommons.org/licenses/by/4.0/deed.ko',
      'CC BY 2.0 kr': 'https://creativecommons.org/licenses/by/2.0/kr/deed.ko',
      'CC BY-SA 1.0': 'https://creativecommons.org/licenses/by-sa/1.0/deed.ko',
      'CC BY-SA 2.0': 'https://creativecommons.org/licenses/by-sa/2.0/deed.ko',
      'CC BY-SA 2.0 kr': 'https://creativecommons.org/licenses/by-sa/2.0/kr/deed.ko',
      'CC BY-SA 2.5': 'https://creativecommons.org/licenses/by-sa/2.5/deed.ko',
      'CC BY-SA 3.0': 'https://creativecommons.org/licenses/by-sa/3.0/deed.ko',
      'CC BY-SA 4.0': 'https://creativecommons.org/licenses/by-sa/4.0/deed.ko',
      'KOGL Type 1': 'https://www.kogl.or.kr/info/licenseType1.do',
      'Pexels License': 'https://www.pexels.com/license/'
    };
    const licRows = Object.keys(credits).sort(function (a, b) { return credits[b] - credits[a]; })
      .map(function (k) {
        const u = LIC_URL[k];
        return '<span class="lic"><b>' + (u ? '<a href="' + u + '" target="_blank" rel="noopener noreferrer">' + esc(k) + '</a>' : esc(k)) + '</b>' + credits[k] + '장</span>';
      }).join('');

    const list = photos.map(function (p) {
      const w = p.source === '자체 제작'
        ? '삼둥3합 제작'
        : p.source === 'AI 생성 이미지'
          ? 'AI 생성 이미지 · 삼둥3합 제작'
          : '<a href="' + esc(p.page) + '" target="_blank" rel="noopener noreferrer">' + esc(p.artist || 'Wikimedia Commons') + '</a> · ' + esc(p.license || '');
      return '<li><span class="crn">' + esc(p.name) + '</span><span class="crw">' + w + '</span></li>';
    }).join('');

    const fontRows = (C.fonts || []).map(function (f) {
      return '<li><b>' + esc(f.name) + '</b> · ' + esc(f.license) + ' <a href="' + esc(f.url) + '" target="_blank" rel="noopener noreferrer">원문</a></li>';
    }).join('');

    return '<div class="page about">' +
      '<div class="about-head">' +
        '<button class="circle-btn" type="button" data-act="back" aria-label="뒤로">' + I.back + '</button>' +
        '<h1>소개 · 저작권</h1>' +
        '<p>삼둥3합이 어떤 앱인지, 어떤 자료를 어떻게 썼는지 정리해 뒀습니다.</p>' +
      '</div>' +

      '<section class="legalbox">' +
        '<h2>비공식 큐레이션 앱입니다</h2>' +
        '<p>' + NOTICE.full + '</p>' +
        '<p>영상은 각 채널의 공식 유튜브로 보내 드리고, 앱은 영상을 복제·재업로드하지 않습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>앱 소개</h2>' +
        '<p>공개된 집밥 영상에서 다룬 요리를 한곳에 모아, 재료·분량·순서를 바로 따라 할 수 있게 정리한 앱입니다. 요리마다 그 요리를 다룬 원본 영상의 채널로 이동할 수 있고, 참고 채널도 함께 표시합니다.</p>' +
        '<p>요리 이름으로 찾지 못하면 각 채널의 검색으로 바로 보내 드리고, 그 밖에 식품의약품안전처 공개 레시피도 함께 보여 줍니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>레시피와 3합 비법</h2>' +
        '<p>' + NOTICE.tip + '</p>' +
        '<p>요리 사진은 저작권이 자유로운 공개 사진(CC0 · CC BY · CC BY-SA 등)과 AI로 새로 만든 이미지이며, 사진마다 지은이·라이선스를 표시했습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>짧은 영상 · 바이럴 레시피</h2>' +
        '<p>모든 레시피에는 <b>유튜브 영상 하나</b>를 연결했습니다(136개 중 116개는 3분 이내). 재생 버튼을 누르면 앱 안에서 바로 열리고, 영상 제목·채널과 ‘유튜브에서 보기’ 버튼을 함께 보여 줍니다. 영상은 각 제작자의 것이며 앱은 복제·재업로드하지 않고, 어떤 채널과도 제휴 관계가 없습니다.</p>' +
        '<p>디저트·베이커리·비법소스 등 일부 레시피는 <b>인스타그램·틱톡·스레드에서 화제가 된 공개 레시피</b>(예: 스레드 @omgdayyy의 만두피 비엔나롤·레몬 타르트)를 참고해 재료·순서를 앱에 맞게 정리한 것입니다. 원작자의 조리법과 다를 수 있고, 사진은 실제 완성 모습과 다를 수 있습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>공개 데이터</h2>' +
        '<ul class="plain">' +
          '<li><b>식품의약품안전처 조리식품의 레시피 DB</b> — 공개 데이터 1,134건(이용 허락범위 제한 없음)</li>' +
        '</ul>' +
        '<p class="small">공개 데이터는 원문을 그대로 옮겼으며, 앱은 여기에 사진·3합 팁을 더하지 않습니다. 원문 링크는 각 레시피의 ‘원문 출처 · 더 보기’에 있습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>사진 출처 (' + (C.total || photos.length) + '장)</h2>' +
        '<p class="small">음식 사진은 ' + [
          (photos.length - selfMade - aiMade - pexelsMade) + '장은 Wikimedia Commons의 자유 이용 사진',
          pexelsMade ? pexelsMade + '장은 Pexels 무료 라이선스 사진' : '',
          selfMade ? selfMade + '장은 직접 제작한 사진' : '',
          aiMade ? aiMade + '장은 AI로 새로 만든 이미지' : ''
        ].filter(Boolean).join(', ') + '입니다. 원본 사진은 정사각형으로 자르고 크기를 줄여 실었으며(변경 사실 표시), 그 2차적저작물은 원래 라이선스(CC BY · CC BY-SA · Pexels License 등)를 그대로 따릅니다. 라이선스 이름을 누르면 원문 조건을 볼 수 있습니다.</p>' +
        '<div class="licrow">' + licRows + '</div>' +
        '<details class="crbox"><summary>사진별 지은이 · 라이선스 전체 보기 (' + photos.length + '장)</summary>' +
          '<ol class="crlist">' + list + '</ol></details>' +
        '<p class="small">사진 이름을 누르면 원본 페이지(사진 출처)로 이동합니다. AI로 새로 만든 이미지는 앱을 위해 생성한 것이며 다른 사진을 쓰지 않았습니다.</p>' +
      '</section>' +

      (C.tools && C.tools.length ? (
      '<section class="aboutsec">' +
        '<h2>조리도구 상품 사진 (' + C.tools.length + '장)</h2>' +
        '<p class="small">장보기·추천 상품의 조리도구 사진은 Wikimedia Commons의 자유 이용 사진(CC BY · CC BY-SA · CC0)입니다. 지은이와 라이선스를 아래에 적었고, 사진을 정사각형으로 자른 2차적저작물은 원래 라이선스를 그대로 따릅니다.</p>' +
        '<details class="crbox"><summary>도구 사진별 지은이 · 라이선스 (' + C.tools.length + '장)</summary>' +
          '<ol class="crlist">' + C.tools.map(function (t) {
            return '<li><span class="crn">' + esc(t.name) + '</span><span class="crw">' +
              (t.page ? '<a href="' + esc(t.page) + '" target="_blank" rel="noopener noreferrer">' + esc(t.artist || 'Wikimedia Commons') + '</a>' : esc(t.artist || 'Wikimedia Commons')) +
              ' · ' + esc(t.license || '') + '</span></li>';
          }).join('') + '</ol></details>' +
      '</section>') : '') +

      '<section class="aboutsec">' +
        '<h2>그림 · 글꼴</h2>' +
        '<p>세쌍둥이 캐릭터(이모티콘 20종·배너)는 이 앱을 위해 새로 그린 오리지널 그림이며, 다른 작가의 캐릭터를 베끼지 않았습니다.</p>' +
        '<ul class="plain">' + fontRows + '</ul>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>음악 (BGM) — 뮤직티 발매곡</h2>' +
        '<p><b>BGM: 뮤직티 (Music Tea) · 제작 전상숙</b></p>' +
        '<p>앱 배경음악은 뮤직티가 디스트로키드·애플뮤직·유튜브 등에 <b>정식 발매한 곡</b>입니다. 상단 헤더 오른쪽 <b>[🎵 음악]</b> 버튼을 한 번 누르면 재생·일시정지, 길게 누르면 다음 곡으로 넘어갑니다. 요리 상세 화면에서는 오른쪽 아래 작은 음표 버튼으로 똑같이 쓸 수 있습니다.</p>' +
        '<ul class="plain">' +
          '<li>Coffee Steam on the Window · 싱글 (2026.01.23)</li>' +
          '<li>Sunday Table · 앨범 《Beyond the Hours》 (2025.07.04)</li>' +
          '<li>Morning in this corner · 싱글 (2025.07.04)</li>' +
          '<li>Clear Mind · 앨범 《Beyond the Hours》 (2025.07.04)</li>' +
          '<li>Sunlit You · 싱글 (2025.07.05)</li>' +
          '<li>Light on the Wall · 앨범 《Beyond the Hours》 (2025.07.04)</li>' +
          '<li>Snowfall on the Corner Cafe · 《Christmas Lights and Coffee》</li>' +
          '<li>Christmas Lights on Quiet Streets · 《Christmas Lights and Coffee》</li>' +
          '<li>Fireplace and Cinnamon · 《Christmas Lights and Coffee》</li>' +
          '<li>Pine Trees in the Window · 《Christmas Lights and Coffee》</li>' +
          '<li>A Slow Christmas Morning · 《Christmas Lights and Coffee》</li>' +
        '</ul>' +
        '<p class="small">앞의 여섯 곡은 발매 음원의 공식 미리듣기(30초 클립)를 두 번씩 들려 드리고, 뒤의 다섯 곡은 겨울 카페 앨범 《Christmas Lights and Coffee》 전곡입니다. 음원은 용량과 데이터를 아끼려고 96kbps MP3로 줄였습니다. <a href="https://www.youtube.com/@%EB%AE%A4%EC%A7%81%ED%8B%B0" data-ext target="_blank" rel="noopener noreferrer">뮤직티 공식 아티스트 채널(@뮤직티)</a>에서도 들으실 수 있습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>제휴(광고) 고지</h2>' +
        '<p>' + esc((SHOW && SHOW.disclosure) || CFG.disclosure || '이 포스팅은 네이버 쇼핑 커넥트 활동의 일환으로, 판매 발생 시 수수료를 제공받습니다.') + '</p>' +
        '<p class="small">' + NOTICE.shopPic + ' 가격은 표시된 날짜 기준이며, 판매처 사정에 따라 달라질 수 있습니다. 구매·배송·교환은 해당 판매처가 진행합니다. 상품을 누른 뒤 구매하지 않아도 추가 비용은 없습니다.</p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>개인정보 · 문의</h2>' +
        '<p>회원가입이 없고, 개인정보를 서버로 보내지 않습니다. 자세한 내용은 <a href="privacy.html" rel="noopener">개인정보처리방침</a>에서 확인하실 수 있습니다.</p>' +
        '<p class="small">문의 · <a href="mailto:pstk3@naver.com">pstk3@naver.com</a></p>' +
      '</section>' +

      '<section class="aboutsec">' +
        '<h2>안전하게 요리하세요</h2>' +
        '<p class="small">레시피의 시간·불 세기는 기기·조리도구에 따라 다를 수 있습니다. 고기·해산물은 속까지 익혀 주세요. 사진과 실제 요리 모양은 다를 수 있습니다.</p>' +
      '</section>' +

      '<p class="about-ver">삼둥3합 v' + esc(DATA.meta.version || '') + ' · ' + esc(DATA.meta.updated || '') + '</p>' +
      '<div class="foot"><p class="footlinks"><a href="#home">둘러보기로 돌아가기</a><i>·</i><a href="privacy.html" rel="noopener">개인정보처리방침</a></p></div>' +
    '</div>';
  }

  const view = $('#view');
  const appbar = $('#appbar');
  const tabbar = $('#tabbar');

  let renderedHash = (location.hash || '#home');   /* 지금 화면에 그려져 있는 주소 — 뒤로가기 복귀 판단에 쓴다 */
  function route(keepScroll) {
    renderedHash = location.hash || '#home';
    const keepY = keepScroll ? window.scrollY : 0;
    const h = location.hash.replace(/^#/, '') || 'home';
    let html = '', tab = 'home', isDetail = false;
    if (h.indexOf('r/') === 0) {
      const r = byId(h.slice(2));
      if (r) {
        state.detailId = r.id;
        touchRecent(r.id);
        html = viewDetail(r);
        isDetail = true;
        document.title = r.name + ' · 삼둥3합';
      } else { location.hash = '#home'; return; }
    } else if (h.indexOf('p/') === 0) {
      const r = pubById(h.slice(2));
      if (r) {
        state.detailId = r.id;
        html = viewPubDetail(r);
        isDetail = true;
        document.title = r.name + ' · 삼둥3합';
      } else if (!PUB.loaded) {
        // 공개 데이터를 아직 안 불러온 상태(새로고침 후 딥링크)
        html = '<div class="page">' + loadingRow() + '</div>';
        loadPublic();
      } else { location.hash = '#home'; return; }
    } else if (h === 'types') { html = viewTypes(); tab = 'types'; document.title = '요리 종류 · 삼둥3합'; }
    else if (h === 'shop') { html = viewShop(); tab = 'shop'; document.title = '장보기 · 삼둥3합'; }
    else if (h === 'my') { html = viewMy(); tab = 'my'; document.title = '내 레시피 · 삼둥3합'; }
    else if (h === 'about') { html = viewAbout(); tab = ''; document.title = '소개 · 저작권 · 삼둥3합'; }
    /* v2.7.0 · 공유하기 · 방송채널 · 소통하기 · AI 척척요리사 · 받은 식단 · 초대 */
    else if (window.S3X && window.S3X.handles(h)) { html = window.S3X.view(h); tab = ''; document.title = window.S3X.title(h); }
    else { html = viewHome(); document.title = '삼둥3합 · 집밥 레시피'; }

    view.innerHTML = html;
    // 화면이 바뀌면 열려 있던 시트는 닫는다(다른 화면으로 갔는데 시트가 남지 않게)
    // v2.7.1 · 이때는 뒤로가기 기록을 건드리지 않는다(화면 이동 기록은 따로 쌓인다)
    ovQuiet = true;
    if (tipSheet && !tipSheet.hidden) closeTipSheet();
    if (previewSheet && !previewSheet.hidden) closePreview();
    if (sortSheet && !sortSheet.hidden) closeSortSheet();
    if (tipCardSheet && !tipCardSheet.hidden) closeTipCard();
    if (shortSheet && !shortSheet.hidden) closeShort();
    if (sheet && !sheet.hidden) stopTimer();
    ovQuiet = false;
    view.className = 'view' + (isDetail ? ' view--detail' : '');
    document.body.classList.toggle('is-detail', isDetail);
    document.body.classList.toggle('is-pro-home', !isDetail && tab === 'home');
    appbar.style.display = isDetail ? 'none' : '';
    $$('.tab').forEach(function (t) { t.classList.toggle('is-on', t.dataset.tab === tab && !isDetail); });
    tabbar.style.display = isDetail ? 'none' : '';
    window.scrollTo(0, keepY);
    refreshShopDot();

    if (isDetail) {
      bindDetailScroll();
      const s = $('#searchBox'); if (s) s.classList.remove('is-filled');
      requestAnimationFrame(startHeroPreview);
      requestAnimationFrame(markPubHead);
    } else if (tab === 'home') {
      bindSearch();
    } else if (tab === 'my') {
      bindMemo();
    }
    bindTipsNews();
    // v1.7.8 · 카드 제목이 찜(하트) 버튼에 가리거나 카드 밖으로 넘치지 않게 살짝 줄인다
    fitHooks();
    // 공개 데이터는 첫 화면을 그린 뒤 천천히 불러온다
    if (!PUB.loaded && !PUB.loading) setTimeout(loadPublic, 120);
    if (window.S3X && window.S3X.onRoute) window.S3X.onRoute();
  }

  /* 카드 제목이 카드 밖·하트 버튼과 겹치면 1px씩 줄여 들어가게 (기기 글씨 확대 대응) */
  /* v2.4.1 · 재료 칸이 스크롤되는 화면에서만 '아래로 더' 안내를 보여 준다 */
  function markPubHead() {
    const box = document.querySelector('.phead__ing');
    if (!box) return;
    const list = box.querySelector('.phead__list');
    if (!list) return;
    const sync = function () {
      const over = list.scrollHeight - list.clientHeight - list.scrollTop > 8;
      box.classList.toggle('is-more', over);
      box.classList.toggle('is-fit', list.scrollHeight <= list.clientHeight + 2);
    };
    sync();
    if (!list.dataset.moreBound) {
      list.dataset.moreBound = '1';
      list.addEventListener('scroll', sync, { passive: true });
    }
  }  function fitHooks() {
    const items = [];
    $$('.card').forEach(function (c) {
      const hook = c.querySelector('.card__hook');
      if (!hook) return;
      hook.style.fontSize = '';
      items.push({ hook: hook, fav: c.querySelector('.card__fav') });
    });
    for (let round = 0; round < 10; round++) {
      const dirty = [];
      items.forEach(function (it) {
        const fs = parseFloat(getComputedStyle(it.hook).fontSize) || 0;
        if (fs <= 13) return;
        const rng = document.createRange();
        rng.selectNodeContents(it.hook);
        const first = rng.getClientRects()[0];
        if (!first) return;
        const fr = it.fav ? it.fav.getBoundingClientRect() : null;
        const hr = it.hook.getBoundingClientRect();
        const hitFav = fr && fr.width > 0 && first.top < fr.bottom && first.bottom > fr.top && first.right > fr.left - 2;
        const outBox = first.right > hr.right + 1;
        if (hitFav || outBox) dirty.push(it);
      });
      if (!dirty.length) break;
      dirty.forEach(function (it) {
        const fs = parseFloat(getComputedStyle(it.hook).fontSize) || 0;
        it.hook.style.fontSize = (fs - 1) + 'px';
      });
    }
  }
  let fitTimer = null;
  window.addEventListener('resize', function () {
    clearTimeout(fitTimer);
    fitTimer = setTimeout(fitHooks, 150);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitHooks);

  function touchRecent(id) {
    store.recent = [id].concat(store.recent.filter(function (x) { return x !== id; })).slice(0, 12);
    saveStore();
  }

  function refreshShopDot() {
    const dot = $('#shopDot');
    if (!dot) return;
    const n = store.shop.filter(function (i) { return !i.done; }).length;
    dot.hidden = n === 0;
  }

  /* ── 타이머 ─────────────────────────────────────────────── */
  const timer = { total: 0, left: 0, tick: null, running: false, label: '' };
  const sheet = $('#timerSheet');

  function fmtDur(sec) {
    const m = Math.floor(sec / 60), s = sec % 60;
    return m + ':' + (s < 10 ? '0' : '') + s;
  }
  function beep(times) {
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      const ctx = new AC();
      let t = ctx.currentTime;
      for (let i = 0; i < (times || 3); i++) {
        const o = ctx.createOscillator(), g = ctx.createGain();
        o.type = 'sine'; o.frequency.value = 880;
        g.gain.setValueAtTime(0.0001, t);
        g.gain.exponentialRampToValueAtTime(0.25, t + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t + 0.28);
        o.connect(g); g.connect(ctx.destination);
        o.start(t); o.stop(t + 0.32);
        t += 0.42;
      }
      setTimeout(function () { try { ctx.close(); } catch (e) { } }, 2200);
    } catch (e) { }
  }
  function askNotify() {
    try {
      if ('Notification' in window && Notification.permission === 'default') Notification.requestPermission();
    } catch (e) { }
  }
  function startTimer(sec, label) {
    timer.total = sec; timer.left = sec; timer.label = label || '조리 타이머';
    timer.running = true;
    $('#timerStep').textContent = timer.label;
    $('#timerToggle').textContent = '일시정지';
    sheet.hidden = false;
    ovOpen('timer', stopTimer);
    renderTimer();
    clearInterval(timer.tick);
    timer.tick = setInterval(function () {
      if (!timer.running) return;
      timer.left -= 1;
      if (timer.left <= 0) { timer.left = 0; finishTimer(); }
      renderTimer();
    }, 1000);
    askNotify();
    if (navigator.vibrate) navigator.vibrate(12);
  }
  function renderTimer() {
    $('#timerTitle').textContent = fmtDur(timer.left);
    $('#timerTitle').classList.toggle('is-done', timer.left === 0);
    const pct = timer.total ? (timer.left / timer.total) * 100 : 0;
    $('#timerBar').style.width = pct + '%';
  }
  function finishTimer() {
    timer.running = false;
    clearInterval(timer.tick);
    $('#timerTitle').textContent = '완료!';
    $('#timerTitle').classList.add('is-done');
    $('#timerBar').style.width = '0%';
    $('#timerToggle').textContent = '다시 시작';
    beep(4);
    if (navigator.vibrate) navigator.vibrate([260, 120, 260]);
    toast('타이머가 끝났어요 · ' + timer.label);
    try {
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('삼둥3합 · 타이머 완료', { body: timer.label, icon: 'assets/images/icon-192.png' });
      }
    } catch (e) { }
  }
  function stopTimer() {
    clearInterval(timer.tick); timer.running = false; sheet.hidden = true;
    ovClose('timer');
  }

  /* ── 3합 비법 시트 (상세 상단 ‘3합 비법’ 버튼) ────────────
     조리 순서를 위로 올리려고 사진·버튼을 줄인 대신, 비법은 화면을 밀지 않고
     아래에서 시트로 바로 띄운다. 사람을 눌러 바꾸면 뒤의 3합 비법 섹션도 같이 맞춘다. */
  const tipSheet = $('#tipSheet');
  const NOS3 = ['①', '②', '③'];
  function tipKeyOf(r) {
    const n = Number((state.tipOf && state.tipOf[r.id]) || 0);
    return String(Math.min(2, Math.max(0, n)));
  }
  function powerPillHtml(key, actAttr) {
    return [0, 1, 2].map(function (i) {
      const on = String(key) === String(i);
      return '<button class="person' + (on ? ' is-on' : '') + '" type="button" ' + actAttr + ' data-p="' + i + '" style="' + (on ? '' : '--tip-color:#6E6A63') + '">' +
        '<span class="person__dot" style="background:' + (on ? '#C2410C' : '#8A8478') + '">' + NOS3[i] + '</span>비법 ' + NOS3[i] + '</button>';
    }).join('');
  }
  function powerOf(r, key) {
    const pw = (window.S3CH && window.S3CH.powers) ? window.S3CH.powers(r) : [];
    const p = pw[Number(key) || 0] || { v: '', d: '' };
    return p.v + (p.d ? ' — ' + p.d : '');
  }
  function pointSheetHTML(r) {
    if (r.verifiedTop3) {
      const rankedPoints = (window.S3CH && window.S3CH.rankPoints) ? window.S3CH.rankPoints(r) : [];
      return '<ul class="points">'+rankedPoints.map(function(p){return '<li>'+esc(p)+'</li>';}).join('')+'</ul>' + (rankedPoints.length ? '' : '<p class="note-line">차별화된 비법을 검수 중입니다.</p>');
    }
    if (r.tipsFrom === '바이럴') {
      const points=(r.tipPoints || []);
      return '<ul class="points">'+points.map(function(p){return '<li>'+esc(p)+'</li>';}).join('')+'</ul>'+
        (r.intro?'<p class="dintro">'+esc(r.intro)+'</p>':'')+
        (r.viral===false
          ? '<p class="note-line">이 요리는 삼둥3합에서 정리한 샐러드·브런치 레시피입니다. 집에 있는 재료로 바꿔도 좋아요.</p>'
          : '<p class="note-line">이 요리는 인스타·틱톡·스레드에서 화제가 된 공개 레시피를 정리한 것입니다. 원작자와 다를 수 있고, 정확한 과정은 위 짧은 영상으로 확인하세요.</p>');
    }
    const powers=(window.S3CH && window.S3CH.powers)?window.S3CH.powers(r):[];
    return (powers.length?'<ul class="points">'+powers.map(function(p,i){
      return '<li><b>비법 '+(NOS3[i]||i+1)+'</b> '+esc((p.v||'')+(p.d?' — '+p.d:''))+'</li>';
    }).join('')+'</ul>':'<p class="note-line">이 요리의 비법을 아직 정리하지 못했어요.</p>')+'<p class="note-line">'+NOTICE.tip+'</p>';
  }
  function paintTipSheet() {
    const r=byId(state.detailId);
    if(!r)return;
    $('#tipSheetTitle').textContent=r.name;
    $('#tipSheetContent').innerHTML=pointSheetHTML(r);
  }
  function openTipSheet() {
    const r = byId(state.detailId);
    if (!r || !tipSheet) return;
    paintTipSheet();
    tipSheet.hidden = false;
    ovOpen('tip', closeTipSheet);
  }
  function closeTipSheet() {
    if (!tipSheet) return;
    tipSheet.hidden = true;
    ovClose('tip');
  }

  /* ── 짧은 영상(숏폼) 모달 · 꿀팁 카드 시트 (v1.9.0) ────────── */
  const shortSheet = $('#shortSheet');
  const shortFrame = $('#shortFrame');
  function openShort(r) {
    if (!shortSheet || !r) return;
    bgmPauseForVideo();
    const sh = mainRecipeVideo(r);
    /* v3 · 영상 제목·채널 이름은 그대로 보여 주지 않는다(저작권·상표권 안전) */
    const isIg = !!(sh && sh.type === 'ig');
    const hasVid = !!(sh && sh.videoId);
    const isTop = !!(sh && sh.rank === 1);
    const title = r.name + (isTop ? ' TOP1 원본 영상' : ' 짧은 영상');
    $('#shortTitle').textContent = title;
    $('#shortAuthor').textContent = (isTop ? sh.author + ' · 유튜브' : (isIg ? '인스타그램' : '유튜브')) + (sh && sh.sec ? ' · ' + fmtDur(sh.sec) : '');
    const open = $('#shortOpen');
    const poster = $('#shortPoster');
    const posterImg = $('#shortPosterImg');
    const frameBox = shortFrame ? shortFrame.parentNode : null;

    /* v2.5.0 · 프레임과 포스터는 반드시 하나만 보인다.
       (예전에는 [hidden] 이 CSS display:block 에 밀려 둘 다 보여서
        검은 화면 + 깨진 사진 아이콘이 겹쳐 나왔다) */
    function showFrame() {
      if (frameBox) { frameBox.hidden = false; frameBox.style.display = ''; }
      if (poster) { poster.hidden = true; poster.style.display = 'none'; }
    }
    function showPoster(url, label, vid) {
      if (frameBox) { frameBox.hidden = true; frameBox.style.display = 'none'; }
      if (shortFrame) { try { shortFrame.src = 'about:blank'; } catch (e) { } }
      if (!poster) return;
      if (posterImg) {
        posterImg.onerror = function () {
          this.onerror = null;
          this.src = 'assets/images/jeyuk.jpg';
        };
        posterImg.src = r.image || 'assets/images/jeyuk.jpg';
        posterImg.alt = (r.name || '요리') + ' 완성 사진';
      }
      poster.dataset.url = url;
      if (vid) poster.dataset.vid = vid; else delete poster.dataset.vid;
      poster.hidden = false;
      poster.style.display = 'block';
      const play = poster.querySelector('.shortpanel__posterplay');
      if (play) play.innerHTML = '<i>▶</i>' + esc(label);
    }

    if (isIg) {
      /* 인스타 릴스: 임베드는 9:16 액자에서 깨져 보여서, 실사 사진 + 재생 버튼을 띄우고
         누르면 인스타그램(앱)에서 바로 재생한다. */
      const base = sh.url || ('https://www.instagram.com/reel/' + sh.code + '/');
      showPoster(base, '릴스 재생');
      open.href = base;
      open.textContent = '인스타그램에서 보기';
    } else if (hasVid) {
      /* v2.5.0 · 바로 임베드를 띄우면 검은 화면·광고가 먼저 보인다.
         완성 사진을 크게 보여 주고, '릴스 재생'을 누르면 그 자리에서 재생한다. */
      const yurl = sh.url || ('https://www.youtube.com/watch?v=' + sh.videoId);
      showPoster(yurl, isTop ? (sh.embeddable ? 'TOP1 원본 재생' : '유튜브 원본 보기') : '릴스 재생', isTop && !sh.embeddable ? null : sh.videoId);
      open.href = yurl;
      open.textContent = '유튜브에서 보기';
    } else {
      const url = (sh && sh.url) || ('https://www.youtube.com/results?search_query=' + encodeURIComponent(r.name + ' 레시피'));
      showPoster(url, '영상 찾기');
      open.href = url;
      open.textContent = '유튜브에서 보기';
    }
    shortSheet.hidden = false;
    ovOpen('short', closeShort);
  }

  /* v2.3.0 · 상세 상단 조리 과정 히어로
     · video : 무음 MP4 를 바로 재생하고, 영상 시간에 맞춰 단계 자막·진행바를 바꾼다
     · dyn   : 사진을 1.8초마다 다른 크롭·배율로 움직여 단계가 넘어가는 것처럼 보이게 한다 */
  const HERO_STEP_MS = 1800;
  const HERO_MOVE = [
    { s: 1.06, x: 0, y: 0, o: '50% 50%' },
    { s: 1.2, x: -5, y: -4, o: '34% 40%' },
    { s: 1.12, x: 6, y: 3, o: '66% 58%' },
    { s: 1.26, x: 0, y: -6, o: '50% 34%' }
  ];
  let heroT = null, heroIdx = 0, heroVideo = null, heroMoveT = null;
  let heroYtBox = null, heroYtSay = null, heroYtOn = false;

  /* 유튜브 플레이어가 보내는 메시지로 '영상이 실제로 돌고 있는지'를 확인한다.
     (재생 중이면 포스터를 걷어 영상이 보이게, 막혀 있으면 포스터를 그대로 둔다) */
  window.addEventListener('message', function (e) {
    if (!heroYtBox || !document.body.contains(heroYtBox)) return;
    if (typeof e.data !== 'string' || e.data.indexOf('"event"') === -1) return;
    let d = null;
    try { d = JSON.parse(e.data); } catch (err) { return; }
    if (!d) return;
    if (d.event === 'onStateChange') {
      const info = typeof d.info === 'number' ? d.info : (d.info && d.info.playerState);
      if (info === 1 || info === 3) {
        heroYtOn = true;
        heroYtBox.classList.add('is-playing');
        heroYtBox.setAttribute('data-playing', '1');
      } else if (info === 0 || info === 2 || info === 5) {
        heroYtOn = false;
        heroYtBox.classList.remove('is-playing');
        heroYtBox.removeAttribute('data-playing');
      }
    } else if (d.event === 'infoDelivery' && d.info) {
      /* v2.6.2 · API 를 안 불러오는 임베드에서는 재생 상태가 infoDelivery 로만 온다
         (playerState 1=재생, 2=일시정지, 3=버퍼링). currentTime 이 흐르면 재생 중이다. */
      const ps = d.info.playerState;
      if (ps === 1 || ps === 3) {
        heroYtOn = true;
        heroYtBox.classList.add('is-playing');
        heroYtBox.setAttribute('data-playing', '1');
        if (typeof d.info.muted === 'boolean') heroYtBox.setAttribute('data-muted', String(d.info.muted));
      } else if (ps === 2) {
        heroYtOn = false;
        heroYtBox.classList.remove('is-playing');
        heroYtBox.removeAttribute('data-playing');
      } else if (ps === 5 || ps === 0) {
        heroYtOn = false;
        heroYtBox.classList.remove('is-playing');
        heroYtBox.removeAttribute('data-playing');
      }
    } else if (d.event === 'onError') {
      heroYtOn = false;
      heroYtBox.classList.remove('is-playing');
      heroYtBox.classList.add('is-blocked');
    }
  });

  function stopHero() {
    clearInterval(heroT); heroT = null;
    clearInterval(heroMoveT); heroMoveT = null;
    if (heroVideo) { try { heroVideo.pause(); } catch (e) { } heroVideo = null; }
    heroYtBox = null; heroYtSay = null; heroYtOn = false;
  }

  function startHeroPreview() {
    stopHero();
    const box = document.querySelector('[data-hero]');
    if (!box) return;
    const kind = box.getAttribute('data-kind') || 'dyn';

    /* v2.6.2 · 실제 유튜브 영상 히어로 — 플레이어와 연결해 '재생 중'을 확인한다.
       재생이 확인되면 포스터를 걷고, 막혀 있으면 포스터 + '눌러서 영상 보기'를 그대로 둔다. */
    if (kind === 'yt') {
      const f = box.querySelector('.hmedia__frame');
      if (!f) return;
      const vid = box.getAttribute('data-vid') || '';
      const say = function (obj) {
        try { f.contentWindow.postMessage(JSON.stringify(obj), '*'); } catch (e) { }
      };
      heroYtBox = box;
      heroYtSay = say;
      /* 플레이어가 준비되면 대화를 연다(이걸 보내야 onStateChange 가 온다) */
      f.addEventListener('load', function () {
        say({ event: 'listening', id: 'hero-' + vid, channel: 'widget' });
      });
      say({ event: 'listening', id: 'hero-' + vid, channel: 'widget' });
      return;
    }

    const steps = box.querySelectorAll('.hmedia__step');
    const bars = box.querySelectorAll('.hmedia__bars i b');
    if (steps.length < 2) return;
    const img = box.querySelector('.hmedia__poster');
    heroIdx = 0;

    function paint(i) {
      for (let k = 0; k < steps.length; k++) {
        steps[k].classList.toggle('is-on', k === i);
        if (bars[k]) {
          bars[k].parentNode.classList.toggle('is-on', k === i);
          bars[k].parentNode.classList.toggle('is-done', k < i);
        }
      }
      if (kind === 'dyn' && img) {
        const m = HERO_MOVE[i % HERO_MOVE.length];
        img.style.transform = 'scale(' + m.s + ') translate(' + m.x + '%, ' + m.y + '%)';
        img.style.objectPosition = m.o;
      }
    }
    paint(0);

    if (kind === 'video') {
      const v = box.querySelector('video');
      heroVideo = v;
      const dur = parseFloat(box.getAttribute('data-dur') || '0') || steps.length * 1.7;
      const per = dur / steps.length;
      let started = false;
      if (v) {
        const kick = function () { const p = v.play(); if (p && p.catch) p.catch(function () { }); };
        const sync = function () {
          const t = v.currentTime || 0;
          let idx = 0;
          for (let k = 0; k < steps.length; k++) if (t >= k * per - 0.04) idx = k;
          if (idx !== heroIdx) { heroIdx = idx; paint(idx); }
          for (let k = 0; k < bars.length; k++) {
            const p = Math.max(0, Math.min(1, (t - k * per) / per));
            bars[k].style.transition = 'none';
            bars[k].style.width = (p * 100) + '%';
          }
        };
        v.addEventListener('playing', function () { started = true; sync(); });
        v.addEventListener('timeupdate', sync);
        /* timeupdate(4Hz) 만으로는 자막이 반 박자 늦게 보여서 0.2초마다 한 번 더 맞춘다 */
        heroMoveT = setInterval(function () {
          if (!document.body.contains(box)) { clearInterval(heroMoveT); heroMoveT = null; return; }
          sync();
        }, 200);
        kick();
        setTimeout(function () { if (!started || v.paused) kick(); }, 700);
        /* 자동재생이 막힌 기기에서는 자막만이라도 계속 돌린다 */
        setTimeout(function () {
          if (v.paused) {
            heroT = setInterval(function () { heroIdx = (heroIdx + 1) % steps.length; paint(heroIdx); }, HERO_STEP_MS);
          }
        }, 1500);
      }
      return;
    }

    heroT = setInterval(function () {
      if (!document.body.contains(box)) { clearInterval(heroT); heroT = null; return; }
      heroIdx = (heroIdx + 1) % steps.length;
      paint(heroIdx);
    }, HERO_STEP_MS);
  }

  function closeShort() {
    if (!shortSheet) return;
    shortSheet.hidden = true;
    try { shortFrame.src = 'about:blank'; } catch (e) { }
    bgmResumeFromVideo();
    /* 2026-12-27 · 다른 시트처럼 닫을 때 뒤로가기 기록 한 칸도 함께 정리한다
       (이 한 줄이 없어서 짧은 영상을 본 뒤 뒤로가기가 계속 먹히지 않았다 · #93567) */
    ovClose('short');
  }

  /* ── v2.1.0 · 광고 없는 조리 미리보기 시트(9:16) ──────────────
     상세 상단 사진을 누르면 열린다. 유튜브 임베드가 아니라 사진 + 조리 단계 카드라
     프리롤 광고가 뜨지 않는다. 영상은 '유튜브/인스타에서 보기' 버튼으로 나간다. */
  const previewSheet = $('#previewSheet');
  const PV_STEP_MS = 3000;
  let pvTimer = null, pvStep = 0, pvSteps = [], pvRecipe = null;

  function renderPreviewStep() {
    const st = pvSteps[pvStep];
    if (!st) return;
    const num = $('#storyNum'), t = $('#storyT'), d = $('#storyD'), tm = $('#storyTm');
    if (num) num.textContent = String(pvStep + 1);
    if (t) t.textContent = st.title || '';
    if (d) d.textContent = st.desc || '';
    if (tm) {
      if (st.timer) { tm.hidden = false; tm.textContent = '⏱ ' + fmtDur(st.timer); }
      else { tm.hidden = true; tm.textContent = ''; }
    }
    if (pvRecipe && pvRecipe.image) {
      const img = $('#storyImg');
      if (img && img.getAttribute('src') !== pvRecipe.image) img.src = pvRecipe.image;
      const card = $('#storyCard');
      if (card) card.style.setProperty('--pv-o', ['50% 50%', '50% 34%', '50% 66%', '50% 44%'][pvStep % 4]);
    }
    const bars = $('#storyBars');
    if (bars) {
      const kids = bars.children;
      for (let i = 0; i < kids.length; i++) {
        kids[i].className = i < pvStep ? 'is-done' : (i === pvStep ? 'is-on' : '');
      }
    }
  }
  function startPreviewTimer() {
    clearInterval(pvTimer);
    pvTimer = null;
    if (pvSteps.length < 2) return;
    pvTimer = setInterval(function () {
      if (!previewSheet || previewSheet.hidden) { clearInterval(pvTimer); pvTimer = null; return; }
      pvStep = (pvStep + 1) % pvSteps.length;
      renderPreviewStep();
    }, PV_STEP_MS);
  }
  function stepPreview(d) {
    if (!pvSteps.length) return;
    pvStep = (pvStep + d + pvSteps.length) % pvSteps.length;
    renderPreviewStep();
    startPreviewTimer();
  }
  function openPreview(r) {
    if (!previewSheet || !r) return;
    pvRecipe = r;
    const steps = (r.steps || []).filter(function (st) { return st && st.title; });
    pvSteps = steps.slice(0, 8);
    const sh = mainRecipeVideo(r) || null;
    $('#previewTitle').textContent = r.name;
    $('#previewSub').textContent = (pvSteps.length || steps.length || 1) + '단계'
      + (sh && sh.sec ? ' · 짧은 영상 ' + fmtDur(sh.sec) : ' · 약 ' + (r.time || 0)) + (sh && sh.sec ? '' : '분');
    const bars = $('#storyBars');
    if (pvSteps.length) {
      bars.innerHTML = pvSteps.map(function () { return '<i></i>'; }).join('');
      pvStep = 0;
      renderPreviewStep();
      startPreviewTimer();
    } else {
      bars.innerHTML = '<i class="is-on"></i>';
      const img = $('#storyImg');
      if (img) img.src = r.image || '';
      $('#storyNum').textContent = '🍚';
      $('#storyT').textContent = r.name;
      $('#storyD').textContent = r.tagline || r.intro || '';
      const tm = $('#storyTm');
      if (tm) { tm.hidden = false; tm.textContent = '⏱ ' + (r.time || 0) + '분'; }
    }
    const open = $('#previewOpen');
    if (sh && sh.type === 'ig') {
      open.href = sh.url || ('https://www.instagram.com/reel/' + sh.code + '/');
      open.textContent = '인스타그램에서 보기';
    } else if (sh && sh.videoId) {
      open.href = sh.url || ('https://www.youtube.com/watch?v=' + sh.videoId);
      open.textContent = '유튜브에서 보기';
    } else {
      open.href = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(r.name + ' 레시피');
      open.textContent = '유튜브에서 검색해 보기';
    }
    previewSheet.hidden = false;
    ovOpen('preview', closePreview);
  }
  function closePreview() {
    if (!previewSheet) return;
    clearInterval(pvTimer);
    pvTimer = null;
    previewSheet.hidden = true;
    pvSteps = [];
    pvRecipe = null;
    ovClose('preview');
  }

  /* ── v2.1.0 · 정렬 시트 (추천순·최신순·시간 짧은 순·가나다 순) ── */
  const sortSheet = $('#sortSheet');
  function openSortSheet() {
    if (!sortSheet) return;
    const box = $('#sortList');
    if (box) {
      box.innerHTML = SORTS.map(function (s) {
        return '<button class="sortopt' + (state.sort === s ? ' is-on' : '') + '" type="button" data-act="set-sort" data-sort="' + esc(s) + '" aria-pressed="' + (state.sort === s) + '">' +
          '<span class="sortopt__b"><b>' + esc(s) + '</b><i>' + esc(SORT_HINT[s] || '') + '</i></span>' +
          '<span class="sortopt__ck" aria-hidden="true">✓</span></button>';
      }).join('');
    }
    sortSheet.hidden = false;
    ovOpen('sort', closeSortSheet);
  }
  function closeSortSheet() {
    if (!sortSheet) return;
    sortSheet.hidden = true;
    ovClose('sort');
  }

  const tipCardSheet = $('#tipCardSheet');
  function openTipCard(i) {
    const t = TIPS[i];
    if (!t || !tipCardSheet) return;
    $('#tipCardTag').textContent = t.tag || '주방 꿀팁';
    $('#tipCardTitle').textContent = t.title;
    $('#tipCardSub').textContent = (t.emoji ? t.emoji + ' ' : '') + (t.sub || '');
    /* v2.7.7 · 꿀팁도 한 장 카드처럼 — 실사 사진 한 장을 위에 */
    const tcImg = $('#tipCardImg');
    if (tcImg) {
      if (t.image) { tcImg.src = t.image; tcImg.alt = t.title + ' 사진'; tcImg.hidden = false; }
      else { tcImg.removeAttribute('src'); tcImg.hidden = true; }
    }
    $('#tipCardSteps').innerHTML = (t.steps || []).map(function (s) { return '<li>' + esc(s) + '</li>'; }).join('');
    tipCardSheet.hidden = false;
    ovOpen('tipcard', closeTipCard);
  }
  function closeTipCard() {
    if (!tipCardSheet) return;
    tipCardSheet.hidden = true;
    ovClose('tipcard');
  }
  function jumpToTips() {
    const t = document.getElementById('secTips');
    if (!t) return;
    const y = Math.max(0, t.getBoundingClientRect().top + window.scrollY - 58);
    window.scrollTo({ top: y, behavior: 'smooth' });
    t.classList.remove('is-flash');
    void t.offsetWidth;
    t.classList.add('is-flash');
  }

  /* ── 토스트 ─────────────────────────────────────────────── */
  let toastT = null;
  /* v2.4.0 · kind='bgm' 이면 화면 가운데를 가리지 않는 작은 알약 토스트(상단)로 띄운다 */
  function toast(msg, kind) {
    const el = $('#toast');
    el.textContent = msg;
    el.classList.toggle('toast--bgm', kind === 'bgm');
    el.classList.add('is-on');
    clearTimeout(toastT);
    toastT = setTimeout(function () { el.classList.remove('is-on'); }, kind === 'bgm' ? 2600 : 2200);
  }

  /* ── 장보기 담기 ────────────────────────────────────────── */
  function recipeShopQty(r, servings) {
    var card = window.S3CH && window.S3CH.model(r, servings);
    var norm = function (name) { return String(name || '').replace(/\s/g, ''); };
    return function (item, sauce) {
      if (item.verifiedQuantity) return qtyText(item, r.baseServings || 2, servings);
      var match = card && (sauce ? card.sauce : card.ing).find(function (line) {
        return norm(line.n) === norm(item.n);
      });
      if (match) return (match.num || '') + (match.unit || '') || '약간';
      if (card && item.u && item.q != null && typeof item.q === 'number') {
        var unit = item.u === '큰술' ? 'T' : (item.u === '작은술' ? 't' : item.u);
        var scaled = window.S3CH.scaleQty(item.q, unit, r.baseServings || 2, servings);
        return (scaled.num || '') + (scaled.unit || '') || '약간';
      }
      return qtyText(item, r.baseServings || 2, servings);
    };
  }

  function updateShopServings(r, servings) {
    var rows = store.shop.filter(function (item) { return item.recipeId === r.id; });
    if (!rows.length || !r.ingredients || Array.isArray(r.ingredients)) return;
    var getQty = recipeShopQty(r, servings);
    rows.forEach(function (item) {
      var group = item.sauce ? r.ingredients.sauce : r.ingredients.main;
      var source = (group || []).find(function (x) { return x.verifiedQuantity ? item.key === r.id + '|' + x.id : x.n === item.name; });
      if (source) item.qty = getQty(source, item.sauce);
    });
    saveStore();
  }

  function addToShop(r) {
    const base = r.baseServings || 2;
    const servings = state.servings[r.id] || base;
    const all = [].concat(
      (r.ingredients.main || []).map(function (x) { return { x: x, sauce: false }; }),
      (r.ingredients.sauce || []).map(function (x) { return { x: x, sauce: true }; })
    );
    let added = 0;
    const getQty = recipeShopQty(r, servings);
    all.forEach(function (o) {
      const key = r.id + '|' + (o.x.verifiedQuantity ? o.x.id : o.x.n);
      const existing = store.shop.find(function(i){return i.key === key;}) || (o.x.verifiedQuantity && store.shop.find(function(i){return i.key === r.id + '|' + o.x.n && i.recipeId===r.id && i.sauce===o.sauce;}));
      if (existing) {
        if (o.x.verifiedQuantity) { existing.key=key; existing.qty = qtyText(o.x, base, servings); }
        return;
      }
      store.shop.push({
        key: key, name: o.x.n, qty: getQty(o.x, o.sauce),
        recipeId: r.id, recipeName: r.name, sauce: o.sauce, done: false
      });
      added++;
    });
    saveStore();
    refreshShopDot();
    toast(added ? added + '개 재료를 장보기에 담았어요' : '이미 장보기에 담겨 있어요');
    // 담은 뒤 바로 장보기 목록을 볼 수 있게 이동한다(뒤로 가면 요리 화면으로 돌아온다)
    setTimeout(function () { setHash('#shop'); route(); pushNav(); }, 260);
  }

  /* ── 이벤트 ─────────────────────────────────────────────── */
  function bindSearch() {
    const input = $('#q');
    if (!input) return;
    let t = null;
    input.addEventListener('input', function () {
      const box = $('#searchBox');
      box.classList.toggle('is-filled', !!input.value);
      clearTimeout(t);
      t = setTimeout(function () {
        state.q = input.value;
        state.spage = 1;
        buildResults();
      }, 140);
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        input.blur();
        // v2.0.0 · 검색도 뒤로가기 순서에 넣는다(뒤로 = 검색 전 화면)
        if (input.value.trim()) pushNav();
      }
    });
  }

  // 검색 중에는 포커스를 유지한 채 결과 영역만 다시 그린다.
  function buildResults() {
    const list = listRecipes();
    const pubs = searchPublic(30);
    const nameOk = nameHit();
    const tk = tokens();
    const wrap = $('#view .page');
    if (!wrap) return;
    // 제목·필터·배너를 검색 상태에 맞춰 함께 바꿔 준다 (글자만 다시 그리면 어긋나 보임)
    const title = $('.filterbar__title');
    if (title) {
      title.innerHTML = tk.length
        ? '검색 결과 <span>' + (list.length + (PUB.loaded ? pubs.length : 0)) + '</span>'
        : '전체 레시피 <span>' + allCount().toLocaleString() + '</span>';
    }
    const filters = $('.filters');
    if (filters) filters.style.display = (tk.length || state.world) ? 'none' : '';
    /* 검색·세계요리 중에는 오늘의 추천을 접는다 (확정 시안: 홈 기본 화면에서만) */
    ['.phero', '.pcats', '.phe', '.x-themes', '.pquick', '.pmain'].forEach(function (sel) {
      const els = document.querySelectorAll('#view .page > ' + sel);
      for (let i = 0; i < els.length; i++) els[i].style.display = (tk.length || state.world) ? 'none' : '';
    });

    const host = $('#resultArea');
    if (!host) { route(true); return; }

    let html = '';
    if (state.world) {
      const page = state.page || 1;
      const pl = publicList(state.world === '기타' ? '동남아·기타' : state.world, page);
      html = '<div class="section-head"><h2>' + esc(state.world) + ' 요리</h2><span class="count">' + pl.total + '개</span></div>' +
        '<div class="publist">' + pl.items.map(pubRow).join('') + '</div>' +
        (pl.total > page * PUB_PAGE ? '<button class="pmore" type="button" data-act="more">더 보기 <span>' + Math.min(pl.total, page * PUB_PAGE) + ' / ' + pl.total + '</span></button>' : '');
    } else if (tk.length) {
      const shown = pubs.slice(0, (state.spage || 1) * 30);
      html = (list.length === 0 ? watchCard(state.q.trim(), false) : '') +
        '<div class="section-head"><h2>3합 레시피</h2><span class="count">' + list.length + '개</span></div>' +
        (list.length ? '<div class="grid grid--3">' + list.map(cardHTML).join('') + '</div>' : '<p class="note-line">3합 레시피에는 없어요. 아래 공개 레시피에서 찾아보세요.</p>') +
        '<div class="section-head"><h2>공개 레시피</h2><span class="count">' + (PUB.loaded ? shown.length : '') + '개</span></div>' +
        (PUB.loaded ? (shown.length ? '<div class="publist">' + shown.map(pubRow).join('') + '</div>' : '<p class="note-line">공개 레시피에서도 찾지 못했어요.</p>') : loadingRow()) +
        (PUB.loaded && shown.length >= (state.spage || 1) * 30 ? '<button class="pmore" type="button" data-act="smore">공개 레시피 더 보기</button>' : '') +
        (!nameOk && list.length ? watchStrip(state.q.trim()) : '') +
        (PUB.loaded && !shown.length && !list.length ? '<div class="emptyacts"><button type="button" data-act="clear-q">전체 레시피 보기</button><button type="button" data-act="chicken">🍗 치킨 인기 요리</button></div>' : '');
    } else {
      /* 검색을 지우면 화면 전체를 원래 홈(히어로·빠른 메뉴 포함)으로 다시 그린다 */
      route(true);
      return;
    }
    host.innerHTML = html;
    const note = $('.search-note');
    if (note) note.remove();
    // 결과가 다시 그려진 뒤 제목·필터도 한 번 더 맞춘다 (PUB 로딩으로 숫자가 늦게 오는 경우)
    const t2 = $('.filterbar__title');
    if (t2 && tk.length) t2.innerHTML = '검색 결과 <span>' + (list.length + (PUB.loaded ? searchPublic(60).length : 0)) + '</span>';
  }

  function bindMemo() {
    const memo = $('#memo');
    if (!memo) return;
    memo.addEventListener('input', function () {
      store.memo = memo.value;
      saveStore();
      const h = $('#memoHint');
      if (h) { h.textContent = '저장 중…'; clearTimeout(h._t); h._t = setTimeout(function () { h.textContent = '자동 저장됨'; }, 500); }
    });
  }

  function bindDetailScroll() {
    const top = $('#detailTop');
    if (!top) return;
    const onScroll = function () { top.classList.toggle('is-scrolled', window.scrollY > 150); };
    window.removeEventListener('scroll', window._ds || function () { });
    window._ds = onScroll;
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* 외부 링크(인포크링크·인스타 릴스 등) — 안드로이드 웹뷰·PWA에서도 새 창/브라우저로 열리게 */
  function openExternal(url) {
    if (!url) return;
    const native = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
    let w = null;
    try { w = window.open(url, native ? '_system' : '_blank'); } catch (err) { w = null; }
    if (!w) location.href = url;   // 팝업이 막히면 현재 창에서 연다
  }
  document.addEventListener('click', function (e) {
    const a = e.target.closest ? e.target.closest('a[data-ext]') : null;
    if (!a) return;
    const url = a.getAttribute('href');
    if (!url) return;
    e.preventDefault();
    openExternal(url);
  });

  /* ── 화면 이동 기록 ──────────────────────────────────────────
     v2.0.0 · 안드로이드 뒤로가기 = 앱 종료가 아니라 들어온 순서대로 한 칸씩
     (홈 → 디저트 → 크리스마스 음식 → 상세 → 뒤로: 상세 → 크리스마스 음식 → 디저트 → 홈) */
  function snap(y0) {
    return {
      cat: state.cat, party: state.party, q: state.q, world: state.world,
      sort: state.sort, fast: state.fast, theme: state.theme, page: state.page || 1, spage: state.spage || 1,
      hash: location.hash || '#home', y: (typeof y0 === 'number' ? y0 : (window.scrollY || 0))
    };
  }
  function navKey() {
    return JSON.stringify([state.cat, state.party, state.q, state.world, state.sort,
      state.fast, state.theme, state.page, state.spage, location.hash]);
  }
  function applySnap(s) {
    if (!s) return;
    state.cat = s.cat || '전체';
    state.party = s.party || null;
    state.q = s.q || '';
    state.world = s.world || null;
    if (s.sort) state.sort = s.sort;
    state.fast = !!s.fast;
    state.theme = s.theme || null;
    state.page = s.page || 1;
    state.spage = s.spage || 1;
    if (location.hash !== (s.hash || '#home')) setHash(s.hash || '#home');
  }
  /* 새 기록을 쌓는다(뒤로가기 한 칸) */
  function pushNav(y0) {
    try { history.pushState({ s3: 'st', st: snap(y0) }, '', location.href); } catch (e) { }
  }
  /* v2.9.7 · 2026-12-21 — 화면을 떠나기 직전, 지금 기록(한 칸)에 보던 스크롤 자리·필터 상태를 새긴다.
     이렇게 해야 뒤로가기로 돌아왔을 때 그 자리 그대로 복원된다. */
  function writeHere(st) {
    const cur = history.state;
    if (!cur || (cur.s3 !== 'st' && cur.s3 !== 'base')) return;
    try { history.replaceState({ s3: cur.s3, st: st }, '', location.href); } catch (e) { }
  }
  /* 주소 해시를 기록 없이 바꾼다 — 기록은 pushNav 가 한 번만 쌓는다 */
  function setHash(h) {
    try { history.replaceState(history.state, '', h); }
    catch (e) { location.hash = h; }
  }
  const NAV_ACTS = { cat: 1, party: 1, world: 1, time: 1, chicken: 1, 'clear-q': 1,
    'reset-filters': 1, fast: 1, sort: 1, tip: 1, theme: 1, 'theme-clear': 1 };
  const MODAL_ACTS = {};   /* v2.7.1 · 모달은 열릴 때 스스로 history 한 칸을 쌓는다(이중 기록 방지) */

  function handleClickAct(e) {
    const el = e.target.closest('[data-act]');
    if (!el) return;
    const act = el.dataset.act;

    if (act === 'fav') {
      e.preventDefault();
      const id = el.dataset.id;
      const i = store.fav.indexOf(id);
      if (i > -1) { store.fav.splice(i, 1); toast('찜을 해제했어요'); }
      else { store.fav.push(id); toast('찜한 레시피에 담았어요'); }
      saveStore();
      el.classList.toggle('is-on', i === -1);
      el.setAttribute('aria-pressed', String(i === -1));
      return;
    }
    if (act === 'cat') {
      e.preventDefault();
      const next = el.dataset.cat;
      if (state.cat === next && next !== '김치') { /* 같은 버튼을 다시 눌러도 그대로 */ }
      state.cat = next;
      state.party = null;
      state.theme = null;
      state.page = 1;
      setHash('#home');
      route();
      return;
    }
    if (act === 'world') {
      e.preventDefault();
      const w = el.dataset.world;
      state.world = w || null;
      state.page = 1;
      state.q = '';
      state.fast = false;
      state.theme = null;
      state.cat = '전체';
      if (!PUB.loaded) loadPublic();
      setHash('#home');
      route();
      window.scrollTo(0, 0);
      return;
    }
    if (act === 'more') {
      state.page = (state.page || 1) + 1;
      route(true);
      return;
    }
    if (act === 'smore') {
      state.spage = (state.spage || 1) + 1;
      route(true);
      return;
    }
    if (act === 'chicken') {
      state.q = '치킨'; state.cat = '전체'; state.theme = null; state.page = 1; state.spage = 1;
      route(true);
      const q = $('#q'); if (q) q.value = '치킨';
      return;
    }
    if (act === 'fast') {
      state.fast = !state.fast;
      state.page = 1;
      route(true);
      return;
    }
    /* ── v2.9.11 · 홈 상황별 가로 테마 줄 — '레시피 N개 ›' → 테마 필터 목록 · 칩 ✕ → 해제 ── */
    if (act === 'theme') {
      e.preventDefault();
      const th = themeById(el.dataset.theme);
      if (!th) return;
      state.theme = th.id;
      state.cat = '전체'; state.party = null; state.fast = false;
      state.q = ''; state.world = null; state.page = 1; state.spage = 1; state.sort = '추천 순';
      setHash('#home');
      route();
      toast(th.ico + ' ' + th.title + ' · 레시피 ' + themeRecipes(th).length + '개를 모아 봤어요');
      return;
    }
    if (act === 'theme-clear') {
      e.preventDefault();
      state.theme = null;
      state.page = 1;
      setHash('#home');
      route();
      return;
    }
    if (act === 'sort') { openSortSheet(); return; }
    if (act === 'set-sort') {
      const v = el.dataset.sort;
      if (!v || SORTS.indexOf(v) === -1) return;
      state.sort = v;
      state.page = 1;
      closeSortSheet();
      route(true);
      toast(v + '으로 정렬했어요');
      return;
    }
    if (act === 'clear-q') {
      state.q = '';
      state.spage = 1;
      const input = $('#q');
      if (input) { input.value = ''; input.focus(); }
      $('#searchBox').classList.remove('is-filled');
      route();
      return;
    }
    if (act === 'reset-filters') {
      state.q = ''; state.cat = '전체'; state.party = null; state.fast = false; state.sort = '추천 순';
      state.world = null; state.theme = null; state.page = 1; state.spage = 1;
      route();
      toast('전체 레시피를 보여 드려요');
      return;
    }
    if (act === 'time') {
      const max = Number(el.dataset.max);
      state.fast = max <= 20;
      state.cat = '전체';
      state.theme = null;
      state.sort = '추천 순';
      state.world = null;
      setHash('#home');
      route();
      setTimeout(function () {
        const list = listRecipes().filter(function (r) { return r.time <= max; });
        toast(max + '분 안에 되는 요리 ' + list.length + '개');
      }, 60);
      return;
    }
    if (act === 'serv') {
      const r = byId(state.detailId) || (PUB.loaded ? pubById(state.detailId) : null);
      if (!r) return;
      const base = r.baseServings || 2;
      const cur = state.servings[r.id] || base;
      const next = Math.min(8, Math.max(1, cur + Number(el.dataset.d)));
      if (next === cur) return;
      state.servings[r.id] = next;
      if (byId(r.id)) updateShopServings(r, next);
      route(true);
      return;
    }
    if (act === 'step') {
      const li = el.closest ? el.closest('.st') : null;
      if (li) li.classList.toggle('is-open');
      return;
    }
    if (act === 'add-shop') {
      const r = byId(el.dataset.id);
      if (r) addToShop(r);
      return;
    }
    if (act === 'timer') {
      startTimer(Number(el.dataset.sec), el.dataset.step);
      return;
    }
    if (act === 'jump') {
      e.preventDefault();
      const target = document.getElementById(el.dataset.to);
      if (!target) return;
      if (el.dataset.open && target.tagName === 'DETAILS') target.open = true;
      const y = Math.max(0, target.getBoundingClientRect().top + window.scrollY - 58);
      window.scrollTo({ top: y, behavior: 'smooth' });
      target.classList.remove('is-flash');
      void target.offsetWidth;
      target.classList.add('is-flash');
      return;
    }
    if (act === 'tip') {
      state.tipOf = state.tipOf || {};
      state.tipOf[state.detailId] = el.dataset.p;
      route(true);
      return;
    }
    if (act === 'tip-sheet') { openTipSheet(); return; }
    if (act === 'hero-sound') {
      /* v2.6.2 · 상단 영상은 음소거로 시작한다(모바일 정책) — 우하단 버튼으로 소리만 켜고 끈다 */
      e.preventDefault();
      e.stopPropagation();
      const box = el.closest('.hmedia--yt');
      const f = box && box.querySelector('.hmedia__frame');
      if (!f || !heroYtOn || !heroYtSay) {
        const rr = byId(state.detailId);
        if (rr) openShort(rr);
        return;
      }
      const on = el.getAttribute('aria-pressed') !== 'true';
      el.setAttribute('aria-pressed', String(on));
      el.setAttribute('aria-label', on ? '영상 소리 끄기' : '영상 소리 켜기');
      const lb = el.querySelector('b');
      if (lb) lb.textContent = on ? '소리 켬' : '소리';
      heroYtSay({ event: 'command', func: on ? 'unMute' : 'mute', args: [] });
      if (on) { heroYtSay({ event: 'command', func: 'setVolume', args: [100] }); bgmPauseForVideo(); }
      else { bgmResumeFromVideo(); }
      return;
    }
    if (act === 'short') {
      e.preventDefault();
      const r = byId(state.detailId);
      if (r) openShort(r);
      return;
    }
    if (act === 'preview') {
      e.preventDefault();
      const r = byId(state.detailId) || (PUB.loaded ? pubById(state.detailId) : null);
      if (r) openPreview(r);
      return;
    }
    if (act === 'tipcard') { openTipCard(Number(el.dataset.i)); return; }
    if (act === 'party') {
      e.preventDefault();
      const p = el.dataset.party || null;
      state.party = (p && state.party !== p) ? p : null;
      state.page = 1;
      route(true);
      return;
    }
    if (act === 'back') {
      if (history.length > 1) history.back();
      else { setHash('#home'); route(); }
      return;
    }
    if (act === 'shop-toggle') {
      const key = el.dataset.key;
      store.shop.forEach(function (i) { if (i.key === key) i.done = !i.done; });
      saveStore(); refreshShopDot(); route(true);
      return;
    }
    if (act === 'shop-del') {
      const key = el.dataset.key;
      store.shop = store.shop.filter(function (i) { return i.key !== key; });
      saveStore(); refreshShopDot(); route(true);
      return;
    }
    if (act === 'clear-done') {
      const before = store.shop.length;
      store.shop = store.shop.filter(function (i) { return !i.done; });
      saveStore(); refreshShopDot(); route(true);
      toast(before === store.shop.length ? '완료된 항목이 없어요' : (before - store.shop.length) + '개를 지웠어요');
      return;
    }
    if (act === 'copy-shop') {
      const txt = store.shop.filter(function (i) { return !i.done; })
        .map(function (i) { return '- ' + i.name + ' ' + i.qty; }).join('\n');
      const done = function () { toast('장보기 목록을 복사했어요'); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt || '장보기 목록이 비어 있어요').then(done).catch(function () { toast('복사할 수 없는 환경이에요'); });
      } else { toast('복사할 수 없는 환경이에요'); }
      return;
    }
    /* ── v2.9.10 · 2026-12-22 한 줄 후기 · 나만 보는 요리 메모 ── */
    if (act === 'rv-open') { e.preventDefault(); openReviewSheet(el.dataset.rid || ''); return; }
    if (act === 'rv-close') { closeReviewSheet(); return; }
    if (act === 'rv-photo') { rvAskPhoto('sheet', ''); return; }
    if (act === 'rv-photo-inline') { rvAskPhoto('inline', el.dataset.rid || ''); return; }
    if (act === 'rv-photo-del') {
      if (el.dataset.kind === 'inline') { RV_INLINE.img = ''; RV_INLINE.rid = ''; }
      else RV_PENDING.img = '';
      rvRenderPhoto(el.dataset.kind === 'inline' ? 'inline' : 'sheet');
      return;
    }
    if (act === 'rv-save') { rvSubmitSheet(); return; }
    if (act === 'rv-send') { rvSubmitInline(el.dataset.rid || ''); return; }
  }

  /* 🔒 나만 보는 요리 메모 — 적는 대로 바로 이 기기에 자동 저장 */
  document.addEventListener('input', function (e) {
    const t = e.target;
    if (!t || t.id !== 'rvMemo') return;
    const rid = t.dataset.rid || '';
    if (!rid) return;
    const ok = mmSave(rid, t.value);
    const ind = document.getElementById('rvMemoSaved');
    if (ind) {
      ind.textContent = ok ? '저장됨 ✓' : '저장 실패';
      ind.classList.add('is-on');
    }
  }, false);

  document.addEventListener('click', function (e) {
    const el = e.target.closest ? e.target.closest('[data-act]') : null;
    if (!el) return;
    const act = el.dataset.act;
    const before = navKey();
    const wasDetail = state.detailId;
    const leaveSnap = snap();
    handleClickAct(e);
    if (MODAL_ACTS[act]) { pushNav(); return; }
    if (NAV_ACTS[act] && (navKey() !== before || state.detailId !== wasDetail)) {
      writeHere(leaveSnap);
      pushNav();
    }
  }, false);

  /* 카드·탭 링크(#r/…)도 같은 기록 규칙으로 쌓는다 */
  document.addEventListener('click', function (e) {
    const a = e.target.closest ? e.target.closest('a[href^="#"]') : null;
    if (!a || a.hasAttribute('data-act')) return;
    const h = a.getAttribute('href');
    if (!h || h === '#') return;
    e.preventDefault();
    /* v2.9.7 · 2026-12-21 — route() 가 맨 위로 올리기 전에 보던 스크롤 위치를 떠나는 기록에 새겨 둔다(뒤로가기 때 그 자리로) */
    writeHere(snap());
    if (location.hash !== h) setHash(h);
    route();
    pushNav();
  }, true);

  /* ── 짧은 영상·꿀팁 시트 이벤트 ──────────────────────────── */
  if (shortSheet) {
    var sp = $('#shortPoster');
    if (sp) sp.addEventListener('click', function () {
      const vid = sp.dataset.vid;
      const f = document.querySelector('.shortpanel__frame');
      if (vid && shortFrame && f) {
        f.hidden = false; f.style.display = '';
        shortFrame.src = 'https://www.youtube-nocookie.com/embed/' + vid +
          '?autoplay=1&playsinline=1&rel=0&modestbranding=1&hl=ko';
        sp.hidden = true; sp.style.display = 'none';
        return;
      }
      const u = sp.dataset.url;
      if (u) { closeShort(); openExternal(u); }
    });
    shortSheet.addEventListener('click', function (e) { if (e.target === shortSheet) closeShort(); });
    $('#shortClose').addEventListener('click', closeShort);
    $('#shortOpen').addEventListener('click', function () { setTimeout(closeShort, 120); });
  }
  if (tipCardSheet) {
    tipCardSheet.addEventListener('click', function (e) { if (e.target === tipCardSheet) closeTipCard(); });
    $('#tipCardClose').addEventListener('click', closeTipCard);
  }
  /* v2.1.0 · 광고 없는 조리 미리보기 시트 */
  if (previewSheet) {
    previewSheet.addEventListener('click', function (e) { if (e.target === previewSheet) closePreview(); });
    $('#previewClose').addEventListener('click', closePreview);
    $('#previewOpen').addEventListener('click', function () { setTimeout(closePreview, 120); });
    $('#storyPrev').addEventListener('click', function () { stepPreview(-1); });
    $('#storyNext').addEventListener('click', function () { stepPreview(1); });
    const storyCard = $('#storyCard');
    if (storyCard) storyCard.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('.story__nav')) return;
      stepPreview(1);
    });
  }
  /* v2.1.0 · 정렬 시트 */
  if (sortSheet) {
    sortSheet.addEventListener('click', function (e) { if (e.target === sortSheet) closeSortSheet(); });
    $('#sortClose').addEventListener('click', closeSortSheet);
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target && e.target.id === 'rvText') { e.preventDefault(); rvSubmitSheet(); return; }
    if (e.key === 'Enter' && e.target && e.target.id === 'rvOne') {
      e.preventDefault();
      const box = e.target.closest ? e.target.closest('.memo-input') : null;
      const btn = box ? box.querySelector('[data-act="rv-send"]') : null;
      rvSubmitInline(btn ? (btn.dataset.rid || '') : '');
      return;
    }
    if (e.key !== 'Escape') return;
    if (shortSheet && !shortSheet.hidden) closeShort();
    if (previewSheet && !previewSheet.hidden) closePreview();
    if (sortSheet && !sortSheet.hidden) closeSortSheet();
    if (tipCardSheet && !tipCardSheet.hidden) closeTipCard();
    const rvS = document.getElementById('rvSheet');
    if (rvS && !rvS.hidden) closeReviewSheet();
  });

  /* ── 글씨 크기 ──────────────────────────────────────────── */
  /* 하단 ‘둘러보기’를 누르면 검색·필터를 걷어내고 처음 화면으로 (다른 탭에서 돌아올 때 특히) */
  document.addEventListener('click', function (e) {
    const t = e.target.closest ? e.target.closest('.tab') : null;
    if (!t || t.dataset.tab !== 'home') return;
    if (!state.q && !state.world && !state.fast && !state.theme && state.cat === '전체') return;
    state.q = ''; state.world = null; state.fast = false; state.theme = null; state.cat = '전체'; state.party = null;
    state.page = 1; state.spage = 1;
    if (location.hash === '#home' || location.hash === '') {
      e.preventDefault();
      route();
      // 지금 기록을 ‘초기화된 홈’ 상태로 바꿔 둔다(뒤로 갔을 때 어긋나지 않게)
      try { history.replaceState({ s3: 'st', st: snap() }, '', location.href); } catch (err) { }
    }
  });

  const scaleBtn = $('#scaleToggle');
  function applyScale() {
    document.documentElement.classList.toggle('large', store.scale === 'large');
    scaleBtn.setAttribute('aria-pressed', String(store.scale === 'large'));
    scaleBtn.querySelector('.scale-btn__txt').textContent = store.scale === 'large' ? '원래 크기' : '큰 글씨';
    fitHooks();
  }
  scaleBtn.addEventListener('click', function () {
    store.scale = store.scale === 'large' ? 'normal' : 'large';
    saveStore(); applyScale();
    toast(store.scale === 'large' ? '글씨를 크게 했어요' : '글씨를 원래 크기로 했어요');
  });

  /* ── 타이머 시트 이벤트 ─────────────────────────────────── */
  $('#timerToggle').addEventListener('click', function () {
    if (timer.left === 0) { startTimer(timer.total, timer.label); return; }
    timer.running = !timer.running;
    this.textContent = timer.running ? '일시정지' : '계속';
  });
  $('#timerPlus').addEventListener('click', function () { timer.left += 60; timer.total = Math.max(timer.total, timer.left); renderTimer(); });
  $('#timerMinus').addEventListener('click', function () { timer.left = Math.max(0, timer.left - 60); renderTimer(); });
  $('#timerClose').addEventListener('click', stopTimer);
  sheet.addEventListener('click', function (e) { if (e.target === sheet) stopTimer(); });

  /* ── 3합 비법 시트 이벤트 ────────────────────────────────── */
  if (tipSheet) {
    tipSheet.addEventListener('click', function(e){if(e.target===tipSheet)closeTipSheet();});
    $('#tipSheetClose').addEventListener('click',closeTipSheet);
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !tipSheet.hidden) closeTipSheet();
    });
  }

  /* ── 뮤직티 BGM ─────────────────────────────────────────────
     오디오 객체는 앱 전체에서 하나만 만든다. route() 는 #view 안쪽만 바꾸므로
     요리 상세·타이머 화면을 오가도 곡이 끊기지 않는다.
     · 2026-12-03 · 디스트로키드에 정식 발매한 크리스마스 연주곡 13곡 중
       밝고 경쾌하면서도 차분한 5곡으로 추렸다(요리에 방해되지 않는 톤).
       5곡이 끝나면 처음 곡으로 돌아가 계속 이어서 들린다.
     모바일 브라우저 정책상 소리는 사용자의 첫 탭에서 시작하고,
     한 번 끄면(store.bgm='off') 다음부터는 스스로 켜지 않는다. */
  const BGM_TRACKS = [
    { f: 'assets/audio/bgm-01-frosty-window-jazz.mp3', ko: 'Frosty Window Jazz', sh: 'Frosty Jazz', alb: '《Midnight Snow and Warm Cocoa》' },
    { f: 'assets/audio/bgm-02-snowfall-cafe.mp3', ko: 'Snowfall on the Corner Cafe', sh: 'Snowfall Cafe', alb: '《Christmas Lights and Coffee》' },
    { f: 'assets/audio/bgm-03-christmas-lights.mp3', ko: 'Christmas Lights on Quiet Streets', sh: 'Christmas Lights', alb: '《Christmas Lights and Coffee》' },
    { f: 'assets/audio/bgm-04-slow-christmas-morning.mp3', ko: 'A Slow Christmas Morning', sh: 'Slow Morning', alb: '《Christmas Lights and Coffee》' },
    { f: 'assets/audio/bgm-05-warm-socks-morning.mp3', ko: 'Warm Socks Morning', sh: 'Warm Socks', alb: '《Midnight Snow and Warm Cocoa》' }
  ];
  const BGM_GLYPH = {
    play: '<svg viewBox="0 0 24 24"><path d="M9.4 6.2v11.6L19 12z" fill="currentColor" stroke="none"/></svg>',
    pause: '<svg viewBox="0 0 24 24"><rect x="8" y="6" width="3.4" height="12" rx="1.3" fill="currentColor" stroke="none"/><rect x="12.6" y="6" width="3.4" height="12" rx="1.3" fill="currentColor" stroke="none"/></svg>'
  };
  const bgmToggleEl = $('#bgmToggle');   // 상단 헤더 [🎵 음악]
  const bgmNextEl = $('#bgmNext');       // 상단 헤더 [⏭ 다음 곡]
  const bgmLabelEl = $('#bgmLabel');     // 상단 헤더 곡명
  const bgmFabEl = $('#bgmFab');         // 요리 상세 오른쪽 아래 원형 버튼
  const bgmEl = (bgmToggleEl || bgmFabEl) ? new Audio() : null;
  const bgmState = { idx: 0, on: false, started: false };
  /* v2.7.6 · '꺼짐' 으로 저장해 둔 설정이 다시 켜지지 않도록, 부팅(loadStore)보다 먼저
     저장된 값을 여기서 직접 읽어 둔다. (BGM 초기화가 loadStore 보다 위에서 돌기 때문) */
  try {
    const savedPref = JSON.parse(localStorage.getItem('s3hap.v1') || '{}');
    if (savedPref && savedPref.bgm === 'off') store.bgm = 'off';
  } catch (e) { }
  /* v2.6.2 · 볼륨은 예전(0.55)의 절반 아래인 0.25 로 은은하게
     v2.9.9 (#81110) · 앱을 열거나 화면을 옮길 때는 소리가 나지 않는다.
     사용자가 [🎵 음악감상] 버튼을 직접 눌러 켠(bgmUserOn) 뒤에만 이어진다. */
  const BGM_VOLUME = 0.25;
  let bgmUnlockArmed = false;
  let bgmHoldFired = false;              // 길게 눌러 곡을 넘겼으면 뒤따라오는 click 은 무시
  let bgmResumeAfterVideo = false;       // 영상 소리 때문에 잠시 멈춘 경우, 닫으면 다시 켠다
  let bgmUserOn = false;                 // v2.9.9 — [음악감상] 버튼 클릭으로 켠 상태에서만 true
  let bgmUserGesture = false;            // v2.9.9 — 버튼 클릭 핸들러가 실행 중인 순간에만 true
  function bgmWithGesture(fn) { bgmUserGesture = true; try { return fn(); } finally { bgmUserGesture = false; } }

  function bgmPaint() {
    if (!bgmEl) return;
    const t = BGM_TRACKS[bgmState.idx];
    const label = bgmState.on
      ? '배경음악 일시정지 — 길게 누르면 다음 곡'
      : '배경음악 재생 — 길게 누르면 다음 곡';
    [bgmToggleEl, bgmFabEl].forEach(function (b) {
      if (!b) return;
      b.setAttribute('aria-pressed', String(bgmState.on));
      b.setAttribute('aria-label', label);
      b.title = '뮤직티 · ' + t.ko + ' (' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length + ')';
    });
    /* 헤더 버튼의 글자 = 항상 '음악감상' (곡 제목을 넣으면 헤더가 밀려 [가 큰 글씨]를 가린다) */
    if (bgmLabelEl) bgmLabelEl.textContent = '음악감상';
    if (bgmToggleEl) bgmToggleEl.classList.toggle('is-on', bgmState.on);
    if (bgmNextEl) bgmNextEl.hidden = true;
  }

  /* 2027-01-01 #104121 — 삼성 상단 미디어 카드 완전 종료(teardown):
     닫기·정지·종료 때 playbackState none · metadata null · 조작 핸들러 해제까지 내려 카드가 즉시 사라지게 합니다. */
  const BGM_MS_ACTIONS = ['play', 'pause', 'stop', 'seekbackward', 'seekforward', 'seekto', 'previoustrack', 'nexttrack'];
  function bgmMsState(st) {
    if (!('mediaSession' in navigator) || !navigator.mediaSession) return;
    try { navigator.mediaSession.playbackState = st; } catch (e) { }
  }
  function bgmMsClear() {
    if (!('mediaSession' in navigator) || !navigator.mediaSession) return;
    const m = navigator.mediaSession;
    try { m.playbackState = 'none'; } catch (e) { }
    try { m.metadata = null; } catch (e) { }
    try { if (typeof m.setPositionState === 'function') m.setPositionState(); } catch (e) { }
    BGM_MS_ACTIONS.forEach(function (a) { try { m.setActionHandler(a, null); } catch (e) { } });
  }
  function bgmSessionHandlers() {
    if (!('mediaSession' in navigator) || !navigator.mediaSession || !navigator.mediaSession.setActionHandler) return;
    try {
      /* v2.9.9 (#81110) — 잠금 화면·이어폰 버튼의 재생(play)은 [음악감상] 버튼을 누른 것으로 보지 않는다 → 재생 연결 안 함 */
      navigator.mediaSession.setActionHandler('play', function () { });
      navigator.mediaSession.setActionHandler('pause', function () { bgmEl.pause(); });
      navigator.mediaSession.setActionHandler('nexttrack', function () { if (bgmUserOn) bgmWithGesture(function () { bgmNext(true); }); });
      /* 2027-01-01 #104121 — 시스템 정지(카드 닫기·밀어 지우기)도 완전 종료 */
      navigator.mediaSession.setActionHandler('stop', function () { bgmTeardown(); });
    } catch (e) { }
  }
  function bgmSession() {
    if (!('mediaSession' in navigator) || !navigator.mediaSession || typeof MediaMetadata === 'undefined') return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: BGM_TRACKS[bgmState.idx].ko,
        artist: '뮤직티 (Music Tea)',
        album: BGM_TRACKS[bgmState.idx].alb
      });
    } catch (e) { }
    bgmSessionHandlers();
  }
  /* 완전 정지(닫기) — 소리 · <audio> src · 미디어 카드를 모두 내립니다 */
  function bgmTeardown() {
    if (!bgmEl) return;
    bgmUserOn = false;
    bgmState.on = false;
    bgmState.started = false;
    bgmResumeAfterVideo = false;
    try { bgmEl.pause(); } catch (e) { }
    try { bgmEl.currentTime = 0; } catch (e) { }
    try { bgmEl.removeAttribute('src'); bgmEl.load(); } catch (e) { }
    store.bgm = 'off'; saveStore();
    bgmMsClear();
    bgmPaint();
  }

  function bgmLoad(i) {
    bgmState.idx = (i + BGM_TRACKS.length) % BGM_TRACKS.length;
    bgmEl.src = BGM_TRACKS[bgmState.idx].f;
    bgmEl.load();
    bgmSession();
    bgmPaint();
  }
  function bgmPlay(silent) {
    if (!bgmEl) return;
    /* v2.9.9 (#81110·#81122) — [음악감상] 버튼을 직접 누른 순간이 아니면 절대 재생하지 않는다 */
    if (!bgmUserGesture && !bgmUserOn) { bgmState.on = false; bgmPaint(); return; }
    if (!bgmState.started) {
      bgmState.started = true;
      bgmLoad(bgmState.idx);
      if (!silent) toast('♪ ' + BGM_TRACKS[bgmState.idx].ko + ' · ' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length, 'bgm');
    }
    bgmEl.volume = BGM_VOLUME;
    const p = bgmEl.play();
    if (p && p.catch) p.catch(function () {
      /* 브라우저가 소리를 막았다 — 다음에 버튼을 누를 때 다시 시도한다(자동 재생은 하지 않는다) */
      bgmState.on = false; bgmUserOn = false; bgmPaint();
    });
    store.bgm = 'on'; saveStore();
  }

  function bgmToggle() {
    if (!bgmEl) return;
    if (bgmState.on) {
      bgmUserOn = false;
      bgmEl.pause();
      store.bgm = 'off'; saveStore();
      return;
    }
    bgmUserOn = true;
    bgmPlay();
  }

  function bgmNext(silent) {
    if (!bgmEl) return;
    if (!bgmUserGesture && !bgmUserOn) return;   /* v2.9.9 — 버튼 클릭·켜 둔 곡의 다음 곡일 때만 */
    bgmState.started = true;
    bgmLoad(bgmState.idx + 1);
    bgmPlay();
    if (!silent) toast('♪ ' + BGM_TRACKS[bgmState.idx].ko + ' · ' + (bgmState.idx + 1) + '/' + BGM_TRACKS.length, 'bgm');
  }

  /* 영상에 소리가 나면 배경음악과 겹치지 않게 잠시 멈춘다 — 영상을 닫으면 다시 이어진다 */
  function bgmPauseForVideo() {
    if (!bgmEl || !bgmState.on) return;
    bgmResumeAfterVideo = true;
    bgmEl.pause();
  }
  function bgmResumeFromVideo() {
    if (!bgmResumeAfterVideo) return;
    bgmResumeAfterVideo = false;
    if (store.bgm !== 'off') bgmPlay(true);
  }

  /* 첫 터치·스크롤로 저절로 켜지던 동작은 없앤다 — [🎵 음악감상] 을 눌렀을 때만 재생한다 */
  function bgmArmUnlock() { /* v2.9.2 · 자동 재생 제거로 쓰지 않는다 */ }
  function bgmFirstTap() { /* v2.9.2 · 자동 재생 제거로 쓰지 않는다 */ }

  /* 한 번 누르면 재생/일시정지, 0.55초 이상 누르고 있으면 다음 곡 (헤더 버튼·상세 원형 버튼 공통) */
  function bgmBind(el) {
    if (!el) return;
    let hold = null;
    el.addEventListener('pointerdown', function () {
      bgmHoldFired = false;
      clearTimeout(hold);
      hold = setTimeout(function () {
        bgmHoldFired = true;
        if (bgmState.on || bgmUserOn) bgmWithGesture(function () { bgmNext(); });
      }, 550);
    });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (ev) {
      el.addEventListener(ev, function () { clearTimeout(hold); });
    });
    el.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    el.addEventListener('click', function () {
      if (bgmHoldFired) { bgmHoldFired = false; return; }
      bgmWithGesture(bgmToggle);
    });
  }

  if (bgmEl) {
    bgmEl.preload = 'none';
    bgmEl.setAttribute('playsinline', '');
    bgmEl.setAttribute('aria-hidden', 'true');
    bgmEl.style.display = 'none';
    document.body.appendChild(bgmEl);
    bgmEl.addEventListener('playing', function () { bgmState.on = true; bgmMsState('playing'); bgmPaint(); });
    bgmEl.addEventListener('pause', function () { bgmState.on = false; if (bgmEl.getAttribute('src')) bgmMsState('paused'); bgmPaint(); });
    bgmEl.addEventListener('ended', function () {
      /* 5곡이 끝나면 처음 곡으로 돌아가 계속 이어 듣는다 */
      bgmNext(true);
    });
    bgmEl.addEventListener('error', function () {
      if (bgmState.on) toast('음악을 불러오지 못했어요. 잠시 뒤 다시 눌러 주세요.', 'bgm');
      bgmState.on = false; bgmPaint();
    });
    bgmBind(bgmToggleEl);
    if (bgmNextEl) bgmNextEl.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (bgmState.on || bgmUserOn) bgmWithGesture(function () { bgmNext(); });
    });
    bgmPaint();
    /* v2.9.2 · v2.9.9 (#81110·#81122) · 앱에 들어와도 음악은 켜지 않는다 — [🎵 음악감상] 을 직접 눌렀을 때만 재생 */
    bgmSessionHandlers();
  }

  /* ── 부팅 ───────────────────────────────────────────────── */
  loadStore();
  applyScale();

  /* v2.0.0 · 안드로이드 뒤로가기 = 앱 종료 대신 홈으로
     WebView 는 히스토리가 남아 있으면 back 으로 보고, 없으면 액티비티를 끝낸다.
     그래서 항상 ‘문지기’ 히스토리를 하나 쌓아 두고, 뒤로가기가 들어오면 다시 쌓아
     앱이 끝나지 않게 한 뒤 화면을 홈으로 돌린다. */
  (function backGuard() {
    const HOME = { cat: '전체', party: null, q: '', world: null, fast: false, theme: null, page: 1, spage: 1, hash: '#home' };
    /* 2026-12-27 · 대표님 핀셋 지침(#93567) — 홈에서만 '한 번 더 → 종료', 다른 화면은 늘 왔던 길로.
       부팅 기록을 세 경우로 나눈다.
       · 새로고침으로 돌아옴(state 가 이미 우리 기록) → 쌓인 앞 화면들은 그대로 두고 지금 칸만 새로 적는다
       · 모달을 연 채 새로고침(state 가 ov/bdsheet) → 사라진 모달 칸 하나를 걷어 내고 아래 화면에 선다
       · 새로 켬 → 첫 칸(base)은 홈. #r/… 같은 주소로 바로 열었어도 뒤로 한 번에 홈으로 돌아온다 */
    try {
      const cur = history.state;
      if (cur && (cur.s3 === 'st' || cur.s3 === 'base') && cur.st) {
        history.replaceState({ s3: cur.s3, st: snap() }, '', location.href);
      } else if (cur && (cur.s3 === 'ov' || cur.bdsheet)) {
        history.back();
      } else {
        const h0 = String(location.hash || '#home').replace(/^#/, '');
        const atRoot = (h0 === '' || h0 === 'home');
        history.replaceState({ s3: 'base', st: atRoot ? snap() : HOME }, '', location.href);
        history.pushState({ s3: 'st', st: snap() }, '', location.href);
      }
    } catch (e) { }
    let pend = 0, rootNotice = 0;
    window.addEventListener('popstate', function (ev) {
      const stt = ev.state;

      /* ④ X·배경·ESC 로 모달을 닫으면서 우리가 부른 back — 화면은 이미 닫혔다
         다만 모달 위에 다른 화면(레시피)을 열어 둔 채 돌아온 것이면 그 밑 화면으로 되돌린다 */
      if (ovByCode) {
        ovByCode = false;
        if (stt && stt.st && (stt.st.hash || '#home') !== renderedHash) {
          applySnap(stt.st);
          route();
          if (stt.st.y) setTimeout(function () { window.scrollTo(0, stt.st.y); }, 30);
        }
        return;
      }

      /* ⑤ 모달 기록으로 돌아온 경우
         · 달력·챗 시트 위에서 레시피를 보고 '뒤로' 온 것이면 그 시트를 그대로 다시 띄운다 (왔던 길 복귀)
         · 그 밖의 남아 있던 모달 기록(앞으로 이동 등)은 모달이 이미 닫혔으니 무시 */
      if (stt && stt.s3 === 'ov') {
        clearTimeout(pend);
        /* 2026-12-27 · 시트 위에서 레시피를 열면 그 칸의 주소가 레시피 주소로 바뀌어 있었다 →
           시트를 다시 띄우기 전에 원래 화면·주소(bh)부터 되돌린다 (route 는 이 두 시트를 닫지 않는다) */
        if (stt.bh && location.hash !== stt.bh) { setHash(stt.bh); route(); }
        if (stt.cal && window.S3X && window.S3X.openCalendar) {
          window.S3X.openCalendar({ restore: true, cal: stt.cal });
        } else if (stt.chat && window.S3X && window.S3X.reopenChat) {
          window.S3X.reopenChat();
        }
        return;
      }

      /* ① 겹쳐 열린 모달이 있으면 — 지금 보고 있던 화면은 그대로 두고 맨 위 모달 하나만 닫는다 */
      if (OV.length) {
        clearTimeout(pend);
        const top = OV[OV.length - 1];
        try { top.close(); } catch (e) { }
        if (!OV.length && stt && stt.st) {
          /* 달력 위 레시피 → 뒤로 → 달력 → 뒤로 처럼, 모달 밑에 다른 화면이 남아 있었으면 그 화면으로 되돌린다 */
          if ((stt.st.hash || '#home') !== renderedHash) { applySnap(stt.st); route(); }
          if (stt.st.y) setTimeout(function () { window.scrollTo(0, stt.st.y); }, 30);
        }
        return;
      }

      /* ② 들어온 순서대로 한 화면씩 되돌린다 (홈 → 카테고리 → 상세 …) */
      if (stt && stt.st) {
        clearTimeout(pend);
        applySnap(stt.st);
        route();
        if (stt.st.y) setTimeout(function () { window.scrollTo(0, stt.st.y); }, 30);
        /* v2.7.1 · 홈 맨 밑까지 왔다는 신호 — 한 번 더 누르면 앱이 끝난다고 알려 준다
           2026-12-27 · 앱(안드로이드 WebView)에서는 MainActivity 가 "한 번 더" 안내와 종료를 맡는다.
           웹에서 또 띄우면 '한 번 더'라 해 놓고 한 번 더 눌러도 안내만 다시 나와 어긋난다. */
        if (stt.s3 === 'base') {
          const inApp = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
          const now = Date.now();
          if (!inApp && now - rootNotice > 4000) { rootNotice = now; toast('한 번 더 누르면 앱을 종료해요'); }
        }
        return;
      }

      /* ③ 기록이 아예 없는 바닥 — 앱이 꺼지지 않게 한 칸 다시 세우고 홈으로 */
      const h0 = location.hash;
      clearTimeout(pend);
      pend = setTimeout(function () {
        if (location.hash !== h0) return;
        /* v2.7.0 · 공유·채널·소통·AI·받은 식단·초대 주소는 홈으로 되돌리지 않는다 */
        if (window.S3X && window.S3X.handles(String(location.hash).replace(/^#/, ''))) {
          route();
          try { history.pushState({ s3: 'st', st: snap() }, '', location.href); } catch (e) { }
          return;
        }
        ovQuiet = true;
        ovCloseAll();
        ovQuiet = false;
        applySnap(HOME);
        setHash('#home');
        route();
        try { history.pushState({ s3: 'st', st: snap() }, '', location.href); } catch (e) { }
      }, 60);
    });
  })();

  /* 2026-12-03 · 안드로이드 시스템 뒤로가기 (MainActivity 의 OnBackPressedCallback 이 부른다)
     · 화면 기록은 위 backGuard(pushState/popstate)가 이미 한 칸씩 되돌린다.
     · 여기서는 '모달이면 닫기'와 '지금 나가도 되는가'만 판단한다.
       홈 맨 아래(base)에서만 'exit' → 네이티브가 "한 번 더 누르면 종료" 안내. */
  window.S3Back = function () {
    try {
      if (OV.length) {
        if (history.state && history.state.s3 === 'ov') history.back();
        else { try { OV[OV.length - 1].close(); } catch (e2) { } }
        return 'handled';
      }
      /* 홈 맨 윗면(필터·검색·카테고리 없음)에서만 종료 — 네이티브가 "한 번 더" 안내 후 끝낸다 */
      const h = String(location.hash || '#home').replace(/^#/, '');
      const root = (h === '' || h === 'home') && state.cat === '전체' && !state.party &&
        !state.q && !state.world && !state.fast && !state.theme && (state.page || 1) === 1 &&
        (state.sort || '추천 순') === '추천 순';
      if (root) return 'exit';
      history.back();
      return 'handled';
    } catch (e) { return 'exit'; }
  };

  /* ── v2.7.0 · extras.js(새 기능 5가지)에 내부 함수를 넘긴다 ───── */
  window.S3HAP = {
    esc: esc, byId: byId, RECIPES: RECIPES, DATA: DATA, PUB: PUB, state: state,
    store: store, saveStore: saveStore, route: route, setHash: setHash, pushNav: pushNav,
    toast: toast, cardHTML: cardHTML, popTitle: popTitle, qtyText: qtyText,
    ovOpen: ovOpen, ovClose: ovClose, ovIsOpen: ovIsOpen, ovNames: ovNames, ovCloseAll: ovCloseAll,
    ovDrop: ovDrop, ovMarkScreen: ovMarkScreen, ovKeepState: ovKeepState, ovAdopt: ovAdopt,
    addToShop: addToShop, fmtDur: fmtDur, I: I, CFG: CFG, SHOP_URL: SHOP_URL,
    listRecipes: listRecipes, pubById: pubById, viewDetail: viewDetail, pubPhoto: pubPhoto,
    mealForDate: mealForDate, seasonSpecials: seasonSpecials
  };

  window.addEventListener('hashchange', route);
  document.addEventListener('visibilitychange', function(){if(!document.hidden) refreshHomeSeason();});
  setInterval(refreshHomeSeason,60000);
  route();
  setTimeout(loadPublic, 400);

  // config/affiliate_links.json 이 있으면 읽어서 최신 설정으로 다시 그린다.
  var canFetchCfg = location.protocol.indexOf('http') === 0;
  if (canFetchCfg) fetch('config/affiliate_links.json', { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (cfg) {
      if (!cfg || !cfg.items) return;
      CFG = cfg;
      if (state.detailId && location.hash.indexOf('#r/') === 0) route();
    })
    .catch(function () { });

  // 서비스워커 (http/https 에서만) — 앱을 열거나 다시 볼 때마다 업데이트를 확인하고, 새 버전이 제어권을 잡으면 한 번만 새로고침한다.
  if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
    var swHadController = !!navigator.serviceWorker.controller; // 앱을 처음 설치한 직후(컨트롤러 없음)인지 구분
    var SW_RELOAD_KEY = 's3hap-sw-reloaded';
    var swReloadTimer = null;
    // 새로고침 뒤 일정 시간이 지나면 플래그를 지워, 다음 업데이트 때도 한 번 더 새로고침될 수 있게 한다(루프 방지용 1회 플래그).
    try {
      if (sessionStorage.getItem(SW_RELOAD_KEY)) {
        swReloadTimer = setTimeout(function () { try { sessionStorage.removeItem(SW_RELOAD_KEY); } catch (e) { } }, 4000);
      }
    } catch (e) { }
    navigator.serviceWorker.addEventListener('controllerchange', function () {
      if (!swHadController) { swHadController = true; return; } // 첫 설치·클레임은 새로고침 불필요
      var already = false;
      try { already = !!sessionStorage.getItem(SW_RELOAD_KEY); } catch (e) { already = true; }
      if (already) return; // 루프 방지
      try { sessionStorage.setItem(SW_RELOAD_KEY, '1'); } catch (e) { return; }
      location.reload();
    });
    var swReg = null;
    var swCheckUpdate = function () {
      if (document.visibilityState === 'hidden') return;
      if (swReg) { try { swReg.update().catch(function () { }); } catch (e) { } return; }
      if (navigator.serviceWorker.getRegistration) {
        navigator.serviceWorker.getRegistration().then(function (reg) {
          if (reg) { swReg = reg; return reg.update(); }
        }).catch(function () { });
      }
    };
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (reg) {
        swReg = reg;
        if (reg.waiting) { try { reg.waiting.postMessage({ type: 'SKIP_WAITING' }); } catch (e) { } }
        try { reg.update().catch(function () { }); } catch (e) { }
      }).catch(function () { });
    });
    document.addEventListener('visibilitychange', swCheckUpdate); // 앱으로 돌아왔을 때
    window.addEventListener('focus', swCheckUpdate);               // 창이 다시 활성화될 때
    window.addEventListener('pageshow', function (ev) { if (ev.persisted) swCheckUpdate(); }); // bfcache 복귀
  }
})();
