"""Minimal .elpx writer for eXeLearning 4.

Game iDevices are cloned from real reference components (ref/*.xml, taken from
eXeLearning's own test fixture) and only their data JSON, instructions and ids
are replaced, so the markup stays exactly what eXeLearning expects.
"""
from __future__ import annotations

import html
import json
import random
import re
import shutil
import string
import urllib.parse
import zipfile
from datetime import datetime
from pathlib import Path

from kk_msgs import KK

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "ref"
TEMPLATE = ROOT / "template"

_used: set[str] = set()


def new_id() -> str:
    """ODE id: YYYYMMDDHHmmss + 6 [A-Z0-9]."""
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    while True:
        i = stamp + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if i not in _used:
            _used.add(i)
            return i


def js_escape(s: str) -> str:
    """JavaScript escape() — some game fields are stored this way."""
    out = []
    for ch in s:
        o = ord(ch)
        if ch.isascii() and (ch.isalnum() or ch in "@*_+-./"):
            out.append(ch)
        elif o < 256:
            out.append("%%%02X" % o)
        else:
            out.append("%%u%04X" % o)
    return "".join(out)


def encrypt(s: str) -> str:
    """Inverse of $exeDevices...helpers.decrypt: XOR 146, then escape()."""
    return js_escape("".join(chr(ord(c) ^ 146) for c in s))


def cdata(s: str) -> str:
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def _decode_game(raw: str) -> dict:
    t = html.unescape(raw)
    if not t.startswith("{"):  # legacy XOR-146 "encryption"
        s = urllib.parse.unquote(t, encoding="latin-1")
        t = "".join(chr(ord(c) ^ 146) for c in s)
    return json.loads(t)


_DG = re.compile(r'(<div class="[\w-]+DataGame[^"]*"[^>]*>)(.*?)(</div>)', re.S)
_INSTR = re.compile(r'(<div class="[\w-]*-instructions[^"]*">)(.*?)(</div>)', re.S)


class Component:
    def __init__(self, type_: str, html_view: str, json_props: dict | None):
        self.type, self.html_view, self.json_props = type_, html_view, json_props
        self.id = new_id()


def text(body_html: str) -> Component:
    inner = f'<div class="exe-text">{body_html}</div>'
    view = (
        '<div class="exe-text-template"><div class="textIdeviceContent"><div class="exe-text-activity">'
        f'<div>{inner}<p class="clearfix"></p></div></div></div></div>'
    )
    c = Component("text", view, None)
    c.json_props = {
        "ideviceId": c.id, "textInfoDurationInput": "", "textInfoDurationTextInput": "Ұзақтығы",
        "textInfoParticipantsInput": "", "textInfoParticipantsTextInput": "Топтастыру",
        "textTextarea": inner, "textFeedbackInput": "Кері байланыс", "textFeedbackTextarea": "",
    }
    return c


def game(type_: str, data: dict, instructions: str = "", after_html: str | None = None,
         clue: str | None = None, clue_pct: int = 60, text_game: str | None = None) -> Component:
    """Clone ref/<type_>.xml, replace its game data. `data` is merged into the reference JSON."""
    ref = (REF / f"{type_}.xml").read_text(encoding="utf-8")
    view = re.search(r"<htmlView>(.*?)</htmlView>", ref, re.S).group(1).strip()
    if view.startswith("<![CDATA["):
        view = view[9:-3]
    m = _DG.search(view)
    d = _decode_game(m.group(2))
    old_id = re.search(r'data-id="([^"]+)"', view)
    old_ids = {x for x in (d.get("id"), old_id.group(1) if old_id else None) if x}

    c = Component(type_, "", None)
    d.update(data)
    d["id"] = c.id
    d["evaluation"], d["isScorm"], d["evaluationID"] = False, 0, ""
    d["author"] = d.get("author") and ""
    d["textAfter"] = ""
    if "msgs" in d:
        d["msgs"] = {**KK, **{k: KK.get(k, v) for k, v in d["msgs"].items()}}  # runtime also reads keys missing in the template
    if "itinerary" in d:
        d["itinerary"] = {
            "showClue": bool(clue), "clueGame": clue or "", "percentageClue": clue_pct,
            "showCodeAccess": False, "codeAccess": "", "messageCodeAccess": "",
        }

    raw_json = json.dumps(d, ensure_ascii=False)
    encrypted = not html.unescape(m.group(2)).startswith("{")
    payload = encrypt(raw_json) if encrypted else html.escape(raw_json, quote=False)
    view = view[: m.start()] + m.group(1) + payload + m.group(3) + view[m.end():]
    # instructions shown above the game (first *-instructions div)
    if _INSTR.search(view):
        view = _INSTR.sub(lambda mm: mm.group(1) + instructions + mm.group(3), view, count=1)
    # padlock: success text
    view = re.sub(r'(<div class="candado-retro js-hidden">)(.*?)(</div>)',
                  lambda mm: mm.group(1) + (after_html or "") + mm.group(3), view, flags=re.S)
    if type_ == "padlock":
        view = re.sub(r'(<div class="candado-instructions js-hidden">)(.*?)(</div>)',
                      lambda mm: mm.group(1) + instructions + mm.group(3), view, flags=re.S)
    # reference feedback text, crossword background link, complete's visible text
    view = re.sub(r'(<div class="[\w-]+-feedback-game">)(.*?)(</div>)', r"\1\3", view, flags=re.S)
    view = re.sub(r'<a href="[^"]*" class="js-hidden crucigrama-LinkBack"[^>]*>[^<]*</a>', "", view)
    if text_game is not None:
        view = re.sub(r'(<div class="completa-text-game js-hidden">)(.*?)(</div>)',
                      lambda mm: mm.group(1) + text_game + mm.group(3), view, flags=re.S)
    # drop reference media links, translate the leftover Spanish fallback
    view = re.sub(r'<a href="[^"]*" class="js-hidden [\w-]+Link[\w-]*">\d+</a>', "", view)
    view = view.replace("Su navegador no es compatible con esta herramienta",
                        "Браузерің бұл құралды қолдамайды")
    for oid in old_ids:
        view = view.replace(oid, c.id)
    view = re.sub(r'data-evaluationid="[^"]*"', 'data-evaluationid=""', view)
    c.html_view = view
    c.json_props = {
        "ideviceId": c.id, "textInfoDurationInput": "", "textInfoParticipantsInput": "",
        "textInfoDurationTextInput": "", "textInfoParticipantsTextInput": "",
        "textTextarea": view, "textFeedbackInput": "", "textFeedbackTextarea": "",
    }
    return c


