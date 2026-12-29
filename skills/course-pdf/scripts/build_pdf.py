# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py>=3.0", "pypdf>=4.0"]
# ///
"""Turn a checked Course Master Skill course folder into a PDF.

Usage: build_pdf.py <course-folder> [--out file.pdf] [--html-only] [--paper A4|Letter]
Needs an installed Chrome, Edge or Chromium. Without one it keeps the HTML to print by hand.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html import escape, unescape
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_course as cc  # noqa: E402

try:
    from markdown_it import MarkdownIt
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import NameObject, TextStringObject
except ImportError:
    cc.die("Missing packages. Run:  pip install markdown-it-py pypdf\n"
           "(or run this script with:  uv run build_pdf.py ...)", 2)

# id: (name, colour, question for the worksheet). Every colour has at least 4.5:1 contrast on white.
LEVEL = {
    "what": ("What", "#1B2A6B", "What is it? What is in, and what is not?"),
    "why": ("Why", "#2E7D32", "What problem did it come to solve?"),
    "how": ("How", "#B8480A", "What goes in? What comes out?"),
    "components": ("Components", "#6A35B0", "What are its parts? How do they relate?"),
    "cause": ("Cause", "#C62828", "Why does Y change when X changes?"),
    "effect": ("Effect", "#0F766E", "What follows, now and later?"),
    "example": ("Example", "#24408E", "What are three different examples?"),
    "daily-life": ("Daily life", "#3B7A1E", "Where did I see this today?"),
    "connection": ("Connection", "#86308F", "Which other ideas does it link to?"),
    "comparison": ("Comparison", "#C2256B", "What can it be confused with?"),
    "exception": ("Exception", "#0B7285", "Where does the rule fail?"),
    "application": ("Application", "#A9550B", "How will I use it in a new situation?"),
    "prediction": ("Prediction", "#1D5FBF", "If X rises, then what? If X falls?"),
    "critical-test": ("Critical test", "#8E1B1B", "Always true? Any counter-example?"),
    "explain": ("Explain", "#1C7547", "Can I teach it in one minute?"),
}
GROUPS = [("Recognition", 0, 3), ("Structure", 3, 6), ("Reality", 6, 9), ("Depth", 9, 11),
          ("Higher-order thinking", 11, 14), ("Mastery", 14, 15)]
EXTRA_NAMES = {"quiz": "Quiz", "summary": "Summary"}
LANGUAGES = {"english": "en", "hindi": "hi", "marathi": "mr", "nepali": "ne", "sanskrit": "sa", "bengali": "bn",
             "tamil": "ta", "telugu": "te", "gujarati": "gu", "kannada": "kn", "malayalam": "ml", "punjabi": "pa",
             "urdu": "ur", "arabic": "ar", "hebrew": "he", "persian": "fa", "spanish": "es", "french": "fr",
             "german": "de", "portuguese": "pt", "chinese": "zh", "japanese": "ja", "korean": "ko"}
# Fixed text in other languages. To add one, copy the "hi" block; anything missing falls back to English.
WORDS = {"hi": {
    "What": "क्या", "Why": "क्यों", "How": "कैसे", "Components": "घटक", "Cause": "कारण", "Effect": "प्रभाव",
    "Example": "उदाहरण", "Daily life": "दैनिक जीवन", "Connection": "संबंध", "Comparison": "तुलना", "Exception": "अपवाद",
    "Application": "अनुप्रयोग", "Prediction": "पूर्वानुमान", "Critical test": "आलोचनात्मक जाँच", "Explain": "समझाना",
    "What is it? What is in, and what is not?": "यह क्या है? इसमें क्या आता है और क्या नहीं?",
    "What problem did it come to solve?": "यह किस समस्या को हल करने आया?",
    "What goes in? What comes out?": "क्या अंदर जाता है? क्या बाहर आता है?",
    "What are its parts? How do they relate?": "इसके भाग क्या हैं? वे आपस में कैसे जुड़े हैं?",
    "Why does Y change when X changes?": "X बदलने पर Y क्यों बदलता है?",
    "What follows, now and later?": "अभी और आगे क्या असर होगा?",
    "What are three different examples?": "तीन अलग-अलग उदाहरण क्या हैं?",
    "Where did I see this today?": "आज मैंने इसे कहाँ देखा?",
    "Which other ideas does it link to?": "यह किन और विचारों से जुड़ता है?",
    "What can it be confused with?": "इसे किससे मिलाकर भ्रम हो सकता है?",
    "Where does the rule fail?": "यह नियम कहाँ लागू नहीं होता?",
    "How will I use it in a new situation?": "नई स्थिति में मैं इसे कैसे लगाऊँगा/लगाऊँगी?",
    "If X rises, then what? If X falls?": "X बढ़े तो क्या होगा? घटे तो?",
    "Always true? Any counter-example?": "क्या यह हमेशा सच है? कोई उल्टा उदाहरण?",
    "Can I teach it in one minute?": "क्या मैं इसे एक मिनट में समझा सकता/सकती हूँ?",
    "Recognition": "पहचान", "Structure": "संरचना", "Reality": "वास्तविकता", "Depth": "गहराई",
    "Higher-order thinking": "उच्च-स्तरीय सोच", "Mastery": "महारत",
    "Quiz": "अभ्यास प्रश्न", "Summary": "सारांश", "Contents": "विषय-सूची", "Answers": "उत्तर", "Sources": "स्रोत",
    "Blank worksheet": "खाली अभ्यास पत्र", "Concept": "अवधारणा", "Date": "दिनांक", "For": "किसके लिए", "Goal": "लक्ष्य",
    "Time": "समय", "Language": "भाषा", "Hindi": "हिन्दी", "Levels in this course": "इस कोर्स के स्तर", "not used": "नहीं",
    "Answers are at the back": "उत्तर अंत में दिए गए हैं", "Licence": "लाइसेंस", "Licence not stated": "लाइसेंस नहीं बताया गया",
    "Untitled": "बिना शीर्षक",
    "strip": "किसी विचार को 15 स्तरों तक सीखा जा सकता है। इस कोर्स में {used} स्तर इस्तेमाल हुए हैं। स्तर के आगे की संख्या बताती है कि वह कितने पाठों में आया है।",
    "foot": "यह कोर्स {n} स्रोतों के आधार पर लिखा गया है, जिनकी सूची अंत में है। इन स्रोतों के प्रकाशकों ने इस कोर्स की न तो समीक्षा की है, न इसका समर्थन किया है।",
    "retrieved": "देखा गया: {x}", "used in": "पाठ {x} में प्रयुक्त", "stop": "।",
    "months": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर"}}
SHORT_CARD_WORDS = 110      # cards up to this size are never split over two pages
MAX_IMAGE_BYTES = 8_000_000


# ---------- Markdown ----------

def web_url(url: str) -> str:
    """The address if it is a normal web link, else ""."""
    url = (url or "").strip()
    try:
        return url if urlsplit(url).scheme in ("http", "https") and urlsplit(url).netloc else ""
    except ValueError:
        return ""


def moment_url(source: dict, stamp: str) -> str:
    """Link to the given time in a YouTube video."""
    url = web_url(source.get("url", ""))
    host = (urlsplit(url).hostname or "") if url else ""
    if not (host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")):
        return url
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if k not in ("t", "start")]
    return urlunsplit(parts._replace(query=urlencode(query + [("t", f"{cc.seconds(stamp)}s")]), fragment=""))


def make_markdown(folder: Path, by_id: dict[str, dict]) -> MarkdownIt:
    # html=False: any HTML in course.md is shown as text, never run or loaded.
    md = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])

    def cite_rule(state, silent):
        m = cc.CITE.match(state.src, state.pos)
        if not m:
            return False
        if not silent:
            state.push("cite", "", 0).content = m[1]
        state.pos = m.end()
        return True

    def br_rule(state, silent):
        m = re.compile(r"<br\s*/?>", re.I).match(state.src, state.pos)
        if not m:
            return False
        if not silent:
            state.push("hardbreak", "br", 0)
        state.pos = m.end()
        return True

    def rule_quotes(state):
        """Mark '> Rule: ...' quotes and take the word itself out; it is printed as a label."""
        for i, token in enumerate(state.tokens[:-2]):
            if token.type == "blockquote_open" and state.tokens[i + 2].type == "inline":
                inline = state.tokens[i + 2]
                m = re.match(r"(?:(\*\*|__)(Rule|नियम)\s*(?::\s*\1|\1\s*:)|(\*\*|__)?(Rule|नियम)\s*:)\s*", inline.content, re.I)
                if m:
                    rest = inline.content[m.end():]
                    inline.content = (m[3] or "") + rest[:1].upper() + rest[1:]
                    token.attrSet("class", "rule")
                    token.meta["label"] = m[2] or m[4]

    md.inline.ruler.before("link", "cite", cite_rule)
    md.inline.ruler.before("autolink", "br", br_rule)
    md.core.ruler.before("inline", "rule_quotes", rule_quotes)

    def cite(tokens, idx, options, env):
        def link(m):
            sid, stamp = "S" + m[1], m[2]
            source = by_id.get(sid, {})
            url = moment_url(source, stamp) if stamp else ""
            return f'<a href="{escape(url or "#src-" + sid)}">{escape(m[0].replace("s", "S"))}</a>'
        text, out, pos = tokens[idx].content, [], 0
        for m in cc.CITE_ITEM.finditer(text):
            out += [escape(text[pos:m.start()]), link(m)]
            pos = m.end()
        return f'<span class="cite">[{"".join(out)}{escape(text[pos:])}]</span>'

    def quote_open(tokens, idx, options, env):
        label = tokens[idx].meta.get("label")
        return f'<blockquote class="rule"><b class="label">{escape(label)}</b><div>' if label else "<blockquote><div>"

    def fence(tokens, idx, options, env):
        token = tokens[idx]
        if token.info.strip().lower() != "flow":
            return f"<pre><code>{escape(token.content)}</code></pre>\n"
        rows = []
        for line in filter(str.strip, token.content.split("\n")):
            steps = [s.strip() for s in re.split(r"\s*(?:-+>|=+>|→|⇒|⟶)\s*", line) if s.strip()]
            chips = [f'<span class="chip">{md.renderInline(s)}</span>' for s in steps]
            # Keep each arrow with the chip it points to, so a wrapped line starts with the arrow.
            rows.append('<div class="chain">' + "".join(
                c if i == 0 else f'<span class="step"><span class="arrow">→</span>{c}</span>'
                for i, c in enumerate(chips)) + "</div>")
        return f'<div class="flow">{"".join(rows)}</div>\n'

    def link_open(tokens, idx, options, env):
        url = web_url(tokens[idx].attrGet("href"))
        return f'<a href="{escape(url)}">' if url else "<a>"

    def image(tokens, idx, options, env):
        token = tokens[idx]
        src, alt = token.attrGet("src") or "", token.content
        missing = f'<span class="noimg">[Picture{": " + escape(alt) if alt else ""}]</span>'
        if re.match(r"[a-z][a-z0-9+.-]+:|//", src, re.I):
            return missing
        try:
            path = (folder / re.sub(r"%20", " ", src)).resolve()
            kind = mimetypes.guess_type(path.name)[0] or ""
            if not path.is_relative_to(folder) or not kind.startswith("image/") or path.stat().st_size > MAX_IMAGE_BYTES:
                return missing
            data = base64.b64encode(path.read_bytes()).decode()
        except (OSError, ValueError):
            return missing
        return f'<img src="data:{kind};base64,{data}" alt="{escape(alt)}">'

    md.renderer.rules.update({
        "cite": cite, "fence": fence, "link_open": link_open, "image": image, "blockquote_open": quote_open,
        "code_block": lambda t, i, o, e: f"<pre><code>{escape(t[i].content)}</code></pre>\n",
        "blockquote_close": lambda t, i, o, e: "</div></blockquote>\n"})
    return md


# ---------- HTML ----------

def css_text(text: str) -> str:
    """Text as a CSS string, safe inside <style>."""
    return '"' + "".join(c if c.isalnum() or c == " " else f"\\{ord(c):x} " for c in text) + '"'


def accent_colour(value: str) -> str:
    """The chosen accent, darkened until white text on it is readable."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value or ""):
        return "#1B2A6B"
    rgb = [int(value[i:i + 2], 16) for i in (1, 3, 5)]

    def luminance():
        c = [v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    while luminance() > 0.12:
        rgb = [int(v * 0.92) for v in rgb]
    return "#" + "".join(f"{v:02X}" for v in rgb)


def nice_date(value: str, months: str = "") -> str:
    try:
        day = dt.date.fromisoformat(value) if value else dt.date.today()
    except ValueError:
        return value
    if months:
        return f"{day.day} {months.split()[day.month - 1]} {day.year}"
    return f"{day.day} {day.strftime('%B %Y')}"


CSS = """
@page { size: %(paper)s; margin: 19mm 19mm 20mm;
  @bottom-left { content: %(footer)s; font: 8pt %(font)s; color: #5B6275; }
  @bottom-right { content: counter(page); font: 9pt %(font)s; color: #3A4156; } }
@page cover { margin: 0; @bottom-left { content: none; } @bottom-right { content: none; } }
@page sheet { margin: 13mm 17mm 14mm; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html { font: 10.6pt/1.55 %(font)s; color: #1D2233; --accent: %(accent)s; }
html:is(:lang(hi), :lang(mr), :lang(ne), :lang(sa)) { line-height: 1.7; }
body { margin: 0; }
/* Page widths are not whole pixels; without this the right-hand borders are cut in half. */
main, body > section:not(.cover) { padding-inline: 1px; }
p, ul, ol, table, pre, blockquote, .flow { margin: 0 0 8pt; }
p, li { orphans: 2; widows: 2; }
ul, ol { padding-inline-start: 17pt; }
li { margin-bottom: 3pt; }
li > p { margin-bottom: 4pt; }
a { color: #1F4FA3; text-decoration-thickness: .5pt; text-underline-offset: 2pt; overflow-wrap: anywhere; }
/* The padding keeps tall letters inside the heading; otherwise their tops are drawn on the page before. */
h1, h2, h3, h4 { color: var(--accent); line-height: 1.25; margin: 0; padding-top: .3em; break-after: avoid; break-inside: avoid; text-wrap: balance; }
img { max-width: 100%%; max-height: 150mm; display: block; margin: 4pt auto; }
code { font: .9em Consolas, Menlo, "DejaVu Sans Mono", monospace; background: #F1F3F8; padding: 0 2pt; border-radius: 2pt; }
pre { background: #F5F6FA; border: .6pt solid #D5D9E4; border-radius: 5pt; padding: 7pt 9pt; white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.4; }
pre code { background: none; padding: 0; }
b, strong { font-weight: 700; }
.cite { font-size: .78em; color: #4A5168; }
.cite a { text-decoration: none; white-space: nowrap; }
.noimg { color: #5B6275; font-style: italic; }

.cover { page: cover; height: %(height)s; padding: 34mm 24mm 22mm; display: flex; flex-direction: column; break-after: page; }
.cover h1 { font-size: 36pt; line-height: 1.12; font-weight: 700; letter-spacing: -.01em; overflow-wrap: break-word; }
.cover h1.long { font-size: 27pt; line-height: 1.2; }
.cover h1:is(:lang(hi), :lang(mr), :lang(ne), :lang(sa)) { line-height: 1.4; }
.cover .sub { font-size: 15pt; line-height: 1.4; color: #3A4156; margin: 10pt 0 0; max-width: 135mm; }
.dots { display: flex; gap: 2.4mm; margin: 14mm 0 12mm; }
.cover dl { margin: 0; display: grid; grid-template-columns: 26mm 1fr; font-size: 11.5pt; border-top: .8pt solid #C9CEDB; }
.cover dt, .cover dd { margin: 0; padding: 7pt 0; border-bottom: .8pt solid #C9CEDB; }
.cover dt { color: #5B6275; }
.cover .foot { margin: auto 0 0; font-size: 9pt; color: #5B6275; max-width: 140mm; }
.dot { --c: #5B6275; flex: none; display: inline-flex; align-items: center; justify-content: center; width: 17pt; height: 17pt;
  border-radius: 50%%; border: 1pt solid var(--c); background: var(--c); color: #fff; font-size: 9pt; font-weight: 700; line-height: 1; }
.dot.off { background: #fff; color: #6B7286; border: .8pt dashed #9AA1B3; font-weight: 400; }

.part { font-size: 21pt; margin-bottom: 9pt; }
.toc { list-style: none; padding: 0; margin: 0 0 16pt; }
.toc li { margin: 0; break-inside: avoid; }
.toc a { display: flex; gap: 8pt; align-items: baseline; color: inherit; text-decoration: none; padding: 2.4pt 0; }
.toc .n { flex: none; width: 15pt; color: #5B6275; text-align: end; }
.toc .t { flex: 1; overflow-wrap: break-word; }
.toc .p { flex: none; min-width: 16pt; text-align: end; font-variant-numeric: tabular-nums; }
.toc .m { break-after: avoid; }
.toc .m a { font-weight: 700; color: var(--accent); margin-top: 7pt; border-bottom: .6pt solid #C9CEDB; }

.strip { break-inside: avoid; margin-top: 8pt; }
.strip h2 { font-size: 13pt; }
.strip > p { font-size: 9.5pt; color: #3A4156; margin: 3pt 0 7pt; }
.groups { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6pt; font-size: 9.2pt; line-height: 1.3; }
.groups > div { border: .7pt solid #C9CEDB; border-radius: 6pt; padding: 6pt 8pt; }
.groups b { display: block; margin-bottom: 3pt; }
.lv { display: flex; align-items: center; gap: 5pt; padding: 1.4pt 0; }
.lv .dot { width: 14pt; height: 14pt; font-size: 7.6pt; }
.lv small { margin-inline-start: auto; font-size: 8pt; color: #5B6275; }

main { break-before: page; }
.module { margin: 26pt 0 12pt; padding-bottom: 6pt; border-bottom: 2pt solid var(--accent); font-size: 21pt; }
.lesson { margin: 24pt 0 8pt; font-size: 16pt; display: flex; gap: 8pt; align-items: baseline; }
.module + .lesson { margin-top: 12pt; }
main > :first-child, .answers > .part { margin-top: 0; }
.lesson .n { flex: none; font-weight: 400; color: #5B6275; }
.hook { font-size: 11.2pt; color: #3A4156; break-after: avoid; break-inside: avoid; margin-bottom: 10pt; }
.hook p:last-child { margin: 0; }
.plain { font-size: 12.5pt; margin: 12pt 0 5pt; }
h4, .body h1, .body h2, .body h3 { font-size: 11pt; margin: 8pt 0 3pt; color: inherit; }

.card { --c: #3A4156; border: 1pt solid var(--c); border-radius: 8pt; padding: 9pt 12pt 3pt; margin: 0 0 11pt;
  box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.card.short { break-inside: avoid; }
.card > h3 { padding: 0; display: flex; align-items: center; gap: 7pt; margin-bottom: 6pt; font-size: 12pt; color: #1D2233; }
.card > h3 .name { flex: none; color: var(--c); font-weight: 700; }
.card > h3 .title { font-weight: 700; border-inline-start: .8pt solid #B4BACA; padding-inline-start: 7pt; }
.card > h3 + * > :first-child { break-before: avoid; }
blockquote { border-inline-start: 2pt solid #B4BACA; padding-inline-start: 9pt; color: #3A4156; break-inside: avoid; }
blockquote p:last-child { margin: 0; }
blockquote.rule { display: flex; gap: 8pt; align-items: baseline; border: 1pt solid var(--c, var(--accent)); border-radius: 5pt;
  background: #F6F7FB; background: color-mix(in srgb, var(--c, var(--accent)) 6%%, white); padding: 5pt 9pt; margin: 9pt 0; color: #1D2233; font-weight: 600; }
.rule .label { color: var(--c, var(--accent)); flex: none; }
.rule .cite { font-weight: 400; }

table { width: 100%%; border-collapse: collapse; font-size: 9.6pt; line-height: 1.42; }
thead { display: table-header-group; }
table:not(:has(tbody tr:nth-child(9))) { break-inside: avoid; }
.body table:has(tbody tr:first-child td:last-child:empty) td:last-child { width: 50%%; }
.body td:last-child:empty { height: 30pt; }
tr { break-inside: avoid; }
th, td { border: .6pt solid #C3C8D6; padding: 4pt 6pt; text-align: start; vertical-align: top; overflow-wrap: break-word; }
th { background: #EEF0F6; font-weight: 700; }
table:has(tr > :nth-child(6)) { font-size: 8.3pt; }
table:has(tr > :nth-child(6)) :is(th, td) { padding: 3pt 4pt; overflow-wrap: anywhere; }

.chain { display: flex; flex-wrap: wrap; align-items: center; gap: 5pt; break-inside: avoid; margin-bottom: 6pt; }
.step { display: inline-flex; align-items: center; gap: 5pt; max-width: 100%%; }
.chip { border: .9pt solid var(--c, var(--accent)); border-radius: 11pt; padding: 2pt 9pt; background: #fff; font-size: 9.8pt; line-height: 1.4; font-weight: 600; }
.arrow { color: var(--c, var(--accent)); font-weight: 700; }

.back { font-size: 9pt; margin: 0 0 8pt; }
.answers { break-before: page; }
.answers h3 { font-size: 12pt; margin: 12pt 0 5pt; }
.sources.new { break-before: page; }
.answers + .sources { margin-top: 26pt; }
.src { display: grid; grid-template-columns: 24pt 1fr; gap: 2pt 6pt; break-inside: avoid; padding: 7pt 0; border-top: .6pt solid #C9CEDB; }
.src > b { color: var(--accent); }
.src p { margin: 0; }
.src .meta { font-size: 9.2pt; color: #3A4156; }

.sheet { page: sheet; break-before: page; }
.sheet .part { font-size: 17pt; margin-bottom: 4pt; }
.sheet .fill { display: flex; gap: 14pt; font-size: 9.5pt; margin: 0 0 7pt; }
.sheet .fill span { border-bottom: .7pt solid #6B7286; flex: 1; height: 16pt; }
.sheet .fill span + span { flex: 0 0 42mm; }
.sheet table { margin: 0; table-layout: fixed; }
.sheet td { height: %(row)s; padding: 4pt 6pt; border-color: #9AA1B3; }
.sheet td:first-child { width: 62mm; font-size: 8.6pt; line-height: 1.25; }
.sheet .lv { padding: 0 0 2pt; font-weight: 700; color: var(--c); font-size: 10pt; }

@media screen { body { max-width: 186mm; margin: 0 auto; padding: 0 6mm; } .cover { padding-inline: 0; height: auto; min-height: 90vh; } }
"""

FONT = ('"Segoe UI", "Helvetica Neue", Roboto, "Noto Sans", "Liberation Sans", Arial, "Nirmala UI", '
        '"Noto Sans Devanagari", "Kohinoor Devanagari", "Devanagari Sangam MN", Mangal, sans-serif')


def dot(level: str, on: bool = True) -> str:
    number = cc.LEVELS.index(level) + 1
    return f'<span class="dot" style="--c:{LEVEL[level][1]}">{number}</span>' if on else f'<span class="dot off">{number}</span>'


def build_html(folder: Path, course: cc.Course, sources: list[dict], paper: str, pages: dict[str, int]) -> str:
    """The whole document. `pages` maps anchors to page numbers for the contents list (empty on the first pass)."""
    by_id = {s["id"]: s for s in sources}
    md = make_markdown(folder, by_id)
    meta, lessons = course.meta, course.lessons()
    title = meta.get("title", "")
    out: list[str] = []

    counts = {k: sum(k in l.levels() for l in lessons) for k in cc.LEVELS}
    language = meta.get("language", "").strip()
    lang = LANGUAGES.get(language.split(" ")[0].lower(), language.lower() if re.fullmatch(r"[a-zA-Z]{2}", language) else "en")
    words = WORDS.get(lang, {})

    def tr(text: str, default: str = "") -> str:
        return words.get(text, default or text)

    months = words.get("months", "")

    # Cover
    facts = [("For", meta.get("audience")), ("Goal", meta.get("goal")), ("Time", meta.get("time")),
             ("Language", tr(language) if lang != "en" else ""), ("Date", nice_date(meta.get("date", ""), months))]
    foot = tr("foot", f"Written from {{n}} source{'s' if len(sources) != 1 else ''}, listed at the back. "
              "The publishers of these sources have not reviewed or endorsed this course.").format(n=len(sources)) if sources else ""
    out.append(f'<section class="cover"><h1{" class=long" if len(title) > 45 else ""}>{escape(title)}</h1>'
               + (f'<p class="sub">{escape(meta["subtitle"])}</p>' if meta.get("subtitle") else "")
               + f'<div class="dots" aria-hidden="true">{"".join(dot(k, counts[k] > 0) for k in cc.LEVELS)}</div><dl>'
               + "".join(f"<dt>{tr(k)}</dt><dd>{escape(v)}</dd>" for k, v in facts if v)
               + f'</dl><p class="foot">{foot}</p></section>')

    # Number lessons and collect the back matter
    ids = {id(l): f"lesson-{n}" for n, l in enumerate(lessons, 1)}
    units = [u for m in course.modules for u in [m] + m.lessons]
    ids |= {id(m): f"module-{n}" for n, m in enumerate(course.modules, 1)}
    answered = [u for u in units if any(b.kind == "answers" for b in u.blocks)]

    def entry(anchor, number, text, css=""):
        return (f'<li class="{css}"><a href="#{anchor}"><span class="n">{number}</span><span class="t">{escape(text)}</span>'
                f'<span class="p">{pages.get(anchor, "")}</span></a></li>')

    single = len(lessons) == 1 and len(course.modules) == 1      # one lesson: the module title only repeats it
    out.append(f'<section><h1 class="part">{tr("Contents")}</h1><ul class="toc">')
    number = 0
    for m in course.modules:
        if m.title and not single:
            out.append(entry(ids[id(m)], "", m.title, "m").replace('<span class="n"></span>', ""))
        for l in m.lessons:
            number += 1
            out.append(entry(ids[id(l)], number, l.title))
    back = ([("answers", tr("Answers"))] if answered else []) + ([("sources", tr("Sources"))] if sources else [])
    if meta.get("worksheet", "").lower() in ("true", "yes", "1"):
        back.append(("worksheet", tr("Blank worksheet")))
    out += [entry(a, "", t, "m").replace('<span class="n"></span>', "") for a, t in back]
    out.append("</ul>")

    used = sum(c > 0 for c in counts.values())
    out.append(f'<div class="strip"><h2>{tr("Levels in this course")}</h2><p>'
               + tr("strip", "Each idea can be learned at up to 15 levels. "
                    f'This course uses {"all 15" if used == 15 else "{used} of them"}. '
                    "The number beside a level is how many lessons use it.").format(used=used)
               + '</p><div class="groups">')
    for name, a, b in GROUPS:
        out.append(f"<div><b>{tr(name)}</b>" + "".join(
            f'<div class="lv">{dot(k, counts[k] > 0)}{tr(LEVEL[k][0])}<small>{counts[k] or tr("not used")}</small></div>'
            for k in cc.LEVELS[a:b]) + "</div>")
    out.append("</div></div></section>")

    # Lessons
    def blocks(unit):
        for b in unit.blocks:
            body = md.render(b.body)
            if b.kind == "answers":
                continue
            if b.kind == "other":
                out.append(f'<h3 class="plain">{md.renderInline(b.heading)}</h3><div class="body">{body}</div>')
                continue
            if b.kind in LEVEL:
                name, colour, _ = LEVEL[b.kind]
                mark = dot(b.kind) + " "
            else:
                name, colour, mark = EXTRA_NAMES[b.kind], "#3A4156", ""
            if b.kind == "quiz" and unit in answered:
                body += f'<p class="back"><a href="#ans-{ids[id(unit)]}">{tr("Answers are at the back")}</a></p>'
            heading = f' <span class="title">{md.renderInline(b.heading)}</span>' if b.heading else ""
            short = " short" if len(b.body.split()) <= SHORT_CARD_WORDS else ""
            out.append(f'<section class="card{short}" style="--c:{colour}"><h3>{mark}<span class="name">{tr(name)}</span>{heading}</h3>'
                       f'<div class="body">{body}</div></section>')

    out.append("<main>")
    if course.preface:
        out.append(f'<div class="body">{md.render(course.preface)}</div>')
    number = 0
    for m in course.modules:
        if m.title and not single:
            out.append(f'<h1 class="module" id="{ids[id(m)]}">{md.renderInline(m.title)}</h1>')
        if m.intro.strip():
            out.append(f'<div class="body">{md.render(m.intro)}</div>')
        blocks(m)
        for l in m.lessons:
            number += 1
            out.append(f'<h2 class="lesson" id="{ids[id(l)]}"><span class="n">{number}</span> <span>{md.renderInline(l.title)}</span></h2>')
            if l.intro.strip():
                out.append(f'<div class="hook">{md.render(l.intro)}</div>')
            blocks(l)
    out.append("</main>")

    if answered:
        out.append(f'<section class="answers"><h1 class="part" id="answers">{tr("Answers")}</h1>')
        for u in answered:
            label = f"{lessons.index(u) + 1} " if u in lessons else ""
            out.append(f'<h3 id="ans-{ids[id(u)]}">{label}{md.renderInline(u.title or tr("Quiz"))}</h3>')
            for b in u.blocks:
                if b.kind == "answers":
                    out.append(f'<div class="body">{f"<h4>{md.renderInline(b.heading)}</h4>" if b.heading else ""}{md.render(b.body)}</div>')
        out.append("</section>")

    if sources:
        cited_in: dict[str, list[int]] = {}
        for n, l in enumerate(lessons, 1):
            for sid in dict.fromkeys(s for s, _ in cc.citations(l.text())):
                cited_in.setdefault(sid, []).append(n)
        out.append(f'<section class="sources{"" if answered else " new"}"><h1 class="part" id="sources">{tr("Sources")}</h1>')
        for s in sources:
            url = web_url(s.get("url", ""))
            by = ", ".join(escape(x) for x in dict.fromkeys([s.get("author", ""), s.get("publisher", "")]) if x)
            where = cited_in.get(s["id"], [])
            licence = s.get("licence", "")
            facts = [f"{tr('Licence')}: {escape(licence)}" if licence and licence.lower() != "unknown" else tr("Licence not stated"),
                     tr("retrieved", "retrieved {x}").format(x=nice_date(s["retrieved"], months)) if s.get("retrieved") else "",
                     tr("used in", f"used in lesson{'s' if len(where) > 1 else ''} {{x}}").format(x=", ".join(map(str, where))) if where else ""]
            out.append(f'<div class="src" id="src-{s["id"]}"><b>{s["id"]}</b><div><p><strong>{escape(s.get("title") or url or tr("Untitled"))}</strong></p>'
                       + (f"<p>{by}</p>" if by else "")
                       + (f'<p class="meta"><a href="{escape(url)}">{escape(url)}</a></p>' if url else "")
                       + f'<p class="meta">{(tr("stop", ".") + " ").join(f[0].upper() + f[1:] for f in facts if f)}{tr("stop", ".")}</p></div></div>')
        out.append("</section>")

    if back and back[-1][0] == "worksheet":
        rows = "".join(f'<tr><td style="--c:{c}"><div class="lv">{dot(k)}{tr(n)}</div>{tr(q)}</td><td></td></tr>' for k, (n, c, q) in LEVEL.items())
        out.append(f'<section class="sheet"><h1 class="part" id="worksheet">{tr("Blank worksheet")}</h1>'
                   f'<p class="fill">{tr("Concept")} <span></span> {tr("Date")} <span></span></p>'
                   f"<table>{rows}</table></section>")

    footer = title if len(title) <= 80 else title[:79].rstrip() + "…"
    css = CSS % {"paper": paper, "font": FONT, "accent": accent_colour(meta.get("accent", "")), "footer": css_text(footer),
                 "height": "296.5mm" if paper == "A4" else "278.9mm", "row": "16.4mm" if paper == "A4" else "13.9mm"}
    direction = ' dir="rtl"' if lang in ("ar", "ur", "he", "fa") else ""
    # The policy blocks every network request, whatever the course text contains.
    return (f'<!DOCTYPE html>\n<html lang="{lang}"{direction}><head><meta charset="utf-8">'
            '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:">'
            f"<title>{escape(title)}</title><style>{css}</style></head>\n<body>\n" + "\n".join(out) + "\n</body></html>\n")


# ---------- PDF ----------

def find_browsers() -> list[str]:
    """Installed Chromium-based browsers, best first, then any that Playwright downloaded."""
    found: list[Path | str] = [os.environ.get("COURSE_PDF_BROWSER", "")]
    env = os.environ.get
    if sys.platform == "win32":
        roots = [env("PROGRAMFILES"), env("PROGRAMFILES(X86)"), env("LOCALAPPDATA")]
        for tail in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe",
                     r"Chromium\Application\chrome.exe", r"BraveSoftware\Brave-Browser\Application\brave.exe"):
            found += [Path(r, tail) for r in roots if r]
        cache = Path(env("LOCALAPPDATA") or Path.home(), "ms-playwright")
    elif sys.platform == "darwin":
        for app in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser"):
            found += [Path(r, "Applications", f"{app}.app", "Contents", "MacOS", app) for r in ("/", Path.home())]
        cache = Path.home() / "Library/Caches/ms-playwright"
    else:
        cache = Path.home() / ".cache/ms-playwright"
    found += [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "microsoft-edge", "microsoft-edge-stable",
                                              "chromium", "chromium-browser", "chrome", "brave-browser")]
    for base in filter(None, [env("PLAYWRIGHT_BROWSERS_PATH"), cache, "/opt/pw-browsers"]):
        for pattern in ("chromium-*/chrome-*/chrome", "chromium-*/chrome-*/chrome.exe",
                        "chromium-*/chrome-*/*.app/Contents/MacOS/*",
                        "chromium_headless_shell-*/*/*headless*shell", "chromium_headless_shell-*/*/*headless*shell.exe"):
            found += sorted(Path(base).glob(pattern), reverse=True)
    return list(dict.fromkeys(str(p) for p in found if p and Path(p).is_file()))


