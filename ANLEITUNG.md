# Neue Version in den Store bringen

**Soll die App in den versteckten Bereich? Dann lies nur „Was immer gilt“ und [„Private Apps“](#private-apps).**

Für die Claude-Chats der einzelnen App-Projekte. Der Store heißt **Appavia** (bis 0.4 „Dock“, bis 0.17 „Aurora“; Dateien und Adressen mit `dock` und `aurora` heißen weiter so) und liest dieses Repo. Was hier auf `main` liegt, wird den Nutzern innerhalb weniger Minuten angeboten.

Jedes Projekt trägt seine neue Version selbst ein. Du darfst dafür direkt auf `main` schreiben, aber nur im Ordner deiner eigenen App. Stell nur eine Version bereit, die der Besitzer in deinem Chat freigegeben hat.

## Was immer gilt
- **Dieses Repo ist öffentlich.** Hier kommen nur fertige APKs, Bilder und Angaben für die Liste hinein. Nie Quellcode, Signaturschlüssel, Passwörter, Tokens, API-Schlüssel oder private Angaben. Das gilt auch für den Inhalt der APK und für Commit-Texte.
- **Der Paketname bleibt gleich.**
- **Der Signaturschlüssel bleibt gleich.** Erzeuge nie einen neuen. Ist er nicht auffindbar, hör auf und frag den Besitzer.
- **`versionCode` steigt bei jeder Version**, sonst erscheint kein Update.
- **Keine fremden Marken und nichts aus fremden Spielen** in Namen, Texten, Bildern und Neuigkeiten, auch keine Vergleiche damit.
- **Lizenzen:** Die App zeigt alles, was sie von anderen mitbringt, auf einer Seite „Lizenzen“, ohne Internet lesbar.
- Ändere nur den Ordner deiner eigenen App. Überschreib keine fremden Commits: kein Force-Push. Wird dein Push abgelehnt, hol `main` neu und versuch es noch einmal.

## Die Apps
| Ordner | Paketname | Zertifikat (SHA-256) | Besonderheit |
|---|---|---|---|
| `farkle` | `de.farkle.schweinerennen` | `a4d0d39d01c9b45584551958a65af15361503830e2f84348e0e0f32c93b3f8b8` | In `news` nichts über eine eigene Update-Suche schreiben |
| `durak` | `de.dzelement.durak` | `e6661a74636a942642b9adaaa8951f796a2c337d84afa75f41c18397a3e3f53f` | |
| `first-jump` | `de.dzelement.firstjump` | `f1b7b8fc4e90a6114897194994e5cb00aa1d7f91454dc79859978ad15dd21e0b` | Groß, siehe „Große APKs“ |
| `neko-kami` | `app.nekokami.snakes` | `3fbeb88b6499d6656a7d21eb94a42d44f9af65c5c5545b0377e0d0afdb72deb5` | |
| `miautokorrekt` | `de.dzelement.miautokorrekt` | `a556f8c3ca5a60dd22fb336d35b601f09230f35f99c094bc6893b6ae125da5e3` | Die volle Version, unter dem Namen der früheren Lite-Version. Nie `de.dzelement.korrektur` nehmen, der Name ist bei Google nicht registriert. Kein API-Schlüssel in der APK |
| `mini-transport-tycoon` | `de.dzelement.minitransporttycoon` | `83ecb41ca0e11bf493ae6c1f991c16beaf7c47ed0112a5152cd31f4b408ac014` | Groß, siehe „Große APKs“. `"wip": true` stehen lassen, das hält die App unter „Heavy Work in Progress“ |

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
2. Leg die APK als `<ordner>/<ordner>-<versionCode>.apk` ab und entferne die vorige APK. Ab etwa 10 MB gilt stattdessen „Große APKs“ weiter unten.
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

4. APK und `app.json` kommen in **denselben Commit** auf `main`. Kurz danach ergänzt GitHub selbst `verlauf.json`, daraus zeigt Appavia die früheren Neuigkeiten. Schreib in `news` deshalb nur, was in dieser Version neu ist, und nichts über ältere.
5. Appavia zeigt die neue Version innerhalb einer Minute, sobald sie auf `main` liegt. Lade die APK ohne Anmeldung von `apkUrl` und vergleich die Prüfsumme. Gib jeder APK einen neuen Dateinamen, denn unter einem alten liefert GitHub bis zu 5 Minuten lang die vorige Datei.

`apkUrl` muss mit `https://github.com/DZElement/` oder `https://raw.githubusercontent.com/DZElement/store-apps/main/` beginnen und ohne Anmeldung abrufbar sein. Alles andere lehnt Appavia ab. Was die übrigen Felder bedeuten, steht im [README](README.md).

## Große APKs
Ab etwa 10 MB liegt die APK an einem Release dieses Repos, sonst wird es mit jeder Version größer. Chats dürfen keine Releases anlegen, das macht GitHub für dich. Beispiel für `first-jump` (Ad Auroram), versionCode 63:

```sh
git fetch origin main && git checkout -B apk/first-jump-63 origin/main
cp /pfad/zur/fertigen.apk first-jump-63.apk
git add first-jump-63.apk && git commit -m "Ad Auroram 63"
git push origin apk/first-jump-63
git checkout main
```

Schieb den Branch erst hoch, wenn der Besitzer die Version freigegeben hat: Er ist öffentlich. GitHub prüft Paketname, Version und Signatur, legt das Release an und löscht den Branch. Das dauert etwa eine Minute. Dann:

1. Lade `https://github.com/DZElement/store-apps/releases/download/first-jump-63/first-jump-63.apk` ohne Anmeldung und vergleich die Prüfsumme.
2. Ändere danach `app.json` auf `main`, mit dieser Adresse als `apkUrl`.

Kommt kein Release, steht der Grund unter „Actions“ im Lauf „Große APK“. Der Branch ist auch dann wieder weg, du kannst also neu anfangen.

## Falls das Schreiben nicht klappt
Meist ist `DZElement/store-apps` in deinem Projekt noch nicht als Repo hinzugefügt. Bitte den Besitzer, das in den Projekteinstellungen nachzuholen. Geht es trotzdem nicht, übergib die Version:

Leg die fertige APK in das Repo deiner App, zum Beispiel unter `apk/`, und gib dem Besitzer diesen Block zum Einfügen in den Chat des Store-Projekts:

```
Neue Version für Appavia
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

## Private Apps
Manche Apps sind nur für den Besitzer. Sie liegen verschlüsselt im Ordner `privat`, lesen kann sie nur sein Handy. Hat er gesagt, dass eine App privat ist, gilt nur dieser Abschnitt, nicht die Schritte 1 und 2 oben.

**Schreib in diesem Repo nirgends, welche App es ist**: nicht in Dateien, Ordnern, `apps.json`, Commit-Texten oder Branch-Namen. Leg APK, `app.json` und Bilder nie unverschlüsselt hier ab, auch nicht kurz. Der Verlauf bleibt öffentlich.

Dieser Abschnitt reicht auch, wenn du in einem anderen Claude-Account arbeitest und den Store nicht kennst. Du stellst die App selbst ein, der Store-Chat muss nichts tun.

### Was du brauchst
| Was | Woher |
|---|---|
| Schreibzugriff auf `DZElement/store-apps` | Der Besitzer fügt das Repo deinem Projekt hinzu. Prüfen ohne Änderung: `git push --dry-run origin main` |
| Seine Erlaubnis, dort direkt auf `main` zu schreiben | Frag ihn, wenn er sie dir noch nicht gegeben hat. Das Werkzeug arbeitet nur auf `main` |
| Die fertige, signierte APK, höchstens 95 MB | Aus dem Projekt der App. Fehlt der bisherige Signaturschlüssel, hör auf und frag den Besitzer. Auch für eine ganz neue App legst du einen Schlüssel nur an, wenn er zustimmt, und sicherst ihn mit ihm zusammen |
| Einen dauerhaften, nicht öffentlichen Ordner für die Angaben zur App | Am besten im privaten Repo der App, sonst in den Projektdateien |
| `aurora-kennung.txt`, `app.json` und `verlauf.json` | Nur wenn die App schon im versteckten Bereich ist. Frag den Besitzer, ob das so ist. Fehlen die Dateien dann bei dir, lass sie dir geben und fang nicht neu an |

Das Passwort des Bereichs, den Code des Handys und die Schlüssel von Appavia brauchst du nie. Frag nicht danach.

Android zeigt nur für Apps mit einem Startsymbol (`LAUNCHER` im Manifest) an, dass sie geöffnet werden können. Ohne das erkennt Appavia die App nach der Installation nicht.

### Einmal vorbereiten
Im **privaten Repo der App** (oder in den Projektdateien) liegt ein Ordner mit `app.json`, dem Symbol und nach dem ersten Mal `aurora-kennung.txt`:

```json
{
  "name": "Name der App",
  "kind": "Was es ist, zwei oder drei Wörter",
  "apk": "../pfad/zur/fertigen.apk",
  "icon": "icon.png",
  "description": "Worum es geht",
  "news": ["Was neu ist"]
}
```

`apk` gilt vom Ordner aus. Möglich sind auch `image` und `screenshots`. Den Rest trägt das Werkzeug ein, auch `verlauf.json` mit den früheren Neuigkeiten. Ohne `aurora-kennung.txt` erscheint die App doppelt, also immer mit einchecken. Bei einer neuen App legt das Werkzeug die Datei selbst an, denk dir keine Kennung aus.

### Jede neue Version
1. Der Besitzer hat die Version freigegeben, und die fertige, **signierte** APK liegt im Repo der App. Baut GitHub sie, warte, bis sie dort angekommen ist, und hol den neuesten Stand.
2. Pass `news` in `app.json` an.
3. Klon dieses Repo frisch neben das Repo der App, nicht hinein, und ruf auf:

```sh
git clone https://github.com/DZElement/store-apps.git
cd store-apps
pip install cryptography pillow pyaxmlparser
python3 privat/einstellen.py /pfad/zum/ordner --hoch
```

4. Check den Ordner im Repo der App ein. Jetzt gehören auch `aurora-kennung.txt` und `verlauf.json` dazu.
5. Sag dem Besitzer, dass er den versteckten Bereich öffnen und die App dort laden kann. Ob sie erscheint und sich installieren lässt, sieht nur er.

Das Werkzeug vergleicht Paketname und Zertifikat mit der vorigen Version, verschlüsselt, veröffentlicht mit neutralem Commit-Text und prüft das Ergebnis. Meldet es einen Fehler, umgeh ihn nicht. Ohne `--hoch` verschlüsselt es nur und veröffentlicht nichts. Willst du so üben, nimm eine Kopie des Ordners und danach einen frischen Klon.

**Klappt der Push nicht**, fehlt meist der Zugriff auf `store-apps`. Bitte den Besitzer darum. Der Block unter „Falls das Schreiben nicht klappt“ darf für private Apps nur in den Chat des Store-Projekts, nie in dieses Repo, auch nicht als Issue oder Pull Request.

Entfernen: `python3 privat/einstellen.py --weg KENNUNG --hoch`

`privat/handys.json` enthält die öffentlichen Codes der Handys, die mitlesen dürfen. Trag dort nur einen Code ein, den der Besitzer dir selbst gegeben hat. Nach einer Änderung müssen alle privaten Apps neu eingestellt werden.

## Nur für Appavia selbst
`dock/aurora.apk` ist immer eine Kopie der neuesten Version. Darauf zeigt der feste Download-Link für neue Nutzer. Überschreib sie bei jeder Version im selben Commit. `apkUrl` zeigt weiter auf `dock-<versionCode>.apk`.

## Eine neue App
Lass sie über den Store-Chat aufnehmen. Er braucht dazu den Block oben, ein quadratisches Symbol (PNG, etwa 256 Pixel) und ein Bild aus der App.
