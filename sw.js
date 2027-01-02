/* 삼둥3합 · Service Worker
   앱 셸과 음식 사진을 미리 캐시해 오프라인에서도 열립니다.
   파일을 고친 뒤에는 아래 VERSION 을 올려 주세요. */
const VERSION = 's3hap-v2.10.2';
const SHELL = [
  './',
  './index.html',
  './recipe-share.html',
  './assets/js/recipe-share.js',
  './config/share-release.json',
  './manifest.json',
  './privacy.html',
  './assets/css/app.css',
  './assets/js/data.js',
  './assets/js/top3-data.js',
  './assets/js/chefcard.js',
  './assets/js/step-inline.js',
  './assets/js/app.js',
  './assets/images/chicken-snack-wrap-recipe.png',
  './assets/images/airfryer-gyeranppang.jpg',
  './assets/images/one-pan-omurice.jpg',
  './assets/images/salad-chicken-cobb.jpg',
  './assets/images/salad-avocado-shrimp.jpg',
  './assets/images/salad-grilled-fish-greenbean.jpg',
  './assets/images/salad-red-cabbage-slaw.jpg',
  './assets/images/salad-cucumber-corn-shrimp.jpg',
  './assets/images/salad-broccoli-paprika.jpg',
  './assets/images/salad-potato-herb.jpg',
  './assets/images/salad-burrata-tomato-avocado.jpg',
  './assets/images/salad-smoked-duck-arugula.jpg',
  './assets/images/salad-crab-avocado.jpg',
  './assets/images/salad-scrambled-egg-brunch.jpg',
  './assets/images/salad-sunny-egg-avocado.jpg',
  './assets/images/salad-boiled-egg-rye.jpg',
  './assets/images/salad-salmon-avocado-bowl.jpg',
  './assets/images/salad-tofu-broccoli-bowl.jpg',
  './assets/images/salad-chicken-caesar.jpg',
  './assets/images/salad-caprese-cherry.jpg',
  './assets/images/salad-berry-kiwi-yogurt.jpg',
  './assets/images/salad-quinoa-blackbean-bowl.jpg',
  './assets/images/salad-greek-feta.jpg',
  './assets/js/channels.js',
  './assets/js/share.js?v=6',
  './assets/js/extras.js',
  './assets/images/season-dec-roast-chicken.webp',
  './assets/images/season-dec-cream-wreath-dip.webp',
  './assets/images/season-dec-red-lace-cups.webp',
  './assets/images/season-dec-cucumber-tree-skewers.webp',
  './assets/fonts/Pretendard-Light.woff2',
  './assets/fonts/Pretendard-Regular.woff2',
  './assets/fonts/Pretendard-Medium.woff2',
  './assets/fonts/Pretendard-SemiBold.woff2',
  './assets/fonts/Pretendard-Bold.woff2',
  './assets/fonts/Pretendard-ExtraBold.woff2',
  './assets/fonts/gaegu-400.woff2',
  './assets/fonts/jua-400.woff2',
  './assets/fonts/gowun-dodum-400.woff2',
  './data/public_recipes.json',
  './data/pub_photos.json',
  './config/affiliate_links.json',
  './assets/images/creators/chuchu.jpg',
  './assets/images/creators/eonam.svg',
  './assets/images/creators/ttakdaki.jpg',
  './assets/images/trio-hero.png',
  './assets/images/trio-eat.png',
  './assets/images/trio-shop.png',
  './assets/images/icon-192.png',
  './assets/images/icon-512.png',
  './assets/images/icon-maskable-512.png',
  './assets/images/apple-touch-icon.png',
  './assets/images/favicon-32.png',
  './assets/images/emoji/e01.webp',
  './assets/images/emoji/e11.webp',
  './assets/images/emoji/e15.webp'
];

const PHOTOS = [
  'app-icon', 'jeyuk', 'kimchi-jjigae', 'dubu-jorim', 'tteokbokki', 'gyeranmari',
  'doenjang-jjigae', 'eomuk-bokkeum', 'ganjang-gyeranbap', 'dakbokkeumtang',
  'sundubu-jjigae', 'japchae', 'kimchi-bokkeumbap', 'sobulgogi', 'miyeokguk',
  'myeolchi-bokkeum', 'janchi-guksu', 'gamja-jorim', 'kongnamul-guk'
].map(function (n) { return './assets/images/' + n + '.jpg'; });

self.addEventListener('install', function (e) {
  e.waitUntil(
    caches.open(VERSION).then(function (c) {
      return c.addAll(SHELL.concat(PHOTOS)).catch(function () {
        // 일부 파일이 없어도 설치는 계속한다.
        return Promise.all(SHELL.concat(PHOTOS).map(function (u) {
          return c.add(u).catch(function () { });
        }));
      });
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      // 이 앱(삼둥3합)의 옛 버전 캐시만 전부 삭제한다. (같은 github.io origin 을 쓰는 다른 앱 캐시는 건드리지 않음)
      var isOurs = function (k) { return /^(s3hap-|samdung-3hap|3hap-)/.test(k); };
      return Promise.all(keys.filter(function (k) { return isOurs(k) && k !== VERSION; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (e) {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // 유튜브·네이버 등 외부 링크는 그대로 통과

  // 화면·스크립트·스타일·데이터는 네트워크 우선 + 브라우저 HTTP 캐시도 건너뛴다(업데이트가 바로 보이게). 실패하면 캐시
  const isDoc = req.mode === 'navigate' || /\/$/.test(url.pathname) || /\.(html|js|css|json)$/.test(url.pathname);
  if (isDoc) {
    e.respondWith(
      fetch(req, { cache: 'no-store' }).then(function (res) {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () {
        return caches.match(req, { ignoreSearch: true }).then(function (hit) {
          return hit || caches.match('./index.html');
        });
      })
    );
    return;
  }

  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(function (hit) {
      if (hit) {
        // 캐시 우선 + 뒤에서 갱신(사진 등)
        fetch(req).then(function (res) {
          if (res && res.ok) caches.open(VERSION).then(function (c) { c.put(req, res.clone()); });
        }).catch(function () { });
        return hit;
      }
      return fetch(req).then(function (res) {
        // 한 번 재생한 BGM 은 다음부터 오프라인에서도 들리게 저장한다(부분 응답은 제외)
        if (res && res.status === 200 && (req.destination === 'image' || req.destination === 'style' || req.destination === 'script' || req.destination === 'audio' || req.destination === 'video')) {
          const copy = res.clone();
          caches.open(VERSION).then(function (c) { c.put(req, copy); });
        }
        return res;
      }).catch(function () {
        return caches.match('./index.html');
      });
    })
  );
});
