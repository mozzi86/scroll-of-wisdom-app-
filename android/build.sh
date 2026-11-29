#!/bin/bash
# Builds ScrollOfWisdom.apk from ../index.html. Needs the JDK and SDK under ~/Library/Android.
set -euo pipefail
cd "$(dirname "$0")"
export JAVA_HOME="$HOME/Library/Android/jdk17/Contents/Home"
SDK="$HOME/Library/Android/sdk"; BT="$SDK/build-tools/34.0.0"; JAR="$SDK/platforms/android-34/android.jar"
VCODE="${1:-1}"; VNAME="${2:-1.0}"
rm -rf build && mkdir -p build/gen build/classes build/dex assets
# macOS folder-icon files ("Icon\r") can appear in any folder; build from clean copies without them.
rsync -a --exclude 'Icon?' res/ build/res/
# The published page has no document skeleton; the app needs a complete HTML file.
{ printf '<!doctype html>\n<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><style>body{margin:0}[hidden]{display:none!important}</style>\n'; cat ../index.html; printf '\n</html>\n'; } > assets/index.html
rsync -a --exclude 'Icon?' assets/ build/assets/
"$BT/aapt2" compile --dir build/res -o build/res.zip
"$BT/aapt2" link -o build/base.apk -I "$JAR" --manifest AndroidManifest.xml -A build/assets --java build/gen build/res.zip \
  --min-sdk-version 29 --target-sdk-version 34 --version-code "$VCODE" --version-name "$VNAME"
"$JAVA_HOME/bin/javac" -Xlint:-options --release 11 -classpath "$JAR" -d build/classes $(find src build/gen -name '*.java')
"$BT/d8" --lib "$JAR" --min-api 29 --output build/dex $(find build/classes -name '*.class')
(cd build/dex && zip -q ../base.apk classes.dex)
"$BT/zipalign" -f -p 4 build/base.apk build/aligned.apk
if [ ! -f release.keystore ]; then
  PW=$(openssl rand -hex 16); printf 'storePassword=%s\n' "$PW" > keystore.properties; chmod 600 keystore.properties
  "$JAVA_HOME/bin/keytool" -genkeypair -keystore release.keystore -alias scroll -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$PW" -keypass "$PW" -dname "CN=Scroll of Wisdom" >/dev/null 2>&1
fi
PW=$(sed -n 's/^storePassword=//p' keystore.properties)
"$BT/apksigner" sign --ks release.keystore --ks-key-alias scroll --ks-pass "pass:$PW" --key-pass "pass:$PW" --out ../ScrollOfWisdom.apk build/aligned.apk
rm -f ../ScrollOfWisdom.apk.idsig
"$BT/apksigner" verify --verbose ../ScrollOfWisdom.apk | head -6
"$BT/aapt2" dump badging ../ScrollOfWisdom.apk | grep -E "^package|sdkVersion|targetSdk|application-label:|launchable"
ls -lh ../ScrollOfWisdom.apk
