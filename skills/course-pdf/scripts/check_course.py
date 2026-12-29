# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Check a Course Master Skill course folder (course.md + sources/sources.json).

Usage: check_course.py <course-folder>
Exit code 0: no errors (there may be warnings). 1: errors to fix.

build_pdf.py imports this file, so the checker and the PDF always read course.md the same way.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

LEVELS = ["what", "why", "how", "components", "cause", "effect", "example", "daily-life",
          "connection", "comparison", "exception", "application", "prediction", "critical-test", "explain"]
EXTRAS = ["quiz", "answers", "summary"]
KNOWN = LEVELS + EXTRAS
# Shortened names people write by mistake. Only a warning: they can also be real headings.
NEAR_NAMES = {"daily": "daily-life", "everyday-life": "daily-life", "compare": "comparison", "versus": "comparison",
              "connect": "connection", "connections": "connection", "apply": "application", "predict": "prediction",
              "critical": "critical-test", "critical-thinking": "critical-test", "component": "components"}
NOT_TYPOS = {"show", "who", "when", "where", "now", "cases", "case", "affect"}

MAX_WORDS = 1500
MAX_LEVELS = 10

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^(#{1,3})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
TIME = r"\d{1,2}:\d{2}(?::\d{2})?"
CITE = re.compile(r"(?<!\\)\[([Ss]\d+\b[^\[\]\n]*)\](?!\()")
CITE_ITEM = re.compile(rf"\b[Ss](\d+)\b(?:\s*@\s*({TIME})(?:\s*[-–]\s*{TIME})?)?")
CITE_OK = re.compile(rf"^{CITE_ITEM.pattern}(?:\s*[,;]\s*{CITE_ITEM.pattern})*\s*$")
RAW_HTML = re.compile(r"</?(?!br\b)[a-zA-Z][a-zA-Z0-9-]*(?:\s+[a-zA-Z-]+(?:\s*=\s*[^>]*)?)*\s*/?>")


@dataclass
class Block:
    kind: str            # a level id, quiz, answers, summary, or "other"
    heading: str
    line: int
    body: str = ""


@dataclass
class Lesson:
    title: str
    line: int
    intro: str = ""
    blocks: list[Block] = field(default_factory=list)

    def levels(self) -> list[str]:
        return [b.kind for b in self.blocks if b.kind in LEVELS]

    def text(self) -> str:
        return "\n\n".join([self.intro] + [b.heading + "\n\n" + b.body for b in self.blocks])


@dataclass
class Module(Lesson):    # blocks here are the ones written before the module's first lesson
    lessons: list[Lesson] = field(default_factory=list)


@dataclass
class Course:
    meta: dict[str, str]
    modules: list[Module]
    preface: str
    problems: list[tuple[str, int, str]]   # (error|warning, line, message)

    def lessons(self) -> list[Lesson]:
        return [l for m in self.modules for l in m.lessons]


def die(message: str, code: int = 1):
    print(message, file=sys.stderr)
    sys.exit(code)


def utf8_output():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def fence_mask(lines: list[str]) -> tuple[list[bool], int]:
    """Which lines are inside a fenced block, and the line number of a fence never closed (0 if none)."""
    mask, open_mark, open_line = [], "", 0
    for n, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if open_mark:
            mask.append(True)
            if m and m[1][0] == open_mark[0] and len(m[1]) >= len(open_mark) and not m[2].strip():
                open_mark = ""
        elif m and not (m[1][0] == "`" and "`" in m[2]):
            open_mark, open_line = m[1], n
            mask.append(True)
        else:
            mask.append(False)
    return mask, open_line if open_mark else 0


def prose(text: str) -> str:
    """Text without fenced blocks (flow kept) and inline code, so examples of syntax are not checked."""
    out, keep = [], False
    lines = text.split("\n")
    mask, _ = fence_mask(lines)
    for i, line in enumerate(lines):
        if mask[i]:
            m = FENCE.match(line)
            if m:
                keep = m[2].strip().lower() == "flow"
                out.append("")
            else:
                out.append(line if keep else "")
        else:
            out.append(line)
    return re.sub(r"(`+)(?!`).+?(?<!`)\1(?!`)", " ", "\n".join(out))


def citations(text: str) -> list[tuple[str, str]]:
    """Every (source id, time or "") cited in the text."""
    return [("S" + i[1], i[2] or "") for m in CITE.finditer(prose(text)) for i in CITE_ITEM.finditer(m[1])]


def seconds(stamp: str) -> int:
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def nearest(name: str) -> str:
    if name in NOT_TYPOS:
        return ""
    for k in KNOWN:
        if sorted(k) == sorted(name) or name.replace("-", "") == k.replace("-", ""):
            return k
    hit = difflib.get_close_matches(name, KNOWN, n=1, cutoff=0.8)
    return hit[0] if hit else ""


def read_heading(raw: str, line: int, problems: list) -> tuple[str, str]:
    """Turn the text after ### into (kind, heading)."""
    before, colon, after = raw.partition(":")
    name = re.sub(r"[\s_]+", "-", before.strip().strip("*`").lower())
    if name in KNOWN:
        return name, after.strip()
    bare = re.sub(r"^(?:level-)?\d+[.)-]*", "", name)
    guess = bare if bare in KNOWN else nearest(bare)
    if not guess and bare in NEAR_NAMES:
        problems.append(("warning", line, f'"### {raw}" is printed as an ordinary heading. '
                         f'If it is a level, write "### {NEAR_NAMES[bare]}: ..."'))
    elif guess:
        severity = "error" if colon else "warning"
        problems.append((severity, line, f'unknown level "{before.strip()}" in "### {raw}". Did you mean '
                         f'"### {guess}: {after.strip() or "..."}"? (If it is an ordinary heading, reword it.)'))
    return "other", raw


def parse_meta(lines: list[str], problems: list) -> tuple[dict[str, str], int]:
    """Read the `key: value` block between the two --- lines. Returns it and the first line after it."""
    if not lines or lines[0].strip() != "---":
        problems.append(("error", 1, 'course.md must start with a "---" block holding at least "title: ..."'))
        return {}, 0
    meta: dict[str, str] = {}
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() in ("---", "..."):
            return meta, i + 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", line)
        if not m:
            problems.append(("warning", i + 1, f'not "key: value", ignored: {line.strip()[:60]}'))
            continue
        value = m[2].strip()
        quoted = re.match(r"""^(["'])(.*?)\1\s*(?:#.*)?$""", value)
        meta[m[1].lower()] = quoted[2] if quoted else re.sub(r"\s+#.*$", "", value)
    problems.append(("error", 1, 'the "---" block at the top is never closed; add "---" on its own line after it'))
    return meta, len(lines)


def parse_course(text: str) -> Course:
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text)
    problems: list[tuple[str, int, str]] = []
    lines = text.split("\n")
    meta, start = parse_meta(lines, problems)
    # Remove HTML comments (notes to self), keeping line numbers.
    body = "\n".join([""] * start + lines[start:])
    chunks = body.split("\n")
    mask, unclosed = fence_mask(chunks)
    if unclosed:
        problems.append(("error", unclosed, "this ``` block is never closed, so it swallows everything after it"))
    hidden = "\n".join("\x00" * len(l) if inside else l for l, inside in zip(chunks, mask))
    for m in reversed(list(re.finditer(r"<!--.*?-->", hidden, re.S))):
        if "\x00" not in m[0]:
            body = body[:m.start()] + "\n" * m[0].count("\n") + body[m.end():]
    chunks = body.split("\n")
    mask, _ = fence_mask(chunks)

    modules: list[Module] = []
    preface: list[str] = []
    sink = preface            # list of lines that currently receives text
    sinks: list[tuple[object, str, list[str]]] = []

    def new_sink(owner, attr):
        nonlocal sink
        sink = []
        sinks.append((owner, attr, sink))

    for n, line in enumerate(chunks, 1):
        m = None if mask[n - 1] else HEADING.match(line)
        if not m:
            sink.append(line)
            continue
        depth, title = len(m[1]), (m[2] or "").strip()
        if depth == 1:
            modules.append(Module(title, n))
            new_sink(modules[-1], "intro")
            continue
        if not modules:
            modules.append(Module("", n))
        if depth == 2:
            if not title:
                problems.append(("error", n, "lesson heading (##) has no title"))
            modules[-1].lessons.append(Lesson(title, n))
            new_sink(modules[-1].lessons[-1], "intro")
        else:
            kind, heading = read_heading(title, n, problems)
            owner = modules[-1].lessons[-1] if modules[-1].lessons else modules[-1]
            owner.blocks.append(Block(kind, heading, n))
            new_sink(owner.blocks[-1], "body")
    for owner, attr, content in sinks:
        setattr(owner, attr, "\n".join(content).strip("\n"))
    return Course(meta, modules, "\n".join(preface).strip(), problems)


