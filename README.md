# New Zealand: law history in git

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="New Zealand law in this repository: what it holds, changes by the year they took effect, completeness against the official sources, and the correctness of what is held" src="data/effort-light.svg" width="880">
</picture>

The law of New Zealand as a git history: one file per provision, one commit per law on the day its change took effect, and the Act or Order that made each change as the commit's author. `git blame` names the law behind every subsection; `git log` lists every change to a section; picking a date gives the text in force that day.

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is New Zealand's national law, which global-law reads at `new-zealand/national/acts/`.

**What is in it now:** 14,478 Acts of Parliament from the Parliamentary Counsel Office's official texts and 27,897 dated versions, from 1841 to 2026. 50 Acts (45 in force, 5 repealed; 1,574 versions) are built provision by provision from archived official consolidations, among them the Constitution Act 1986, the New Zealand Bill of Rights Act 1990, the Crimes Act 1961 and the Employment Relations Act 2000. The other 14,428 Acts, with 26,323 versions, are copied from the open repository nz-acts, one commit per published version of the Act. Versions dated before 1970 are committed on 1 January 1970 with their real day in In-force. [`REPRODUCE.md`](REPRODUCE.md) lists the 50 provision-level Acts with their versions; [`data/laws.csv`](data/laws.csv) lists every law the history names.

Each Act is a folder in `acts/<public, local, private or imperial>/<year>/`, as legislation.govt.nz addresses it (until 2026-12-17 every folder was at the top; see [`STRUCTURE.md`](STRUCTURE.md)), with one file per section or schedule (and its long title, where it has one), plus a `README.md` listing its provisions and their changes (`acts/public/2000/employment-relations-act/sec-067a.md` is section 67A of the Employment Relations Act 2000, 2000 No 24; `sch-01.md` is Schedule 1). Acts copied from nz-acts keep that repository's layout in their folder (`sections/`, `schedules/`, `front.md`, `index.md`, with the history notes under each provision).

The text is in English, as the PCO publishes it; none of these Acts has a te reo Māori text.

## Questions as git commands

| Question | Command |
| --- | --- |
| Every change to section 67A of the Employment Relations Act (trial periods) | `git log -p --word-diff -- acts/public/2000/employment-relations-act/sec-067a.md employment-relations-act/sec-067a.md` |
| Which law wrote each line of section 67A? | `git blame acts/public/2000/employment-relations-act/sec-067a.md` |
| Every change to the Act, with the day each took effect and the law that made it | `git log --format="%h %(trailers:key=In-force,valueonly,separator=) %an" -- acts/public/2000/employment-relations-act employment-relations-act ':!*/README.md'` |
| Section 67A as it stood on 1 January 2019 | `python tools/on.py 2019-01-01 employment-relations-act sec-067a` |

**Outside git**, we also host this record publicly, for free:

