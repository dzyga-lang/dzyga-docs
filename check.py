#!/usr/bin/env python3
"""Checks the documentation: python3 check.py path/to/dzyga

- every ```ruby block is run;
- `expression  # => value` and `puts x  # => text` are compared with the output;
- `# IndexError: text` or another name of an error: the line must fail with this name and text, and
  after `end` it is everything from the last line without an indent;
- `# error: text`: the same without a name;
- a ```text block right after ```ruby is the whole output of the program, or the report for tests;
- links lead to existing files and headings.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DZYGA = Path(sys.argv[1]).resolve()
FAILS = re.compile(r"^(.*?)\s*# (error|(?:[A-Z]\w*::)*[A-Z]\w*): (.+)$")
# A line that starts with `#` is a comment, and `dzyga test` checks examples in it.
VALUE = re.compile(r"^(?!\s*#)(.*?)\s*# => (.*)$")
BLOCK = re.compile(r"^( *)```ruby\n(.*?)^ *```$(?:\n\n```text\n(.*?)^```$)?", re.M | re.S)
problems = []
# Examples do not see the settings of the person who runs them.
ENV = {name: value for name, value in os.environ.items() if name in ("PATH", "HOME", "TMPDIR")}


def run(command, lines):
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder, "a.dzg")
        file.write_text("\n".join(lines) + "\n")
        args = [DZYGA, command, "a.dzg"]
        return subprocess.run(args, cwd=folder, env=ENV, input="", capture_output=True, text=True, timeout=60)


def check_block(place, code, output):
    lines, expected, falls = [], [], []
    for line in code.split("\n"):
        if match := FAILS.match(line):
            text = match[3] if match[2] == "error" else f"{match[2]}: {match[3]}"
            falls.append((lines[:], match[1], text))
            if match[1] == "end":
                start = max(i for i, line in enumerate(lines) if line[:1].strip())
                # Decorators above `def`.
                while start and lines[start - 1].startswith("@"):
                    start -= 1
                del lines[start:]
        elif match := VALUE.match(line):
            shown = match[1].startswith("puts ")
            expected.append(match[2] if shown else f"[{match[2]}]")
            lines.append(match[1] if shown else f"puts [({match[1]})]")
        else:
            lines.append(line)
    result = run("run", lines)
    if result.returncode:
        problems.append(f"{place}: did not run\n{result.stderr}")
    printed = result.stdout.splitlines()
    if output is not None:
        if re.search(r"^(test|describe) ", code, re.M):
            printed = run("test", lines).stdout.splitlines()
        expected = output.splitlines()
    # A block may also print things the text does not show, so we compare in order.
    rest = iter(printed)
    if output is not None and printed != expected or not all(e in rest for e in expected):
        problems.append(f"{place}: expected {expected}, got {printed}")
    for before, line, text in falls:
        result = run("run", before + [line])
        if result.returncode != 1 or text not in result.stderr:
            problems.append(f"{place}: `{line}` must fail with '{text}'\n{result.stderr}")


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
            problems.append(f"{name}: no file {target}")
        elif anchor and anchor not in anchors(page):
            problems.append(f"{name}: no heading {target}")

print("\n".join(problems))
print(f"Blocks: {blocks}, links: {links}, problems: {len(problems)}")
sys.exit(bool(problems))
