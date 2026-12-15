#!/usr/bin/env python3
"""Nur noch Hilfsfunktionen (Tabellen in index.html) für scripts/sync_katalog.py.

Früher: Skills für die Website packen: skills/<name>.zip und skills/index.json.

    python3 scripts/build_skills.py

Jeder Ordner skills/<name>/ mit einer SKILL.md wird zu skills/<name>.zip
(feste Zeitstempel und Reihenfolge: gleicher Inhalt, gleiche Prüfsumme).
index.json ist der Katalog, den `unibe-agent skill install` liest:
Name, Beschreibung, Fassung (Datum, an dem sich das Zip zuletzt geändert hat), Zip, SHA-256.
Nach jeder Änderung an einem Skill ausführen und Zip + index.json mit committen.

Programme (Erweiterungen wie live-notes, `unibe-agent addon install`) stehen in derselben
index.json unter `programs`. Ihr Zip wird nicht hier gebaut, sondern im Repo des Programms
(live-notes: scripts/build_dist.py) und mit einer Beschreibung addons/<name>.json hierher gelegt:
{"name", "version", "zip", "platform", "description"}. Prüfsumme und Grösse rechnet dieses Skript.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ADDONS = ROOT / "addons"
SKIP = {".DS_Store", "__pycache__"}


def frontmatter(md: Path) -> dict:
    m = re.match(r"^---\n(.*?)\n---", md.read_text(), re.S)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        k, _, v = line.partition(":")
        if v:
            out[k.strip()] = v.strip().strip("\"'")
    return out


def previous() -> dict:
    try:
        return {e["name"]: e for e in json.loads((SKILLS / "index.json").read_text())["skills"]}
    except (OSError, ValueError, KeyError):
        return {}


def pack(d: Path) -> Path:
    out = SKILLS / f"{d.name}.zip"
    files = sorted(p for p in d.rglob("*") if p.is_file() and not SKIP & set(p.parts))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            info = zipfile.ZipInfo(str(p.relative_to(SKILLS)), date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = (0o755 if p.stat().st_mode & 0o111 else 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, p.read_bytes())
    return out


def main() -> None:
    raise SystemExit("Skills werden in DHBern/unibe-openhands gepflegt. Katalog hier mit "
                     "scripts/sync_katalog.py spiegeln.")


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render(entries: list[dict]) -> None:
    """Liste in index.html zwischen <!-- skills:start --> und <!-- skills:end --> setzen."""
    page = ROOT / "index.html"
    html = page.read_text()
    start, end = "<!-- skills:start -->", "<!-- skills:end -->"
    rows = "\n".join(
        f'    <tr><td><strong>{esc(e["name"])}</strong><br><small>Stand {esc(e["version"])}</small></td>'
        f'<td>{esc(e["description"])}</td>'
        f'<td><a href="skills/{esc(e["zip"])}" download>{esc(e["zip"])}</a> ({e["size"] // 1024} KB)<br>'
        f'<code>unibe-agent skill install {esc(e["name"])}</code></td></tr>'
        for e in entries)
    block = (f'{start}\n<div class="table-wrap">\n<table>\n'
             f'  <thead><tr><th>Skill</th><th>Was er kann</th><th>Laden</th></tr></thead>\n'
             f'  <tbody>\n{rows}\n  </tbody>\n</table>\n</div>\n{end}')
    a, b = html.index(start), html.index(end) + len(end)
    page.write_text(html[:a] + block + html[b:])


def render_programs(programs: list[dict]) -> None:
    """Liste in index.html zwischen <!-- programs:start --> und <!-- programs:end --> setzen."""
    page = ROOT / "index.html"
    html = page.read_text()
    start, end = "<!-- programs:start -->", "<!-- programs:end -->"
    rows = "\n".join(
        f'    <tr><td><strong>{esc(p["name"])}</strong><br><small>Fassung {esc(p["version"])}</small></td>'
        f'<td>{esc(p["description"])}<br><small>{esc(p["platform"])}</small></td>'
        f'<td><code>unibe-agent addon install {esc(p["name"])}</code><br>'
        f'<small>Paket: <a href="addons/{esc(p["zip"].rsplit("/", 1)[-1])}">{esc(p["zip"].rsplit("/", 1)[-1])}</a> '
        f'({p["size"] / 1e6:.1f} MB), SHA-256 <code>{p["sha256"][:12]}…</code></small></td></tr>'
        for p in programs)
    block = (f'{start}\n<div class="table-wrap">\n<table>\n'
             f'  <thead><tr><th>Programm</th><th>Was es kann</th><th>Installieren</th></tr></thead>\n'
             f'  <tbody>\n{rows}\n  </tbody>\n</table>\n</div>\n{end}')
    a, b = html.index(start), html.index(end) + len(end)
    page.write_text(html[:a] + block + html[b:])


if __name__ == "__main__":
    main()
