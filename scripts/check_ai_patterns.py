#!/usr/bin/env python3
"""Проверка постов на AI-паттерны (002_AI_ПАТТЕРНЫ.txt + 013_РОЛЬ-ДЕТЕКТОР-ИИ.md).

Ловит маркеры машинного текста:
  - длинное тире «—» (запрещено полностью, ноль на статью);
  - избыток средних тире «–» (норма: только диапазоны, максимум 3 на статью);
  - канцелярит, шаблонные конструкции, связки и клише нейросети;
  - английские слова в русском тексте (кроме технических терминов);
  - склейки латиницы и кириллицы внутри слова («ЕслиPacman», «доКnown»).

Запускать перед каждым git push (аналогично check_dates.py).
Использование:
    python3 scripts/check_ai_patterns.py            # все посты _posts/*.md
    python3 scripts/check_ai_patterns.py _posts/X.md  # один файл (для агента)
"""
import glob
import re
import sys

EM = "\u2014"  # —
EN = "\u2013"  # –

# Стоп-паттерны нейросети. \bявляется\b НЕ матчит «появляется/проявляется» (нет границы слова).
AI_PATTERNS = [
    r"\bявляется\b",
    r"представляет собой",
    r"осуществл\w*",
    r"\bданн(ый|ая|ое|ого|ому|ым|ой|ыми|ую)\b",
    r"\bв целях\b",
    r"играет важную роль",
    r"способствует развитию",
    r"давайте рассмотрим",
    r"важно понимать",
    r"но есть нюанс",
    r"\bименно поэтому\b",
    r"\bпосле этого\b",
    r"начать стоит с",
    r"во многих странах",
    r"следите за обновлениями",
    r"по всему миру",
    r"в последние годы",
    r"\bнезависимо от\b",
    r"вышеуказанн\w*",
    r"вышеописанн\w*",
    r"\bследует отметить\b",
    r"\bстоит отметить\b",
    r"в данной статье",
    r"в этой статье",
    r"\bпредотвра\b",
]
AI_RE = re.compile("|".join(AI_PATTERNS), re.IGNORECASE)

EN_MAX = 3  # максимум средних тире на статью (диапазоны)

# Слова, которые в русском тексте почти всегда нейрослоп и подлежат замене.
# Технические термины (kernel, boot, driver, device, config и т.п.) НЕ сюда:
# они законно встречаются в старых постах как названия пакетов и команд.
BAD_ENGLISH = {
    "impulse", "problem", "problems", "known", "working", "dangerous",
    "statements", "millions", "finally", "actually", "basically",
}

WORD_RE = re.compile(r"[A-Za-zÀ-ÿ]+")  # латиница, включая буквы с диакритикой
# Склейки напрямую и через подчёркивание: «ЕслиPacman», «переустановка_SYSTEM».
GLUE_RE = re.compile(r"[А-Яа-яЁё]_?[A-Za-zÀ-ÿ]|[A-Za-zÀ-ÿ]_?[А-Яа-яЁё]")
# Китайские иероглифы в русском тексте, критичный нейрослоп.
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
# Иноязычные слова, которые нейросеть вставляет в русскую фразу.
FOREIGN_WORDS = {
    "mediante", "poco", "largo", "padame", "usar", "tiene", "probleme",
    "auch", "sehr", "ist", "oder", "nicht", "pour", "avec", "dans", "est",
    "per", "con", "los", "las", "una", "son", "más",
    "obsolete", "disputing", "number", "padding", "inside", "verbose",
    "commands", "needed", "some", "graphical", "again", "verify",
}


def prose_only(text):
    """Убирает front matter, блоки кода, встроенный код и теги, оставляя прозу."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)          # markdown fenced code
    text = re.sub(r"<pre>.*?</pre>", " ", text, flags=re.S | re.I)  # HTML code block
    text = re.sub(r"`[^`]*`", " ", text)                          # inline `code`
    text = re.sub(r"<code>.*?</code>", " ", text, flags=re.S | re.I)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)           # markdown links -> text
    text = re.sub(r"https?://\S+", " ", text)                      # raw URLs
    text = re.sub(r"<[^>]+>", " ", text)
    return text


def check_file(path):
    """Возвращает список проблем по файлу."""
    text = open(path, encoding="utf-8", errors="ignore").read()
    problems = []

    em = text.count(EM)
    if em:
        lines = [i + 1 for i, ln in enumerate(text.splitlines()) if EM in ln]
        problems.append(f"{em} длинных тире (—), строки: {lines[:10]}{' …' if len(lines) > 10 else ''}")

    en = text.count(EN)
    if en > EN_MAX:
        problems.append(f"{en} средних тире (–), допустимо ≤ {EN_MAX} (только диапазоны)")

    hits = AI_RE.findall(text)
    if hits:
        found = {}
        for m in AI_RE.finditer(text):
            key = m.group(0).lower()
            found[key] = found.get(key, 0) + 1
        problems.append("AI-слова: " + ", ".join(f"{k}×{v}" for k, v in sorted(found.items())))

    prose = prose_only(text)

    glue = sorted(set(GLUE_RE.findall(prose)))
    if glue:
        problems.append("склейки латиницы и кириллицы: " + ", ".join(glue[:10]))

    if CJK_RE.search(prose):
        problems.append("китайские иероглифы в русском тексте: " + ", ".join(sorted(set(CJK_RE.findall(prose)))[:10]))

    bad = {}
    for m in WORD_RE.finditer(prose):
        w = m.group(0).lower()
        if w in BAD_ENGLISH or w in FOREIGN_WORDS:
            bad[w] = bad.get(w, 0) + 1
    if bad:
        problems.append("иноязычные слова в русском тексте: " + ", ".join(f"{k}×{v}" for k, v in sorted(bad.items())))

    return problems


def main():
    files = sys.argv[1:] or sorted(glob.glob("_posts/*.md"))
    bad = 0
    for f in files:
        problems = check_file(f)
        if problems:
            bad += 1
            print(f"  {f}")
            for p in problems:
                print(f"      • {p}")

    if bad:
        print(f"\nОШИБКА: {bad} из {len(files)} файлов содержат AI-паттерны.")
        raise SystemExit(1)

    print(f"OK: {len(files)} файлов без AI-паттернов (нет длинных тире, средних ≤ {EN_MAX}, стоп-слов нет).")


if __name__ == "__main__":
    main()
