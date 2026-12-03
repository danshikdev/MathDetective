"""Builders for the game iDevices used in the course (data shapes taken from ref/*.xml)."""
from __future__ import annotations

import base64
import random
import urllib.parse

from elpx import game, js_escape

COLORS = ["#ede9fe", "#dbeafe", "#dcfce7", "#fef3c7", "#fce7f3", "#e0f2fe", "#f3e8ff", "#ffedd5"]


def _uri(s: str) -> str:
    """encodeURIComponent — flipcards/relate decode card texts with decodeURIComponent."""
    return urllib.parse.quote(s, safe="-_.!~*'()")


def _card(front: str, back: str, i: int) -> dict:
    return {
        "url": "", "x": 0, "y": 0, "author": "", "alt": "", "audio": "",
        "color": "#1e1b4b", "backcolor": COLORS[i % len(COLORS)], "eText": _uri(front),
        "urlBk": "", "xBk": 0, "yBk": 0, "authorBk": "", "altBk": "", "audioBk": "",
        "colorBk": "#ffffff", "backcolorBk": "#4c1d95", "eTextBk": _uri(back),
    }


def flipcards(instr: str, cards: list[tuple[str, str]], clue: str | None = None):
    return game("flipcards", {
        "instructions": instr, "cardsGame": [_card(f, b, i) for i, (f, b) in enumerate(cards)],
        "percentajeCards": 100, "type": 0, "randomCards": False, "time": 0,
    }, instr, clue=clue)


def relate(instr: str, pairs: list[tuple[str, str]], clue: str | None = None):
    return game("relate", {
        "instructions": instr, "cardsGame": [_card(f, b, i) for i, (f, b) in enumerate(pairs)],
        "percentajeCards": 100, "randomCards": True, "time": 10,
    }, instr, clue=clue)


def _q(text: str, options: list[str], solution: int) -> dict:
    return {
        "type": 0, "time": 0, "numberOptions": len(options), "x": 0, "y": 0, "author": "", "alt": "",
        "customScore": 1, "url": "", "audio": "", "soundVideo": 1, "imageVideo": 1, "iVideo": 0,
        "fVideo": 0, "silentVideo": 0, "tSilentVideo": 0, "eText": "", "quextion": text,
        "options": options + [""] * (4 - len(options)), "solution": solution, "msgHit": "", "msgError": "",
    }


def quiz(instr: str, questions: list[tuple[str, list[str], int]], clue: str | None = None,
         lives: int = 3, clue_pct: int = 60):
    """Quick-questions game: (question, options, index of the correct option)."""
    return game("quick-questions", {
        "instructionsExe": js_escape(instr), "instructions": "", "idVideo": "", "startVideo": 0,
        "endVideo": 0, "useLives": lives > 0, "numberLives": max(lives, 1), "optionsRamdon": False,
        "answersRamdon": True, "showSolution": True, "timeShowSolution": 3, "percentajeQuestions": 100,
        "questionsGame": [_q(*q) for q in questions], "customScore": False, "gameMode": 0,
    }, instr, clue=clue, clue_pct=clue_pct)


def true_false(instr: str, statements: list[tuple[str, bool]], clue: str | None = None):
    return quiz(instr, [(s, ["Ақиқат", "Жалған"], 0 if ok else 1) for s, ok in statements],
                clue=clue, lives=0)


def complete(instr: str, html_with_blanks: str, clue: str | None = None):
    """Blanks are written as @@answer@@."""
    return game("complete", {
        "instructions": instr, "textText": js_escape(html_with_blanks), "type": 0,
        "caseSensitive": False, "estrictCheck": False, "wordsSize": False, "showSolution": True,
        "attempsNumber": 2, "time": 0, "wordsLimit": False,
    }, instr, clue=clue, text_game=html_with_blanks)


def crossword(instr: str, words: list[tuple[str, str]], clue: str | None = None):
    return game("crossword", {
        "instructions": instr, "hasBack": False, "urlBack": "", "authorBackImage": "",
        "wordsGame": [{"word": w, "definition": d, "x": 0, "y": 0, "author": "", "alt": "", "url": "",
                       "audio": "", "percentageShow": None} for w, d in words],
        "caseSensitive": False, "tilde": True, "showSolution": True, "difficulty": "100",
        "percentajeQuestions": "100", "time": "0",
    }, instr, clue=clue)


