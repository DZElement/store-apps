#!/usr/bin/env bash
# Läuft in familie-apk.yml: legt die verschlüsselte APK des Branches als Release ab. Den Inhalt prüft familie/einstellen.py vorher und Appavia nachher.
set -euo pipefail
trap 'git push origin --delete "$BRANCH"' EXIT # auch nach einem Fehler, denn Chats dürfen keine Branches löschen
fehler() { echo "::error::$1"; exit 1; }
name="${BRANCH#familie/}"
[[ "$name" =~ ^([a-z0-9-]{1,40})-([0-9]{1,9})-f$ ]] || fehler "Der Branch muss familie/<id>-<versionCode>-f heißen."
id="${BASH_REMATCH[1]}"
jq -e --arg id "$id" -s '(.[0].apps | index($id) != null) or (.[1].apps | any(.id == $id))' apps.json familie/index.json > /dev/null || fehler "$id gibt es nicht."
[ -f "$name.bin" ] || fehler "$name.bin liegt nicht im Hauptordner des Branches."
[ "$(head -c 4 "$name.bin")" = AUR1 ] || fehler "$name.bin ist nicht verschlüsselt."
gh release view "$name" > /dev/null 2>&1 && fehler "Das Release $name gibt es schon. Nimm einen höheren versionCode."
gh release create "$name" "$name.bin" --target main --latest=false --title "$name" --notes "Kommt über Appavia aufs Handy."
