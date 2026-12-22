"""course.py мазмұнын docs/ сайтына eXeLearning бағдарламасынсыз шығарады.

    python3 tools/build.py && python3 tools/export_site.py

eXeLearning бұрын экспорттаған беттер қаңқа болып қалады (мәзір, тақырып, төменгі жақ),
тек блоктар, стиль және қажет iDevice скрипттері жаңарады. Соңында add_auth.py іске қосылып,
dist/MathDetective-site.zip (кірусіз нұсқа) қайта жиналады.
"""
import html
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import build
import course

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
AUTH = {"auth-guard.js", "auth-session.js", "firebase-config.js", "login.html", "teacher.html"}
LEVEL = {7: "Негізгі деңгей", 8: "Сол тақырып, күрделендірілген деңгей"}


def article(b, pre: str) -> str:
    nodes = []
    for c in b.components:
        extra = ""
        if c.type == "text":
            data = html.escape('{"ideviceId":"%s"}' % c.id)
            extra = f' data-idevice-component-type="json" data-idevice-json-data="{data}"'
        nodes.append(f'<div id="{c.id}" class="idevice_node {c.type}" data-idevice-path="{pre}idevices/{c.type}/" '
                     f'data-idevice-type="{c.type}"{extra}>\n{c.html_view}\n</div>')
    return (f'<article id="{b.id}" class="box">\n<header class="box-head">\n<div class="box-icon exe-icon">\n'
            f'<img src="{pre}theme/icons/{b.icon}.png" alt="" style="display:block;object-fit:contain;">\n</div>\n'
            f'<h1 class="box-title">{html.escape(b.name)}</h1>\n'
            '<button class="box-toggle box-toggle-on" title="Toggle content">\n<span>Toggle content</span>\n</button></header>\n'
            '<div class="box-content">\n' + "\n".join(nodes) + "\n</div>\n</article>")


def body(page, pre: str) -> str:
    out = [article(b, pre) for b in page.blocks if b.grade is None]
    for g in (7, 8):
        arts = [article(b, pre) for b in page.blocks if b.grade == g]
        if arts:
            out.append(f'<section class="md-grade" data-grade="{g}"><h2 class="md-grade-h"><button type="button" aria-expanded="true" '
                       f'aria-controls="md-grade-{g}"><b>{g}-сынып</b><span>{LEVEL[g]}</span><i>Жинау ▲</i></button></h2>'
                       f'<div class="md-grade-body" id="md-grade-{g}">' + "".join(arts) + "</div></section>")
    return "".join(out)


def sub1(pattern: str, new: str, s: str) -> str:
    s, n = re.subn(pattern, lambda m: new, s, count=1, flags=re.S)
    if n != 1:
        sys.exit(f"Қаңқадан табылмады: {pattern}")
    return s


def main() -> None:
    for i, page in enumerate(course.PAGES):
        f = DOCS / ("index.html" if i == 0 else f"html/{i}-.html")
        pre = "" if i == 0 else "../"
        s = f.read_text(encoding="utf-8")
        s = sub1(r'(?<=class="page-content">\n).*(?=\n</div></main>)', body(page, pre), s)
        s = sub1(r"<style>\n/\* «Матем.*?</style>\n<script>.*?</script>", build.HEAD, s)
        s = sub1(r'(?<=<p class="package-subtitle">).*?(?=</p>)', course.SUBTITLE, s)
        types = list(dict.fromkeys(c.type for b in page.blocks for c in b.components))
        missing = [t for t in types if not (DOCS / "idevices" / t).is_dir()]
        if missing:
            sys.exit(f"docs/idevices ішінде жоқ: {missing}")
        tags = "\n".join(f'<script src="{pre}idevices/{t}/{t}.js"></script><link rel="stylesheet" href="{pre}idevices/{t}/{t}.css">'
                         for t in types)
        s = sub1(r'(?:<script src="[^"]*idevices/[^"]*"></script><link rel="stylesheet" href="[^"]*idevices/[^"]*">\n?)+',
                 tags + "\n", s)
        f.write_text(s, encoding="utf-8")
    with zipfile.ZipFile(ROOT / "dist" / "MathDetective.elpx") as z:
        (DOCS / "content.xml").write_bytes(z.read("content.xml"))
    subprocess.run([sys.executable, ROOT / "tools" / "add_auth.py"], check=True)

    with zipfile.ZipFile(ROOT / "dist" / "MathDetective-site.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(DOCS.rglob("*")):
            rel = f.relative_to(DOCS).as_posix()
            if not f.is_file() or rel in AUTH or f.name.startswith("."):
                continue
            data = f.read_bytes()
            if f.suffix == ".html":
                data = re.sub(rb'<!-- md-auth --><script src="[^"]*"></script>', b"", data)
            z.writestr(rel, data)
    print("✓ dist/MathDetective-site.zip")


if __name__ == "__main__":
    main()