class Block:
    def __init__(self, name: str, components: list[Component], icon: str = ""):
        self.name, self.components, self.icon, self.id = name, components, icon, new_id()
        self.grade: int | None = None  # 7 / 8; None — ортақ блок


class Page:
    def __init__(self, title: str, blocks: list[Block], parent: "Page | None" = None):
        self.title, self.blocks, self.parent, self.id = title, blocks, parent, new_id()


def _prop(tag: str, k: str, v: str) -> str:
    return f"<{tag}><key>{k}</key><value>{html.escape(v, quote=False)}</value></{tag}>"


def content_xml(props: dict[str, str], pages: list[Page], theme: str = "base") -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<!DOCTYPE ode SYSTEM "content.dtd">',
           '<ode xmlns="http://www.intef.es/xsd/ode" version="2.0">',
           "<userPreferences>" + _prop("userPreference", "theme", theme) + "</userPreferences>",
           "<odeResources>" + _prop("odeResource", "odeId", new_id())
           + _prop("odeResource", "odeVersionId", new_id()) + _prop("odeResource", "exe_version", "")
           + "</odeResources>",
           "<odeProperties>" + "".join(_prop("odeProperty", k, v) for k, v in props.items()) + "</odeProperties>",
           "<odeNavStructures>"]
    for pi, p in enumerate(pages):
        out.append(f"<odeNavStructure><odePageId>{p.id}</odePageId>"
                   f"<odeParentPageId>{p.parent.id if p.parent else ''}</odeParentPageId>"
                   f"<pageName>{html.escape(p.title)}</pageName><odeNavStructureOrder>{pi}</odeNavStructureOrder>"
                   "<odeNavStructureProperties>" + _prop("odeNavStructureProperty", "titlePage", p.title)
                   + "</odeNavStructureProperties><odePagStructures>")
        for bi, b in enumerate(p.blocks):
            out.append(f"<odePagStructure><odePageId>{p.id}</odePageId><odeBlockId>{b.id}</odeBlockId>"
                       f"<blockName>{html.escape(b.name)}</blockName><iconName>{b.icon}</iconName>"
                       f"<odePagStructureOrder>{bi}</odePagStructureOrder><odePagStructureProperties>"
                       + "".join(_prop("odePagStructureProperty", k, v) for k, v in
                                 [("visibility", "true"), ("teacherOnly", "false"), ("allowToggle", "true"),
                                  ("minimized", "false"), ("cssClass", "")])
                       + "</odePagStructureProperties><odeComponents>")
            for ci, c in enumerate(b.components):
                jp = cdata(json.dumps(c.json_props, ensure_ascii=False)) if c.json_props is not None else ""
                out.append(f"<odeComponent><odePageId>{p.id}</odePageId><odeBlockId>{b.id}</odeBlockId>"
                           f"<odeIdeviceId>{c.id}</odeIdeviceId><odeIdeviceTypeName>{c.type}</odeIdeviceTypeName>"
                           f"<htmlView>{cdata(c.html_view)}</htmlView><jsonProperties>{jp}</jsonProperties>"
                           f"<odeComponentsOrder>{ci}</odeComponentsOrder><odeComponentsProperties>"
                           + "".join(_prop("odeComponentsProperty", k, v) for k, v in
                                     [("visibility", "true"), ("teacherOnly", "false"), ("identifier", ""),
                                      ("cssClass", "")])
                           + "</odeComponentsProperties></odeComponent>")
            out.append("</odeComponents></odePagStructure>")
        out.append("</odePagStructures></odeNavStructure>")
    out.append("</odeNavStructures></ode>")
    return "\n".join(out)


def write_elpx(path: Path, xml: str, pages: list[Page]) -> None:
    """Template files + content.xml + the runtime files of every iDevice type used."""
    types = {c.type for p in pages for b in p.blocks for c in b.components}
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(TEMPLATE.rglob("*")):
            rel = f.relative_to(TEMPLATE).as_posix()
            if f.is_file() and rel != "content.xml" and not f.name.startswith("._"):
                z.write(f, rel)
        for t in sorted(types):
            d = REF / "idevices" / t
            for f in sorted(d.rglob("*")) if d.exists() else []:
                if f.is_file() and not f.name.startswith("._"):
                    z.write(f, "idevices/" + f.relative_to(REF / "idevices").as_posix())
        z.writestr("content.xml", xml)
