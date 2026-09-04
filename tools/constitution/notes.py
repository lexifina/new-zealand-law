"""Writes constitution-act/notes.json: the official notes of the Constitution Act 1986 consolidation, i.e. the
history note under each provision and the consolidation's reprint notes (general notes and the list of
amendments incorporated).

    python -X utf8 tools/constitution/notes.py --repo DIR [--commit SHA]

Source: the Parliamentary Counsel Office consolidation, as published in the PCO XML and kept as Markdown in the
open repository tonyandrewmeyer/nz-acts (the source this repository is built from), read at a fixed commit from
raw.githubusercontent.com. The script reads acts/constitution-act-1986/index.md for the list of provision files,
takes every bullet under each file's "## History" heading and every note in reprint-notes.md, then re-reads each
source file and checks that every note written occurs in it word for word ("N/N match"). Standard library only.
"""
import argparse
import json
import os
import re
import urllib.request

REPO = "tonyandrewmeyer/nz-acts"
COMMIT = "8d7f793feb1e97858be6f06ccc1f78bd4d015e97"
ACT = "acts/constitution-act-1986"
OFFICIAL = "https://www.legislation.govt.nz/act/public/1986/0114/latest/whole.html"


def get(commit, path):
    url = "https://raw.githubusercontent.com/%s/%s/%s/%s" % (REPO, commit, ACT, path)
    req = urllib.request.Request(url, headers={"User-Agent": "lexifina-constitution-notes"})
    return url, urllib.request.urlopen(req, timeout=60).read().decode("utf-8")


def clean(s):
    return re.sub(r"\s+", " ", s.replace("﻿", "")).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--commit", default=COMMIT)
    a = ap.parse_args()
    _, index = get(a.commit, "index.md")
    files = re.findall(r"\]\(((?:sections|schedules)/[^)]+\.md)\)", index)
    notes, checks = [], []
    for path in files:
        url, text = get(a.commit, path)
        title = clean(text.splitlines()[0].lstrip("# "))
        hist = text.split("\n## History", 1)
        if len(hist) < 2:
            continue
        for line in hist[1].splitlines():
            if line.startswith("- "):
                note = clean(line[2:])
                notes.append({"provision": title, "note": note, "source": url})
                checks.append((note, text))
    url, rn = get(a.commit, "reprint-notes.md")
    for block in re.split(r"\n### ", rn)[1:]:
        head, _, body = block.partition("\n")
        if not head[:1].isdigit():
            continue
        note = clean(body)
        notes.append({"provision": "Reprint notes: " + clean(head), "note": note, "source": url})
        checks.append((note, rn))
    ok = sum(n in clean(t) for n, t in checks)
    print("%d files; %d/%d match" % (len(files), ok, len(checks)))
    if ok != len(checks):
        raise SystemExit("mismatch")
    data = {"source": {"publisher": "Parliamentary Counsel Office consolidation (PCO XML), via %s at %s" % (REPO, a.commit),
                       "official": OFFICIAL},
            "status": [], "notes": notes}
    out = os.path.join(a.repo, "constitution-act", "notes.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("wrote", out, len(notes), "notes")


if __name__ == "__main__":
    main()
