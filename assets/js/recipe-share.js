/* Read-only public sharing page. No personal data or local storage. */
(function () {
  'use strict';
  var p = new URLSearchParams(location.search);
  var id = p.get('id') || '';
  var valid = /^[a-zA-Z0-9_-]{1,160}$/.test(id);
  var isPublic = p.get('source') === 'public';
  var servings = Number(p.get('servings'));
  var root = new URL('./', location.href);
  var app = document.getElementById('app');
  var status = document.getElementById('status');
  var title = document.getElementById('title');
  var photo = document.getElementById('photo');
  var preview = document.getElementById('preview');
  var hint = document.getElementById('hint');
  var zoom = document.getElementById('zoom');
  var large = document.getElementById('large');
  var recipes = (window.APP_DATA || {}).recipes || [];
  var recipe = valid && recipes.find(function(r){return r.id === id;});
  if (recipe) isPublic = false;
  if (valid) root.hash = (isPublic ? 'p/' : 'r/') + encodeURIComponent(id);
  app.href = root.href;
  if (valid && p.get('open') === '1') { location.replace(root.href); return; }

  function show(src, name) {
    photo.onload = function () {
      status.hidden = true; preview.hidden = false; hint.hidden = false;
      photo.alt = name + ' 레시피'; large.alt = photo.alt;
    };
    photo.onerror = function () { status.textContent = '사진을 불러오지 못했어요. 아래 버튼으로 레시피를 확인해 주세요.'; };
    photo.src = src;
  }
  preview.addEventListener('click', function(){
    if (typeof zoom.showModal !== 'function') return;
    large.src = photo.src; zoom.showModal(); zoom.scrollTop = 0; zoom.scrollLeft = 0;
  });
  document.getElementById('close').addEventListener('click',function(){zoom.close();});

  function display(r) {
    if (!r) { status.textContent = '공유 레시피를 찾지 못했어요. 앱에서 검색해 주세요.'; return; }
    var name = r.name || r.dish || '레시피';
    title.textContent = name;
    document.title = name + ' · 삼둥3합';
    function fallback() {
      if (r.image) show(new URL(r.image, location.href).href, name);
      else status.textContent = '아래 버튼을 누르면 전체 레시피를 볼 수 있어요.';
    }
    if (p.get('kind') === 'photo') { fallback(); return; }
    if (Number.isInteger(servings) && servings >= 1 && servings <= 8) window.S3HAP.state.servings[id] = servings;
    window.S3X.renderShareCard(r).then(function(cv){
      if (cv) show(cv.toDataURL('image/png'), name); else fallback();
    }).catch(fallback);
  }
  if (recipe) display(recipe);
  else if (valid && isPublic) {
    fetch('data/public_recipes.json').then(function(res){if(!res.ok)throw Error();return res.json();})
      .then(function(data){display((data.recipes || []).find(function(r){return r.id === id;}));})
      .catch(function(){display(null);});
  } else display(null);

  /* Official store links remain empty until the app is actually published.
     A verified store URL enables the install button without changing shared links. */
  fetch('config/share-release.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw Error();return r.json();})
    .then(function(cfg){
      var ios = /iPhone|iPad|iPod/i.test(navigator.userAgent);
      var url = new URL(ios ? cfg.iosStoreUrl : cfg.androidStoreUrl);
      if (url.protocol !== 'https:' || url.hostname !== (ios ? 'apps.apple.com' : 'play.google.com')) return;
      var install = document.getElementById('install');
      install.href = url.href; install.hidden = false;
    }).catch(function(){});
})();
