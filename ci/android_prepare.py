#!/usr/bin/env python3
"""안드로이드 프로젝트 준비 — 버전 올리기 + 앱 아이콘/스플래시 교체.

  python3 ci/android_prepare.py 1.4.0 4        # versionName versionCode

`npx cap add android` 로 만들어진 android/ 프로젝트에서
  · android/app/build.gradle 의 versionCode / versionName
  · mipmap-*/ic_launcher(.round/-foreground) 아이콘  ← 공식 로고(ci/logo-official.jpg, tools/make_icons.py)
  · drawable*/splash 스플래시                        ← 기존 주황 그릇 그림 그대로(ci/splash-bowl.png)
를 이 앱의 것으로 바꾼다. Capacitor 기본 아이콘(파란 로고)이 스토어에 올라가지 않도록 한다.
"""
import os, sys, glob, re, shutil

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
SPLASH_ART = os.path.join(ROOT, "ci", "splash-art.png")    # 스플래시용 그림(v2.7.3 과 같은 공식 로고)
ORANGE = (241, 89, 42)
ORANGE_TOP, ORANGE_BOT = (243, 97, 45), (232, 78, 32)
DPI = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}

sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_icons as ICONS   # 공식 로고 아이콘 생성기
# 구글 플레이: 2026-08-31 이후 새 앱은 targetSdk 36 이상이어야 등록된다.
# Capacitor 6 기본값(34 / AGP 8.2.1 / Gradle 8.2.1)을 36 에 맞는 조합으로 올린다.
SDK_LEVEL = "36"
# 구글 플레이 자동 보호(Play Protect)는 minSdk 24 미만 번들을 거부한다(Capacitor 6 기본값은 22).
MIN_SDK_LEVEL = "24"
AGP_VERSION = "8.9.2"
GRADLE_VERSION = "8.11.1"


def patch_sdk():
    """minSdk 24 + targetSdk/compileSdk 36 + 그에 맞는 AGP·Gradle 로 올린다."""
    var = os.path.join(ROOT, "android", "variables.gradle")
    if os.path.exists(var):
        s = open(var, encoding="utf-8").read()
        s2 = re.sub(r"compileSdkVersion\s*=\s*\d+", "compileSdkVersion = %s" % SDK_LEVEL, s)
        s2 = re.sub(r"targetSdkVersion\s*=\s*\d+", "targetSdkVersion = %s" % SDK_LEVEL, s2)
        s2 = re.sub(r"minSdkVersion\s*=\s*\d+", "minSdkVersion = %s" % MIN_SDK_LEVEL, s2)
        if s2 != s:
            open(var, "w", encoding="utf-8").write(s2)
        print("sdk: compileSdk/targetSdk =", SDK_LEVEL, "minSdk =", MIN_SDK_LEVEL)

    # 템플릿에 minSdk 가 숫자로 박혀 있는 경우까지 함께 올린다.
    app_gradle = os.path.join(ROOT, "android", "app", "build.gradle")
    if os.path.exists(app_gradle):
        s = open(app_gradle, encoding="utf-8").read()
        s2 = re.sub(r"minSdkVersion\s+\d+", "minSdkVersion %s" % MIN_SDK_LEVEL, s)
        if s2 != s:
            open(app_gradle, "w", encoding="utf-8").write(s2)
            print("sdk: app/build.gradle minSdk =", MIN_SDK_LEVEL)

    root_gradle = os.path.join(ROOT, "android", "build.gradle")
    if os.path.exists(root_gradle):
        s = open(root_gradle, encoding="utf-8").read()
        s2 = re.sub(r"com\.android\.tools\.build:gradle:[0-9.]+",
                    "com.android.tools.build:gradle:%s" % AGP_VERSION, s)
        if s2 != s:
            open(root_gradle, "w", encoding="utf-8").write(s2)
        print("agp:", AGP_VERSION)

    wrap = os.path.join(ROOT, "android", "gradle", "wrapper", "gradle-wrapper.properties")
    if os.path.exists(wrap):
        s = open(wrap, encoding="utf-8").read()
        s2 = re.sub(r"gradle-[0-9.]+-(all|bin)\.zip", "gradle-%s-bin.zip" % GRADLE_VERSION, s)
        if s2 != s:
            open(wrap, "w", encoding="utf-8").write(s2)
        print("gradle:", GRADLE_VERSION)


