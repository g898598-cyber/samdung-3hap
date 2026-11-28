# 🍳 삼둥이의3합 (samdung-3hap)

**추추의 한끼식사 · 어남선생 류수영 · 1분요리 뚝딱이형 · 옥주부(정종철)**
네 사람의 비법을 한 그릇에 담은 집밥 레시피 앱입니다.
설치 없이 브라우저에서 바로 열리고(PWA), 같은 파일로 안드로이드 앱(Capacitor)까지 만들 수 있습니다.

- 버전: **v1.1.0** (2026-11-28)
- **집밥 100선**(4인 팁·인분 계산·타이머·원본영상) + **공개 레시피 1,920선**(식약처·TheMealDB)
- **총 2,020개 레시피**, 없는 요리도 4인 채널 영상으로 바로 찾기, 요리건강tv 연결

---

## 1. v1.1에서 달라진 것

| 항목 | v1.0 | v1.1 |
|---|---|---|
| 레시피 | 18개 | **100선 + 공개 아카이브 1,920개 = 2,020개** |
| 카테고리 | 4개 | 고기·메인 / 국·찌개 / 반찬 / 면·분식 / **밥·덮밥·간식** (5개) |
| 나라 구분 | 없음 | **한식·분식이 주력**, 중식·일식·양식·기타는 작은 보조 칩 |
| 없는 요리 검색 | 빈 화면 | **“'{검색어}' 4인 원본영상 바로 보기” 카드** |
| 인분 조절 | 재료 위 패널 | **요리명 바로 옆 `− 2인분 +`**(스크롤하면 상단 바에도 고정) |
| 수량 표기 | 0.5 · 0.25 같은 소수 | **`1/2개` · `65g` · `2큰술`** (단위별 반올림·분수) |
| 요리건강tv | 미연결 | `https://www.youtube.com/@요리건강tv` 연결 |

---

## 2. 화면과 기능

| 화면 | 내용 |
|---|---|
| **둘러보기** | 로고 + `가 큰 글씨`, 요리명·재료 실시간 검색, 집밥 카테고리 6칸(전체/고기·메인/국·찌개/반찬/면·분식/밥·간식), `20분 이내` 필터, 정렬, **100선 사진 카드**, 그 아래 **한식 공개 레시피 24개씩 더 보기**, 맨 아래 **세계요리 보조칩(중식·일식·양식·기타)** |
| **요리 종류** | 카테고리별 사진 카드 + 개수, 시간별 바로 찾기(15/20/45분), **세계요리 작은 목록** |
| **장보기** | 레시피별로 묶인 재료, 체크·삭제·완료 항목 지우기·목록 복사, 하단 탭 미완료 점 |
| **내 레시피** | 찜한 레시피, 최근 본 레시피, 나만의 메모(자동 저장) |
| **레시피 상세(100선)** | 4:3 사진, **요리명 옆 인분 조절기**, 메타, **1~6인분 자동 재계산**, 주재료/양념 분리(양념 굵은 빨강 `#D92D20`), 장보기에 담기, 단계별 원터치 타이머, 네 사람의 3합 팁(탭), 손질 팁, 원본영상 4개, 도구·재료 사기 + **요리건강tv 카드** |
| **공개 레시피 상세** | 원문 재료·조리 순서·영양(열량·나트륨)·저감 팁, 출처 원문 링크, **4인 채널 영상 바로 보기** |

### 없는 요리도 바로 찾기
검색어가 100선 요리 이름과 맞지 않으면 결과 맨 위에
**“‘감바스’ 4인 원본영상 바로 보기”** 카드가 뜹니다.
추추 · 어남선생 · 뚝딱이형 · 옥주부 채널의 검색 결과와 요리건강tv가 한 번에 열립니다.

### 수량 표기 규칙 (`assets/js/app.js`)
- `g`·`ml` → 100 이상 10 단위, 그 아래 5 단위 (`66.67g` → **`65g`**)
- `개`·`대`·`쪽`·`모`·`장`·`컵` 등 → 정수 또는 **`1/4`·`1/3`·`1/2`·`2/3`·`3/4`** (`0.33개` → **`1/3개`**)
- `큰술`·`작은술` → 0.5 단위, 0.5 미만은 `약간`

---

## 3. 폴더 구조

