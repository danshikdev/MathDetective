"""Build dist/MathDetective.elpx from course.py.   python3 tools/build.py"""
from pathlib import Path

import course
from elpx import content_xml, write_elpx

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "tools" / "style.css").read_text(encoding="utf-8")

# The exporter has no Kazakh locale: translate the few navigation labels it prints in English.
HEAD = "<style>\n" + CSS + "\n</style>\n" + """<script>
function mdKk(){
 var T={'Skip to content':'Мазмұнға өту','Menu':'Мәзір','Previous':'Алдыңғы','Next':'Келесі',
        'Toggle content':'Жасыру/көрсету','Search':'Іздеу','Page':'Бет','Jugadores:':'Ойыншылар:'};
 var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n;
 while((n=w.nextNode())){var k=n.nodeValue.trim(); if(T[k]) n.nodeValue=n.nodeValue.replace(k,T[k]);
   else if(/^Page \\d/.test(k)) n.nodeValue=n.nodeValue.replace('Page','Бет');}
 document.querySelectorAll('[title],[aria-label]').forEach(function(e){['title','aria-label'].forEach(function(a){
   var v=e.getAttribute(a); if(v&&T[v.trim()]) e.setAttribute(a,T[v.trim()]);});});
}
function mdNav(){ if(window.innerWidth<768 && window.jQuery && window.myTheme && !document.body.classList.contains('siteNav-off')){ jQuery('body').addClass('siteNav-off'); try{myTheme.navExpanded(false); myTheme.params('add');}catch(e){} } }
document.addEventListener('DOMContentLoaded',function(){mdKk(); setTimeout(mdNav,0);}); window.addEventListener('load',function(){mdKk(); setTimeout(mdKk,1500);});
// Сынып деңгейлері: mdGrade('7'|'8'|'7-8') — өз сыныбының бөлімін ашады, екіншісін жинайды.
function mdOpen(sec,on){ var b=sec.querySelector('.md-grade-h button'); sec.querySelector('.md-grade-body').hidden=!on;
 b.setAttribute('aria-expanded',on); b.querySelector('i').textContent=on?'Жинау ▲':'Ашу ▼';
 if(on) window.dispatchEvent(new Event('resize')); }
function mdGrade(g){ g=String(g||''); document.querySelectorAll('.md-grade').forEach(function(s){ mdOpen(s, !/^[78]$/.test(g) || s.dataset.grade===g); }); }
document.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('.md-grade-h button'); if(b) mdOpen(b.closest('.md-grade'), b.getAttribute('aria-expanded')!=='true'); });
</script>"""

PROPS = {
    "pp_title": course.TITLE,
    "pp_subtitle": course.SUBTITLE,
    "pp_author": "Bilim Academy",
    "pp_description": "Логика, сандық заңдылықтар және қызықты есептер бойынша интерактивті курс.",
    "pp_lang": "kk",
    "pp_license": "creative commons: attribution - share alike 4.0",
    "pp_theme": "base",
    "pp_addMathJax": "true",
    "pp_addPagination": "true",
    "pp_addExeLink": "false",
    "pp_addSearchBox": "false",
    "pp_addAccessibilityToolbar": "false",
    "pp_globalFont": "default",
    "pp_customStyles": CSS,
    "pp_extraHeadContent": HEAD,
    "exportSource": "true",
    "footer": "<p>«Білім беруді цифрландыру» пәні бойынша оқу жобасы · Bilim Academy</p>",
}

if __name__ == "__main__":
    out = ROOT / "dist" / "MathDetective.elpx"
    write_elpx(out, content_xml(PROPS, course.PAGES), course.PAGES)
    n = sum(len(b.components) for p in course.PAGES for b in p.blocks)
    print(f"{out}  pages={len(course.PAGES)} components={n}")
