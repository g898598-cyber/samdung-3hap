#!/usr/bin/env bash
# 삼둥이의3합 — 플레이 업로드용 서명 AAB 빌드 (로컬 툴체인 사용)
#   bash tools/build_aab.sh [versionName] [versionCode]
#   예) bash tools/build_aab.sh 1.4.0 4
#
# 준비물(이 워크스페이스에 이미 있음):
#   /workspace/.toolchain/{jdk,node,android-sdk,gradle-home}  JDK17·Node20·Android SDK36·Gradle
#   apps/samdung-3hap/keystore/upload-keystore.jks            업로드 키(절대 공개 저장소에 올리지 말 것)
# 결과물: documents/play-store-release/samdung-3hap-v<이름>-<코드>.aab
set -euo pipefail

APP_DIR=/workspace/apps/samdung-3hap
REPO=${REPO:-/workspace/work/samdung-3hap-git}
CT=/workspace/.toolchain
VERSION_NAME=${1:-1.4.0}
VERSION_CODE=${2:-4}
OUT_DIR=/workspace/documents/play-store-release

# shellcheck disable=SC1091
. "$CT/env.sh"
export NODE_OPTIONS="--require $CT/patch-os-userinfo.js"   # 샌드박스에 /etc/passwd 항목이 없어 필요

cd "$REPO"
# 배포 저장소가 원본인 경우(이미 여기서 고친 경우) SKIP_SYNC=1 로 동기화를 건너뛴다
if [ "${SKIP_SYNC:-0}" != "1" ]; then
  python3 tools/sync_repo.py >/dev/null || true
fi

[ -d node_modules ] || npm install --no-audit --no-fund
npm run build:www

if [ ! -d android ]; then
  npx cap add android
fi
npx cap sync android

KS="$APP_DIR/keystore/upload-keystore.jks"
if [ ! -f "$KS" ]; then
  echo "!! 업로드 키스토어가 없습니다: $KS" >&2
  exit 1
fi
# shellcheck disable=SC1091
. "$APP_DIR/keystore/keystore.env"

KS_B64="$(python3 -c "import base64,sys;sys.stdout.write(base64.b64encode(open('$KS','rb').read()).decode())")" \
KS_PASS="$STORE_PASS" KEY_ALIAS="$ALIAS" KEY_PASS="$KEY_PASS" bash ci/keystore.sh
# shellcheck disable=SC1091
. .ci/keystore.env

python3 ci/android_prepare.py "$VERSION_NAME" "$VERSION_CODE"

export AAB_KEYSTORE="$REPO/.ci/upload-keystore.jks"
export AAB_STORE_PASS="$STORE_PASS"
export AAB_KEY_ALIAS="$ALIAS"
export AAB_KEY_PASS="$KEY_PASS"

( cd android && ./gradlew bundleRelease --no-daemon --console=plain )

VERSION_NAME="$VERSION_NAME" VERSION_CODE="$VERSION_CODE" GENERATED=0 bash ci/sign_aab.sh

mkdir -p "$OUT_DIR"
cp "dist/samdung-3hap-v${VERSION_NAME}-${VERSION_CODE}.aab" "$OUT_DIR/"
echo "완료: $OUT_DIR/samdung-3hap-v${VERSION_NAME}-${VERSION_CODE}.aab"