def classify(instr: str, groups: list[str], items: list[tuple[str, int]], clue: str | None = None):
    return game("classify", {
        "instructions": instr, "groups": groups + [f"Топ {i}" for i in range(len(groups) + 1, 5)],
        "numberGroups": len(groups), "gameLevel": 1, "time": 0, "percentajeQuestions": 100,
        "customMessages": False,
        "wordsGame": [{"type": 1, "x": 0, "y": 0, "author": "", "alt": "", "url": "", "audio": "",
                       "eText": t, "color": "#1e1b4b", "backcolor": "#ffffff", "group": g,
                       "msgHit": "", "msgError": ""} for t, g in items],
    }, instr, clue=clue)


def identify(instr: str, riddles: list[tuple[str, str, list[str]]], clue: str | None = None):
    """(question, answer to type, clues revealed one by one)."""
    return game("identify", {
        "instructionsExe": js_escape(instr), "instructions": "", "questionsRamdon": False,
        "showSolution": True, "timeShowSolution": 5, "avancedMode": True, "percentajeQuestions": 100,
        "questionsGame": [{"numberClues": len(c), "x": 0, "y": 0, "author": "", "alt": "", "url": "",
                           "audio": "", "question": q, "solution": a, "clues": c + [""] * (8 - len(c)),
                           "msgHit": "", "msgError": "", "attempts": 3} for q, a, c in riddles],
    }, instr, clue=clue)


def sort_phrases(instr: str, phrases: list[tuple[str, str]], clue: str | None = None):
    """Each phrase is split by spaces into cards the learner puts in order. (phrase, hint)."""
    return game("sort", {
        "instructions": instr, "type": 0, "timeShowSolution": 3, "time": 0, "percentajeQuestions": 100,
        "startAutomatically": False, "caseSensitive": False,
        "phrasesGame": [{"cards": [{"id": random.randint(10**11, 10**12), "type": 2, "x": 0, "y": 0,
                                    "author": "", "alt": "", "url": "", "audio": "", "eText": "",
                                    "color": "#000000", "backcolor": "#ffffff"}],
                         "msgError": "", "msgHit": "", "definition": hint, "phrase": p,
                         "audioDefinition": "", "audioHit": "", "audioError": ""} for p, hint in phrases],
    }, instr, clue=clue)


def _b64(s: str) -> str:
    return base64.b64encode(js_escape(s).encode("ascii")).decode()


def trivial(instr: str, topics: list[tuple[str, list[tuple[str, list[str], int]]]]):
    """Board game with dice: up to 6 topics, each with (question, 4 options, correct index)."""
    temas = []
    for _, qs in topics:
        temas.append([{
            "a": "", "b": 0, "c": 0, "d": 0, "f": 0, "g": 35, "h": "", "i": 1, "j": 1, "m": 0, "n": 4,
            "o": opts, "p": 0, "q": q, "r": "", "s": _b64(str(len(q)) + "ABCD"[sol]), "t": "", "u": "",
            "x": 0, "y": 0, "z": 0, "ad": "",
        } for q, opts, sol in qs])
    names = [t for t, _ in topics] + [f"Тақырып {i}" for i in range(len(topics) + 1, 7)]
    return game("trivial", {
        "instructionsExe": instr, "instructions": "", "numeroTemas": len(topics), "nombresTemas": names,
        "temas": temas, "useLives": False, "optionsRamdon": True, "answersRamdon": True, "idVideo": "",
    }, instr)


def padlock(instr: str, code: str, success_html: str, minutes: int = 60):
    return game("padlock", {
        "candadoSolution": code, "candadoTime": minutes, "candadoAttemps": "5",
        "candadoErrorMessage": "Код қате. Уликаларды қайта тексер!", "candadoInstructions": "",
        "candadoRetro": "", "candadoReboot": True, "candadoShowMinimize": False,
    }, instr, after_html=success_html)
