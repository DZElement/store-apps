#!/usr/bin/env python3
"""Stellt eine App in den privaten Bereich von Aurora. Anleitung: ANLEITUNG.md, "Private Apps".

    python3 privat/einstellen.py ORDNER            einstellen oder aktualisieren
    python3 privat/einstellen.py --weg KENNUNG     entfernen

ORDNER liegt außerhalb dieses Repos und enthält app.json, genau eine .apk und die in app.json genannten Bilder.
Braucht: pip install cryptography pillow
"""
import base64, hashlib, io, json, os, re, secrets, sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from PIL import Image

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


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--weg":
        kennung = sys.argv[2]
        if not re.fullmatch("[0-9a-f]{16}", kennung):
            sys.exit("Das ist keine Kennung.")
        for alt in HIER.glob(kennung + "*.bin"):
            alt.unlink()
        index(lambda ids: ids.discard(kennung))
        return print("Entfernt. Jetzt committen und pushen.")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ordner = Path(sys.argv[1]).resolve()
    if HIER.parent in [ordner, *ordner.parents]:
        sys.exit("Der Ordner liegt im öffentlichen Repo. Leg ihn außerhalb ab, sonst wird die App sichtbar.")
    codes = json.loads((HIER / "handys.json").read_text())["codes"]
    if not all(re.fullmatch("[A-Za-z0-9_-]{87}", c) for c in codes):
        sys.exit("In privat/handys.json steht ein beschädigter Code. Ein Code hat 87 Zeichen.")
    if not codes:
        sys.exit("In privat/handys.json steht noch kein Code. Der Besitzer bekommt ihn in Aurora im privaten Bereich.")
    apks = list(ordner.glob("*.apk"))
    if len(apks) != 1:
        sys.exit("Im Ordner muss genau eine .apk liegen.")
    apk = apks[0].read_bytes()
    if len(apk) > 95 * 10**6:
        sys.exit("Die APK ist zu groß für dieses Repo (höchstens 95 MB). Frag im Store-Chat.")
    a = json.loads((ordner / "app.json").read_text())
    fehlt = [f for f in ("name", "packageName", "versionCode", "versionName", "minSdk", "certSha256") if not a.get(f)]
    if fehlt:
        sys.exit("In app.json fehlt: " + ", ".join(fehlt))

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
    print(f"Fertig. Kennung {kennung} steht in {merker}, heb die Datei im privaten Repo der App auf.")
    print("Commit-Text ohne Namen der App, zum Beispiel: Privater Bereich aktualisiert")


if __name__ == "__main__":
    main()
