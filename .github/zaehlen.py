"""Läuft in zaehlen.yml, damit GitHub die Downloads aller öffentlichen Apps mitzählt (nur die Anzahl, nicht wer).

ablegen: Liegt die APK einer App als Datei auf main, kommt sie zusätzlich an ein Release, und apkUrl zeigt danach dorthin.
zahlen DATEI: schreibt eine Übersicht der Downloads.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = "DZElement/store-apps"
ROH = f"https://raw.githubusercontent.com/{REPO}/main/"


def gh(*was):
    return subprocess.run(["gh", *was], check=True, capture_output=True, text=True).stdout


def releases():
    alle, seite = {}, 1
    while True:
        teil = json.loads(gh("api", f"repos/{REPO}/releases?per_page=100&page={seite}"))
        alle.update({r["tag_name"]: r["assets"] for r in teil})
        if len(teil) < 100:
            return alle
        seite += 1


def apps():
    return [(i, json.loads(Path(i, "app.json").read_text("utf-8"))) for i in json.loads(Path("apps.json").read_text())["apps"]
            if re.fullmatch(r"[a-z0-9-]{1,40}", i) and Path(i, "app.json").is_file()]


def familie():
    """Familien-Apps sind verschlüsselt, lesbar ist hier nur Ordner und versionCode."""
    datei = Path("familie/index.json")
    return [(a["id"], {"name": a["id"], "versionName": a["version"], "versionCode": a["version"]}) for a in json.loads(datei.read_text())["apps"]] if datei.is_file() else []


def summe(assets, datei):
    """Prüfsumme laut GitHub. Die Datei dafür zu laden, würde als Download zählen."""
    return next((a.get("digest") for a in assets if a["name"] == datei and a["state"] == "uploaded"), None)


def ablegen():
    """Ist etwas nicht in Ordnung, bleibt apkUrl, wie sie ist: Die App lädt dann weiter wie bisher, nur ungezählt."""
    da, fehler = releases(), False
    for app, a in apps():
        alt = a.get("apkUrl", "")
        if not alt.startswith(ROH):
            continue
        name = f"{app}-{int(a['versionCode'])}"
        soll, apk = "sha256:" + a["sha256"].lower(), Path(app, f"{name}.apk")
        if name not in da:
            if alt != f"{ROH}{app}/{name}.apk" or not apk.is_file() or "sha256:" + hashlib.sha256(apk.read_bytes()).hexdigest() != soll:
                print(f"::error::{name}: apkUrl, Datei und Prüfsumme passen nicht zusammen.")
                fehler = True
                continue
            gh("release", "create", name, str(apk), "--repo", REPO, "--target", "main", "--latest=false",
               "--title", f"{a['name']} {a['versionCode']}", "--notes", "Kommt über Appavia aufs Handy.")
            da[name] = json.loads(gh("api", f"repos/{REPO}/releases/tags/{name}"))["assets"]
        if summe(da[name], f"{name}.apk") != soll:
            print(f"::error::{name}: Am Release liegt eine andere Datei als im Store. Eine geänderte APK braucht einen höheren versionCode.")
            fehler = True
            continue
        datei = Path(app, "app.json")
        datei.write_text(datei.read_text("utf-8").replace(alt, f"https://github.com/{REPO}/releases/download/{name}/{name}.apk"), "utf-8")
        print(f"{name}: wird gezählt")
    return fehler


def zahlen(ziel):
    da = releases()
    zeilen, einzeln = [], []
    for app, a in apps() + familie():
        je = {}
        for tag, assets in da.items():
            t = re.fullmatch(re.escape(app) + r"-(\d+)(-f)?", tag)
            if t:
                je[int(t[1])] = je.get(int(t[1]), 0) + sum(x["download_count"] for x in assets if x["name"].endswith((".apk", ".bin")))
        jetzt = je.get(a["versionCode"])
        zeilen.append(f"| {a['name']} | {a['versionName']} | {'–' if jetzt is None else jetzt} | {sum(je.values())} | {len(je)} |")
        if je:
            letzte = sorted(je, reverse=True)[:15]
            einzeln += ["", f"**{a['name']}**", "", "| versionCode | Downloads |", "|---|---|", *(f"| {c} | {je[c]} |" for c in letzte)]
    stand = datetime.now(ZoneInfo("Europe/Berlin")).strftime("%d.%m.%Y, %H:%M Uhr")
    Path(ziel).write_text("\n".join([
        "# Downloads", "", f"Stand: {stand}. Wird jeden Tag und nach jeder neuen Version erneuert.", "",
        "| App | Version | Downloads dieser Version | Alle gezählten | Gezählte Versionen |", "|---|---|---|---|---|", *zeilen, "",
        "- Updates zählen mit. Wer oft aktualisiert, steckt also mehrmals in „Alle gezählten“.",
        "- Auch Prüfungen beim Veröffentlichen zählen, bei älteren Versionen meist zwei bis drei je Version.",
        "- Bei Appavia zählen nur Updates und das Laden in Appavia selbst, nicht der Download-Link aus der Einladung.",
        "- GitHub zählt nur die Anzahl. Wer lädt, ist nicht zu sehen.", "", "## Die letzten Versionen", *einzeln, ""]), "utf-8")


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent.parent)
    if sys.argv[1] == "ablegen":
        sys.exit(ablegen())
    zahlen(sys.argv[2])
