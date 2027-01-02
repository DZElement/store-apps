# Appavia

Ein kleiner App-Store mit selbst gemachten Apps und Spielen für Android. Kostenlos, ohne Werbung, ohne Anmeldung und ohne Tracking.

**[Appavia herunterladen](https://raw.githubusercontent.com/DZElement/store-apps/main/dock/aurora.apk)** (ab Android 10)

<img src="bilder/appavia.jpg" alt="Appavia auf dem kleinen und dem großen Bildschirm" width="720">

## Das gibt es
| | App | Was es ist |
|---|---|---|
| <img src="farkle/icon.png" width="56" alt=""> | **Farkle** | Würfelspiel im Mittelalter: Jeder Punkt bringt dein Schwein näher ans Ziel. Als [Testversion im Play Store](https://play.google.com/apps/testing/de.farkle.schweinerennen), vorher der [Tester-Gruppe](https://groups.google.com/g/farkle-appavia) beitreten |
| <img src="durak/icon.png" width="56" alt=""> | **Durak** | Kartenspiel: Werde alle Karten los, sonst bist du der Dummkopf mit der Narrenkappe |
| <img src="first-jump/icon.png" width="56" alt=""> | **Ad Auroram – First Jump** | Ruhiges Weltraumspiel: Erkunde Planeten und ferne Sterne in deinem Raumschiff |
| <img src="neko-kami/icon.png" width="56" alt=""> | **Neko & Kami** | Snake im Look alter Handys, mit Geschichte in 20 Leveln |
| <img src="miautokorrekt/icon.png" width="56" alt=""> | **Meowcorrect** | Verbessert deine Texte. Braucht einen eigenen Claude-API-Schlüssel |
| <img src="mini-transport-tycoon/icon.png" width="56" alt=""> | **Traffolino** | Aufbauspiel: Aus kleinen Dörfern werden mit Straßen, Schienen und Linien große Städte. Noch in Arbeit |

## So geht es los
1. Lade Appavia herunter und öffne die Datei.
2. Fragt Android, ob dein Browser Apps installieren darf, erlaube es.
3. Öffne Appavia, such dir eine App aus und tippe auf „Laden“. Updates zeigt dir Appavia selbst an.

Samsung blockiert die Installation? Schalte in den Einstellungen unter „Sicherheit und Datenschutz“ die „Automatische Sperre“ aus. Sie schützt vor fremden Apps, blockiert aber auch Appavia und seine Updates.

Appavia prüft vor jeder Installation, ob die Datei vollständig und unverändert ist.

---

# Für alle, die Apps bereitstellen
Hier liegen nur fertige Apps, Bilder und die App-Liste. Kein Quellcode, keine Signaturschlüssel, keine Passwörter und keine API-Schlüssel.

- [ANLEITUNG.md](ANLEITUNG.md): eine neue Version in den Store bringen
- [EINLADUNG.md](EINLADUNG.md): Nachricht für neue Nutzer
- `apps.json`: welche Apps Appavia zeigt, in dieser Reihenfolge
- `<id>/app.json`: Angaben zu einer App, daneben Symbol, Bilder und kleine APKs. Große APKs (ab etwa 10 MB) liegen nur an einem Release, kleine hängt GitHub zusätzlich an eines, damit Downloads gezählt werden (`.github/zaehlen.py`)
- [Downloads](https://github.com/DZElement/store-apps/blob/zahlen/README.md): wie oft jede App geladen wurde, nur die Anzahl
- `dock` ist Appavia selbst, so hieß der Store bis 0.4, bis 0.17 dann Aurora. Deshalb heißt auch die Datei `dock/aurora.apk` noch so
- `familie/`: verschlüsselte Apps für die Familie, lesbar nur mit dem Familienschlüssel in Appavia (ab 0.23). Siehe [ANLEITUNG.md](ANLEITUNG.md#familien-apps)
- `verlauf.json`: was in früheren Versionen neu war. GitHub schreibt sie nach jeder Änderung neu (`.github/verlauf.py`)

## Felder in app.json
| Feld | Bedeutung |
|---|---|
| `name`, `kind` | Name und Art, zum Beispiel „Würfelspiel“ |
| `packageName`, `versionCode`, `versionName`, `minSdk` | genau wie in der APK |
| `apkUrl` | Beim Eintragen `https://raw.githubusercontent.com/DZElement/store-apps/main/<id>/<id>-<versionCode>.apk`, am Release (dorthin stellt GitHub um) `https://github.com/DZElement/store-apps/releases/download/<id>-<versionCode>/<id>-<versionCode>.apk` |
| `size` | Größe der APK in Byte |
| `sha256`, `certSha256` | Prüfsumme der APK und des Signaturzertifikats, 64 Zeichen ohne Doppelpunkte |
| `news` | Liste der Neuerungen |
| `icon`, `image`, `screenshots` | Dateinamen im selben Ordner, `screenshots` ist eine Liste |
| `variant` | freiwillig, zum Beispiel `-lite`: Updates nur, wenn der installierte `versionName` so endet |
| `description` | Beschreibung auf der Produktseite |
| `wip` | freiwillig, `true`: Die App steht ganz unten im Bereich „Heavy Work in Progress“ (ab Appavia 0.16, ältere Versionen zeigen sie als normale App) |
| `testen` | freiwillig, statt `apkUrl`, `size`, `sha256`, `certSha256` und `news`: Die App gibt es nur als Testversion im Play Store. `title`, `steps` (je `text`, dazu freiwillig `button` und `url`) und `description` zeigt Appavia ab 0.25, ältere Versionen nur die normale `description` |

Ohne `apkUrl`, `size`, `sha256` und `certSha256` zeigt Appavia die App als „Bald“ an. Stimmt eine Angabe nicht mit der APK überein, installiert Appavia sie nicht.
