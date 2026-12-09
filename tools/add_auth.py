"""Экспортталған сайтқа (docs/) Firebase арқылы кіруді қосады.

    python3 tools/add_auth.py [сайт_папкасы]   # әдепкі: docs

tools/auth/ ішіндегі файлдарды сайт түбіне көшіреді және әр HTML беттің
<head> ішіне auth-guard.js қосады. Қайта іске қосуға болады.
"""
import pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "auth"
site = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs"
MARK = "<!-- md-auth -->"

for name in ("auth-guard.js", "auth-session.js", "firebase-config.js", "login.html", "teacher.html"):
    shutil.copy2(SRC / name, site / name)

pages = [site / "index.html", *sorted((site / "html").glob("*.html"))]
for page in pages:
    prefix = "" if page.parent == site else "../"
    tag = f'{MARK}<script src="{prefix}auth-guard.js"></script>'
    text = page.read_text(encoding="utf-8")
    text = re.sub(re.escape(MARK) + r'<script src="[^"]*auth-guard\.js"></script>', "", text)
    text, n = re.subn(r"(<head[^>]*>)", r"\1" + tag.replace("\\", "\\\\"), text, count=1)
    if n != 1:
        sys.exit(f"<head> табылмады: {page}")
    page.write_text(text, encoding="utf-8")
    print("✓", page.relative_to(site))