def load_sources(folder: Path) -> tuple[list[dict], list[tuple[str, int, str]]]:
    path = folder / "sources" / "sources.json"
    if not path.is_file():
        return [], []
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as e:
        return [], [("error", 0, f"sources/sources.json cannot be read: {e}")]
    if not isinstance(data, list) or not all(isinstance(s, dict) for s in data):
        return [], [("error", 0, "sources/sources.json must be a list of source records")]
    problems, seen, out = [], set(), []
    for s in data:
        sid = str(s.get("id") or "")
        if not re.fullmatch(r"S\d+", sid):
            problems.append(("error", 0, f'sources.json: id "{sid}" should look like S1, S2, ...'))
        elif sid in seen:
            problems.append(("error", 0, f"sources.json: id {sid} is used twice"))
        else:
            seen.add(sid)
            out.append({k: "" if v is None else str(v) for k, v in s.items()})
    return out, problems


def last_marker(folder: Path, source: dict) -> int:
    """Time in seconds of the last [mm:ss] marker in a fetched transcript, 0 if there is none."""
    path = folder / "sources" / Path(source.get("file") or f"{source['id']}.md").name
    try:
        marks = re.findall(rf"\[({TIME})\]", path.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return 0
    return max(map(seconds, marks), default=0)


def numbered(body: str) -> int:
    return len(re.findall(r"^ ?\d+[.)]\s", prose(body), re.M))


def check(folder: Path, course: Course, sources: list[dict], source_problems: list) -> tuple[list, list]:
    """All problems as (errors, warnings), each a list of (line, message)."""
    found = list(course.problems) + list(source_problems)

    def error(line, msg): found.append(("error", line, msg))
    def warn(line, msg): found.append(("warning", line, msg))

    if course.meta and not course.meta.get("title"):
        error(1, 'no title: add "title: ..." to the block at the top')
    for key in ("audience", "goal"):
        if course.meta and not course.meta.get(key):
            warn(1, f"no {key} at the top; the cover will leave it out")
    accent = course.meta.get("accent", "")
    if accent and not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
        warn(1, f'accent "{accent}" is not a colour like "#1B2A6B"; the default is used')

    lessons = course.lessons()
    if not lessons:
        error(0, 'no lessons: each lesson starts with "## Lesson title"')

    by_id = {s["id"]: s for s in sources}
    cited: set[str] = set()
    ends: dict[str, int] = {}

    def check_text(name: str, line: int, text: str) -> int:
        clean = prose(text)
        for m in CITE.finditer(clean):
            if not CITE_OK.match(m[1]):
                warn(line, f"{name}: citation [{m[1]}] is not in the form [S1], [S1, S3] or [S2 @ 12:40]")
        pairs = citations(text)
        for sid, stamp in dict.fromkeys(pairs):
            source = by_id.get(sid)
            if not source:
                error(line, f"{name}: cites {sid}, which is not in sources/sources.json")
                continue
            cited.add(sid)
            if stamp:
                if source.get("type") != "youtube":
                    warn(line, f"{name}: [{sid} @ {stamp}] gives a time, but {sid} is not a YouTube source")
                else:
                    end = ends.setdefault(sid, last_marker(folder, source))
                    if end and seconds(stamp) > end + 120:
                        warn(line, f"{name}: [{sid} @ {stamp}] is later than the end of the transcript of {sid}")
        html = RAW_HTML.search(clean)
        if html:
            warn(line, f"{name}: HTML such as {html[0][:40]} is printed as plain text; use Markdown")
        if re.search(r"!\[[^\]]*\]\(\s*<?(?:https?:)?//", clean):
            warn(line, f"{name}: images from the web are not loaded; save the file in the course folder or drop it")
        if re.search(r"\$\$|\\(?:frac|sum|sqrt|times|text|left)\b|\\\(", clean):
            warn(line, f"{name}: LaTeX maths is not drawn; write it in plain text, e.g. profit = price - cost")
        return len(pairs)

    check_text("text before the first module", 1, course.preface)
    for module in course.modules:
        check_text(f'module "{module.title}"', module.line, module.text())
        if not module.lessons and not module.blocks:
            warn(module.line, f'module "{module.title}" has no lessons')
        for b in module.blocks:
            if b.kind in LEVELS:
                error(b.line, f'"### {b.kind}" is outside a lesson; add "## Lesson title" above it')
        for unit in [module] + module.lessons:
            name = f'"{unit.title}"'
            quiz = [b for b in unit.blocks if b.kind == "quiz"]
            answers = [b for b in unit.blocks if b.kind == "answers" and b.body.strip()]
            if quiz:
                asked, solved = (sum(numbered(b.body) for b in x) for x in (quiz, answers))
                if not answers:
                    error(quiz[0].line, f'{name}: the quiz has no answers; add "### answers:" in the same lesson')
                elif solved < asked and solved:
                    error(quiz[0].line, f"{name}: the quiz has {asked} questions but only {solved} answers")
            elif answers:
                warn(answers[0].line, f"{name}: has answers but no quiz")
            for b in unit.blocks:
                if b.kind != "other" and not b.body.strip():
                    error(b.line, f'{name}: "### {b.kind}" is empty')

    for lesson in lessons:
        name, have = f'"{lesson.title}"', lesson.levels()
        if not check_text(name, lesson.line, lesson.text()):
            warn(lesson.line, f"{name}: no citations, so the reader cannot check it")
        for options in (("what",), ("why", "how"), ("example", "daily-life"), ("application", "explain")):
            if not set(options) & set(have):
                error(lesson.line, f'{name}: missing {" or ".join(options)}; add "### {options[0]}: ..."')
        order = [LEVELS.index(k) for k in have]
        while order and LEVELS[order[-1]] in ("application", "explain"):     # these may close a lesson
            order.pop()
        for a, b in zip(order, order[1:]):
            if b < a:
                warn(lesson.line, f"{name}: levels out of order ({LEVELS[b]} comes after {LEVELS[a]})")
                break
        for k in dict.fromkeys(k for k in have if have.count(k) > 1):
            warn(lesson.line, f"{name}: {k} is used {have.count(k)} times; merge them if they make the same point")
        if len(set(have)) > MAX_LEVELS:
            warn(lesson.line, f"{name}: uses {len(set(have))} levels; keep only the ones that teach something new")
        words = len(" ".join([lesson.intro] + [b.body for b in lesson.blocks if b.kind not in ("quiz", "answers")]).split())
        if words > MAX_WORDS:
            warn(lesson.line, f"{name}: {words} words is long for one lesson (aim under {MAX_WORDS}); split or trim")

    for s in sources:
        if s["id"] not in cited:
            warn(0, f'{s["id"]} ({s.get("title") or s.get("url") or "untitled"}) is never cited')
    errors, warnings = ([(l, m) for sev, l, m in found if sev == want] for want in ("error", "warning"))
    return sorted(errors), sorted(warnings)


def load(path: str) -> tuple[Path, Course, list[dict], list, list]:
    """Read and check a course folder. Returns folder, course, sources, errors, warnings."""
    folder = Path(path).expanduser().resolve()
    if folder.name == "course.md" and folder.is_file():
        folder = folder.parent
    if not folder.is_dir():
        die(f"Folder not found: {folder}")
    file = folder / "course.md"
    if not file.is_file():
        die(f"No course.md in {folder}")
    try:
        text = file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        die(f"{file} is not UTF-8 text; save it again as UTF-8")
    except OSError as e:
        die(f"Cannot read {file}: {e.strerror}")
    course = parse_course(text)
    sources, source_problems = load_sources(folder)
    return folder, course, sources, *check(folder, course, sources, source_problems)


def show_problems(errors: list, warnings: list):
    for label, items in (("ERROR", errors), ("warning", warnings)):
        for line, message in items:
            print(f"{label}{f' (line {line})' if line else ''}: {message}")


def show_citations(folder: Path, course: Course):
    """Print each timed citation beside the transcript at that moment, so the claim can be checked."""
    for line in "\n".join([course.preface] + [u.text() for m in course.modules for u in [m] + m.lessons]).splitlines():
        for sid, stamp in citations(line):
            if not stamp:
                continue
            print(f"\nCLAIM   {line.strip()[:400]}\n{sid} @ {stamp}")
            file = folder / "sources" / f"{sid}.md"
            if not file.is_file():
                print("  no saved text for this source")
                continue
            parts = re.split(rf"\[({TIME})\]", file.read_text(encoding="utf-8", errors="replace"))
            marks = [(seconds(t), text) for t, text in zip(parts[1::2], parts[2::2])]
            near = [i for i, (t, _) in enumerate(marks) if t <= seconds(stamp)]
            for t, text in marks[near[-1]:near[-1] + 2] if near else marks[:1]:
                print(f"  [{t // 60}:{t % 60:02}] {' '.join(text.split())[:900]}")


def main():
    utf8_output()
    parser = argparse.ArgumentParser(description="Check course.md before making the PDF.")
    parser.add_argument("course_folder")
    parser.add_argument("--citations", action="store_true", help="show each timed citation beside the transcript")
    args = parser.parse_args()
    folder, course, sources, errors, warnings = load(args.course_folder)
    if args.citations:
        show_citations(folder, course)
        return

    print(f"{course.meta.get('title') or '(no title)'}: {len(course.lessons())} lesson{'s' if len(course.lessons()) != 1 else ''}, "
          f"{len(sources)} source{'s' if len(sources) != 1 else ''}\n")
    for n, lesson in enumerate(course.lessons(), 1):
        have = [f"{LEVELS.index(k) + 1} {k}" for k in lesson.levels()]
        extra = [b.kind for b in lesson.blocks if b.kind in EXTRAS]
        print(f"{n}. {lesson.title}")
        print(f"   levels: {', '.join(have) or 'none'}" + (f"  + {', '.join(extra)}" if extra else ""))
        print(f"   {len(lesson.text().split())} words, {len(citations(lesson.text()))} citations")
    used = {k for l in course.lessons() for k in l.levels()}
    print(f"\nLevels used in the course: {len(used)} of 15"
          + (f" (not used: {', '.join(k for k in LEVELS if k not in used)})" if used and len(used) < 15 else ""))
    print()
    show_problems(errors, warnings)
    print(f"{len(errors)} errors, {len(warnings)} warnings" if errors or warnings else "No problems found.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    try:
        main()
    except OSError:         # the reader went away, e.g. output piped into head
        os._exit(0)
