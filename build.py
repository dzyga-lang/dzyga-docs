#!/usr/bin/env python3
"""Builds the site from Markdown into the _site directory: python3 build.py

Needs markdown-it-py: pip install -r requirements.txt
"""
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import unquote

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"

GROUPS = {
    "Pages": ["README.md", "docs/install.md", "docs/quickstart.md", "docs/from-ruby.md", "docs/cli.md", "CHANGELOG.md"],
    "Language": [f"docs/language/{name}.md" for name in
             ["basics", "types", "functions", "objects", "mixins", "extensions", "decorators", "macros", "matching", "generics", "nil", "errors", "actors", "config", "shared-tables", "contracts", "tests", "project", "spins", "rust"]],
    "Types": [f"docs/api/{name}.md" for name in
             ["README", "Int", "Float", "String", "Array", "Hash", "Set", "Range", "Enumerable", "Tuple", "Lambda", "Error", "JSON", "functions"]],
}
SHORT = {"README.md": "Home", "docs/api/README.md": "All types"}
BADGES = {"docs/api/Tuple.md": "type", "docs/api/Lambda.md": "type", "docs/api/functions.md": "functions", "docs/api/README.md": ""}
# These lines are needed on GitHub, on the site the menu replaces them.
MENU_LINE = re.compile(r"^(\[(Documentation|Reference)\]\(|\*\*(Methods|Functions):\*\*).*\n\n?", re.M)

KEYWORDS = set("""def end class struct enum module error if elsif else then while for in case begin rescue finally
    raise raises try return break next do self super forall private writable lazy and test describe context it let before
    after assert assert_raises loop""".split())
TOKEN = re.compile(r"""(?P<comment>\#[^\n]*)|(?P<string>\"\"\".*?\"\"\"|"(?:\\.|\#\{[^}]*\}|[^"\\])*")
    |(?P<symbol>(?<![\w:)]):[a-z_]\w*[?!]?)|(?P<number>\b\d[\d_]*(?:\.\d+)?\b)
    |(?P<constant>\b(?:[A-Z]\w*|true|false|nil)\b)|(?P<word>\b[a-z_]\w*[?!]?)""", re.X | re.S)


def highlight(code):
    result, last = [], 0
    for match in TOKEN.finditer(code):
        kind, text = match.lastgroup, match[0]
        result.append(html.escape(code[last:match.start()], quote=False))
        last = match.end()
        if kind == "word":
            kind = "keyword" if text in KEYWORDS and code[match.start() - 1:match.start()] != "." else None
        text = html.escape(text, quote=False)
        result.append(f'<span class="{kind}">{text}</span>' if kind else text)
    return "".join(result) + html.escape(code[last:], quote=False)


