#!/usr/bin/env bash
# 업로드 키스토어 준비 — GitHub Actions 안에서 실행된다.
#   secrets.ANDROID_KEYSTORE_BASE64 가 있으면 그 키를 쓰고,
#   없으면 이 실행용 키를 새로 만들어 결과물에 함께 담는다(다음 빌드 때 같은 키를 쓰려면 보관 필요).
set -euo pipefail

OUT=".ci"
mkdir -p "$OUT"
KS="$OUT/upload-keystore.jks"
ALIAS="${KEY_ALIAS:-upload}"

if [ -n "${KS_B64:-}" ]; then
  echo "저장된 업로드 키를 사용합니다 (secret ANDROID_KEYSTORE_BASE64)"
  printf '%s' "$KS_B64" | base64 -d > "$KS"
  if [ -z "${KS_PASS:-}" ]; then
    echo "::error::ANDROID_KEYSTORE_BASE64 가 설정되어 있으면 ANDROID_KEYSTORE_PASSWORD 도 필요합니다."
    exit 1
  fi
  STORE_PASS="$KS_PASS"
  KEY_PASS="${KEY_PASS:-$STORE_PASS}"
  GENERATED=0
else
  echo "::warning::저장된 업로드 키가 없어 이 실행에서 새로 만듭니다. 결과물의 upload-keystore.jks 를 꼭 보관하세요(다음 업로드에 같은 키가 필요합니다)."
  STORE_PASS="${KS_PASS:-samdung3hap-2026}"
  KEY_PASS="${KEY_PASS:-$STORE_PASS}"
  keytool -genkeypair -noprompt \
    -keystore "$KS" -storetype JKS -alias "$ALIAS" \
    -keyalg RSA -keysize 2048 -validity 10950 \
    -storepass "$STORE_PASS" -keypass "$KEY_PASS" \
    -dname "CN=Jeon Sang Suk, OU=Bideungang, O=Bideungang, L=Seoul, ST=Seoul, C=KR" >/dev/null
  GENERATED=1
fi

{
  echo "ALIAS=$ALIAS"
  echo "STORE_PASS=$STORE_PASS"
  echo "KEY_PASS=$KEY_PASS"
  echo "GENERATED=$GENERATED"
} > "$OUT/keystore.env"

echo "키스토어 준비 완료 (alias=$ALIAS, 새로 만듦=$GENERATED)"
keytool -list -keystore "$KS" -storepass "$STORE_PASS" -alias "$ALIAS" 2>/dev/null | grep -iE "SHA|알고리즘|Algorithm" || true