```
apps/samdung-3hap/
├─ index.html                 앱 화면(단일 페이지)
├─ manifest.json / sw.js      PWA 매니페스트 / 서비스워커(v1.1.0 캐시)
├─ assets/
│  ├─ css/app.css             디자인 시스템 + 아카이브·영상카드·인분조절기 스타일
│  ├─ js/data.js              ← 빌드 결과(직접 고치지 말 것)
│  ├─ js/app.js               앱 로직(라우팅·검색·아카이브·타이머·장보기)
│  ├─ fonts/                  Pretendard 5종
│  └─ images/                 음식 사진 100장 + 앱 아이콘
├─ config/affiliate_links.json  수익화 링크 + 요리건강tv 주소
├─ data/
│  ├─ recipes.json            집밥 100선 원본(재료·양념·순서·팁·손질팁·나라)
│  ├─ youtube_links.json      4명 × 100요리 링크(검증 영상 65 + 채널 검색 335)
│  ├─ public_recipes.json     공개 레시피 1,920개(식약처 1,155 + TheMealDB 788, 중복 제거)
│  ├─ new_recipes/            v1.1 신규 82개 원본(part1~7)
│  ├─ image_prompts*.json     사진 생성 프롬프트
│  └─ recipes_v1_backup.json  v1.0 18개 스냅샷(사진·링크 동일)
├─ tools/
│  ├─ build.py                recipes + youtube + affiliate → assets/js/data.js
│  ├─ expand_recipes.py       new_recipes/*.json → recipes.json (100선, 나라·순번)
│  ├─ make_search_links.py    새 요리 4인 채널 검색 링크 생성(+--verify)
│  ├─ fetch_foodsafety_pages.py  식약처 레시피 공개 화면 수집(캐시)
│  ├─ fetch_public_recipes.py    공개 데이터 정제 → public_recipes.json
│  ├─ gen_images_v11.py       신규 82장 사진 생성(900×900 JPEG)
│  ├─ fetch_youtube.py        (v1.0) 유튜브 영상 수집·검증(oEmbed)
│  ├─ screenshot.py           390×844 헤드리스 검수 + 스크린샷
│  ├─ make_www.py             Capacitor용 www/ 생성
│  └─ fetch_chrome_deps.py    (검수 환경용) 크로미움 의존 라이브러리
├─ package.json / capacitor.config.json
├─ preview_*.png              검수 스크린샷
└─ www/                       (생성물) Capacitor가 읽는 웹 폴더
```

---

## 4. 실행

```bash
cd apps/samdung-3hap
python3 -m http.server 8080     # 브라우저에서 http://localhost:8080
```
`index.html` 더블클릭도 열립니다(설정은 내장 기본값). 서비스워커·설정 파일은 http(s)에서만 동작합니다.

---

## 5. 데이터 다시 만들기

```bash
# 1) 집밥 100선 (신규 파트 병합)
python3 tools/expand_recipes.py

# 2) 새 요리의 4인 채널 검색 링크
python3 tools/make_search_links.py --verify

# 3) 공개 레시피 아카이브 (식약처 화면 + TheMealDB)
python3 tools/fetch_foodsafety_pages.py --budget 250   # 1,156건 상세 캐시(이어받기)
python3 tools/fetch_public_recipes.py                  # 정제 → public_recipes.json

# 4) 앱 데이터 빌드
python3 tools/build.py

# 5) 안드로이드용 www/
python3 tools/make_www.py
```

### 공개 데이터 출처와 규칙
- **식품의약품안전처 조리식품의 레시피 DB** (이용허락범위 제한 없음) — 1,155건. 식품안전나라 공개 화면에서 받아 미리 저장합니다(앱 실행 중 외부 요청 없음).
- **TheMealDB** 무료 공개 API — 788건(해외 요리).
- 이름 정규화 후 **중복 제거**: 100선과 같은 이름 0건, 아카이브 내부 중복 0건.
- 조리 단계가 2개 미만인 행은 제외. 원문에 재료가 비어 있는 3건은 그대로 표시(출처 명시).
- 나라 분류: 한식 / 중식 / 일식 / 양식 / 동남아·기타(앱에서는 ‘기타’).

### 100선 사진
`python3 tools/gen_images_v11.py --workers 5` — 82장을 생성해 900×900 JPEG(품질 82)로 저장합니다. 이미 있는 파일은 건너뜁니다.

---

## 6. 유튜브 링크

