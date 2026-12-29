---
name: course-pdf
description: Checks a course written in course.md (lessons built from "### what", "### why", "### example" and other level blocks) and turns it into a clean, printable PDF with a cover, contents, coloured level cards, quiz answers at the back, a Sources page and an optional blank worksheet. Use when a course is ready to export, when the user asks to make, rebuild, restyle or fix the course PDF, when they want a course file checked for missing levels, broken citations or quizzes without answers, or when they want their own study notes in this layout as a PDF. Works offline with an installed Chrome, Edge or Chromium. Not for editing or merging existing PDF files.
---

# Course PDF

Turn `course.md` into a PDF that is pleasant to read on screen and on paper. The checks come first because a
wrong citation or a missing answer is much harder to spot in a finished PDF.

## What you need

A course folder:

    my-course/
      course.md
      sources/sources.json     only needed when the text has citations such as [S1]

If the user has notes in another shape, first rewrite them into this format. `references/format.md` in this skill's
folder explains it and has a short complete example. Do not invent sources: notes without sources simply have no
citations, and the checker only warns about that.

## Steps

1. **Check.** Run `scripts/check_course.py` in this skill's folder:

       uv run scripts/check_course.py <course-folder>

   Without `uv`, use `python scripts/check_course.py <course-folder>`.
   Add `--citations` to print each video citation beside the transcript at that moment.
   It lists the levels in each lesson, then errors (must fix) and warnings (use judgement).

2. **Fix the errors** in `course.md`, using the table below, and check again.

3. **Build.** Run `scripts/build_pdf.py` in this skill's folder:

       uv run scripts/build_pdf.py <course-folder>

   Without `uv`: `pip install markdown-it-py pypdf`, then use `python`.
   The PDF is saved as `<course-folder>/<folder name>.pdf`.

   | Option | Use |
   |---|---|
   | `--paper Letter` | Readers in the US or Canada. The default is A4 |
   | `--out file.pdf` | Save somewhere else |
   | `--html-only` | Write the HTML page instead of a PDF |

4. **Look at every page** before handing it over. The script cannot tell whether a page looks right. Read the PDF
   with the Read tool, or turn the pages into images and view those:

       uv run --with pymupdf python -c "import pymupdf,sys; [p.get_pixmap(dpi=110).save(f'{sys.argv[2]}/p{i:02}.png') for i,p in enumerate(pymupdf.open(sys.argv[1]),1)]" course.pdf <temp-folder>

   Look for: a page that is mostly empty, a table with cramped columns, a flow chain with very long steps, text shown
   as raw Markdown or HTML, boxes instead of letters, and headings that repeat the level name ("What: What is...").
   Fix these in `course.md`, not in the script, and build again. Delete the images afterwards.

5. **Hand over.** Give the full path of the PDF and the page count. Mention any warning you chose to leave.

## Fixing errors

| Message | What to do |
|---|---|
| no title | Add `title: ...` between the two `---` lines at the top |
| "---" block is never closed | Add a line with only `---` after the last `key: value` line |
| no lessons | Start each lesson with `## Lesson title`. A single `#` is a module |
| cites S4, which is not in sources.json | Correct the number, or fetch the source with the course-sources skill. Never add a made-up record |
| missing what / why or how / example or daily-life / application or explain | Write that block. These four are the least a learner needs: meaning, reason, a concrete case, and using it. The concept-mastery skill says how to write each |
| unknown level "exmaple" | Use the suggested id. If it really is an ordinary heading, reword it so it does not look like a level |
| the quiz has no answers | Add `### answers:` with the same numbering, in the same lesson |
| the quiz has 5 questions but only 4 answers | Add the missing answer. Number every answer |
| "### why" is empty | Write it or delete the heading |
| outside a lesson | Put a `## Lesson title` above the block |
| ``` block is never closed | Add the closing ``` line |
| sources.json cannot be read | Repair the JSON at the place the message names |

## Judging warnings

- **No citations**: fine for the user's own notes, not for a course built from sources.
- **Never cited**: cite the source where it was used, or remove its record if it was not used.
- **Uses more than 10 levels, or more than 1500 words**: usually padding. Cut the levels that repeat an earlier one,
  or split the lesson.
- **Levels out of order**: reorder, unless the lesson clearly reads better this way.
- **Later than the end of the transcript**: the time is wrong. Look it up again in `sources/S2.md`.
- **Not in the form [S1]...**: citations are `[S1]`, `[S1, S3]` or `[S2 @ 12:40]`. Put page numbers in the sentence.

## If the PDF is not made

- **No Chrome, Edge or Chromium found** (exit code 3): the HTML is kept. Ask the user to open it in any browser,
  choose Print, then Save as PDF, with background graphics on and headers and footers off. That copy has no page
  numbers in the contents list. Where installing is acceptable, `uvx playwright install chromium` also works, and the
  script finds it by itself.
- **Browser in an unusual place**: set the environment variable `COURSE_PDF_BROWSER` to its full path.
- **The PDF is open in another program**: the new version is saved beside it under another name.

## Good to know

- Any HTML in `course.md` is printed as plain text, and the page cannot load anything from the internet, because the
  text comes from web pages. Pictures must be files inside the course folder: `![A supply curve](images/curve.png)`.
- `language: Hindi` also turns the fixed text (Contents, level names, Answers) into Hindi. Other languages get the lesson
  text in their own script but fixed text in English: tell the user. A translation can be added to `WORDS` in
  `scripts/build_pdf.py`.
- Copying or searching Hindi text in the PDF can give wrong letters, though the page looks right. Use `course.md` to copy.
- Hindi and other scripts use the fonts on the computer. On a bare Linux machine install Noto fonts
  (for example `fonts-noto-core`), or letters may print as boxes.
- The cover says the publishers have not reviewed or endorsed the course. Keep that when sharing it.