def slug(title):
    """The anchor of a heading, the way GitHub makes it."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def method_name(signature):
    """`first → T?` is `first`, `items[i] = x` is `[]=`, `a < b, a <= b → Bool` is `<, <=`."""
    call = signature.split(" → ")[0]
    if index := re.match(r"\w+\[[^\]]*\](?: (\S*=))?", call):
        return ("[..]" if ".." in index[0] else "[]") + (index[1] or "")
    operators = re.findall(r"(?:^|, )[a-z]+ ([^\s\w{(]+) [a-z]", call)
    return ", ".join(operators) or re.match(r"\w+[?!]?", call)[0]


def method_id(name):
    return "method-" + re.sub(r"[^\w]", lambda char: f"-{ord(char[0]):02X}", name.split(", ")[0])


class Page:
    def __init__(self, source):
        self.source = source
        path = source.removeprefix("docs/")
        path = re.sub(r"README\.md$", "index.md", path).replace("CHANGELOG", "changelog")
        self.url = path.removesuffix(".md") + ".html"
        self.is_api = source.startswith("docs/api/") and not source.endswith("README.md")
        text = MENU_LINE.sub("", (ROOT / source).read_text())
        self.tokens = MarkdownIt("commonmark").enable("table").parse(text)
        self.headings, self.ids, used = [], {}, {}
        for i, token in enumerate(self.tokens):
            if token.type != "heading_open":
                continue
            inline = self.tokens[i + 1]
            title = "".join(child.content for child in inline.children if child.type in ("text", "code_inline"))
            anchor = slug(title)
            count = used[anchor] = used.get(anchor, -1) + 1
            anchor += f"-{count}" if count else ""
            method = method_name(title) if self.is_api and token.tag == "h3" and inline.content.startswith("`") else None
            unique = method_id(method) if method else anchor
            while unique in self.ids.values():
                unique += "-2"
            self.ids[anchor] = unique
            token.attrSet("id", unique)
            token.meta = {"method": method, "title": title}
            self.headings.append((int(token.tag[1]), title, unique, method))
        self.title = self.headings[0][1]
        self.name = SHORT.get(source, self.title)

    def link(self, other, anchor=""):
        base = os.path.relpath(other.url, os.path.dirname(self.url) or ".")
        return base + (f"#{anchor}" if anchor else "")


def resolve(page, pages, href):
    if re.match(r"[a-z]+:", href):
        return href
    file, _, anchor = unquote(href).partition("#")
    target = page
    if file:
        target = pages[os.path.normpath(os.path.join(os.path.dirname(page.source), file))]
    if anchor and anchor not in target.ids:
        raise SystemExit(f"{page.source}: no heading {href}")
    anchor = target.ids[anchor] if anchor else ""
    return f"#{anchor}" if not file else page.link(target, anchor)


def render(page, pages):
    md = MarkdownIt("commonmark").enable("table")
    result, chunk, in_method = [], [], False

    def flush():
        result.append(md.renderer.render(chunk, md.options, {}))
        chunk.clear()

    tokens = iter(page.tokens)
    for token in tokens:
        for child in token.children or []:
            if child.type == "link_open":
                child.attrSet("href", resolve(page, pages, child.attrGet("href")))
        if token.type == "table_open":
            flush()
            result.append('<div class="table">')
        if token.type == "fence":
            flush()
            code = highlight(token.content) if token.info == "ruby" else html.escape(token.content, quote=False)
            label = '<span class="label">Output</span>' if token.info == "text" else ""
            result.append(f'<div class="code">{label}<pre><code>{code}</code></pre>'
                          '<button class="copy" type="button" aria-label="Copy code">Copy</button></div>\n')
            continue
        if token.type == "heading_open":
            flush()
            if in_method and token.tag <= "h3":
                result.append("</div></section>\n")
                in_method = False
            anchor, title, method = token.attrGet("id"), token.meta["title"], token.meta["method"]
            if method:
                next(tokens), next(tokens)
                in_method = True
                result.append(f'<section class="method" id="{anchor}"><h3><a href="#{anchor}" title="Link to this method">'
                              f"{html.escape(title)}</a></h3><div class=\"about\">\n")
                continue
        chunk.append(token)
        if token.type == "table_close":
            flush()
            result.append("</div>")
    flush()
    if in_method:
        result.append("</div></section>\n")
    return "".join(result)


def menu(page, pages):
    def section(title, items, is_open):
        rows = "".join(f'<li><a href="{href}"{current}>{html.escape(name)}</a></li>' for name, href, current in items)
        return f'<details{" open" if is_open else ""}><summary>{title}</summary><ul>{rows}</ul></details>'

    parts = []
    methods = [(method, f"#{anchor}", "") for _, _, anchor, method in page.headings if method]
    for title, sources in GROUPS.items():
        if title == "Types" and methods:
            parts.append(section("Functions" if page.source.endswith("functions.md") else "Methods", methods, True))
        items = [(pages[s].name, page.link(pages[s]), ' aria-current="page"' if s == page.source else "") for s in sources]
        here = page.source in sources or page.source == "README.md"
        parts.append(section(title, items, here or title == "Types"))
    return "".join(parts)


def contents(page):
    rows = [f'<li class="level{level}"><a href="#{anchor}">{html.escape(title)}</a></li>'
            for level, title, anchor, method in page.headings if level <= 3 and not method]
    return "".join(rows)


def search_index(pages):
    rows = []
    for page in pages.values():
        for level, title, anchor, method in page.headings:
            if method:
                rows.append({"name": method, "where": page.title, "text": title, "url": f"{page.url}#{anchor}", "kind": 0})
            elif level == 1:
                rows.append({"name": page.name, "where": "page", "text": "", "url": page.url, "kind": 1})
            else:
                rows.append({"name": title, "where": page.name, "text": "", "url": f"{page.url}#{anchor}", "kind": 2})
    return "window.SEARCH = " + json.dumps(rows, ensure_ascii=False) + ";\n"


def main():
    pages = {source: Page(source) for sources in GROUPS.values() for source in sources}
    lost = {str(path.relative_to(ROOT)) for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md")]} - pages.keys()
    if lost:
        raise SystemExit(f"not in the menu, add to GROUPS: {', '.join(sorted(lost))}")
    template = (ROOT / "site/page.html").read_text()
    shutil.rmtree(OUT, ignore_errors=True)
    for page in pages.values():
        badge = BADGES.get(page.source, "class" if page.is_api else "") if page.source.startswith("docs/api/") else ""
        values = {
            "title": "Dzyga documentation" if page.source == "README.md" else f"{html.escape(page.title)} · Dzyga",
            "root": "../" * page.url.count("/"),
            "menu": menu(page, pages),
            "badge": f'<span class="badge">{badge}</span>' if badge else "",
            "body": render(page, pages),
            "contents": contents(page),
        }
        file = OUT / page.url
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], template))
    for name in ("style.css", "script.js"):
        shutil.copy(ROOT / "site" / name, OUT / name)
    (OUT / "search.js").write_text(search_index(pages))
    print(f"Pages: {len(pages)}, directory {OUT.relative_to(ROOT)}")


main()
