# Course Master Skill

Tell Claude what you want to learn. Get a short, targeted course as a PDF.

It is a set of four skills for [Claude Code](https://claude.com/claude-code). It finds open material from
universities, open courseware, textbooks and videos, or uses links and files you give it. Then it writes a course at your
level, with sources cited, using a 15-level framework for understanding any concept.

> **Status:** `course-sources`, the skill that finds and downloads material, is in final testing and is not in this repo
> yet. Until it arrives, give Claude your own notes or files.

## Install

In Claude Code, type these two lines:

```
/plugin marketplace add anshumantewary-pm/course-master-skill
/plugin install course-master-skill@course-master-skill
```

You also need:

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which runs the scripts and fetches what they need
- Google Chrome, Microsoft Edge or Chromium, which makes the PDF

## Use

Ask in your own words:

- "Make me a 3-hour course on negotiation. I'm a first-time founder."
- "Turn this YouTube playlist into study notes: (link)"
- "Teach me opportunity cost for the UPSC exam, in Hindi."
- "Make a course on corporate finance from MIT and IIM material."

You get a folder with the PDF, the editable text (`course.md`) and the sources used.

## What is inside

| Skill | What it does |
|---|---|
| `make-course` | Runs the whole job, from your request to the PDF |
| `course-sources` | Finds and downloads web pages, PDFs and video transcripts |
| `concept-mastery` | Teaches one concept with the levels that suit it |
| `course-pdf` | Checks the course and builds the PDF |

## The 15 levels

| Group | Levels |
|---|---|
| Recognition | 1 What, 2 Why, 3 How |
| Structure | 4 Components, 5 Cause, 6 Effect |
| Reality | 7 Example, 8 Daily life, 9 Connection |
| Depth | 10 Comparison, 11 Exception |
| Higher-order thinking | 12 Application, 13 Prediction, 14 Critical test |
| Mastery | 15 Explain |

A lesson uses only the levels that help, usually 6 to 9. The framework is adapted from the "Concept Mastery Framework"
poster by Aspirants Hub.

## Good to know

- It reads only openly available pages. It does not get around logins, paywalls or blocks, and some sites do refuse
  automated reading. You can download a page or file yourself and give it to Claude instead.
- Courses are written in fresh words with citations. They are not made or endorsed by the universities cited.
- Many open courses allow non-commercial use only. Check the licences on the Sources page before you sell or publish a
  course.
- Claude can make mistakes. Check important facts against the linked sources.

The file format and design are described in [docs/SPEC.md](docs/SPEC.md).

## Licence

The code is under the [MIT licence](LICENSE). Material you fetch keeps its own licence.