def print_pdf(browser: str, page: Path, pdf: Path, profile: Path) -> str:
    """Print the page. Returns "" when it worked, else the reason."""
    pdf.unlink(missing_ok=True)
    command = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               "--disable-extensions", "--disable-background-networking", "--disable-component-update", "--disable-sync",
               f"--user-data-dir={profile}", "--no-pdf-header-footer", "--generate-pdf-document-outline",
               f"--print-to-pdf={pdf}", page.as_uri()]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        command.insert(1, "--no-sandbox")       # Chromium refuses to start as root (containers) without this
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        _, err = process.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        if sys.platform == "win32":             # also stops the helper processes this browser started
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
        process.kill()
        process.communicate()
        return "took more than 2 minutes"
    if pdf.is_file() and pdf.stat().st_size > 1000:
        return ""
    lines = err.decode("utf-8", "replace").strip().splitlines()
    return lines[-1][:200] if lines else f"stopped with code {process.returncode}"


def anchor_pages(pdf: Path) -> tuple[dict[str, int], int]:
    """Page number of every link target, and the number of pages."""
    reader = PdfReader(pdf)
    pages = {}
    for name, target in reader.named_destinations.items():
        number = reader.get_destination_page_number(target)
        if number is not None and number >= 0:
            pages[name.lstrip("/")] = number + 1
    return pages, len(reader.pages)


