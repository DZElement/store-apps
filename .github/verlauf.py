"""Läuft in verlauf.yml: sammelt, was in früheren Versionen neu war, und schreibt es in verlauf.json.

Was schon in verlauf.json steht, bleibt. Aus dem Git-Verlauf kommen neue Versionen und nachgebesserte Texte dazu."""
import json
import subprocess

GRENZE = 25  # Versionen je App


def git(*was):
    return subprocess.run(["git", *was], check=True, capture_output=True, text=True).stdout


def versionen(app, bisher):
    """Neueste zuerst. Wird eine Version nachgebessert, zählt ihr letzter Text und der erste Tag."""
    datei, alle = f"{app}/app.json", {}
    for zeile in git("log", "--format=%H %cs", "--", datei).splitlines():
        commit, tag = zeile.split()
        try:
            a = json.loads(git("show", f"{commit}:{datei}"))
            code, eintrag = int(a["versionCode"]), {"versionName": a["versionName"], "date": tag, "news": [str(n) for n in a["news"]]}
        except (subprocess.CalledProcessError, ValueError, KeyError, TypeError):
            continue  # gelöscht oder unvollständig
        if code in alle:
            alle[code]["date"] = tag
        elif eintrag["news"]:
            alle[code] = eintrag
    for b in bisher:
        code = b["versionCode"]
        neu = alle.get(code, b)
        alle[code] = {"versionName": neu["versionName"], "date": min(b["date"], neu["date"]), "news": neu["news"]}
    return [{"versionCode": c, **alle[c]} for c in sorted(alle, reverse=True)][:GRENZE]


apps = json.load(open("apps.json"))["apps"]
try:
    bisher = json.load(open("verlauf.json"))
except FileNotFoundError:
    bisher = {}
with open("verlauf.json", "w") as f:
    json.dump({app: versionen(app, bisher.get(app, [])) for app in apps}, f, ensure_ascii=False, indent=1)
    f.write("\n")