- 100선 × 4명 = **400개 링크**: 검증된 영상 65개 + 채널 검색 335개.
- 새 요리는 각 채널의 검색 주소로 연결합니다(실제 200 응답 확인).
  - `https://www.youtube.com/@chuchu_cook/search?query=갈비찜`
  - `https://www.youtube.com/@1mincook/search?query=갈비찜`
  - `https://www.youtube.com/@옥주부-odj/search?query=갈비찜`
  - 어남선생은 개인 채널이 없어 `youtube.com/results?search_query=어남선생 류수영 갈비찜 레시피`
- **가짜 영상 ID는 넣지 않습니다.** 영상을 못 찾은 조합은 항상 열리는 검색 URL로 저장됩니다.

---

## 7. 수익화 (네이버 쇼핑 커넥트 · 요리건강tv)

`config/affiliate_links.json` 한 파일만 고치면 앱 전체 버튼이 바뀝니다.

- `items.<상품id>.url` 에 발급 링크를 넣고 `status`를 `"connected"`로.
- `tv.url` = `https://www.youtube.com/@요리건강tv` (확인 완료). 모든 100선 상세의 구매 영역 위에 “요리건강tv에서 보기” 카드가 표시됩니다.
- 대가성 문구(`disclosure`)는 항상 표시됩니다.

---

## 8. 배포

- **PWA**: `index.html, manifest.json, sw.js, assets/, config/, data/` 를 HTTPS 정적 호스팅에 올립니다.
- **안드로이드**: `npm install` → `python3 tools/make_www.py` → `npx cap add android` → `npm run cap:sync` → Android Studio에서 서명.
- 앱 ID `com.bideungang.samdung3hap`, 테마 `#F1592A`.

---

## 9. 검수 (2026-11-28, 390×844 DPR2 헤드리스 크로미움)

```bash
python3 tools/screenshot.py
```

**전 항목 OK · 콘솔 오류 0 · 실패 요청 0 · 깨진 이미지 0(101개 경로 전수 확인)**

| 확인 | 결과 |
|---|---|
| 홈 카드(100선) | 100 |
| 카테고리 타일 | 6 |
| 첫 카드(한식 대표) | 제육볶음 |
| 공개 아카이브 1페이지 | 24줄 · 더 보기 시 48줄 |
| 공개 데이터 | 1,920개(한식 1,015) |
| 세계요리 보조칩 | 4개 · 중식 40 |
| 없는 요리 ‘감바스’ | 영상카드 5줄(4인+요리건강tv) |
| 인분 조절기 | 요리명 옆(y축 차이 0.008px) |
| 수량 표기 | 1~6인분 117개 값 모두 깔끔 |
| 양념 강조 | `rgb(217,45,32)` / 700 |
| 원본영상 | 4개 · 전부 youtube.com |
| 요리건강tv 카드 | `@요리건강tv` |
| 공개 레시피 상세 | `#p/fs-3095` · 6단계 · 출처 링크 |

| 파일 | 화면 |
|---|---|
| `preview_home.png` | 홈(100선) |
| `preview_home_scroll.png` | 홈 스크롤(공개 아카이브) |
| `preview_watch.png` | ‘감바스’ 4인 원본영상 카드 |
| `preview_world.png` | 세계요리(중식) 작은 목록 |
| `preview_search.png` | 검색 결과(100선+공개) |
| `preview_detail.png` | 상세 상단 · 요리명 옆 인분 조절기 |
| `preview_detail_ingredients.png` | 재료·양념(빨간 굵은 양념) |
| `preview_detail_steps.png` | 조리 순서 + 타이머 |
| `preview_detail_video.png` | 원본영상 · 요리건강tv · 도구 |
| `preview_public_detail.png` | 공개 레시피 상세 |
| `preview_shopping.png` | 장보기 |
| `preview_types.png` | 요리 종류 |
| `preview_my.png` | 내 레시피 |
| `preview_large_text.png` | 큰 글씨 모드 |

---

## 10. 고지

- 100선의 ‘3합 팁’은 네 사람이 공개한 영상·인터뷰에서 다룬 방식을 **참고해 재구성**한 것이며, 원작자의 공식 레시피와 다를 수 있습니다.
- 공개 아카이브 레시피는 식품의약품안전처·TheMealDB의 **공개 데이터를 원문 그대로** 옮긴 것이며, 사진·3합 팁은 제공하지 않습니다.
- 음식 사진 100장은 이 앱을 위해 생성한 이미지입니다.
- 폰트: Pretendard (SIL Open Font License 1.1).

