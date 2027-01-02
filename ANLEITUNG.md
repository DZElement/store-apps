# Neue Version in den Store bringen

**Soll die App in den versteckten Bereich? Dann lies nur „Was immer gilt“, [„Private Apps“](#private-apps), [„Eine gute Seite in Appavia“](#eine-gute-seite-in-appavia) und, wenn du die APK selbst signierst, [„APK signieren“](#apk-signieren).**

**Steht in [`familie/index.json`](familie/index.json) `"umstellung": true`? Dann gilt für alle Apps außer Appavia statt Schritt 1, Schritt 2 und „Große APKs“ der Abschnitt [„Familien-Apps“](#familien-apps).** Solange dort `false` steht, bleibt alles wie bisher.

Für die Claude-Chats der einzelnen App-Projekte. Der Store heißt **Appavia** (bis 0.4 „Dock“, bis 0.17 „Aurora“; Dateien und Adressen mit `dock` und `aurora` heißen weiter so) und liest dieses Repo. Was hier auf `main` liegt, wird den Nutzern innerhalb weniger Minuten angeboten.

Jedes Projekt trägt seine neue Version selbst ein. Du darfst dafür direkt auf `main` schreiben, aber nur im Ordner deiner eigenen App. Stell nur eine Version bereit, die der Besitzer in deinem Chat freigegeben hat.

## Was immer gilt
- **Dieses Repo ist öffentlich.** Hier kommen nur fertige APKs, Bilder und Angaben für die Liste hinein. Nie Quellcode, Signaturschlüssel, Passwörter, Tokens, API-Schlüssel oder private Angaben. Das gilt auch für den Inhalt der APK und für Commit-Texte.
- **Der Paketname bleibt gleich.**
- **Der Signaturschlüssel bleibt gleich.** Erzeuge nie einen neuen. Ist er nicht auffindbar, hör auf und frag den Besitzer. Die einzige Ausnahme ist eine ganz neue App, siehe [„APK signieren“](#apk-signieren).
- **`versionCode` steigt bei jeder Version**, sonst erscheint kein Update.
- **Keine fremden Marken und nichts aus fremden Spielen** in Namen, Texten, Bildern und Neuigkeiten, auch keine Vergleiche damit.
- **Lizenzen:** Die App zeigt alles, was sie von anderen mitbringt, auf einer Seite „Lizenzen“, ohne Internet lesbar.
- Ändere nur den Ordner deiner eigenen App. Überschreib keine fremden Commits: kein Force-Push. Wird dein Push abgelehnt, hol `main` neu und versuch es noch einmal.

## Die Apps
| Ordner | Paketname | Zertifikat (SHA-256) | Besonderheit |
|---|---|---|---|
| `farkle` | `de.farkle.schweinerennen` | `a4d0d39d01c9b45584551958a65af15361503830e2f84348e0e0f32c93b3f8b8` | **Nicht mehr hier einstellen.** Farkle gibt es nur noch als Testversion im Play Store, `farkle/app.json` erklärt den Weg dorthin. `versionCode` dort auf 27 lassen |
| `durak` | `de.dzelement.durak` | `e6661a74636a942642b9adaaa8951f796a2c337d84afa75f41c18397a3e3f53f` | |
| `first-jump` | `de.dzelement.firstjump` | `f1b7b8fc4e90a6114897194994e5cb00aa1d7f91454dc79859978ad15dd21e0b` | Groß, siehe „Große APKs“ |
| `neko-kami` | `app.nekokami.snakes` | `3fbeb88b6499d6656a7d21eb94a42d44f9af65c5c5545b0377e0d0afdb72deb5` | |
| `miautokorrekt` | `de.dzelement.miautokorrekt` | `a556f8c3ca5a60dd22fb336d35b601f09230f35f99c094bc6893b6ae125da5e3` | Die volle Version, unter dem Namen der früheren Lite-Version. Nie `de.dzelement.korrektur` nehmen, der Name ist bei Google nicht registriert. Kein API-Schlüssel in der APK |
| `mini-transport-tycoon` | `de.dzelement.traffolino` | `83ecb41ca0e11bf493ae6c1f991c16beaf7c47ed0112a5152cd31f4b408ac014` | Traffolino. Groß, siehe „Große APKs“. `"wip": true` stehen lassen, das hält die App unter „Heavy Work in Progress“ |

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
6. Etwa eine Minute später hängt GitHub die APK von selbst an ein Release und stellt `apkUrl` in deiner `app.json` darauf um. Nur dort werden Downloads gezählt. Lass die neue Adresse stehen und die APK in deinem Ordner liegen, bis die nächste Version kommt. Bei der trägst du wieder die Adresse aus dem Beispiel ein. Eine geänderte APK braucht immer einen höheren `versionCode`.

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

1. Vergleich die Prüfsumme, ohne die APK zu laden, denn jeder Abruf zählt als Download: `gh api repos/DZElement/store-apps/releases/tags/first-jump-63 --jq '.assets[0].digest'`
2. Ändere danach `app.json` auf `main`, mit `https://github.com/DZElement/store-apps/releases/download/first-jump-63/first-jump-63.apk` als `apkUrl`.

Kommt kein Release, steht der Grund unter „Actions“ im Lauf „Große APK“. Der Branch ist auch dann wieder weg, du kannst also neu anfangen.

## Wie oft eine App geladen wurde
Steht im Branch [`zahlen`](https://github.com/DZElement/store-apps/blob/zahlen/README.md), jeden Tag neu. Gezählt wird nur die Anzahl, nicht wer lädt. Private Apps werden nicht gezählt. Warum etwas nicht gezählt wird, steht unter „Actions“ im Lauf „Downloads zählen“, die App lässt sich trotzdem laden.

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
| Die fertige, signierte APK, höchstens 95 MB | Aus dem Projekt der App. Musst du sie erst signieren, steht der Ablauf unter [„APK signieren“](#apk-signieren). Fehlt der bisherige Signaturschlüssel, hör auf und frag den Besitzer |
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

`apk` gilt vom Ordner aus. Dazu gehören auch `image` und `screenshots`, siehe [„Eine gute Seite in Appavia“](#eine-gute-seite-in-appavia). Den Rest trägt das Werkzeug ein, auch `verlauf.json` mit den früheren Neuigkeiten. Ohne `aurora-kennung.txt` erscheint die App doppelt, also immer mit einchecken. Bei einer neuen App legt das Werkzeug die Datei selbst an, denk dir keine Kennung aus.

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

## Familien-Apps
Gilt erst, wenn in `familie/index.json` `"umstellung": true` steht. Vorher lehnt das Werkzeug das Veröffentlichen ab. Umgestellt wird nur im Store-Chat, wenn der Besitzer es sagt.

Die Apps liegen dann verschlüsselt in diesem Repo. Lesen kann sie nur, wer in Appavia (ab 0.23) den Familienschlüssel eingetragen hat. Von außen sieht man den Ordnernamen der App, `versionCode`, Größe und die Zahl der Downloads. Den Familienschlüssel brauchst du nicht, frag nicht danach.

### Einmal vorbereiten
Leg im **privaten Repo der App** (oder in den Projektdateien) einen Ordner an. Hinein kommen `app.json`, Symbol und Bilder aus dem bisherigen Ordner der App hier. Ergänz in `app.json`:

```json
"id": "bisheriger Ordnername hier, zum Beispiel durak",
"apk": "../pfad/zur/fertigen.apk"
```

`apk` gilt vom Ordner aus. Paketname, Version, Zertifikat und Größe trägt das Werkzeug ein.

### Jede neue Version
1. Der Besitzer hat die Version freigegeben, die fertige, signierte APK liegt bereit (höchstens 104 MB), `news` ist angepasst.
2. Klon dieses Repo frisch neben das Repo der App und ruf auf:

```sh
git clone https://github.com/DZElement/store-apps.git
cd store-apps
pip install cryptography pillow pyaxmlparser
python3 familie/einstellen.py /pfad/zum/ordner --hoch
```

3. Check den Ordner im Repo der App ein, auch `verlauf.json` und `familie.json`, die das Werkzeug anlegt.

Das Werkzeug prüft Paketname, Zertifikat und Version, verschlüsselt, lässt GitHub die APK an ein Release hängen (dort zählen die Downloads) und trägt sie ein. Beim ersten Mal nimmt es die offene Fassung aus der Liste. Es dauert meist eine bis zwei Minuten. Meldet es einen Fehler, umgeh ihn nicht. Willst du nur Texte oder Bilder ändern, ruf es mit derselben APK noch einmal auf.

Leg danach nie wieder eine APK, `app.json` oder Bilder dieser App offen hier ab, auch nicht kurz.

Entfernen: `python3 familie/einstellen.py --weg ORDNERNAME --hoch`

## Eine gute Seite in Appavia
Gilt für öffentliche und für private Apps. Jede App bekommt ein Symbol, ein Titelbild, fünf Bilder, eine Beschreibung und Neuigkeiten. Fehlt etwas, wirkt die Seite leer: Ohne Titelbild steht dort nur das Symbol auf einer Farbfläche, ohne Beschreibung „Beschreibung und Bilder folgen.“

Alles steht in `app.json`, die Bilder liegen als Dateien daneben:

```json
"name": "Name der App",
"kind": "Kartenspiel",
"icon": "icon.png",
"image": "titel.jpg",
"screenshots": ["1-gross-start.jpg", "2-gross-spiel.jpg", "3-gross-auswahl.jpg", "4-klein-start.jpg", "5-klein-ergebnis.jpg"],
"description": "Erster Satz, der neugierig macht.\n\nWas man damit macht.\n\nWas man wissen muss.",
"news": ["Was in dieser Version neu ist"]
```

Bei öffentlichen Apps ist das der Ordner der App in diesem Repo, bei privaten der Ordner aus „Private Apps“, der nie hierher kommt. Alle übrigen Felder bleiben, wie sie sind.

### Texte
Einfaches Deutsch, per Du. Appavia zeigt reinen Text: Absätze mit `\n\n` gehen, Markdown und Links nicht.

| Feld | So wird es gut |
|---|---|
| `name` | Wie auf dem Handy unter dem Symbol, möglichst kurz |
| `kind` | Ein oder zwei Wörter, was es ist: „Würfelspiel“, „Textkorrektur“. Steht klein unter dem Namen |
| `description` | Etwa 500 bis 900 Zeichen in drei bis fünf kurzen Absätzen. Zuerst ein Satz, der Lust macht. Dann, was man konkret tut und was es Besonderes gibt. Am Ende, was man vorher wissen muss: Internet, Kosten, Konto, besondere Berechtigungen, noch nicht fertig |
| `news` | Ein bis vier kurze Punkte, nur zu dieser Version, aus Sicht der Nutzer. Keine Technik wie „Code aufgeräumt“. Frühere Neuigkeiten zeigt Appavia von selbst |

Schreib nur, was die App wirklich kann. „Keine Werbung“ oder „läuft ohne Internet“ nur, wenn es stimmt.

### Bilder
| Was | Format | Worauf es ankommt |
|---|---|---|
| `icon` | PNG, quadratisch, 256 × 256 | Dasselbe Symbol wie in der App. Bis zum Rand füllen, die Ecken rundet Appavia ab |
| `image` | JPG, etwa 1400 × 1120 | Der Aufhänger: ein starkes Motiv aus der App. Kein Rahmen, höchstens der Name als Schrift |
| `screenshots` | Fünf JPG, erst aufgeklappt (etwa 1500 × 1666), dann zugeklappt (etwa 822 × 1880) | Echte Bilder aus der laufenden App, jedes zeigt etwas anderes. Das beste zuerst |

Halte jedes Bild unter etwa 500 KB. Tauschst du später eins aus, gib ihm einen neuen Dateinamen und entferne das alte.

**Das Titelbild wird überall anders beschnitten**, auf dem aufgeklappten Handy sogar zu einem schmalen Hochformat. Alles Wichtige, auch Schrift, gehört deshalb in die Mitte: in das mittlere Drittel der Breite und die mittlere Hälfte der Höhe. So siehst du die Ausschnitte nebeneinander:

```sh
pip install pillow
python3 - titel.jpg /tmp/ausschnitte.png <<'ENDE'
import sys
from PIL import Image, ImageOps
b = Image.open(sys.argv[1]).convert("RGB")
# Breite, Höhe, Lage: kleine Karte, große Karte zu und auf, Seite zugeklappt, Seite aufgeklappt
arten = [(190, 150, .35, .45), (390, 320, .5, .6), (710, 308, .5, .6), (411, 395, .5, .5), (375, 833, .5, .5)]
aus = Image.new("RGB", (sum(a[0] + 20 for a in arten), 833), "white")
x = 0
for w, h, lx, ly in arten:
    aus.paste(ImageOps.fit(b, (w, h), centering=(lx, ly)), (x, 0))
    x += w + 20
aus.save(sys.argv[2])
ENDE
```

Sieh dir das Ergebnis an. Ist irgendwo das Motiv abgeschnitten, nimm einen anderen Ausschnitt.

**So kommst du an die Bilder:** aus dem Emulator, bei Web-Apps aus dem Browser in den Größen 750 × 833 und 411 × 940 mit doppelter Auflösung, oder du bittest den Besitzer um Bildschirmfotos. Zeig Beispieldaten statt echter und keine leeren Seiten oder Fehlermeldungen.

**Vor dem Hochladen jedes Bild einzeln ansehen.** Nicht darauf sein dürfen: echte Namen, Nachrichten, Kontakte, Standorte, Schlüssel und Codes, Benachrichtigungen in der Statusleiste, fremde Marken und, bei öffentlichen Apps, die Namen privater Apps.

### Was bei privaten Apps anders ist
- Bilder gehen genauso. Das Werkzeug verkleinert und verschlüsselt sie und nimmt höchstens sechs `screenshots`.
- Es veröffentlicht Texte und Bilder zusammen mit der APK. Willst du nur die Seite verbessern, ruf es mit derselben APK noch einmal auf, der `versionCode` darf dann gleich bleiben.
- „Fehler oder Wunsch melden“ gibt es dort nicht.

### Zum Schluss
1. Jeder Dateiname in `app.json` stimmt genau, auch groß und klein geschrieben, und `app.json` ist gültig: `python3 -m json.tool app.json`
2. Zeig dem Besitzer Titelbild und Texte, bevor du sie zum ersten Mal veröffentlichst.
3. Bitte ihn, die Seite danach in Appavia anzusehen, zugeklappt und aufgeklappt.

## APK signieren
Für Chats, die die App selbst bauen, ohne GitHub Actions. Hat das Projekt der App schon einen eigenen Ablauf, bleib dabei.

**Jede App hat ihren eigenen Schlüssel.** Der Besitzer bewahrt ihn in seinem Passwortmanager auf, als Eintrag „App-SIGNATUR“. Gibt es den Eintrag, nimm nur diesen Schlüssel, sonst sind keine Updates mehr möglich. Findest du ihn nicht, frag den Besitzer.

### Der Eintrag
Er enthält Passwort **und** Schlüsseldatei, als Text in dieser Form:

```
App: ...
Schlüsseldatei: ...
Alias: ...
Passwort: ...
Zertifikat SHA-256: ...
-----BEGIN SCHLUESSEL BASE64-----
...
-----END SCHLUESSEL BASE64-----
```

Bitte den Besitzer, ihn als Textdatei in die privaten Projektdateien der App zu laden, nicht in den Chat zu schreiben. Für dich gilt:
- Öffne die Datei nie, weder mit `cat` noch mit einem Lesewerkzeug. Sonst steht das Passwort im Chat.
- Kein `set -x`, und das Passwort nie direkt in einen Befehl schreiben.
- Die Datei kommt in kein Repo, auch nicht in ein privates.

### Bauen, signieren, prüfen
Nötig sind JDK und Android SDK mit `build-tools;35.0.0` und der Plattform, die die App verlangt. Der Release-Build darf keine `signingConfig` haben, dann entsteht eine unsignierte APK. Pass `SIG` und bei Bedarf die Pfade an und führ alles in **einem** Aufruf im Ordner der App aus:

```bash
(
set +x; set -euo pipefail; umask 077
SIG="/pfad/zu/App-SIGNATUR.txt"
BT="$ANDROID_HOME/build-tools/35.0.0"
ROH=app/build/outputs/apk/release/app-release-unsigned.apk
FERTIG=app-signiert.apk

rm -f "$FERTIG"
./gradlew :app:assembleRelease

W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
wert() { sed -n "s/^$1: *//p" "$SIG" | tr -d '\r' | sed -n 1p; }
sed -n '/BEGIN SCHLUESSEL/,/END SCHLUESSEL/p' "$SIG" | grep -v -- '-----' | tr -d '\r' | base64 -d > "$W/app.ks"
export KS_PASS="$(wert Passwort)"

"$BT/zipalign" -f -p 4 "$ROH" "$W/a.apk"
"$BT/apksigner" sign --ks "$W/app.ks" --ks-type PKCS12 --ks-key-alias "$(wert Alias)" \
  --ks-pass env:KS_PASS --key-pass env:KS_PASS --out "$W/fertig.apk" "$W/a.apk"
"$BT/zipalign" -c -p 4 "$W/fertig.apk"

klein() { tr -d ': \r\n' | tr 'A-F' 'a-f'; }
IST=$("$BT/apksigner" verify --print-certs "$W/fertig.apk" | sed -n 's/.*certificate SHA-256 digest: //p' | klein)
SOLL=$(wert "Zertifikat SHA-256" | klein)
[ -n "$SOLL" ] && [ "$IST" = "$SOLL" ] || { echo "Falsches Zertifikat, nicht veröffentlichen."; exit 1; }
cp "$W/fertig.apk" "$FERTIG"
echo "Signiert, das Zertifikat stimmt: $FERTIG"
)
```

Kommt am Ende keine Erfolgsmeldung, gibt es keine fertige APK. Veröffentliche dann nichts und frag den Besitzer, wenn das Zertifikat nicht passt.

### Nur für eine ganz neue App ohne Schlüssel
Erst fragen: Der Besitzer muss zustimmen und bestätigen, dass es für diese App noch keinen Eintrag gibt. Dieser Aufruf legt Schlüssel und Eintrag zusammen an und überschreibt nichts:

```bash
(
set +x; set -euo pipefail; umask 077
APP="MeineApp"; ALIAS="meineapp"
SIG="/pfad/zu/$APP-SIGNATUR.txt"
[ ! -e "$SIG" ] || { echo "Es gibt schon einen Schlüssel."; exit 1; }
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
export KS_PASS="$(openssl rand -hex 16)"
keytool -genkeypair -storetype PKCS12 -keystore "$W/app.p12" -alias "$ALIAS" \
  -keyalg RSA -keysize 3072 -validity 36500 -dname "CN=$APP" -storepass:env KS_PASS
ZERT=$(keytool -exportcert -keystore "$W/app.p12" -alias "$ALIAS" -storepass:env KS_PASS | sha256sum | cut -d' ' -f1)
{
  echo "App: $APP"
  echo "Schlüsseldatei: $ALIAS.p12"
  echo "Alias: $ALIAS"
  echo "Passwort: $KS_PASS"
  echo "Zertifikat SHA-256: $ZERT"
  echo "-----BEGIN SCHLUESSEL BASE64-----"
  base64 "$W/app.p12"
  echo "-----END SCHLUESSEL BASE64-----"
} > "$W/eintrag.txt"
cp "$W/eintrag.txt" "$SIG"
echo "Angelegt: $SIG"
)
```

Leg die Datei in die privaten Projektdateien der App und gib sie dem Besitzer als Datei. Veröffentliche die erste Version erst, wenn er sie in seinem Passwortmanager gesichert hat: Geht der Schlüssel verloren, lässt sich die App nie wieder aktualisieren.

## Nur für Appavia selbst
`dock/aurora.apk` ist immer eine Kopie der neuesten Version. Darauf zeigt der feste Download-Link für neue Nutzer. Überschreib sie bei jeder Version im selben Commit. Trag als `apkUrl` weiter die Adresse von `dock-<versionCode>.apk` ein, GitHub stellt sie danach um wie bei den anderen Apps.

## Eine neue App
Lass sie über den Store-Chat aufnehmen. Er braucht den Block oben, dazu Symbol, Bilder und Texte wie unter [„Eine gute Seite in Appavia“](#eine-gute-seite-in-appavia).
