#!/usr/bin/env bash
# Gradle 이 만든 AAB 에 업로드 키로 서명하고 dist/ 에 모은다.
#   AAB 는 JAR 형식이라 jarsigner 로 서명한다(플레이 콘솔 업로드 서명 = V1 JAR 서명).
set -euo pipefail

# shellcheck disable=SC1091
source .ci/keystore.env

KS=".ci/upload-keystore.jks"
VERSION_NAME="${VERSION_NAME:-1.4.0}"
VERSION_CODE="${VERSION_CODE:-1}"

AAB="$(ls -1 android/app/build/outputs/bundle/release/*.aab 2>/dev/null | head -n 1 || true)"
if [ -z "$AAB" ]; then
  echo "::error::AAB 를 찾지 못했습니다 (android/app/build/outputs/bundle/release/*.aab)"
  exit 1
fi
echo "대상: $AAB ($(du -h "$AAB" | cut -f1))"

if jarsigner -verify "$AAB" >/dev/null 2>&1; then
  echo "이미 서명되어 있습니다."
else
  jarsigner -keystore "$KS" -storetype JKS \
    -storepass "$STORE_PASS" -keypass "$KEY_PASS" \
    -sigalg SHA256withRSA -digestalg SHA-256 \
    "$AAB" "$ALIAS"
fi

echo "--- 서명 검증 ---"
jarsigner -verify -verbose:summary "$AAB" | tail -n 5

mkdir -p dist
OUT_AAB="dist/samdung-3hap-v${VERSION_NAME}-${VERSION_CODE}.aab"
cp "$AAB" "$OUT_AAB"
sha256sum "$OUT_AAB" | tee dist/SHA256.txt

if [ "${GENERATED}" = "1" ]; then
  cp "$KS" dist/upload-keystore.jks
  {
    echo "삼둥이의3합 — 업로드 키스토어"
    echo "빌드: v${VERSION_NAME} (versionCode ${VERSION_CODE})"
    echo ""
    echo "keystore : upload-keystore.jks  (JKS)"
    echo "alias    : ${ALIAS}"
    echo "storePassword = keyPassword : ${STORE_PASS}"
    echo ""
    echo "이 파일과 비밀번호는 다음 업로드에도 같은 키가 필요하므로 안전한 곳에 보관하세요."
    echo "GitHub 저장소 → Settings → Secrets and variables → Actions 에 아래 4개를 넣으면"
    echo "다음 빌드부터는 이 키를 그대로 씁니다."
    echo "  ANDROID_KEYSTORE_BASE64   = 이 파일을 base64 로 인코딩한 값"
    echo "  ANDROID_KEYSTORE_PASSWORD = ${STORE_PASS}"
    echo "  ANDROID_KEY_ALIAS         = ${ALIAS}"
    echo "  ANDROID_KEY_PASSWORD      = ${STORE_PASS}"
  } > dist/키스토어-안내.txt
  echo "새 키스토어를 dist/ 에 함께 담았습니다."
fi

ls -la dist
