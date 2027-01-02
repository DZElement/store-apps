#!/usr/bin/env python3
"""Stellt eine App für die Familie in Appavia ein. Anleitung: ANLEITUNG.md, "Familien-Apps".

    python3 familie/einstellen.py ORDNER --hoch   prüfen, verschlüsseln und veröffentlichen
    python3 familie/einstellen.py ORDNER          dasselbe ohne Veröffentlichen
    python3 familie/einstellen.py --weg ID --hoch App entfernen
    python3 familie/einstellen.py --vorbereiten ID ORDNER  ORDNER mit den bisherigen Texten, Bildern und Neuigkeiten anlegen

ORDNER liegt im privaten Repo der App, nie in diesem, und enthält app.json (mit "id") und die dort genannten Bilder.
Lag die App bisher offen in diesem Repo, nimmt das Werkzeug sie dabei aus dem offenen Teil heraus.
Braucht: pip install cryptography pillow pyaxmlparser
"""
import base64
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
spec = importlib.util.spec_from_file_location("privat_einstellen", REPO / "privat" / "einstellen.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
NAME = "DZElement/store-apps"
OFFEN = "dc5ab43"  # letzter Stand, in dem alle Apps offen lagen
GRENZE = 100 * 2**20 - 10**5  # mehr nimmt GitHub im Branch nicht an


def lies_index():
    return json.loads((HIER / "index.json").read_text())


def schreibe_index(x):
    """Danach bleibt nur liegen, was noch in der Liste steht."""
    (HIER / "index.json").write_text(json.dumps(x, indent=1) + "\n")
    da = {n for a in x["apps"] for n in [a["info"], *a["bilder"]]}
    for datei in HIER.glob("*.bin"):
        if datei.stem not in da:
            datei.unlink()


def lege(code, klar):
    """Der Name hängt vom Inhalt ab, damit Appavia nur lädt, was sich geändert hat."""
    name = hashlib.sha256(code.encode() + klar).hexdigest()[:16]
    if not (HIER / f"{name}.bin").exists():
        (HIER / f"{name}.bin").write_bytes(p.verschluessle(klar, [code]))
    return name


def bild(code, pfad, kante, art):
    return lege(code, base64.b64decode(p.als_text(pfad, kante, art).split(",", 1)[1]))


def digest(tag):
    """Prüfsumme der Datei am Release, ohne sie zu laden, denn jeder Abruf zählt als Download. None, wenn es das Release nicht gibt."""
    e = subprocess.run(["gh", "api", f"repos/{NAME}/releases/tags/{tag}"], capture_output=True, text=True)
    if e.returncode:
        if "404" in e.stderr + e.stdout:
            return None
        sys.exit("GitHub antwortet nicht: " + e.stderr.strip())
    return next((a["digest"] for a in json.loads(e.stdout)["assets"] if a["name"] == f"{tag}.bin"), "")


def ans_release(tag, daten):
    """Ein Branch nur mit dieser Datei. GitHub macht daraus ein Release und löscht den Branch (.github/familie-apk.sh)."""
    with tempfile.TemporaryDirectory() as t:
        datei = Path(t, "a.bin")
        datei.write_bytes(daten)
        umgebung = {**os.environ, "GIT_INDEX_FILE": str(Path(t, "index"))}

        def git(*was):
            return subprocess.run(["git", "-C", str(REPO), "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", *was], check=True, capture_output=True, text=True, env=umgebung).stdout.strip()
        git("read-tree", "HEAD")
        git("update-index", "--add", "--cacheinfo", f"100644,{git('hash-object', '-w', str(datei))},{tag}.bin")
        commit = git("commit-tree", git("write-tree"), "-p", "HEAD", "-m", tag)
        git("push", "origin", f"{commit}:refs/heads/familie/{tag}")
    print("Hochgeladen, GitHub legt das Release an …")
    for _ in range(30):
        time.sleep(10)
        d = digest(tag)
        if d is not None:
            return d
    sys.exit('Es kam kein Release. Der Grund steht auf GitHub unter "Actions" im Lauf "Familien-APK".')


def aus_offenem_teil(kennung):
    """Nimmt die App aus der offenen Liste. Andere Dateien im Ordner bleiben, vielleicht braucht sie die App noch."""
    liste = json.loads((REPO / "apps.json").read_text())
    if kennung not in liste["apps"]:
        return
    ordner = REPO / kennung
    a = json.loads((ordner / "app.json").read_text())
    for name in ["app.json", a.get("icon"), a.get("image"), *a.get("screenshots", []), *[f.name for f in ordner.glob("*.apk")]]:
        if name:
            (ordner / name).unlink(missing_ok=True)
    liste["apps"].remove(kennung)
    (REPO / "apps.json").write_text(json.dumps(liste, indent=2) + "\n")


def vorbereiten(kennung, ordner):
    """Holt Texte, Bilder und frühere Neuigkeiten aus dem letzten offenen Stand."""
    def datei(pfad):
        e = subprocess.run(["git", "-C", str(REPO), "show", f"{OFFEN}:{pfad}"], capture_output=True)
        if e.returncode:
            sys.exit(f"{pfad} gibt es im alten Stand nicht. Klon das Repo ganz, ohne --depth.")
        return e.stdout
    if ordner.exists():
        sys.exit("Den Ordner gibt es schon.")
    a = json.loads(datei(f"{kennung}/app.json"))
    verlauf = json.loads(datei("verlauf.json")).get(kennung, [])
    ordner.mkdir(parents=True)
    for name in [a.get("icon"), a.get("image"), *a.get("screenshots", [])]:
        if name:
            (ordner / name).write_bytes(datei(f"{kennung}/{name}"))
    for feld in ["apkUrl", "size", "sha256"]:
        a.pop(feld, None)
    (ordner / "app.json").write_text(json.dumps({"id": kennung, **a}, ensure_ascii=False, indent=2) + "\n")
    (ordner / "verlauf.json").write_text(json.dumps(verlauf, ensure_ascii=False, indent=1) + "\n")
    print(f"Angelegt: {ordner}. Trag in app.json noch ein, wo die APK liegt (apk).")


def hoch(text):
    p.git("add", "-A")
    if not p.git("status", "--porcelain").stdout.strip():
        return print("Es gab nichts zu ändern.")
    p.git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-m", text)
    for _ in range(4):
        if p.git("push", "origin", "main", pruefe=False).returncode == 0:
            break
        time.sleep(3)
        p.git("fetch", "origin", "main")
        if p.git("rebase", "origin/main", pruefe=False).returncode:
            p.git("rebase", "--abort", pruefe=False)
            p.git("reset", "--hard", "origin/main")
            sys.exit("Gleichzeitig hat ein anderer Chat etwas geändert. Ruf das Werkzeug noch einmal auf.")
    else:
        sys.exit("Der Push klappt nicht. Fehlt diesem Projekt der Zugriff auf DZElement/store-apps?")
    stand = p.git("rev-parse", "HEAD").stdout.strip()
    with urllib.request.urlopen(f"https://raw.githubusercontent.com/{NAME}/{stand}/familie/index.json") as antwort:
        if antwort.read() != (HIER / "index.json").read_bytes():
            sys.exit("Öffentlich liegt etwas anderes als hier. Prüf den letzten Commit.")
    print("Veröffentlicht. Appavia zeigt es innerhalb einer Minute an.")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--vorbereiten":
        return vorbereiten(sys.argv[2], Path(sys.argv[3]).resolve())
    veroeffentlichen = "--hoch" in sys.argv
    if veroeffentlichen:
        sys.argv.remove("--hoch")
        p.auf_stand()
    x = lies_index()
    if veroeffentlichen and not x["umstellung"]:
        sys.exit("Noch nicht so weit: Erst müssen alle Familienhandys den Schlüssel haben. Stell die Version wie bisher ein (Schritt 1 und 2).")
    if len(sys.argv) == 3 and sys.argv[1] == "--weg":
        x["apps"] = [a for a in x["apps"] if a["id"] != sys.argv[2]]
        schreibe_index(x)
        print("Entfernt.")
        return hoch(f"{sys.argv[2]} entfernt") if veroeffentlichen else None
    if len(sys.argv) != 2 or sys.argv[1].startswith("--"):
        sys.exit(__doc__)
    ordner = Path(sys.argv[1]).resolve()
    if REPO in [ordner, *ordner.parents]:
        sys.exit("Der Ordner liegt im öffentlichen Repo. Leg ihn außerhalb ab.")
    kennung = json.loads((ordner / "app.json").read_text()).get("id", "")
    if not re.fullmatch("[a-z0-9-]{1,40}", kennung):
        sys.exit('In app.json fehlt "id", das ist der bisherige Ordnername in store-apps.')
    bisher = next((a for a in x["apps"] if a["id"] == kennung), None)
    offen = REPO / kennung / "app.json"
    if not bisher and not offen.exists():
        sys.exit("Die App ist neu. Lass sie über den Store-Chat aufnehmen.")
    a, apk = p.lies_app(ordner, GRENZE)
    if offen.exists():
        alt = json.loads(offen.read_text())
        if (alt["packageName"], alt["certSha256"].lower()) != (a["packageName"], a["certSha256"]) or a["versionCode"] < alt["versionCode"]:
            sys.exit("Paketname, Zertifikat oder versionCode passen nicht zur Version im Store. Hör auf und frag den Besitzer.")
        frueher = json.loads((REPO / "verlauf.json").read_text()).get(kennung)
        if frueher and not (ordner / "verlauf.json").exists():
            (ordner / "verlauf.json").write_text(json.dumps(frueher, ensure_ascii=False, indent=1) + "\n")
    if bisher and a["versionCode"] < bisher["version"]:
        sys.exit("Der versionCode ist kleiner als im Store.")

    code, tag = x["code"], f"{kennung}-{a['versionCode']}-f"
    a.pop("id")
    a["history"] = p.merke_verlauf(ordner, a)
    a.update(size=len(apk), sha256=hashlib.sha256(apk).hexdigest(), apkUrl=f"https://github.com/{NAME}/releases/download/{tag}/{tag}.bin")
    bilder = []
    for feld, kante, art in [("icon", 256, "png"), ("image", 1000, "jpeg")]:
        if a.get(feld):
            a[feld] = bild(code, ordner / a[feld], kante, art)
            bilder.append(a[feld])
    a["screenshots"] = [bild(code, ordner / s, 1200, "jpeg") for s in a.get("screenshots", [])[:6]]
    bilder += a["screenshots"]

    if veroeffentlichen:
        # familie.json merkt sich, welche APK am Release liegt, damit nur die Seite geändert werden kann
        merker = ordner / "familie.json"
        alt = json.loads(merker.read_text()) if merker.exists() else {}
        da = digest(tag)
        if da is None:
            zu = p.verschluessle(apk, [code])
            merker.write_text(json.dumps({"tag": tag, "sha256": a["sha256"], "digest": "sha256:" + hashlib.sha256(zu).hexdigest()}) + "\n")
            alt = json.loads(merker.read_text())
            da = ans_release(tag, zu)
        if (alt.get("tag"), alt.get("sha256"), alt.get("digest")) != (tag, a["sha256"], da):
            sys.exit(f"Am Release {tag} liegt eine andere Datei. Eine geänderte APK braucht einen höheren versionCode.")

    eintrag = {"id": kennung, "version": a["versionCode"], "info": lege(code, json.dumps(a, ensure_ascii=False, sort_keys=True).encode()), "bilder": bilder}
    x["apps"] = [eintrag if b["id"] == kennung else b for b in x["apps"]] if bisher else [*x["apps"], eintrag]
    x["apps"].sort(key=lambda b: x["reihe"].index(b["id"]) if b["id"] in x["reihe"] else len(x["reihe"]))  # so stehen sie in Appavia
    schreibe_index(x)
    aus_offenem_teil(kennung)
    print(f"Version {a['versionName']} verschlüsselt. Check den Ordner im privaten Repo der App ein, auch verlauf.json und familie.json.")
    if veroeffentlichen:
        hoch(f"{kennung} {a['versionCode']}")


if __name__ == "__main__":
    main()