- **[Ask Claude about New Zealand law](https://global-law.lexifina.com/v1/try_claude?country=new-zealand)**: opens Claude with a first question ready.
- **[Ask ChatGPT](https://global-law.lexifina.com/v1/try_chatgpt?country=new-zealand)**: the same question in ChatGPT.
- **[Search New Zealand law on our site](https://lexifina.com/law?country=new-zealand&q=annual+leave)**: a search for "annual leave", with each provision's text and its versions, no account needed.
- **[Developer REST API](https://global-law.lexifina.com/v1/search_law?query=annual+leave&jurisdiction=new-zealand)**: the same search as JSON, with no key. See the [documentation here](https://lexifina.com/api/global-law).

Both assistants read the record through the free Global law connector (MCP, `https://global-law.lexifina.com/mcp`); the first time, the chat gives you the link that adds it. Ask in English.

**Host it yourself easily.** All it takes is git and Python, and the tools run on your machine:

```sh
git clone --depth 1 https://github.com/lexifina/global-law && cd global-law
python3 tools/countries.py add new-zealand/national/acts
python3 tools/law.py show 2026-01-01 new-zealand/national/acts/acts/public/2000/employment-relations-act/sec-067a.md
```

Opened in Claude Code, Cursor, VS Code or Codex, the clone also starts a local MCP server with the same tools ([MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md)).

## Dates

Each commit is dated at noon, Pacific/Auckland, on the day the change took effect, and carries it in its `In-force:` trailer:

- the day the PCO's history note for the provision gives ("Section 25: repealed, on 13 November 2025, by section 51 of the Parliament (Repeals and Amendments) Act 2025 (2025 No 63)"); no default commencement rule is applied;
- for a change made between two archived consolidations, the day the later one's history notes give, in the later one's words;
- for a retroactive change, the day it was made, not the earlier day it reaches back to; a provision repealed "on the close of" a day is gone from the next day.
- for the Acts copied from nz-acts, the date the PCO gives for that version of the Act ("version as at"), from the published XML; a version dated before 1970 is committed on 1 January 1970 with its real day in `In-force`.

Each change is credited to the Act or Order in Council its history note names (`Employment Relations Amendment Act 2018 <act-2018-053@legislation.govt.nz.invalid>`), and an editorial change the PCO made under the Legislation Act 2019 to `Editorial change by the Parliamentary Counsel Office`. The first version of each Act ("oldest version available", naming the laws that shaped it) and the 149 changes no history note explains, mostly reprint restylings, are the publisher's (`Parliamentary Counsel Office (New Zealand Legislation)`).

## How it is checked

- For the 50 provision-level Acts, `tools/check_repo.py` reads all 1,574 versions back from git on the day each took effect and on the day before, and compares them with the corpus: 0 mismatches (see [`REPRODUCE.md`](REPRODUCE.md)).
- `tools/verify.py` replays each Act version by version and compares it, unit by unit, with the newest archived official page of the Act; every version names its source page and the sha256 of its bytes (`data/versions.json`).
- History is append-only: no merge commits, commit dates never go backwards, nothing is dated in the future, and every commit's trailers parse.
- [vulnerabilities/](vulnerabilities/README.md): possible drafting mistakes in New Zealand law, found by global-law's detectors and checked by hand.

## What it does not show

- **The rest of New Zealand's law.** The 14,478 Acts held are 50 built provision by provision and the rest copied from nz-acts, which keeps one commit per published version of an Act, not one per change; regulations (except as authors of changes), bills and case law are not here.
- **The Acts as passed.** For the 50 provision-level Acts, each history starts at the oldest archived consolidation (for most, from 2007 to 2009; legislation.govt.nz began in 2008), which already holds the earlier amendments; its first commit names them.
- **Consolidations nobody archived.** For the 50 provision-level Acts, only pages the Internet Archive captured are used. Where a provision changed twice between two archived consolidations, the text between the two changes is not known, and for that time the file reads "[The source does not give the text in force on this date.]".
- **Notes and headings.** The PCO's history, reprint and editorial notes are not law text and are used only to date and credit changes; Part and cross headings are not separate files.
- **Changes after 2026-10-29**, when the sources were read; the latest version is in force from 2026-10-01.

## Sources

| Source | Kind | Past versions | Notes |
| --- | --- | --- | --- |
| [legislation.govt.nz](https://www.legislation.govt.nz) (Parliamentary Counsel Office) | Official consolidations | yes, every consolidation | Official versions under section 78 of the Legislation Act 2019; a history note per provision names the amending law and its in-force day |
| [Internet Archive](https://web.archive.org/) | Web archive | the captures it holds | The archived copies of the official pages the versions are read from, each pinned by its capture time |

## Licence

See [`LICENSE`](LICENSE). There is no copyright in New Zealand legislation (Copyright Act 1994, s 27); the rest of legislation.govt.nz is Crown copyright under CC BY. The arrangement, tables, commit messages and tools are Lexifina's, under CC BY 4.0.

No AI model wrote or changed legal text; the scripts were written by an AI model (see [`REPRODUCE.md`](REPRODUCE.md)).

## Visualisations

- [visualisations/](visualisations/): charts drawn from this repository. Not drawn yet.

## More

From [lexifina/global-law](https://github.com/lexifina/global-law):

- [FEATURES.md](https://github.com/lexifina/global-law/blob/main/FEATURES.md): every feature, and what every corpus must support (`git blame`, `law.py`, the MCP tools)
- [FAQ.md](https://github.com/lexifina/global-law/blob/main/FAQ.md): questions and answers · [CONTRIBUTING.md](https://github.com/lexifina/global-law/blob/main/CONTRIBUTING.md): proposing changes · [MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md): the MCP server · [REPRODUCE.md](https://github.com/lexifina/global-law/blob/main/REPRODUCE.md): how it was built · [CHANGELOG.md](https://github.com/lexifina/global-law/blob/main/CHANGELOG.md)
- [FRESHNESS.md](https://github.com/lexifina/global-law/blob/main/FRESHNESS.md): how current each corpus is · [Monitoring](https://github.com/lexifina/global-law/tree/main/monitoring): whether updates are running · [WATCHING.md](https://github.com/lexifina/global-law/blob/main/WATCHING.md): how each official source is watched for changes
- [performance/](https://github.com/lexifina/global-law/tree/main/performance): how fast the tools are, measured
- [visualisations/](https://github.com/lexifina/global-law/tree/main/visualisations): charts and bridges across the world's law
- [Vulnerabilities](https://github.com/lexifina/global-law/tree/main/vulnerabilities): mistakes in legislation as published
