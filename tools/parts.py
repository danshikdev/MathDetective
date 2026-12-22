"""Екі сыныпқа ортақ мәтін бөліктері."""
from elpx import Block, text


def case_card(n: int, title: str, story: str, goal: str) -> str:
    return (f'<div class="md-case"><div class="md-case-no">ІС №{n}</div><h2>{title}</h2>'
            f'<p class="md-story">{story}</p><p class="md-goal"><b>Мақсат:</b> {goal}</p></div>')


def clue_note(n: int) -> str:
    return (f'<div class="md-clue">🔎 <b>Улика №{n}.</b> Қорытынды тестте кемінде 60% жинасаң, '
            'уликаны — бір цифрды аласың. Оны жазып ал: соңғы істегі сейфтің коды осы цифрлардан тұрады.</div>')


def tip(t: str) -> str:
    return f'<div class="md-tip">💡 {t}</div>'


def example(title: str, body: str) -> str:
    return f'<div class="md-example"><div class="md-example-h">🧩 {title}</div>{body}</div>'


def video_block(vid: str, title: str, grade: int = 7) -> Block:
    # referrerpolicy: онсыз YouTube ойнатқышы 153-қатені көрсетуі мүмкін.
    return Block("Видеосабақ" + (" · 8-сынып" if grade == 8 else ""), [text(
        f'<div class="md-video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{title}" loading="lazy" '
        'allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen="allowfullscreen" '
        'referrerpolicy="strict-origin-when-cross-origin"></iframe></div>'
        f'<p class="md-note">🎬 {title}. Видео ашылмаса: '
        f'<a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">YouTube-та көру</a></p>')], "video")
