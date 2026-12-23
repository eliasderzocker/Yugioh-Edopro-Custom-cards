#!/usr/bin/env python3
"""Baut aus src/jjk.toml die Dateien für EDOPro.

  expansions/jjk_cards.cdb   Kartendatenbank
  expansions/strings.conf    Name des Archetyps und der Zählmarke
  jjk_cards.zip              Alles zum Entpacken in den ProjectIgnis-Ordner

Aufruf:  python3 tools/build.py      (Python 3.11 oder neuer, keine Zusatzpakete)
"""
import sqlite3
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "expansions"

TYPES = dict(monster=0x1, spell=0x2, trap=0x4, normal=0x10, effect=0x20, fusion=0x40, token=0x4000,
             quickplay=0x10000, continuous=0x20000, equip=0x40000, field=0x80000, counter=0x100000,
             xyz=0x800000, link=0x4000000)
ATTRIBUTES = dict(earth=0x1, water=0x2, fire=0x4, wind=0x8, light=0x10, dark=0x20, divine=0x40)
RACES = dict(warrior=0x1, spellcaster=0x2, fairy=0x4, fiend=0x8, zombie=0x10)
ARROWS = {"bottom-left": 0x1, "bottom": 0x2, "bottom-right": 0x4, "left": 0x8, "right": 0x20,
          "top-left": 0x40, "top": 0x80, "top-right": 0x100}
SCOPE_CUSTOM = 0x20


def flags(table, text):
    return sum(table[word] for word in (text or "").split())


def rows(card, sets):
    level = card.get("link-rating") or card.get("rank") or card.get("level") or 0
    defense = flags(ARROWS, card["link-arrows"]) if "link-arrows" in card else card.get("def", 0)
    setcode = 0
    for name in card.get("set", "").split():
        setcode = setcode << 16 | sets[name]["code"]
    data = (card["id"], SCOPE_CUSTOM, 0, setcode, flags(TYPES, card["type"]), card.get("atk", 0), defense, level,
            flags(RACES, card.get("race")), flags(ATTRIBUTES, card.get("attribute")), 0)
    strings = card.get("strings", [])
    text = (card["id"], card["name"], (card.get("effect") or card["flavor-text"]).strip(),
            *strings, *[""] * (16 - len(strings)))
    return data, text


def main():
    src = tomllib.loads((ROOT / "src/jjk.toml").read_text("utf-8"))
    cards = sorted(src["card"], key=lambda c: c["id"])

    cdb = EXP / "jjk_cards.cdb"
    cdb.unlink(missing_ok=True)
    db = sqlite3.connect(cdb)
    number = "{} INTEGER NOT NULL DEFAULT 0"
    string = "{} TEXT NOT NULL DEFAULT ''"
    db.execute("CREATE TABLE datas (id INTEGER PRIMARY KEY, " + ", ".join(
        number.format(c) for c in "ot alias setcode type atk def level race attribute category".split()) + ")")
    db.execute("CREATE TABLE texts (id INTEGER PRIMARY KEY, " + ", ".join(
        string.format(c) for c in ["name", "desc"] + [f"str{i}" for i in range(1, 17)]) + ")")
    for card in cards:
        data, text = rows(card, src["set"])
        db.execute(f"INSERT INTO datas VALUES ({','.join('?' * len(data))})", data)
        db.execute(f"INSERT INTO texts VALUES ({','.join('?' * len(text))})", text)
    db.commit()
    db.close()

    lines = [f"!setname {s['code']:#x} {s['name']}" for s in src["set"].values()]
    lines += [f"!counter {c['code']:#x} {c['name']}" for c in src["counter"].values()]
    (EXP / "strings.conf").write_text("\n".join(lines) + "\n", "utf-8")

    missing = [f"{c['id']} {c['name']}: {kind}" for c in cards for kind, ok in (
        ("Bild fehlt", any((EXP / f"pics/{c['id']}.{ext}").exists() for ext in ("png", "jpg"))),
        ("Script fehlt", "normal" in c["type"] or (EXP / f"script/c{c['id']}.lua").exists())) if not ok]

    with zipfile.ZipFile(ROOT / "jjk_cards.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for folder in (EXP, ROOT / "deck"):
            for f in sorted(folder.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(ROOT).as_posix())
    print(f"{len(cards)} Karten gebaut -> expansions/, jjk_cards.zip")
    if missing:
        raise SystemExit("\n".join(missing))


if __name__ == "__main__":
    main()
