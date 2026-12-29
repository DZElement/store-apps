#!/usr/bin/env bash
# Läuft in grosse-apk.yml: prüft die APK des Branches und legt sie als Release ab.
set -euo pipefail
trap 'git push origin --delete "$BRANCH"' EXIT # auch nach einem Fehler, denn Chats dürfen keine Branches löschen
fehler() { echo "::error::$1"; exit 1; }
name="${BRANCH#apk/}"
[[ "$name" =~ ^([a-z0-9-]{1,40})-([0-9]{1,9})$ ]] || fehler "Der Branch muss apk/<ordner>-<versionCode> heißen."
id="${BASH_REMATCH[1]}" code="${BASH_REMATCH[2]}" apk="$name.apk"
jq -e --arg id "$id" '.apps | index($id) != null' apps.json > /dev/null || fehler "$id steht nicht in apps.json."
[ -f "$apk" ] || fehler "$apk liegt nicht im Hauptordner des Branches."
tools=$(ls -d "$ANDROID_HOME"/build-tools/*/ | sort -V | tail -1)
paket=$("${tools}aapt2" dump badging "$apk" | sed -n "s/^package: name='\([^']*\)' versionCode='\([^']*\)'.*/\1 \2/p")
[ "$paket" = "$(jq -r .packageName "$id/app.json") $code" ] || fehler "Paketname oder versionCode passen nicht: $paket"
[ "$code" -gt "$(jq .versionCode "$id/app.json")" ] || fehler "Der versionCode muss höher sein als im Store."
zert=$("${tools}apksigner" verify --print-certs "$apk" | sed -n 's/^.*certificate SHA-256 digest: //p' | sort -u)
[ "$zert" = "$(jq -r .certSha256 "$id/app.json")" ] || fehler "Die APK ist anders signiert als bisher."
gh release view "$name" > /dev/null 2>&1 && fehler "Das Release $name gibt es schon. Nimm einen höheren versionCode."
gh release create "$name" "$apk" --target main --latest=false --title "$(jq -r .name "$id/app.json") $code" --notes "Kommt über Appavia aufs Handy."
