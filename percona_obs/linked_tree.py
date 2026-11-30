"""Walk a package tree whose directories may be symlinks into ``_shared/``.

A package's ``obs/`` can hold links to shared trees (e.g. ``upgrade-scripts``),
and those trees can hold links of their own.  Every consumer (change
detection, the manual-service cache key, the copy into the services workdir)
walks the tree the same way: symlinks followed, broken links and loops
reported instead of crashing or recursing forever.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class LinkedTree:
    """What :func:`walk_linked_tree` found under one top directory.

    ``files`` are regular files, by the path they are reached under.
    ``links`` pairs every symlink met with its lexical target: the link text
    joined to the link's real (link-free) location and normalised, without
    ``Path.resolve()``, so it stays in the checkout's own path namespace.
    ``problems`` are one-line descriptions of dangling links and loops; the
    walk goes on past them.
    """

    files: list[Path] = field(default_factory=list)
    links: list[tuple[Path, Path]] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def walk_linked_tree(top: Path) -> LinkedTree:
    """Walk *top* in sorted order, following symlinks.

    A directory reached twice through different links is walked twice; only a
    link back into a directory the walk is still inside is a loop.
    """
    tree = LinkedTree()
    _walk(top, top, (), tree)
    return tree


def _walk(path: Path, located: Path, inside: tuple[str, ...], tree: LinkedTree):
    # *located* is where *path* really sits, every link on the way replaced by
    # its lexical target; relative link text is relative to that location.
    if path.is_symlink():
        located = Path(os.path.normpath(located.parent / os.readlink(path)))
        tree.links.append((path, located))
        if not path.exists():
            tree.problems.append(
                f"{path}: link target {os.readlink(path)!r} does not exist"
            )
            return
    if path.is_dir():
        real = os.path.realpath(path)
        if real in inside:
            tree.problems.append(f"{path}: link loops back to {real}")
            return
        for child in sorted(path.iterdir()):
            _walk(child, located / child.name, inside + (real,), tree)
    elif path.is_file():
        tree.files.append(path)
