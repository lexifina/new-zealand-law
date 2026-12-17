"""Where each law's folder sits in this repository.

Until 2026-12-17 every law folder was at the top of the repository (`<name>/`). The commit `Layout: ...` of that day
moved them, file for file and with no change to any text, into folders by kind of instrument (see STRUCTURE.md);
data/folders.json maps each moved folder's old name to its new path. Commits before the move hold the old paths, so
readers look a law up under both names (both()) and give every path as it is named now (modern()). The move commit
changes no text, so readers never take it for a version (is_move()). A law added later is looked for in the folders the
move made; a new one goes where PLACE puts it by its source URL, else in NEW, unless it is one of TOP,
which stay at the top. Standard library only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

MOVED = '2026-12-17'
TOP = ('constitution',)  # law folders that stay at the top
NEW = 'acts'  # where a law not in data/folders.json is written
PLACE = ('legislation\\.govt\\.nz/(act|regulation)/(\\w+)/(\\d{4})/', '{0}s/{1}/{2}/{name}')  # (regex on a new law's source URL, folder pattern)
MOVE_SUBJECT = 'Layout: '  # the move commit's subject start

_maps: dict[str, tuple[dict, dict, list]] = {}


def is_move(kind: str, subject: str) -> bool:
    """Whether a commit is the layout move (Kind: documentation, subject Layout: ...): no version of any law."""
    return kind.strip() == 'documentation' and subject.startswith(MOVE_SUBJECT)


def _root(repo=None) -> Path:
    return Path(repo) if repo else Path(__file__).resolve().parent.parent


def _load(repo=None) -> tuple[dict, dict, list]:
    root = _root(repo)
    key = str(root)
    if key not in _maps:
        try:
            m = json.loads((root / 'data' / 'folders.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            m = {}
        groups = sorted({v.rsplit('/', 1)[0] for v in m.values()} | {NEW})
        _maps[key] = (m, {v: k for k, v in m.items()}, groups)
    return _maps[key]


def folders(repo=None) -> dict[str, str]:
    """{old top-level name: folder now} for every folder the move put elsewhere."""
    return _load(repo)[0]


def groups(repo=None) -> list[str]:
    """The folders that hold law folders (`acts`, `legal-notices/2015`, `acts/public/1875`), NEW among them."""
    return _load(repo)[2]


def folder(name: str, repo=None, url: str | None = None) -> str:
    """A law's folder now, from its name (the old top-level folder name) or its path. A law added after the move is
    looked for in the folders the move made (in the checkout); a new one goes where PLACE puts it, else in NEW."""
    name = name.rstrip('/')
    if '/' in name or name in TOP:
        return modern(name, repo)
    got = folders(repo).get(name)
    if got:
        return got
    root = _root(repo)
    got = next((f'{g}/{name}' for g in groups(repo) if (root / g / name).is_dir()), None)
    if got:
        return got
    if url and PLACE:
        m = re.search(PLACE[0], url)
        if m:
            return PLACE[1].format(*m.groups(), name=name)
    return f'{NEW}/{name}'


def modern(path: str, repo=None) -> str:
    """A path as it is named now: a path under an old top-level folder moves with it."""
    top, sep, rest = path.partition('/')
    new = folders(repo).get(top)
    return f'{new}{sep}{rest}' if new else path


def legacy(path: str, repo=None) -> str:
    """A path as commits before the move name it (the path itself if the move did not touch it)."""
    back = _load(repo)[1]
    parts = path.split('/')
    for i in range(len(parts), 0, -1):
        old = back.get('/'.join(parts[:i]))
        if old:
            return '/'.join([old, *parts[i:]])
    return path


def both(path: str, repo=None) -> list[str]:
    """A law's folder (or a file in it), given by name or path: the given form first, then its path now and before
    the move (once each). For a git pathspec that finds it in every commit."""
    path = path.rstrip('/')
    out = [path]
    for p in (folder(path, repo), legacy(path, repo)):
        if p not in out:
            out.append(p)
    return out
