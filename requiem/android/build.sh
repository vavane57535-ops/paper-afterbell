#!/bin/sh
# Fabrique paper-requiem.apk sans Gradle.
# ANDROID_HOME : SDK avec platforms;android-35 et build-tools;35.0.0
# CLE, CLE_PASSE : fichier de signature et son mot de passe. Garder la même clé pour pouvoir mettre à jour l'application.
# OUTILS : dossier dont le node_modules contient esbuild, three et three-mesh-bvh
# DEBUG=1 : version inspectable avec chrome://inspect
set -eu
cd "$(dirname "$0")"
: "${ANDROID_HOME:?}" "${CLE:?}" "${CLE_PASSE:?}"
VERSION=${VERSION:-1.0} CODE=${CODE:-1}
T="$ANDROID_HOME/build-tools/35.0.0" J="$ANDROID_HOME/platforms/android-35/android.jar" B=build SORTIE=${SORTIE:-paper-requiem.apk}
rm -rf "$B"; mkdir -p "$B/assets" "$B/classes" "$B/gen"
node ../assemble.mjs "$B/assets/jeu"
"$T/aapt2" compile --dir res -o "$B/res.zip"
"$T/aapt2" link ${DEBUG:+--debug-mode} -I "$J" --manifest AndroidManifest.xml -A "$B/assets" --min-sdk-version 24 --target-sdk-version 35 --version-code "$CODE" --version-name "$VERSION" --java "$B/gen" -o "$B/base.apk" "$B/res.zip"
javac -nowarn -Xlint:-options -encoding UTF-8 -source 8 -target 8 -bootclasspath "$J:$T/core-lambda-stubs.jar" -d "$B/classes" $(find src "$B/gen" -name '*.java')
"$T/d8" --release --min-api 24 --lib "$J" --output "$B" $(find "$B/classes" -name '*.class')
(cd "$B" && zip -q base.apk classes.dex)
"$T/zipalign" -f -p 4 "$B/base.apk" "$B/aligne.apk"
"$T/apksigner" sign --ks "$CLE" --ks-pass "pass:$CLE_PASSE" --out "$SORTIE" "$B/aligne.apk"
rm -f "$SORTIE.idsig"; rm -rf "$B"; ls -l "$SORTIE"
