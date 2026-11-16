# Tools

The scripts behind this New Zealand-only run of global-law's vulnerability detectors. They run inside a copy of
[global-law/vulnerabilities/scripts](https://github.com/lexifina/global-law/tree/main/vulnerabilities/scripts) (Python 3.11+,
`pip install duckdb pyarrow`), with a bare clone of this repository at `sources/corpus/new-zealand-law.git`, a blobless bare
clone of global-law at `sources/global-law.git`, and a `pins.json` that names only new-zealand-law, its commit, its
language (`en`) and its code (`NZ`). `build_vulns.py`, `flags_chart.py`, `late_ext_select.py`, `late_ext_rebut.py` and
`config.json` sit three folders up, next to the copy of global-law (`gl/vulnerabilities/scripts/`).

| Script | What it does |
| --- | --- |
| `run.sh` | Indexes the history and texts, adds this repository's history rows, and runs the detectors (`bash run.sh <shards>`; run here with 6) |
| `add_root.py` | Builds the history rows from this repository's own commits (global-law replays it only up to an earlier commit), so the history detectors read every change; it already counts this repository's kinds `law`, `decree` and `publisher` as law (1,212 commits) and leaves out `correction` (3), so it was not changed |
| `run_triage.sh` | The model review: the 40 strongest flags per category, the 40 strongest lapsed time limits in law texts, and the empty periods |
| `late_ext_select.py` | Chooses the empty periods for global-law's review of that category (one here) |
| `late_ext_rebut.py` | Adds the second, arguing-against pass to the empty-period review, as `triage.py` does for the other categories |
| `build_vulns.py` | Builds `data/flags.csv`, `data/reviewed.csv` and `data/by_category.csv` from the findings and the model review |
| `flags_chart.py` | Draws the chart at the top of the README, in English, light and dark |
| `config.json` | The repository, its language (English), the category names, the files and folders that are not law, and the chart's labels |
| `patch_detectors.py` | Fixes blind spots found in runs on several country repositories in the copy of global-law's scripts (`python -X utf8 patch_detectors.py <scripts dir>`; a fix already in place is skipped) |
| `patch_en.py`, `patch_en_et.py`, `patch_en_nr.py` | The same for English text (found by the Bhutan, Ethiopia and Nauru runs): "vacated" only as a marker, a provision that repeals another section or a whole earlier law not as a placeholder, a reprint's history notes not as references, "a repealed Act" not as the mark of a repealed section, days written "1st" or "31st" as dates |
| `patch_detectors_vi.py`, `patch_es.py`, `patch_ca.py`, `patch_de.py`, `patch_co.py`, `patch_sv.py`, `patch_pt.py`, `patch_ru.py`, `patch_r18.py`, `patch_xk.py`, `patch_mo.py`, `patch_lu.py`, `patch_li.py`, `patch_mx.py`, `patch_mn.py`, `patch_mt.py`, `patch_np.py` | The same for other languages and jurisdictions (found by other runs); they change nothing in this repository's English text, but `apply_patches.py` and `redo.py` run them on every repository |
| `patch_en_nz.py` | Written for this run (below): New Zealand's numbering, consequential amendment schedules, references to other Acts, ranges and amendment directions, and "$10 million" |
| `apply_patches.py` | Runs the patches above once each, in a fixed order (`patch_en_nz.py` last), and records them in the scripts folder (`.kit_patches.json`) |
| `map_moved.py` | For a repository that moved its act folders (`data/paths.json`), rewrites the paths in the history table to each act's folder since the move; this repository has not moved its folders, so it does nothing here |
| `redo.py` | Runs the patches, then again only the scans and detectors the fixes change, the model review of lapsed time limits, references to deleted provisions and empty periods, and the build (`python -X utf8 redo.py <run folder> [--keep-reviews] [--full]`; `--keep-reviews` keeps every review already made and reviews only new strong flags; `--full` runs every step again through `run.sh`, sends every category to the model and keeps every review already made; `EMBED_FONTS` names the script that embeds the chart's fonts); not needed here, as the steps were re-run by hand after each fix |

The model review needs `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` and `LLM_AUTH` set for an OpenAI-compatible Responses API.
It was run as `bash run_triage.sh '^(data|tools|vulnerabilities)/|README\.md$|^(REPRODUCE\.md|LICENSE|jurisdiction\.json)$'`
(the root files, each Act's `README.md`, `data/` and `tools/` are not law; every flag is in an Act's section or schedule
file), after the fixes to the scans it reads. Every lapsed time limit is in a law text, so the 40 strongest were reviewed twice, once per
step of `run_triage.sh`; the second review is the one kept.

Changes made for this repository, in `patch_en_nz.py` (the copy of global-law's scripts):

- `ingest/refscan.py`:
  - `key()`: a trailing "o" was dropped as an ordinal mark ("4o.", Spanish and Portuguese), so section 312O of the Crimes
    Act 1961 was read as section 312 and section 216O as 216; in English, "o" is now a letter of the section number
    (`NZ_O_SUFFIX`);
  - `refs()`: a unit word ending one line and a number opening the next ("... performance requirement regulation" / "17
    Purpose of ...", in a schedule's table of contents) was read as a reference; in English a reference no longer spans a
    line break (`NZ_LINE_BREAK`);
  - `refs()`: the schedules of consequential amendments and of enactments repealed list other enactments under a line that
    ends with their year and number ("Animal Products Act 1999 (1999 No 93)", "(SR 2003/123)", "(LI 2021/249)"); from the
    first such line on, a file's references are those enactments', not its own Act's (`NZ_AMENDED_ENACTMENT`);
  - `refs()`: "sections 9(2), 10, and 11 of the Family Violence Act 2018" (subsections or a list, then "of the <Name> Act")
    and "Piracy Act 1850: section 6" (an Act's name and year, then the reference) now cite another enactment
    (`NZ_OF_ACT`, `NZ_OF_ACT_RX`, `NZ_ACT_BEFORE`);
- `ingest/textscan.py` `amounts()`: "$10 million" was read as $10, so the Commerce (Cartels and Other Matters) Amendment
  Act 2017, which rewrote "$10,000,000" as "$10 million" in section 80 of the Commerce Act 1986, looked like a cut to $10;
  in English a dollar amount followed by "million" or "billion" is multiplied out (`NZ_MILLION`). Three stale amounts went
  and three amount changes written in millions came in (55 either way);
- `detectors/placeholder_ref.py`:
  - this repository keeps a repealed section and a later section with the same number side by side (`sec-057g.md` reads
    "[Repealed]", `sec-057g-2.md` is the new section 57G of the Commerce Act 1986); a number that a live `-2` file also
    holds is not only a placeholder (`NZ_DUP_LIVE`);
  - in English corpora, an amendment direction ("repeal section 169AA", "In section 5(2), replace ...", "Section 365(2):
    insert ..."), a section inside a range ("sections 117 to 119A", "sections 175 to 179, 181 to 191") and "Article 9" of a
    convention set out in a schedule, where the cited file is a section, are not references to rely on (`NZ_EN_SKIP`,
    `NZ_EN_SKIP_FN`);
- `detectors/dead_fine.py`: the same two rules for dead fines (`NZ_DF_DUP_LIVE`, `NZ_DF_EN_SKIP`, `NZ_DF_IMPORT`):
  "competition study (as defined in section 48)" in section 100 of the Commerce Act 1986 cites the new section 48
  (`sec-048-2.md`), not the repealed one.

Together, references to repealed placeholders went from 553 to 172 and dead fines from 11 to 5. Each change carries the
marker named above and is skipped where the marker is already there; the patch applied to the scripts as they stood after
the other patches gives the same files, and a second run changes nothing.

`config.json` counts as not law `data/`, `tools/`, `vulnerabilities/`, the root files (`README.md`, `REPRODUCE.md`,
`LICENSE`, `jurisdiction.json`) and, through `not_law_files`, each Act's `README.md`.
