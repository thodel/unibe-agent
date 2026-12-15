#!/usr/bin/env python3
"""Skill-Katalog aus DHBern/unibe-openhands spiegeln (einzige Quelle der Skills).

    python3 scripts/sync_katalog.py

Skills werden NICHT mehr hier gepflegt, sondern in https://github.com/DHBern/unibe-openhands
(skills/<name>/, gebaut mit dessen scripts/build_skills.py). Dieses Skript holt von dort
skills/index.json, alle Skill-Zips und die Programm-Zips, prüft jede SHA-256 gegen den
Katalog, legt sie hier unter skills/ bzw. addons/ ab und setzt die Tabellen in index.html.
So bleiben https://thodel.github.io/unibe-agent/skills/index.json (für `unibe-agent skill install`)
und die Download-Links der Anleitung gültig, mit Byte für Byte denselben Dateien.
Nach jeder Änderung im Quell-Repo ausführen und skills/, addons/ und index.html committen.
"""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_skills import render, render_programs  # noqa: E402

SOURCE = "https://raw.githubusercontent.com/DHBern/unibe-openhands/main/skills/index.json"
ROOT = Path(__file__).resolve().parent.parent
SKILLS, ADDONS = ROOT / "skills", ROOT / "addons"


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def get(entry: dict, dest: Path) -> None:
    url = urllib.request.urljoin(SOURCE, entry["zip"])
    data = fetch(url)
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["sha256"]:
        raise SystemExit(f"{url}: SHA-256 {digest[:12]} passt nicht zum Katalog {entry['sha256'][:12]}")
    dest.write_bytes(data)
    print(f"{dest.relative_to(ROOT)}  {digest[:12]}  {len(data)} B")


def main() -> None:
    cat = json.loads(fetch(SOURCE))
    keep = set()
    for e in cat["skills"]:
        get(e, SKILLS / e["zip"])
        keep.add(e["zip"])
    for p in cat.get("programs", []):
        name = p["zip"].rsplit("/", 1)[-1]
        get(p, ADDONS / name)
        keep.add(name)
    for old in list(SKILLS.glob("*.zip")) + list(ADDONS.glob("*.zip")):
        if old.name not in keep:
            old.unlink()
            print(f"entfernt: {old.relative_to(ROOT)}")
    (SKILLS / "index.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
    render(cat["skills"])
    render_programs(cat.get("programs", []))


if __name__ == "__main__":
    main()
