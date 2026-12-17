#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SDK_ROOT="${FLAGS_ANDROID_SDK:-/opt/flags-sdk}"
TOOLS="$SDK_ROOT/android-15"
PLATFORM="$SDK_ROOT/android-35/android.jar"
OUT="$PWD/android/build"
DIST="$PWD/android/dist"
: "${MASIRAD_KEYSTORE:?Set protected publisher keystore path}"
: "${MASIRAD_STOREPASS_FILE:?Set protected password file path}"
ALIAS="${MASIRAD_KEY_ALIAS:-masirad-publisher}"
for f in "$TOOLS/aapt2" "$TOOLS/d8" "$TOOLS/zipalign" "$TOOLS/apksigner" "$PLATFORM"; do test -f "$f"; done
mkdir -p "$OUT/assets/game/flags" "$OUT/res/mipmap-xxxhdpi" "$OUT/classes" "$OUT/dex" "$DIST"
cp public/{game.js,style.css,theme.js,icon.svg,countries.json,about.js,home.js,atlas-history.js,atlas.js,atlas-practice.js,atlas-profile.js,atlas-tv.js,atlas-review.js,atlas-navigation.js,flag-variants.js,geography.js,atlas-art.js,geography-data.json,progress.js,globe.js,d3-array.min.js,d3-geo.min.js,globe-data.json,globe-licenses.json} "$OUT/assets/game/"
cp public/flags/*.svg "$OUT/assets/game/flags/"
cp public/icon-192.png "$OUT/res/mipmap-xxxhdpi/ic_launcher.png"
python3 android/prepare_assets.py "$OUT/assets/game"
"$TOOLS/aapt2" compile --dir "$OUT/res" -o "$OUT/resources.zip"
"$TOOLS/aapt2" link -I "$PLATFORM" --manifest android/AndroidManifest.xml -A "$OUT/assets" -o "$OUT/resources.apk" "$OUT/resources.zip"
javac --release 8 -classpath "$PLATFORM" -d "$OUT/classes" android/src/ir/masirad/flags/MainActivity.java
"$TOOLS/d8" --release --min-api 26 --lib "$PLATFORM" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class')
python3 - "$OUT" <<'PY'
import pathlib,sys,zipfile
p=pathlib.Path(sys.argv[1])
with zipfile.ZipFile(p/'resources.apk','a',compression=zipfile.ZIP_DEFLATED) as z:
 z.write(p/'dex/classes.dex','classes.dex')
PY
"$TOOLS/zipalign" -f -p 4 "$OUT/resources.apk" "$OUT/aligned.apk"
"$TOOLS/apksigner" sign --ks "$MASIRAD_KEYSTORE" --ks-key-alias "$ALIAS" --ks-pass "file:$MASIRAD_STOREPASS_FILE" --out "$DIST/Flags-Android-1.16.0.apk" "$OUT/aligned.apk"
"$TOOLS/apksigner" verify --verbose --print-certs "$DIST/Flags-Android-1.16.0.apk"
"$TOOLS/zipalign" -c -p 4 "$DIST/Flags-Android-1.16.0.apk"
"$TOOLS/aapt2" dump badging "$DIST/Flags-Android-1.16.0.apk" > "$OUT/badging.txt"
head -15 "$OUT/badging.txt"
(cd "$DIST" && sha256sum Flags-Android-1.16.0.apk > SHA256SUMS.txt)
