# store-apps

Fertige Apps und Spieleliste für **Dock**. Hier liegen kein Quellcode, keine Signaturschlüssel, keine Passwörter und keine API-Schlüssel.

## Aufbau
- `apps.json`: welche Apps Dock zeigt, in dieser Reihenfolge
- `<id>/app.json`: Angaben zu einer App, daneben Symbol und Bilder
- Kleine APKs liegen im Ordner der App, große (ab etwa 10 MB) als [Release](../../releases)

## Neue Version bereitstellen
1. APK als `<id>/<id>-<versionCode>.apk` ablegen und die alte entfernen. Große APKs stattdessen an ein Release mit dem Tag `<id>-<versionCode>` hängen.
2. Im selben Commit, bei einem Release erst danach, `<id>/app.json` ändern: `versionCode`, `versionName`, `apkUrl`, `size`, `sha256`, `news`.

Paketname und Signaturschlüssel einer App bleiben immer gleich, sonst gehen Updates und Spielstände verloren.

## Felder in app.json
| Feld | Bedeutung |
|---|---|
| `name`, `kind` | Name und Art, zum Beispiel „Würfelspiel“ |
| `packageName`, `versionCode`, `versionName`, `minSdk` | genau wie in der APK |
| `apkUrl` | `https://raw.githubusercontent.com/DZElement/store-apps/main/<id>/<id>-<versionCode>.apk`, bei Releases `https://github.com/DZElement/store-apps/releases/download/<id>-<versionCode>/<id>-<versionCode>.apk` |
| `size` | Größe der APK in Byte |
| `sha256`, `certSha256` | Prüfsumme der APK und des Signaturzertifikats, 64 Zeichen ohne Doppelpunkte |
| `news` | Liste der Neuerungen |
| `icon`, `image`, `screenshots` | Dateinamen im selben Ordner, `screenshots` ist eine Liste |
| `variant` | freiwillig, zum Beispiel `-lite`: Updates nur, wenn der installierte `versionName` so endet |
| `description` | Beschreibung auf der Produktseite |

Ohne `apkUrl`, `size`, `sha256` und `certSha256` zeigt Dock die App als „Bald“ an. Stimmt eine Angabe nicht mit der APK überein, installiert Dock sie nicht.
