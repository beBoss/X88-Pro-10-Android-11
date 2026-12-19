#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
: "${ANDROID_JAR:?Point ANDROID_JAR to android-35/android.jar and put Build Tools 35 and the JDK on PATH}"
keys="$HOME/.local/share/dusk-community-signing"
dir=$(mktemp -d)
mkdir -p "$dir/classes" "$dir/dex" "$keys"
if [ ! -f "$keys/sign.jks" ]; then
 openssl rand -hex 24 > "$keys/sign.local"
 keytool -genkeypair -keystore "$keys/sign.jks" -alias dusk -storepass:file "$keys/sign.local" -keyalg RSA -keysize 3072 -validity 9000 -dname "CN=Dusk Community"
fi
aapt2 link --manifest AndroidManifest.xml -I "$ANDROID_JAR" -o "$dir/ui.apk"
javac -encoding UTF-8 --release 8 -classpath "$ANDROID_JAR" -d "$dir/classes" Home.java
d8 --min-api 28 --lib "$ANDROID_JAR" --output "$dir/dex" "$dir"/classes/local/dusk/community/*.class
(cd "$dir/dex"; zip -q ../ui.apk classes.dex)
zipalign -f 4 "$dir/ui.apk" "$dir/align.apk"
apksigner sign --ks "$keys/sign.jks" --ks-pass "file:$keys/sign.local" --out ../Dusk.apk "$dir/align.apk"
apksigner verify ../Dusk.apk
