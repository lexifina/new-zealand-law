# Structure

The law of New Zealand: each Act is a folder, filed by its kind and year as the Parliamentary Counsel Office's
legislation.govt.nz addresses it. The Employment Relations Act 2000 is `acts/public/2000/employment-relations-act/` here and
`legislation.govt.nz/act/public/2000/24/` there.

## Top-level folders

- `acts/public/<year>/`: the public Acts, one folder per Act named by its title, in a folder for the year in its
  legislation.govt.nz address (`acts/public/1875/abolition-of-provinces-act-1875/`, `acts/public/2000/employment-relations-act/`; 14,475 Acts in
  181 years, at most 251 in one year).
  The year is the one in the address, which for 25 Acts of 1980 is 1981, as legislation.govt.nz files them.
- `acts/local/<year>/`, `acts/private/<year>/`, `acts/imperial/<year>/`: the local, private and Imperial Acts
  (`acts/local/1841/new-zealand-banking-company-act-1841/`, `acts/private/2026/carter-trust-amendment-act-2026/`,
  `acts/imperial/1688/bill-of-rights-1688/`; one each).
- `regulations/public/<year>/`: secondary legislation (`regulations/public/2016/high-court-rules/`).
- `data/`: tables the tools read (`laws.csv`, `versions.json`, `commits.csv`, `repo.json`, and `folders.json`, which maps
  each Act folder's name before 2026-12-17 to its path now; `paths.json` holds the same map,
  with the rules for a new law's folder, in the form the shared publisher reads).
- `tools/`: the build, append, check and reading scripts (`on.py` reads a law on a given day; `layout.py` says where
  each law's folder sits).
- `vulnerabilities/` and `visualisations/`: each holds only a `README.md`.

Until 2026-12-17 every Act folder was at the top of the repository (`employment-relations-act/`). The commit
`Layout: Acts in acts/<kind>/<year>/, as legislation.govt.nz files them` moved them, file for file, with no change to any text; each kind and year is read from the legislation.govt.nz address in the Act's
commits (`Consolidated:` or `Source:`) or, for the Acts built provision by provision, its `README.md`. Commits and tags
before it hold the old paths: `git log --follow acts/public/2000/employment-relations-act/sec-067a.md` follows a file across the move, and `tools/on.py`
reads either layout (`python tools/on.py 2019-01-01 employment-relations-act sec-067a` still works).

## Inside a law folder

- Acts built provision by provision: `README.md` listing the provisions, `long-title.md`, one file per section
  (`sec-067a.md`) and schedule (`sch-01.md`).
- Acts copied from nz-acts keep that repository's layout: `front.md`, `index.md`, `sections/<number>-<heading>.md`,
  `schedules/`, with the history notes under each provision.

## Top-level files

- `README.md`: what the repository is, the commands, how the dates and credits work.
- `REPRODUCE.md`: every source, how the history was built and how it is checked.
- `corpus.json`, `jurisdiction.json`: how global-law reads this repository.

## History

Each commit is the day a change took effect, with the `In-force:` trailer giving the day exactly. Read one Act with
`git log -- <its folder now> <its old name>` (both paths, for the commits before the move) or
`python tools/on.py <date> <name> [section]`.
