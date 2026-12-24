#!/usr/bin/env python3
"""Проверяет документацию: python3 check.py путь/к/dzyga

- каждый блок ```ruby запускается;
- `выражение  # => значение` и `puts x  # => текст` сверяются с выводом;
- `# panic: текст` и `# ошибка: текст`: строка должна упасть с этим текстом;
- блок ```text сразу после ```ruby это весь вывод программы, а у тестов отчёт;
- ссылки ведут на существующие файлы и заголовки.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DZYGA = Path(sys.argv[1]).resolve()
FAILS = re.compile(r"^(.*?)\s*# (panic|ошибка): (.+)$")
VALUE = re.compile(r"^(.*?)\s*# => (.*)$")
BLOCK = re.compile(r"^( *)```ruby\n(.*?)^ *```$(?:\n\n```text\n(.*?)^```$)?", re.M | re.S)
problems = []


def run(command, lines):
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder, "a.dzg")
        file.write_text("\n".join(lines) + "\n")
        args = [DZYGA, command, "a.dzg"]
        return subprocess.run(args, cwd=folder, input="", capture_output=True, text=True, timeout=60)


def check_block(place, code, output):
    lines, expected, falls = [], [], []
    for line in code.split("\n"):
        if match := FAILS.match(line):
            falls.append((lines[:], match[1], match[3]))
        elif match := VALUE.match(line):
            shown = match[1].startswith("puts ")
            expected.append(match[2] if shown else f"[{match[2]}]")
            lines.append(match[1] if shown else f"puts [({match[1]})]")
        else:
            lines.append(line)
    result = run("run", lines)
    if result.returncode:
        problems.append(f"{place}: не запустилось\n{result.stderr}")
    printed = result.stdout.splitlines()
    if output is not None:
        if re.search(r"^(test|describe) ", code, re.M):
            printed = run("test", lines).stdout.splitlines()
        expected = output.splitlines()
    # Блок может печатать и то, что в тексте не показано, поэтому сверяем по порядку.
    rest = iter(printed)
    if output is not None and printed != expected or not all(e in rest for e in expected):
        problems.append(f"{place}: ждали {expected}, получили {printed}")
    for before, line, text in falls:
        result = run("run", before + [line])
        if result.returncode != 1 or text not in result.stderr:
            problems.append(f"{place}: `{line}` должна упасть с «{text}»\n{result.stderr}")


def anchors(path):
    text = re.sub(r"^ *```.*?^ *```$", "", path.read_text(), flags=re.M | re.S)
    titles = re.findall(r"^#+ (.+)$", text, re.M)
    return {re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-") for title in titles}


blocks = links = 0
for path in sorted(ROOT.rglob("*.md")):
    text, name = path.read_text(), path.relative_to(ROOT)
    for match in BLOCK.finditer(text):
        blocks += 1
        code = re.sub(f"^{match[1]}", "", match[2], flags=re.M)
        check_block(f"{name}:{text[: match.start()].count(chr(10)) + 1}", code, match[3])
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith("http"):
            continue
        links += 1
        file, _, anchor = target.partition("#")
        page = (path.parent / file).resolve() if file else path
        if not page.exists():
            problems.append(f"{name}: нет файла {target}")
        elif anchor and anchor not in anchors(page):
            problems.append(f"{name}: нет заголовка {target}")

print("\n".join(problems))
print(f"Блоков: {blocks}, ссылок: {links}, проблем: {len(problems)}")
sys.exit(bool(problems))
