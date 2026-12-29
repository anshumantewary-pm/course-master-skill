# Starter videos: "YouTube courses that could replace an MBA"

Twelve popular picks, one per skill. Every video was opened in December 2026 and had captions the fetch script can read. All but
two (Claude and Money) have only automatic captions, so check names and numbers. No open licence is stated on any of them:
cite and link, do not copy.

Most are **practitioner opinion**: useful for examples, energy and tactics, weak as evidence. Pair each with the academic source
beside it, and let that source decide the definitions and the facts. These videos do not replace a degree, so never say they do.

| Topic | Video | Channel | Length | Kind |
|---|---|---|---|---|
| Sales | [How to Sell Better than 99% Of People](https://www.youtube.com/watch?v=JE2_7elAcxM) | Alex Hormozi | 4:43:19 | Opinion from a business owner who also sells to this audience |
| Communication | [How To Speak Like The 1% Elite](https://www.youtube.com/watch?v=VY0r0WV0GAQ) | Natalie Dawson | 15:18 | Opinion |
| Thinking | [How To Think SO Clearly People Assume You're Brilliant](https://www.youtube.com/watch?v=mjTgkm-h__M) (retitled since the list was made) | Sandeep Swadia | 19:56 | Opinion |
| Storytelling | [Give me 18min & I'll improve your storytelling skills by 183%](https://www.youtube.com/watch?v=YtkrIaONxu0) | Philipp Humm | 18:34 | Opinion; do not repeat the 183% as a fact |
| Negotiation | [Negotiation skills for life](https://www.youtube.com/watch?v=DpmvQm1PMPk), Matthias Schranner | TEDx Talks | 13:23 | Opinion from a former police negotiator |
| Productivity | [How to Be So Productive it Feels ILLEGAL](https://www.youtube.com/watch?v=hSGt_rhu49U) | Dan Martell | 18:06 | Opinion |
| Learning | [How I Study SMARTER, Not HARDER](https://www.youtube.com/watch?v=jMhhaAQK1NQ) | RESPIRE, **not Andrew Huberman's own channel** | 10:48 | Re-edit by a third party. Prefer the next row |
| Learning | [Optimal Protocols for Studying & Learning](https://www.youtube.com/watch?v=ddq8JIMhz7c) | Andrew Huberman | 1:41:39 | A scientist's summary of research. Check the main claims against the studies |
| AI automation | [N8N FULL COURSE 6 HOURS](https://www.youtube.com/watch?v=2GZ2SNXWK-c) | Nick Saraev | 5:58:32 | Tool tutorial from April 2025: screens may have changed |
| Claude | [The Ultimate Beginner's Guide to Claude AI](https://www.youtube.com/watch?v=9oJySubZRSA) | Metics Media | 1:00:48 | Tool tutorial from August 2026: check against the official documentation |
| Money | [How To Manage Your Money Like The 1%](https://www.youtube.com/watch?v=QThz1B8SHmc) | Mark Tilbury | 33:30 | Opinion. Not advice; accounts and taxes differ by country |
| Focus | [How To Unlock Insane Focus On Command](https://www.youtube.com/watch?v=l86xggdQcKQ) | Rian Doris | 11:16 | Opinion with research claims to check |
| Life strategy | [44 Harsh Truths About The Game Of Life](https://www.youtube.com/watch?v=KyfUysrNaco), Naval Ravikant | Chris Williamson | 3:16:19 | Opinion, a conversation |

## Pair with

| Topic | Academic or official source |
|---|---|
| Sales | [MIT OCW 15.387 Entrepreneurial Sales](https://ocw.mit.edu/courses/15-387-entrepreneurial-sales-spring-2015/); [OpenStax Marketing 15.3, Steps in the personal selling process](https://openstax.org/books/principles-marketing/pages/15-3-steps-in-the-personal-selling-process) |
| Communication | [MIT, How to Speak (Patrick Winston)](https://ocw.mit.edu/courses/res-tll-005-how-to-speak-january-iap-2018/resources/how-to-speak-1/); [Communication in the Real World](https://open.lib.umn.edu/communication/) |
| Thinking | [OpenStax Philosophy 2.2, Overcoming cognitive biases](https://openstax.org/books/introduction-philosophy/pages/2-2-overcoming-cognitive-biases-and-engaging-in-critical-reflection); [Stanford Encyclopedia, Critical Thinking](https://plato.stanford.edu/entries/critical-thinking/) |
| Storytelling | [OpenStax Writing Guide 3.3, The literacy narrative](https://openstax.org/books/writing-guide/pages/3-3-glance-at-genre-the-literacy-narrative); [MIT OCW 21W.747 Rhetoric](https://ocw.mit.edu/courses/21w-747-rhetoric-spring-2015/) |
| Negotiation | [MIT OCW 15.067 Competitive Decision-Making and Negotiation](https://ocw.mit.edu/courses/15-067-competitive-decision-making-and-negotiation-spring-2011/); [Open Yale ECON 159 Game Theory](https://oyc.yale.edu/economics/econ-159) |
| Productivity | [OpenStax College Success 3.4, How to manage time](https://openstax.org/books/college-success/pages/3-4-how-to-manage-time); [OpenStax Management 17.4, Goals](https://openstax.org/books/principles-management/pages/17-4-goals-or-outcome-statements) |
| Learning | [OpenStax Psychology 8.4, Ways to enhance memory](https://openstax.org/books/psychology-2e/pages/8-4-ways-to-enhance-memory); [OpenStax College Success 6.2, Studying](https://openstax.org/books/college-success/pages/6-2-studying) |
| AI automation | [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents) (vendor, but technical); [Stanford CS224N](https://web.stanford.edu/class/cs224n/) for how the models work |
| Claude | [Official documentation](https://platform.claude.com/docs/en/home); [Claude Academy](https://academy.claude.com/) |
| Money | [OpenStax Principles of Finance 2e](https://openstax.org/details/books/principles-finance-2e); [Open Yale ECON 252 Financial Markets](https://oyc.yale.edu/economics/econ-252). In India also [RBI financial education](https://www.rbi.org.in/financialeducation/home.aspx) |
| Focus | [Stanford Encyclopedia, Attention](https://plato.stanford.edu/entries/attention/); [OpenStax Psychology 5.1, Sensation versus perception](https://openstax.org/books/psychology-2e/pages/5-1-sensation-versus-perception), which covers attention |
| Life strategy | [OpenStax Psychology 14.5, The pursuit of happiness](https://openstax.org/books/psychology-2e/pages/14-5-the-pursuit-of-happiness); [Stanford Encyclopedia, Well-Being](https://plato.stanford.edu/entries/well-being/); [Open Yale PHIL 181](https://oyc.yale.edu/philosophy/phil-181) |

To pull one in: `uv run scripts/fetch_source.py https://www.youtube.com/watch?v=DpmvQm1PMPk --out my-course`. The three-hour and longer
videos give 30,000 words or more: search the transcript for the lesson's subject instead of reading it all.
