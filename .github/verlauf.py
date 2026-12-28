"""Läuft in verlauf.yml: sammelt aus dem Git-Verlauf, was in früheren Versionen neu war, und schreibt es in verlauf.json."""
import json
import subprocess

GRENZE = 25  # Versionen je App
# Nachträglich geänderte Texte. Sie gelten statt der Fassung aus dem Git-Verlauf
ERSATZ = {
    ("miautokorrekt", 51): ["Vorbereitet für Strg+Shift+Y in Samsung DeX"],
}


def git(*was):
    return subprocess.run(["git", *was], check=True, capture_output=True, text=True).stdout


def versionen(app):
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
    for code in alle:
        alle[code]["news"] = ERSATZ.get((app, code), alle[code]["news"])
    return [{"versionCode": c, **alle[c]} for c in sorted(alle, reverse=True)][:GRENZE]


apps = json.load(open("apps.json"))["apps"]
with open("verlauf.json", "w") as f:
    json.dump({app: versionen(app) for app in apps}, f, ensure_ascii=False, indent=1)
    f.write("\n")