def patch_signing():
    """업로드 키로 서명하도록 app/build.gradle 에 signingConfig 를 넣는다.
    키 경로·비밀번호는 파일이 아니라 환경변수(AAB_KEYSTORE/AAB_STORE_PASS/AAB_KEY_ALIAS/AAB_KEY_PASS)로 받는다."""
    path = os.path.join(ROOT, "android", "app", "build.gradle")
    if not os.path.exists(path):
        print("!! app/build.gradle 없음:", path)
        return
    s = open(path, encoding="utf-8").read()
    if "signingConfigs" in s:
        print("signing: 이미 설정됨")
        return
    block = """    signingConfigs {
        release {
            def ks = System.getenv("AAB_KEYSTORE")
            if (ks) {
                storeFile file(ks)
                storePassword System.getenv("AAB_STORE_PASS")
                keyAlias System.getenv("AAB_KEY_ALIAS")
                keyPassword System.getenv("AAB_KEY_PASS")
            }
        }
    }
    buildTypes {
        release {
            if (System.getenv("AAB_KEYSTORE")) { signingConfig signingConfigs.release }
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'
        }
    }
}

repositories {"""
    # 기존 defaultConfig~buildTypes 블록을 통째로 교체한다(템플릿 구조가 바뀌어도 buildTypes 는 한 번만 들어가게).
    s2, n = re.subn(
        r"\n    buildTypes \{\n        release \{\n.*?\n    \}\n\}\n\nrepositories \{",
        "\n" + block,
        s, count=1, flags=re.S)
    if n == 1:
        open(path, "w", encoding="utf-8").write(s2)
        print("signing: signingConfig 삽입")
    else:
        print("!! signing: buildTypes 블록을 찾지 못했습니다")


def patch_version(version_name, version_code):
    path = os.path.join(ROOT, "android", "app", "build.gradle")
    if not os.path.exists(path):
        print("!! build.gradle 없음:", path)
        return
    s = open(path, encoding="utf-8").read()
    s2, n1 = re.subn(r"versionCode\s+\d+", "versionCode %s" % version_code, s)
    s2, n2 = re.subn(r'versionName\s+["\'][^"\']*["\']', 'versionName "%s"' % version_name, s2)
    if s2 != s:
        open(path, "w", encoding="utf-8").write(s2)
    print("version: versionCode=%s (%d) versionName=%s (%d)" % (version_code, n1, version_name, n2))


def load_art(path=SPLASH_ART):
    """스플래시 원본 → (정사각 원본 RGB, 흰 그림(그릇)만 남긴 투명 PNG)."""
    src = Image.open(path).convert("RGB")
    w, h = src.size
    px = src.load()
    white = Image.new("L", (w, h), 0)
    wp = white.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r > 170 and g > 170 and b > 170:
                wp[x, y] = 255
    for corner in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if wp[corner] == 255:
            ImageDraw.floodfill(white, corner, 0, thresh=38)
    bbox = white.getbbox()
    if bbox:
        white = white.crop(bbox)
    else:
        white = Image.new("L", (w, h), 0)
    art = white.filter(ImageFilter.SMOOTH)
    return src, art


def gradient_square(size):
    bg = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(bg)
    for y in range(size):
        t = y / max(1, size - 1)
        d.line([(0, y), (size, y)],
               fill=tuple(int(ORANGE_TOP[i] + (ORANGE_BOT[i] - ORANGE_TOP[i]) * t) for i in range(3)))
    return bg


def square_icon(sq, size, round_mask=False):
    im = sq.resize((size, size), Image.LANCZOS).convert("RGBA")
    if round_mask:
        m = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
        im.putalpha(m.resize((size, size), Image.LANCZOS))
    return im


def make_icons(*_ignored):
    """앱 아이콘 — 공식 로고(초록 테두리 흰 냄비)로 mipmap 전체를 다시 그린다."""
    tile, full, bg = ICONS.build_masters()
    ICONS.android_icons(tile, full, bg, RES)