def tidy_pdf(pdf: Path, html: str, title: str):
    """Give the bookmarks readable names (browsers run the parts of a heading together) and set the title."""
    names = {}
    for m in re.finditer(r"<h([1-4])[^>]*>(.*?)</h\1>", html, re.S):
        text = re.sub(r'\s*<span class="title">', ": ", m[2])
        text = " ".join(unescape(re.sub(r"<[^>]+>", "", text)).split())
        key = re.sub(r"\s", "", text.replace(": ", "", 1) if ": " in text and 'class="title"' in m[2] else text)
        names[key] = names[key * 2] = text   # some versions list a heading twice in one bookmark
    writer = PdfWriter(clone_from=pdf)
    outlines = writer.root_object.get("/Outlines")
    queue = [outlines.get_object()] if outlines else []
    while queue:
        item = queue.pop()
        name = names.get(re.sub(r"\s", "", str(item.get("/Title", ""))))
        if name:
            item[NameObject("/Title")] = TextStringObject(name)
        queue += [item[k].get_object() for k in ("/First", "/Next") if k in item]
    writer.add_metadata({"/Title": title, "/Creator": "Course Master Skill"})
    with open(pdf, "wb") as f:
        writer.write(f)


def work_folder(browser: str) -> tempfile.TemporaryDirectory:
    base = None
    if sys.platform.startswith("linux") and ("/snap/" in os.path.realpath(browser) or Path("/snap/bin/chromium").exists()):
        snap = Path.home() / "snap/chromium/common"   # a snap browser cannot see /tmp
        base = snap if snap.is_dir() else None
    return tempfile.TemporaryDirectory(prefix="course-pdf-", dir=base, ignore_cleanup_errors=True)


