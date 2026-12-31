#!/usr/bin/env python3
"""Stellt eine App in den privaten Bereich von Appavia. Anleitung: ANLEITUNG.md, "Private Apps".

    python3 privat/einstellen.py ORDNER --hoch         prüfen, verschlüsseln und veröffentlichen
    python3 privat/einstellen.py ORDNER                dasselbe ohne Veröffentlichen
    python3 privat/einstellen.py --weg KENNUNG --hoch  App entfernen

ORDNER liegt im privaten Repo der App, nie in diesem, und enthält app.json und die dort genannten Bilder. Das Feld "apk"
nennt die APK, vom Ordner aus gesehen. Fehlt es, muss genau eine .apk im Ordner liegen. Paketname, Version und
Mindest-Android liest das Werkzeug aus der APK und trägt sie in app.json ein.
Braucht: pip install cryptography pillow pyaxmlparser
"""
import base64, hashlib, io, json, logging, re, secrets, subprocess, sys, time
import urllib.request
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from PIL import Image
from pyaxmlparser import APK

HIER = Path(__file__).resolve().parent
QUELLE = "https://raw.githubusercontent.com/DZElement/store-apps/main/privat/"
BLOCK = 1 << 20


def verschluessle(daten, codes):
    """Aufbau siehe Siegel.java im Repo aurora."""
    einmal = ec.generate_private_key(ec.SECP256R1())
    punkt = einmal.public_key().public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    schluessel = secrets.token_bytes(32)
    aus = [b"AUR1", bytes([len(codes)]), punkt]
    for code in codes:
        roh = base64.urlsafe_b64decode(code + "=" * (-len(code) % 4))
        geheim = einmal.exchange(ec.ECDH(), ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), roh))
        huelle = hashlib.sha256(b"aurora-privat" + geheim + punkt + roh).digest()
        aus.append(AESGCM(huelle).encrypt(bytes(12), schluessel, None))
    g = AESGCM(schluessel)
    anzahl = max(1, -(-len(daten) // BLOCK))
    for i in range(anzahl):
        nonce = bytes(7) + i.to_bytes(4, "big") + bytes([i == anzahl - 1])
        aus.append(g.encrypt(nonce, daten[i * BLOCK:(i + 1) * BLOCK], None))
    return b"".join(aus)


def als_text(pfad, kante, art):
    """Bilder stecken mit in der verschlüsselten Beschreibung, damit auch sie niemand sieht."""
    b = Image.open(pfad)
    b.thumbnail((kante, kante))
    o = io.BytesIO()
    if art == "png":
        b.save(o, "PNG")
    else:
        b.convert("RGB").save(o, "JPEG", quality=82)
    return f"data:image/{art};base64," + base64.b64encode(o.getvalue()).decode()


def index(aendern):
    datei = HIER / "index.json"
    ids = set(json.loads(datei.read_text())["apps"])
    aendern(ids)
    datei.write_text(json.dumps({"apps": sorted(ids)}) + "\n")


def git(*was, pruefe=True):
    return subprocess.run(["git", "-C", str(HIER.parent), *was], check=pruefe, capture_output=True, text=True)


def auf_stand():
    """Vor dem Veröffentlichen: nichts Fremdes mitnehmen und auf dem neuesten Stand anfangen."""
    if git("status", "--porcelain").stdout.strip():
        sys.exit("In store-apps liegen noch andere Änderungen. Räum sie erst auf.")
    if git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip() != "main":
        sys.exit("store-apps steht nicht auf dem Branch main.")
    git("pull", "--ff-only", "origin", "main")


def hoch(kennung):
    """Commit mit neutralem Text, damit der öffentliche Verlauf nichts verrät."""
    git("add", "-A", "privat")
    if not git("status", "--porcelain").stdout.strip():
        return print("Es gab nichts zu ändern.")
    git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-m", "Privater Bereich aktualisiert")
    for versuch in range(4):
        if git("push", "origin", "main", pruefe=False).returncode == 0:
            break
        time.sleep(3)
        git("fetch", "origin", "main")
        if git("rebase", "origin/main", pruefe=False).returncode:
            git("rebase", "--abort", pruefe=False)
            git("reset", "--hard", "origin/main")
            sys.exit("Gleichzeitig hat ein anderer Chat etwas Privates geändert. Ruf das Werkzeug noch einmal auf.")
    else:
        sys.exit("Der Push klappt nicht. Fehlt diesem Projekt der Zugriff auf DZElement/store-apps?")
    stand = git("rev-parse", "HEAD").stdout.strip()
    for name in [f"{kennung}.bin", *[p.name for p in HIER.glob(kennung + "-*.bin")]]:
        if not (HIER / name).exists():
            continue
        with urllib.request.urlopen(QUELLE.replace("/main/", f"/{stand}/") + name) as antwort:
            if antwort.read() != (HIER / name).read_bytes():
                sys.exit("Öffentlich liegt etwas anderes als hier. Prüf den letzten Commit.")
    print("Veröffentlicht. Appavia zeigt es innerhalb einer Minute an, wenn der Bereich offen ist.")


def merke_verlauf(ordner, a):
    """Frühere Neuigkeiten, neueste zuerst. Sie stehen in verlauf.json im privaten Repo und kommen nur verschlüsselt hierher."""
    datei = ordner / "verlauf.json"
    alt = json.loads(datei.read_text()) if datei.exists() else []
    gleich = next((v for v in alt if v["versionCode"] == a["versionCode"]), {})
    jetzt = {"versionCode": a["versionCode"], "versionName": a["versionName"], "date": gleich.get("date", time.strftime("%Y-%m-%d")), "news": a.get("news", [])}
    neu = sorted([jetzt, *(v for v in alt if v is not gleich)], key=lambda v: -v["versionCode"])[:25]
    datei.write_text(json.dumps(neu, ensure_ascii=False, indent=1) + "\n")
    return neu


def lies_app(ordner, grenze):
    """Liest app.json und die APK, prüft beides und trägt Paketname, Version und Zertifikat in app.json ein. Auch familie/einstellen.py nutzt das."""
    a = json.loads((ordner / "app.json").read_text())
    apks = [ordner / a["apk"]] if a.get("apk") else list(ordner.glob("*.apk"))
    if len(apks) != 1 or not apks[0].is_file():
        sys.exit("APK nicht gefunden. Nenn sie in app.json im Feld apk oder leg genau eine .apk in den Ordner.")
    apk = apks[0].read_bytes()
    if len(apk) > grenze:
        sys.exit(f"Die APK ist zu groß für dieses Repo (höchstens {grenze // 10**6} MB). Frag im Store-Chat.")
    if not a.get("name"):
        sys.exit("In app.json fehlt der Name.")
    logging.disable(logging.CRITICAL)
    drin = APK(str(apks[0]))
    zert = [hashlib.sha256(z).hexdigest() for z in drin.get_certificates_der_v3() or drin.get_certificates_der_v2()]
    if len(zert) != 1:
        sys.exit("Die APK ist nicht signiert. Unsignierte Apps lassen sich nicht installieren.")
    if a.get("packageName", drin.package) != drin.package or a.get("certSha256", zert[0]).lower() != zert[0]:
        sys.exit("Paketname oder Zertifikat sind anders als bisher. Android würde das Update ablehnen. Hör auf und frag den Besitzer.")
    if int(drin.version_code) < int(a.get("versionCode", 0)):
        sys.exit("Der versionCode ist kleiner als bei der vorigen Version.")
    a.update(packageName=drin.package, certSha256=zert[0], versionCode=int(drin.version_code), versionName=drin.version_name,
             minSdk=int(drin.get_min_sdk_version() or 1))
    (ordner / "app.json").write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n")
    a.pop("apk", None)
    return a, apk


def main():
    veroeffentlichen = "--hoch" in sys.argv
    if veroeffentlichen:
        sys.argv.remove("--hoch")
        auf_stand()
    if len(sys.argv) == 3 and sys.argv[1] == "--weg":
        kennung = sys.argv[2]
        if not re.fullmatch("[0-9a-f]{16}", kennung):
            sys.exit("Das ist keine Kennung.")
        for alt in HIER.glob(kennung + "*.bin"):
            alt.unlink()
        index(lambda ids: ids.discard(kennung))
        print("Entfernt.")
        return hoch(kennung) if veroeffentlichen else None
    if len(sys.argv) != 2 or sys.argv[1].startswith("--"):
        sys.exit(__doc__)
    ordner = Path(sys.argv[1]).resolve()
    if HIER.parent in [ordner, *ordner.parents]:
        sys.exit("Der Ordner liegt im öffentlichen Repo. Leg ihn außerhalb ab, sonst wird die App sichtbar.")
    codes = json.loads((HIER / "handys.json").read_text())["codes"]
    if not all(re.fullmatch("[A-Za-z0-9_-]{87}", c) for c in codes):
        sys.exit("In privat/handys.json steht ein beschädigter Code. Ein Code hat 87 Zeichen.")
    if not codes:
        sys.exit("In privat/handys.json steht noch kein Code. Der Besitzer bekommt ihn in Appavia im privaten Bereich.")
    a, apk = lies_app(ordner, 95 * 10**6)
    a["history"] = merke_verlauf(ordner, a)

    merker = ordner / "aurora-kennung.txt"
    kennung = merker.read_text().strip() if merker.exists() else secrets.token_hex(8)
    if not re.fullmatch("[0-9a-f]{16}", kennung):
        sys.exit("aurora-kennung.txt ist beschädigt.")
    datei = f"{kennung}-{secrets.token_hex(4)}.bin"
    a.update(size=len(apk), sha256=hashlib.sha256(apk).hexdigest(), apkUrl=QUELLE + datei)
    if a.get("icon"):
        a["icon"] = als_text(ordner / a["icon"], 256, "png")
    if a.get("image"):
        a["image"] = als_text(ordner / a["image"], 1000, "jpeg")
    a["screenshots"] = [als_text(ordner / s, 1200, "jpeg") for s in a.get("screenshots", [])[:6]]

    apk_zu, app_zu = verschluessle(apk, codes), verschluessle(json.dumps(a, ensure_ascii=False).encode(), codes)
    for alt in HIER.glob(kennung + "-*.bin"):
        alt.unlink()
    (HIER / datei).write_bytes(apk_zu)
    (HIER / f"{kennung}.bin").write_bytes(app_zu)
    index(lambda ids: ids.add(kennung))
    merker.write_text(kennung + "\n")
    print(f"Version {a['versionName']} verschlüsselt. Check {ordner.name}/ im privaten Repo der App ein, auch aurora-kennung.txt und verlauf.json.")
    if veroeffentlichen:
        hoch(kennung)


if __name__ == "__main__":
    main()
