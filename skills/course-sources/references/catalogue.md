# Where to look for course material

Addresses were opened by script in December 2026; the Access column says what happened. "Licence" is what the site itself
states. "Not stated" means treat it as ordinary copyright: read it, cite it, write in your own words, keep quotes short.
Licences and addresses change, so check the page you use. Replace TOPIC in each query.

Three access words are used:
- **Open**: the fetch script can read it.
- **Browser**: it refuses scripts or needs JavaScript. The user can open it and save or paste the text. Do not try to get around it.
- **Sign-up**: the page is open but lessons need a free account, so the user has to download them.

Contents: [Start here](#start-here) · [Ivy League](#ivy-league) · [Other US universities](#other-us-universities) ·
[India](#india) · [UK and Europe](#uk-and-europe) · [Open textbooks](#open-textbooks) · [By subject](#by-subject) · [YouTube](#youtube)

## Start here

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| MIT OpenCourseWare, ocw.mit.edu | Nearly everything technical, plus management (course numbers 15.x) and economics (14.x). Notes, transcripts, exams | CC BY-NC-SA 4.0 | Open. `find_sources.py` searches it. `--links` on a course page lists its PDFs | `site:ocw.mit.edu TOPIC lecture notes` |
| OpenStax, openstax.org | First-year textbooks, business included. Clear and peer reviewed | On each page, usually CC BY-NC-SA 4.0 or CC BY 4.0 | Open. `--links` on the book's page lists the chapters | `site:openstax.org/books TOPIC` |
| Open Yale Courses, oyc.yale.edu | About 40 full lecture courses from 2006 to 2011 with clean transcripts: economics, philosophy, history, psychology | CC BY-NC-SA 3.0 for most material | Open. The transcript is on each lecture page | `site:oyc.yale.edu TOPIC lecture transcript` |

## Ivy League

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| Harvard free catalogue, pll.harvard.edu/catalog/free | Finding which Harvard courses are free | Not stated | The list is open. Most courses run on edX: Sign-up | `site:pll.harvard.edu TOPIC free course` |
| Harvard CS50, cs50.harvard.edu/x | Computer science from zero, with notes and transcripts | CC BY-NC-SA 4.0 (stated at /x/license) | Open | `site:cs50.harvard.edu TOPIC notes` |
| Harvard Program on Negotiation, pon.harvard.edu | Negotiation and conflict articles | All rights reserved | Articles open; reports need an email address | `site:pon.harvard.edu TOPIC` |
| Harvard Business School Working Knowledge, library.hbs.edu/working-knowledge | Plain-English summaries of business research | Not stated | Open | `site:library.hbs.edu/working-knowledge TOPIC` |
| Harvard Justice, justiceharvard.org | Michael Sandel's ethics lectures | Not stated | Open | `site:justiceharvard.org TOPIC` |
| Harvard Stat 110, stat110.hsites.harvard.edu | Probability | Not checked | Browser (403) | `Harvard Stat 110 TOPIC` |
| Penn: Knowledge at Wharton, knowledge.wharton.upenn.edu | Business articles and interviews with faculty | All rights reserved | Open | `site:knowledge.wharton.upenn.edu TOPIC` |
| Penn: Software Foundations, softwarefoundations.cis.upenn.edu | Logic and program proofs | Check inside each volume | Open | `site:softwarefoundations.cis.upenn.edu TOPIC` |
| Princeton: Algorithms and Intro to Programming book sites, algs4.cs.princeton.edu and introcs.cs.princeton.edu | Algorithms, Java | All rights reserved | Open | `site:algs4.cs.princeton.edu TOPIC` |
| Princeton Online, online.princeton.edu | Its course list | Not checked | Browser (403). Courses are also listed at coursera.org/partners/princeton: Sign-up | `site:online.princeton.edu TOPIC` |
| Columbia: Academic Commons, academiccommons.columbia.edu | Research papers | Differs by item | Open front page | `site:academiccommons.columbia.edu TOPIC` |
| Columbia Business School insights, business.columbia.edu/insights | Business articles | Not checked | Browser (403) | `site:business.columbia.edu/insights TOPIC` |
| Cornell: Networks, Crowds, and Markets, cs.cornell.edu/home/kleinber/networks-book | Networks, game theory, markets. Free chapter PDFs | Not stated | Open | `site:cs.cornell.edu/home/kleinber TOPIC` |
| Cornell: Legal Information Institute, law.cornell.edu/wex | US law definitions | Not checked | Open | `site:law.cornell.edu/wex TOPIC` |
| Cornell: OCaml textbook, cs3110.github.io/textbook | Functional programming | CC BY-NC-ND 4.0 | Open | `site:cs3110.github.io TOPIC` |
| Cornell eCommons, ecommons.cornell.edu | Research papers | Differs by item | Limits scripts (429); Browser | `site:ecommons.cornell.edu TOPIC` |
| Brown: Data-Centric Introduction to Computing, dcic-world.org, and PLAI, plai.org | Programming, programming languages | CC BY-NC-SA 4.0 | Open | `site:dcic-world.org TOPIC` |
| Dartmouth: Grinstead and Snell, math.dartmouth.edu/~prob/prob/prob.pdf | A whole probability textbook. Use `--pages` | GNU Free Documentation License (stated on page 1) | Open | `site:math.dartmouth.edu probability TOPIC` |
| Dartmouth (Tuck): Ken French data library, mba.tuck.dartmouth.edu | Finance return data | Not checked | Open | `Ken French data library TOPIC` |

edX has a page for every Ivy (edx.org/school/harvardx, pennx, princetonx, columbiax, cornellx, dartmouthx, brownx). They opened, but
lessons need an account.

## Other US universities

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| Stanford Engineering Everywhere, see.stanford.edu | Nine full courses: programming (CS106A, CS106B, CS107), machine learning (CS229), robotics, Fourier, linear systems, optimisation. Transcripts included | CC BY-NC-SA 4.0 | Open. Run `--links` on a lecture page | `site:see.stanford.edu TOPIC` |
| Stanford public course sites | Current AI courses: cs229.stanford.edu, web.stanford.edu/class/cs224n, cs231n.github.io | Not stated | Open | `site:web.stanford.edu/class TOPIC lecture notes` |
| Stanford eCorner, stvp.stanford.edu/ecorner | Founder and startup talks | Not checked | Open | `site:stvp.stanford.edu/ecorner TOPIC` |
| Stanford Business insights, gsb.stanford.edu/insights | Management and communication articles | Not checked | Open | `site:gsb.stanford.edu/insights TOPIC` |
| Stanford Online free list, online.stanford.edu/free-courses | Its course list | Not checked | Browser (bot check) | `site:online.stanford.edu TOPIC free` |
| Stanford Encyclopedia of Philosophy, plato.stanford.edu | Careful, expert-reviewed entries on ideas, ethics, logic, decision theory. Long and dense | Copyright of the authors | Open. Asks scripts to wait 5 seconds between pages; the script does | `site:plato.stanford.edu TOPIC` |
| Carnegie Mellon OLI, oli.cmu.edu | Interactive statistics, logic, languages | Site footer says CC BY-NC-SA 4.0 | Course list open; courses: Sign-up, some cost money | `site:oli.cmu.edu TOPIC` |
| NYU Stern: Aswath Damodaran, pages.stern.nyu.edu/~adamodar | Valuation and corporate finance: slides, data, webcasts | Not stated | Open | `site:pages.stern.nyu.edu/~adamodar TOPIC` |
| Penn State statistics notes, online.stat.psu.edu | Applied statistics, STAT 500 and others | CC BY-NC 4.0 | Open | `site:online.stat.psu.edu TOPIC` |
| Saylor, learn.saylor.org | Business and general courses | CC BY 3.0 for Saylor's own text; third-party parts differ | Open front page | `site:learn.saylor.org TOPIC` |

## India

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| NPTEL, nptel.ac.in | IIT and IISc courses: engineering, science, management. Usually the best Indian source | Site footer: CC BY-NC-SA (no version given) | Open. Fetching a lesson page saves the video's captions. Slides are often on Google Drive: the user downloads them. Older files: archive.nptel.ac.in | `site:nptel.ac.in TOPIC lecture` |
| SWAYAM, swayam.gov.in | Government course portal. IIM Bangalore runs its management courses | All rights reserved | Listing open; lessons: Sign-up (free) | `site:swayam.gov.in TOPIC` |
| IIMBx, iimbx.iimb.ac.in | IIM Bangalore online. The free ones are at iimbx.iimb.ac.in/swayam; the catalogue also has paid programmes | Not stated | Listing open; lessons: Sign-up. Channel: youtube.com/iimbxonline | `site:iimbx.iimb.ac.in TOPIC` |
| IIM Ahmedabad iima.ac.in, IIM Calcutta iimcal.ac.in, IIM Lucknow iiml.ac.in | Faculty research and articles. They have no open course library that we found | Not stated | Open. www.iimb.ac.in (Bangalore) refuses scripts (403) | `site:iima.ac.in TOPIC` |
| eGyanKosh, egyankosh.ac.in | IGNOU study units: commerce, management, social science, also in Hindi | IGNOU copyright; its 2022 policy says reuse needs permission | Open, but slow to answer. If a PDF turns out to be a scan, the script says so | `site:egyankosh.ac.in TOPIC unit` |
| NCERT, ncert.nic.in/textbook.php | School textbooks, in English and Indian languages | NCERT copyright: free to download and study, republishing prohibited | Dropped our script's connection: Browser | `site:ncert.nic.in TOPIC class 11` |
| NDLI, ndl.iitkgp.ac.in | Search across Indian libraries | Differs by item | Search page open; items live on other sites and may need sign-up | `site:ndl.iitkgp.ac.in TOPIC` |
| Spoken Tutorial, spoken-tutorial.org (IIT Bombay) | Free software lessons in many Indian languages | CC BY-SA 4.0 | Open | `site:spoken-tutorial.org TOPIC` |
| e-PG Pathshala, epgp.inflibnet.ac.in | Postgraduate modules | Not checked | Browser (401) | `site:epgp.inflibnet.ac.in TOPIC` |
| RBI financial education, rbi.org.in/financialeducation, and NCFE, ncfe.org.in | Basic money skills with Indian rules | Not checked | Open | `site:rbi.org.in financial education TOPIC` |
| Zerodha Varsity, zerodha.com/varsity | Indian stock markets. Written by a broker, not a university, so pair it | All rights reserved, reproduction not permitted | Open | `site:zerodha.com/varsity TOPIC` |

## UK and Europe

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| OpenLearn (Open University), open.edu/openlearn | Short, well-taught beginner courses | The Open University says CC BY-NC-SA 4.0; some items are excluded | Browser (403). The site offers downloads the user can save | `site:open.edu/openlearn TOPIC` |
| TU Delft OpenCourseWare, ocw.tudelft.nl | Engineering, water, energy | CC BY-NC-SA 4.0 | Open | `site:ocw.tudelft.nl TOPIC` |
| Oxford podcasts, podcasts.ox.ac.uk | Lectures in most subjects | Differs by episode | Open; transcripts are rare | `site:podcasts.ox.ac.uk TOPIC` |
| Gresham College, gresham.ac.uk | Public lectures | Not checked | Open | `site:gresham.ac.uk TOPIC lecture transcript` |

## Open textbooks

| Source | Good for | Licence | Access | Query |
|---|---|---|---|---|
| LibreTexts (biz., math., socialsci., human., eng.libretexts.org) | Huge range. Quality varies, so check the author | On each page | Open | `site:libretexts.org TOPIC` |
| Open Textbook Library, open.umn.edu/opentextbooks | Reviewed list of open books, with reader reviews | Differs by book | Open | `site:open.umn.edu/opentextbooks TOPIC` |
| University of Minnesota, open.lib.umn.edu | Principles of Management; Communication in the Real World | CC BY-NC-SA 4.0 on those two | Those books open; the front page refuses scripts | `site:open.lib.umn.edu TOPIC` |
| BCcampus, opentextbc.ca | General first-year books | Differs by book | Open | `site:opentextbc.ca TOPIC` |
| CORE Econ, core-econ.org | Modern economics textbook | Not checked | Browser (bot check) | `site:core-econ.org TOPIC` |
| Dive into Deep Learning, d2l.ai | Deep learning with code | CC BY-SA 4.0 | Open | `site:d2l.ai TOPIC` |

## By subject

| Subject | Try first | Then |
|---|---|---|
| Management, strategy | MIT OCW 15.x, OpenStax Principles of Management | NPTEL, IIMBx, Knowledge at Wharton, HBS Working Knowledge |
| Marketing, sales | OpenStax Principles of Marketing, MIT OCW 15.387 Entrepreneurial Sales | Knowledge at Wharton, NPTEL |
| Negotiation | MIT OCW 15.067 and 15.665, Open Yale ECON 159 (game theory) | Program on Negotiation |
| Finance, accounting | MIT OCW 15.401, OpenStax Principles of Finance 2e and Principles of Accounting, Damodaran | Open Yale ECON 252, eGyanKosh, RBI and NCFE for Indian rules |
| Economics | OpenStax Principles of Economics 3e, MIT OCW 14.01 | Open Yale ECON 159, NPTEL |
| Startups | MIT OCW 15.x entrepreneurship courses, OpenStax Entrepreneurship | Stanford eCorner, ycombinator.com/library (practitioner) |
| Communication, writing | MIT OCW How to Speak, OpenStax Writing Guide, open.lib.umn.edu/communication | Stanford Business insights |
| Learning, psychology | OpenStax Psychology 2e and College Success, Open Yale PSYC 110 (oyc.yale.edu/introduction-psychology/psyc-110) | learningscientists.org |
| Philosophy, ethics, thinking | Stanford Encyclopedia of Philosophy, OpenStax Introduction to Philosophy | Open Yale PHIL 181, Harvard Justice |
| Programming, computer science | CS50, MIT OCW 6.x, Stanford SEE | algs4, NPTEL |
| AI, machine learning | Stanford CS229 and CS224N, d2l.ai, MIT OCW | NPTEL. For a product such as Claude, its official documentation |
| Maths, statistics | MIT OCW 18.x, OpenStax, Penn State | math.libretexts.org, Grinstead and Snell |
| Exams (UPSC, GATE, CAT, NET) | The exam body's own site for the syllabus and past papers, then the academic source for each topic | Coaching sites for question wording only: check their answers against the official key or a textbook, and say so if you could not |
| Law | law.cornell.edu/wex (US), OpenStax Business Law I Essentials 2e | For India, the Act on indiacode.nic.in (slow, may need the user to download it) or wipo.int/wipolex (some copies are poor scans), then search for amendments |
| School level | NCERT, OpenStax high-school books | Khan Academy: Browser (bot check) |

## YouTube

`find_sources.py` searches YouTube. Official channels are safer than re-uploads: MIT OpenCourseWare, YaleCourses, Stanford, NPTEL,
IIMBx Online, Aswath Damodaran. See what a playlist holds with `fetch_source.py --list URL`. Unless the description says otherwise,
a video is under YouTube's standard licence: cite it and link to the moment, do not reproduce the transcript.