---

## 11. 배포 (2026-11-28)

| 항목 | 값 |
|---|---|
| **웹 앱(설치 없이 바로)** | <https://g898598-cyber.github.io/samdung-3hap/> |
| 저장소 | <https://github.com/g898598-cyber/samdung-3hap> (public) |
| 웹 배포 브랜치 | `gh-pages` — `www/` 빌드 결과가 **루트**에 있습니다 (GitHub Pages 소스) |
| 소스 브랜치 | `main` — 이 폴더 전체 (Capacitor 프로젝트 포함) |

**웹 앱 갱신 순서**

```bash
python3 tools/build.py          # data/*.json → assets/js/data.js
python3 tools/make_www.py       # www/ 재생성
# www/ 내용을 gh-pages 브랜치 루트에 반영 후 push (GitHub Pages 자동 재배포)
```

**안드로이드 APK/AAB 빌드** — `ci/android-build.yml` 은 GitHub Actions 워크플로입니다.
지금 연결된 GitHub 앱에는 `workflows` 권한이 없어 `.github/workflows/` 로 직접 올릴 수 없습니다.
둘 중 하나로 켜면 됩니다.

1. GitHub 웹에서 `Add file → Create new file` → 파일 이름 `.github/workflows/android-build.yml` → `ci/android-build.yml` 내용을 붙여넣고 커밋
2. 또는 Pickle의 GitHub 연결 권한에 `Workflows` 쓰기를 추가한 뒤 `.github/workflows/` 로 옮겨 커밋

켜진 뒤에는 Actions 탭에서 **Android build (APK / AAB)** → `Run workflow` 를 누르면
`samdung-3hap-debug-apk`(설치용)와 `samdung-3hap-release-aab`(Play Console 업로드용) 아티팩트가 생성됩니다.

---

## 12. v1.2 — 외국 요리 한국어 번역 + 원스크린 상세 (2026-11-28)

**① TheMealDB 공개 레시피 786건 한국어화**
- `data/public_recipes.json`의 TheMealDB 786건(요리명·재료·조리순서·태그·팁)을 전부 한국어로 번역했다.
- 파이프라인: `tools/mt_fill.py`(번역 캐시 채우기) → `tools/apply_ko.py`(후보정 후 데이터 반영). 후보정 규칙은 `tools/kcook.py`.
  - 단위 변환: 파운드/온스 → g, 인치 → cm, °F → °C, 쿼트 → L, 테이블스푼·티스푼 → 큰술·작은술
  - 재료 표기: `"다진 돼지고기 450g"`처럼 재료명+수량 순서로 정리, `To serve X` → `곁들임: X`
  - 요리명 보정 사전(NAME_FIX)·태그 사전 포함, 원문 이름은 `nameEn` 필드에 보존
- 번역 캐시: `data/translation_cache.json` (재번역 없이 다시 빌드 가능)

**② 상세 화면 원스크린 (스크롤 없이 한눈에)**
- 상단 compact header: 뒤로 · 썸네일 · 요리명 · `- N인분 +` · 찜
- 보조 칩 아코디언: 🎬 원본영상 / ✨ 3합 비법 / ⏱ 타이머 / 🛒 장보기 — 누를 때만 펼침
- 재료·양: 손글씨 폰트(Gaegu, `assets/fonts/gaegu-400.woff2`)로 2열 초컴팩트 칩, 양념은 빨간 글씨
- 조리 순서: 번호 + 핵심 문장(2줄, 탭하면 펼침) 컴팩트 카드. 단계가 10개를 넘으면 더 조밀한 목록 모드
- 390×844에서 `#r/jeyuk`·`#r/kimchi-jjigae`·공개 레시피 상세가 **scrollHeight ≤ 844**(스크롤 0)로 확인됨
- 검수 스크립트: `python3 tools/check_onepage.py` (콘솔 오류·깨진 이미지·scrollHeight 측정 + 스크린샷)

**③ 3합 표기 정리**
- 공식 3합은 **추추의 한끼식사 · 어남선생(류수영) · 1분요리 뚝딱이형** 세 사람. '네 사람/4인' 문구를 '세 사람의 한 끼 / 3합'으로 바꿨다.
- 옥주부는 공식 3합에서 빼고, 상세 화면의 **'참고 영상'**과 **'참고' 팁**으로만 남겼다(데이터·영상 링크는 그대로 유지).
