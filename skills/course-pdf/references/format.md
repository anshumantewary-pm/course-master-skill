# The course.md format

One UTF-8 text file. `#` is a module, `##` is a lesson, `###` is a block inside a lesson.

## Top block

    ---
    title: Negotiation Basics                      required
    subtitle: Get better deals calmly
    audience: First-time founder                   shown on the cover as "For"
    goal: Walk into a vendor negotiation with a plan
    time: 3 hours
    language: English                              "Hindi" and others set line spacing and direction
    date: 2026-12-29                               the build date when left out
    accent: "#1B2A6B"                              colour of the headings
    worksheet: true                                adds a blank 15-level page at the end
    ---

Leave out the notes on the right; they are explanations.

## Level blocks

Write `### id: Heading`. The heading may be left out. Use only the levels that teach something new, in this order.

| No. | id | What goes in it |
|---|---|---|
| 1 | what | Meaning, and what is not included |
| 2 | why | The problem it came to solve |
| 3 | how | Input, process, output |
| 4 | components | Parts and how they relate |
| 5 | cause | Why X changes Y |
| 6 | effect | Immediate, later and long-term results |
| 7 | example | Two or three different cases |
| 8 | daily-life | Where the reader has met it |
| 9 | connection | Related ideas |
| 10 | comparison | A table against what it is confused with |
| 11 | exception | Where it fails |
| 12 | application | Using it in a new situation |
| 13 | prediction | If this, then what |
| 14 | critical-test | Evidence, counter-example, hidden assumption |
| 15 | explain | Saying it without notes, for different listeners |

Every lesson needs `what`, one of `why` or `how`, one of `example` or `daily-life`, and one of `application` or `explain`.

The PDF already prints the level's name, so make the heading say something else: `### why: Sellers need a reason to make
more`, not `### why: Why`.

## Other blocks

- `### quiz: ...`: numbered questions.
- `### answers: ...`: numbered the same way, in the same lesson. Printed together at the back.
- `### summary: ...`: what to keep.
- Any other `###` heading is printed as an ordinary heading, without a card.

A module may also hold its own quiz and answers with no lesson, for a final test, or a closing task written with ordinary
headings. Level blocks such as `### application` belong only inside a lesson.

```markdown
# Put it together
### Your plan for the next vendor call
Fill this in before you pick up the phone.

| Question | Your answer |
|---|---|
| What is my walk-away point? | |
| What can I offer that costs me little? | |
```

## Inside a block

- **Rule line**: `> Rule: one line to remember`. Printed as a highlighted line. `> नियम: ...` works too.
- **Citations**: `[S1]`, `[S1, S3]`, or `[S2 @ 12:40]` for a moment in a YouTube video. Ids come from
  `sources/sources.json`. Do not write a Sources section; it is made for you.
- **Flow**: a fenced block marked `flow`, one chain per line, steps joined by `->`. Keep each step to a few words.
- **Tables**: normal Markdown. Up to 5 columns read well; from 6 the text gets smaller. Leave the last cell of each row
  empty to get a wide column to write in.
- Lists, bold, italic, links, code, and `####` for a small heading. `<br>` works inside table cells; other HTML does not.
- **Pictures**: files in the course folder only.
- **Maths**: plain text, such as `profit = price - cost`. LaTeX is not drawn.
- `<!-- a note to yourself -->` is not printed.

## Complete example

`sources/sources.json`:

```json
[{"id": "S1", "title": "Demand and Supply", "author": "", "publisher": "Example Open Textbook",
  "url": "https://example.org/demand", "type": "web", "licence": "CC BY 4.0", "retrieved": "2026-12-29",
  "words": 2100, "file": "S1.md"}]
```

`course.md`:

````markdown
---
title: Demand in One Lesson
audience: Someone new to economics
goal: Explain why people buy less when a price rises
time: 20 minutes
worksheet: true
---
# How prices move

## Demand
How much people buy depends on what it costs them.

### what: How much people want at each price
**Demand** is the amount people are willing *and able* to buy at each price [S1]. Wanting a car is not demand; wanting
it and having the money is.

> Rule: First fix the boundary, then the reasoning will be right.

### how: Price up, buying down
```flow
Price ↑ -> Other things look cheaper -> Some people switch -> Quantity bought ↓
```

### example: Two different cases
| What changed | What people do |
|---|---|
| Bus fare rises | Students walk or share a ride |
| Mango prices fall in June | Families buy a box, not a kilo |

### explain: Say it without the notes
To a child: if sweets cost more, you buy fewer sweets.

### quiz: Check yourself
1. Is wanting a house you cannot afford part of demand?

### answers:
1. No. Demand needs the ability to pay as well as the wish.
````
