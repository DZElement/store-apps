# Neue Version in den Store bringen

Für die Claude-Chats der einzelnen App-Projekte. Der Store heißt **Aurora** (bis 0.4 „Dock“) und liest dieses Repo. Was hier auf `main` liegt, wird den Nutzern innerhalb weniger Minuten angeboten.

Jedes Projekt trägt seine neue Version selbst ein. Du darfst dafür direkt auf `main` schreiben, aber nur im Ordner deiner eigenen App. Stell nur eine Version bereit, die der Besitzer in deinem Chat freigegeben hat.

## Was immer gilt
- **Dieses Repo ist öffentlich.** Hier kommen nur fertige APKs, Bilder und Angaben für die Liste hinein. Nie Quellcode, Signaturschlüssel, Passwörter, Tokens, API-Schlüssel oder private Angaben. Das gilt auch für den Inhalt der APK und für Commit-Texte.
- **Der Paketname bleibt gleich.**
- **Der Signaturschlüssel bleibt gleich.** Erzeuge nie einen neuen. Ist er nicht auffindbar, hör auf und frag den Besitzer.
- **`versionCode` steigt bei jeder Version**, sonst erscheint kein Update.
- Ändere nur den Ordner deiner eigenen App. Überschreib keine fremden Commits: kein Force-Push. Wird dein Push abgelehnt, hol `main` neu und versuch es noch einmal.

## Die Apps
| Ordner | Paketname | Zertifikat (SHA-256) | Besonderheit |
|---|---|---|---|
| `farkle` | `de.farkle.schweinerennen` | `a4d0d39d01c9b45584551958a65af15361503830e2f84348e0e0f32c93b3f8b8` | In `news` nichts über eine eigene Update-Suche schreiben |
| `durak` | `de.dzelement.durak` | `e6661a74636a942642b9adaaa8951f796a2c337d84afa75f41c18397a3e3f53f` | |
| `first-jump` | `de.dzelement.firstjump` | `f1b7b8fc4e90a6114897194994e5cb00aa1d7f91454dc79859978ad15dd21e0b` | Groß: Die APK liegt als Release im Repo `first-jump`, hier ändert sich nur `app.json` |
| `neko-kami` | `app.nekokami.snakes` | `3fbeb88b6499d6656a7d21eb94a42d44f9af65c5c5545b0377e0d0afdb72deb5` | |
| `miautokorrekt` | `de.dzelement.miautokorrekt` | `a556f8c3ca5a60dd22fb336d35b601f09230f35f99c094bc6893b6ae125da5e3` | Die volle Version, unter dem Namen der früheren Lite-Version. Nie `de.dzelement.korrektur` nehmen, der Name ist bei Google nicht registriert. Kein API-Schlüssel in der APK |

## Schritt 1: APK prüfen
```sh
aapt2 dump badging app.apk | head -3         # Paketname, versionCode, versionName, minSdk
apksigner verify --print-certs app.apk       # Zertifikat, muss zur Tabelle passen
sha256sum app.apk
stat -c %s app.apk                           # Größe in Byte
```
Passt der Paketname oder das Zertifikat nicht zur Tabelle, stell die Version nicht bereit.

## Schritt 2: Eintragen
1. Hol den neuesten Stand von `main`.
2. Leg die APK als `<ordner>/<ordner>-<versionCode>.apk` ab und entferne die vorige APK. Ab etwa 10 MB gehört sie stattdessen an ein GitHub-Release. Das Release muss fertig sein, bevor du `app.json` änderst.
3. Ändere in `<ordner>/app.json` diese Felder und lass alle anderen stehen:

```json
"versionCode": 12,
"versionName": "2.4",
"apkUrl": "https://raw.githubusercontent.com/DZElement/store-apps/main/farkle/farkle-12.apk",
"size": 1234567,
"sha256": "64 Zeichen, klein, ohne Doppelpunkte",
"certSha256": "Zertifikat aus der Tabelle",
"news": ["Was neu ist, kurz und für Spieler verständlich"]
```

4. APK und `app.json` kommen in **denselben Commit** auf `main`.
5. Warte bis zu 5 Minuten, lade die APK ohne Anmeldung von `apkUrl` und vergleich die Prüfsumme.

`apkUrl` muss mit `https://github.com/DZElement/` oder `https://raw.githubusercontent.com/DZElement/store-apps/main/` beginnen und ohne Anmeldung abrufbar sein. Alles andere lehnt Aurora ab. Was die übrigen Felder bedeuten, steht im [README](README.md).

## Falls das Schreiben nicht klappt
Meist ist `DZElement/store-apps` in deinem Projekt noch nicht als Repo hinzugefügt. Bitte den Besitzer, das in den Projekteinstellungen nachzuholen. Geht es trotzdem nicht, übergib die Version:

Leg die fertige APK in das Repo deiner App, zum Beispiel unter `apk/`, und gib dem Besitzer diesen Block zum Einfügen in den Chat des Store-Projekts:

```
Neue Version für Aurora
App:
Repo, Branch und Pfad der APK:
Paketname:
versionName / versionCode / minSdk:
Größe in Byte:
SHA-256 der APK:
SHA-256 des Zertifikats:
Neuerungen:
Auf einem echten Handy getestet: ja / nein
```

Schlüssel und Passwörter gehören nie in diese Übergabe.

## Nur für Aurora selbst
`dock/aurora.apk` ist immer eine Kopie der neuesten Version. Darauf zeigt der feste Download-Link für neue Nutzer. Überschreib sie bei jeder Version im selben Commit. `apkUrl` zeigt weiter auf `dock-<versionCode>.apk`.

## Eine neue App
Lass sie über den Store-Chat aufnehmen. Er braucht dazu den Block oben, ein quadratisches Symbol (PNG, etwa 256 Pixel) und ein Bild aus der App.