def make_splash(art):
    n = 0
    for p in glob.glob(os.path.join(RES, "drawable*", "splash.*")):
        base, ext = os.path.splitext(p)
        if ext.lower() not in (".png", ".webp", ".jpg"):
            continue
        try:
            W, H = Image.open(p).size
        except Exception:
            W, H = 1280, 1280
        side = max(W, H)
        bg = gradient_square(side).crop(((side - W) // 2, (side - H) // 2,
                                         (side - W) // 2 + W, (side - H) // 2 + H))
        inner = int(min(W, H) * 0.34)
        scale = inner / max(art.width, art.height)
        aw, ah = max(1, int(art.width * scale)), max(1, int(art.height * scale))
        a = art.resize((aw, ah), Image.LANCZOS)
        white = Image.new("RGB", (W, H), (255, 255, 255))
        m = Image.new("L", (W, H), 0)
        m.paste(a, ((W - aw) // 2, (H - ah) // 2))
        bg.paste(white, (0, 0), m)
        im = bg.convert("RGBA")
        if ext.lower() == ".webp":
            im.save(p, "WEBP")
        elif ext.lower() == ".jpg":
            im.convert("RGB").save(p, "JPEG", quality=90)
        else:
            im.save(p, "PNG")
        n += 1
    print("splash:", n, "파일")


APP_LABEL = "삼둥3합"

MAIN_ACTIVITY = r"""package com.bideungang.samdung3hap;

import android.os.Bundle;
import android.webkit.WebView;
import android.widget.Toast;

import androidx.activity.OnBackPressedCallback;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    private long lastBack = 0;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // v2.6.2 · 앱을 열자마자 뮤직티 배경음악(BGM)이 은은하게 깔리도록
        // 안드로이드 WebView 의 "사용자 제스처 없이는 재생 금지"를 푼다.
        try {
            if (getBridge() != null && getBridge().getWebView() != null) {
                getBridge().getWebView().getSettings().setMediaPlaybackRequiresUserGesture(false);
            }
        } catch (Throwable ignored) {
        }

        /* 2026-12-03 · targetSdk 36(예측형 뒤로가기)에서도 뒤로가기를 받도록 디스패처에 등록.
           웹의 S3Back 이 모달 → 이전 화면 순서로 한 칸씩 되돌리고, 홈에서만 종료 안내. */
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                handleBack();
            }
        });
    }

    private void handleBack() {
        final WebView webView = (getBridge() != null) ? getBridge().getWebView() : null;
        if (webView == null) {
            finish();
            return;
        }
        webView.evaluateJavascript(
                "(function(){try{return (window.S3Back && window.S3Back()) || 'exit';}catch(e){return 'exit';}})()",
                value -> {
                    if (value != null && value.contains("handled")) return;
                    long now = System.currentTimeMillis();
                    if (now - lastBack < 2000) {
                        finish();
                    } else {
                        lastBack = now;
                        Toast.makeText(MainActivity.this, "한 번 더 누르면 앱을 종료합니다", Toast.LENGTH_SHORT).show();
                    }
                });
    }
}
"""


def patch_back_button():
    """cap add android 가 만든 MainActivity 를 뒤로가기 콜백판으로 바꾼다(CI 빌드에도 같은 수정)."""
    p = os.path.join(ROOT, "android", "app", "src", "main", "java",
                     "com", "bideungang", "samdung3hap", "MainActivity.java")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(MAIN_ACTIVITY)
    print("back button: OnBackPressedCallback → window.S3Back()")


def patch_label(name=APP_LABEL):
    """앱 서랍에 보이는 이름(strings.xml app_name) — `cap add/sync` 는 여기를 바꾸지 않는다."""
    p = os.path.join(RES, "values", "strings.xml")
    if not os.path.exists(p):
        print("!! strings.xml 없음:", p)
        return
    s = open(p, encoding="utf-8").read()
    s2 = re.sub(r'<string name="app_name">[^<]*</string>',
                '<string name="app_name">%s</string>' % name, s)
    s2 = re.sub(r'<string name="title_activity_main">[^<]*</string>',
                '<string name="title_activity_main">%s</string>' % name, s2)
    if s2 != s:
        open(p, "w", encoding="utf-8").write(s2)
    print("app label:", name)


def main():
    version_name = sys.argv[1] if len(sys.argv) > 1 else "1.4.0"
    version_code = sys.argv[2] if len(sys.argv) > 2 else "1"
    if not os.path.isdir(RES):
        print("!! android 프로젝트가 없습니다:", RES)
        return 1
    patch_sdk()
    patch_signing()
    patch_version(version_name, version_code)
    patch_label()
    patch_back_button()
    if os.path.exists(ICONS.MASTER):
        make_icons()
    else:
        print("!! 공식 로고 원본 없음:", ICONS.MASTER)
    if os.path.exists(SPLASH_ART):
        make_splash(load_art()[1])
    else:
        print("!! 스플래시 원본 없음:", SPLASH_ART)
    return 0


if __name__ == "__main__":
    sys.exit(main())
