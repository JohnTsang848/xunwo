#!/usr/bin/env bash
# 打包 Android APK —— 不装 Gradle、不装 Android Studio，纯命令行五步。
#
#   1) aapt2 compile/link   资源 + AndroidManifest → base.apk
#   2) ecj                  编译 Java（只有 JRE 没有 javac 时的替代品）
#   3) d8                   class → classes.dex
#   4) zip + zipalign       把 dex 与 assets 塞进 apk 并对齐
#   5) apksigner            签名（首次自动生成 keystore）
#
# 依赖：
#   - Android SDK：build-tools;34.0.0 与 platforms;android-34
#     sdkmanager "build-tools;34.0.0" "platforms;android-34"
#   - ecj.jar（约 3 MB，Maven 中央仓库）
#     curl -L -o ~/ecj.jar https://repo1.maven.org/maven2/org/eclipse/jdt/ecj/3.33.0/ecj-3.33.0.jar
#   - JDK 11+ 的 java / keytool（不需要 javac）
#
# 用法：
#   ./build-apk.sh                 # 产物写到仓库根目录：寻我-<version>.apk
#   VERSION=1.0.1 ./build-apk.sh   # 换版本号（同时手动改 AndroidManifest 的 versionName/Code）
set -euo pipefail

SDK="${ANDROID_SDK_ROOT:-$HOME/android-sdk}"
BT="$SDK/build-tools/34.0.0"
AJ="$SDK/platforms/android-34/android.jar"
ECJ="${ECJ_JAR:-$HOME/ecj.jar}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ANDROID="$ROOT/android"
WEB_HTML="$ROOT/index.html"

VERSION="${VERSION:-1.0.0}"
OUT="$ANDROID/build"
KS="$OUT/xunwo.jks"
KS_PASS="${KS_PASS:-xunwo123}"

for f in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner" "$AJ" "$ECJ" "$WEB_HTML"; do
  [[ -e "$f" ]] || { echo "缺少：$f" >&2; exit 1; }
done

rm -rf "$OUT"
mkdir -p "$OUT"/{gen,classes,dex,stage}

# 0) 把网页装进 assets（图标已内联在 index.html 里，无需额外资源）
mkdir -p "$ANDROID/assets"
cp "$WEB_HTML" "$ANDROID/assets/index.html"

# 1) 资源
"$BT/aapt2" compile --dir "$ANDROID/res" -o "$OUT/res.zip"
"$BT/aapt2" link -o "$OUT/base.apk" -I "$AJ" \
  --manifest "$ANDROID/AndroidManifest.xml" \
  --java "$OUT/gen" --auto-add-overlay "$OUT/res.zip"

# 2) Java（ecj 代替 javac）
java -jar "$ECJ" -source 8 -target 8 -bootclasspath "$AJ" -cp "$AJ" \
  -d "$OUT/classes" $(find "$OUT/gen" "$ANDROID/src" -name '*.java')

# 3) dex
"$BT/d8" --lib "$AJ" --min-api 21 --output "$OUT/dex" \
  $(find "$OUT/classes" -name '*.class')

# 4) 装包 + 对齐（dex 必须落在 apk 根目录）
cp "$OUT/base.apk" "$OUT/stage/app.apk"
cp "$OUT/dex/classes.dex" "$OUT/stage/classes.dex"
cp -R "$ANDROID/assets" "$OUT/stage/assets"
( cd "$OUT/stage" && zip -q -X app.apk classes.dex && zip -q -r -X app.apk assets )
"$BT/zipalign" -f -p 4 "$OUT/stage/app.apk" "$OUT/stage/app-aligned.apk"

# 5) 签名
if [[ ! -f "$KS" ]]; then
  keytool -genkeypair -keystore "$KS" -alias xunwo -keyalg RSA -keysize 2048 \
    -validity 10000 -storepass "$KS_PASS" -keypass "$KS_PASS" \
    -dname "CN=Xunwo, OU=Personal, O=Xunwo, L=Guangzhou, ST=Guangdong, C=CN"
fi
APK="$ROOT/寻我-${VERSION}.apk"
"$BT/apksigner" sign --ks "$KS" --ks-key-alias xunwo \
  --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
  --v1-signing-enabled true --v2-signing-enabled true \
  --out "$APK" "$OUT/stage/app-aligned.apk"

"$BT/apksigner" verify --verbose "$APK" | head -5
"$BT/aapt2" dump badging "$APK" | head -3
ls -lh "$APK"