def save(temp: Path, target: Path) -> Path:
    """Move the PDF into place; if the old one is open in a viewer, save beside it."""
    try:
        shutil.copyfile(temp, target)
        return target
    except PermissionError:
        other = target.with_name(f"{target.stem}-{dt.datetime.now():%H%M%S}{target.suffix}")
        try:
            shutil.copyfile(temp, other)
        except OSError as e:
            cc.die(f"Cannot write {target}: {e.strerror}")
        print(f"{target.name} is open in another program, so the new version has another name.")
        return other
    except OSError as e:
        cc.die(f"Cannot write {target}: {e.strerror}")


def main():
    cc.utf8_output()
    parser = argparse.ArgumentParser(description="Turn course.md into a PDF.")
    parser.add_argument("course_folder")
    parser.add_argument("--out", help="PDF to write (default: <course-folder>/<folder name>.pdf)")
    parser.add_argument("--html-only", action="store_true", help="write the HTML page and stop")
    parser.add_argument("--paper", choices=["A4", "Letter"], default="A4")
    args = parser.parse_args()

    folder, course, sources, errors, warnings = cc.load(args.course_folder)
    cc.show_problems(errors, warnings)
    if errors:
        cc.die(f"Not built: fix the {len(errors)} error{'s' if len(errors) > 1 else ''} above first.")

    target = Path(args.out).expanduser().resolve() if args.out else folder / f"{folder.name}.pdf"
    if target.suffix.lower() != ".pdf":
        target = target.with_name(target.name + ".pdf")
    html_file = target.with_suffix(".html")

    def write_html(path: Path, pages: dict[str, int]):
        try:
            path.write_text(build_html(folder, course, sources, args.paper, pages), encoding="utf-8")
        except OSError as e:
            cc.die(f"Cannot write {path}: {e.strerror}")

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        cc.die(f"Cannot create {target.parent}: {e.strerror}")
    if args.html_only:
        write_html(html_file, {})
        print(f"HTML: {html_file}")
        return

    for browser in find_browsers():
        with work_folder(browser) as temp:
            page, pdf, profile = Path(temp, "course.html"), Path(temp, "course.pdf"), Path(temp, "profile")
            write_html(page, {})
            try:
                problem = print_pdf(browser, page, pdf, profile)
                if not problem:
                    # Second pass: put the page numbers into the contents list.
                    pages, count = anchor_pages(pdf)
                    if pages:
                        write_html(page, pages)
                        problem = print_pdf(browser, page, pdf, profile)
                if not problem:
                    tidy_pdf(pdf, page.read_text(encoding="utf-8"), course.meta["title"])
            except OSError as e:
                problem = e.strerror or str(e)
            except Exception as e:   # pypdf could not read what the browser wrote
                problem = f"wrote an unreadable PDF ({e})"
            if not problem:
                print(f"PDF: {save(pdf, target)} ({count} pages)")
                return
            print(f"{Path(browser).name} could not make the PDF: {problem}", file=sys.stderr)

    write_html(html_file, {})
    print(f"No PDF: no working Chrome, Edge or Chromium was found.\nHTML: {html_file}\n"
          "Open it in any browser, choose Print, then Save as PDF. Turn on background graphics and turn off headers and footers.")
    sys.exit(3)


if __name__ == "__main__":
    main()
