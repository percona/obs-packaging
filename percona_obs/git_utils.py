import os
import socket
import subprocess
import sys
import threading
from pathlib import Path

from .linked_tree import walk_linked_tree

_REPO_DIR = Path(__file__).parent.parent
# Top of the packaging tree; mirrors common.REPO_ROOT.  Defined locally to keep
# this module free of an import cycle with common (which imports git_utils).
_REPO_ROOT = _REPO_DIR / "root"


def _check_git_clean() -> None:
    """Abort if the working tree has uncommitted changes under root/ or HEAD is not pushed to any remote."""
    # Uncommitted changes (staged or unstaged, including untracked) — scoped to
    # root/ so that changes to tooling files (percona_obs/, docs/, etc.) do not
    # block a packaging sync.
    result = subprocess.run(
        ["git", "status", "--porcelain", "--", "root/"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        print(f"error: git status failed: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    if result.stdout.strip():
        print("error: there are uncommitted changes under root/.", file=sys.stderr)
        print(
            "       Commit or stash all changes before running this command.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Block only if there are unpushed commits that touch root/.
    # 'git log HEAD --not --remotes -- root/' lists commits reachable from
    # HEAD but not from any remote ref that change files under root/.
    result = subprocess.run(
        ["git", "log", "HEAD", "--not", "--remotes", "--oneline", "--", "root/"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        print(f"error: git log failed: {result.stderr.strip()}", file=sys.stderr)
        sys.exit(1)
    if result.stdout.strip():
        print("error: there are unpushed commits that modify root/.", file=sys.stderr)
        print("       Push your branch before running this command.", file=sys.stderr)
        sys.exit(1)


def _package_pathspecs(package_path: Path) -> list[Path]:
    """Return the git pathspecs that cover *package_path*'s content.

    A package directory may be a relative symlink into a ``_shared/`` source
    library (see ``common.SHARED_SOURCE_DIRNAME``).  git scopes ``diff``,
    ``log`` and ``status`` to the link *blob* in that case, so the lexical
    link target is added as a second pathspec.  The target is computed with
    ``os.readlink`` + ``normpath`` rather than ``Path.resolve()`` so the result
    stays inside the worktree's own path namespace even when the checkout
    itself sits under a symlink.

    Symlinks anywhere under the package's ``obs/`` (e.g. a shared
    ``upgrade-scripts`` tree, and links inside it) add their lexical targets
    too, resolved from the package's real location (the link target when the
    package itself is a symlink).
    """
    paths = [package_path]
    if package_path.is_symlink():
        target = os.path.normpath(package_path.parent / os.readlink(package_path))
        paths.append(Path(target))
    obs = paths[-1] / "obs"
    if obs.is_dir():
        # Broken links are not this caller's to report: a dangling target is
        # still a harmless pathspec, and the upload path fails on both.
        for _link, target_path in walk_linked_tree(obs).links:
            if target_path not in paths:
                paths.append(target_path)
    return paths


def _has_non_obs_package_changes_since(short_sha: str, package_path: Path) -> bool:
    """Return True if the net file-tree diff between short_sha and HEAD contains
    any file outside the obs/ subdirectory of package_path.

    Uses ``git diff --name-only`` which reports the *net* changes between the
    two tree states (reverted commits cancel out).  This is intentional: we
    want to know whether the packaging content that OBS will fetch is different,
    not merely whether any commits were made.

    Used to distinguish cosmetic obs/ rewrites (e.g. env-var substitutions)
    from real packaging changes (rpm/, debian/, package.yaml, etc.) so that the
    branch decision can skip the obsinfo check only when it is safe to do so.

    Symlinked package directories also cover their ``_shared/`` target (see
    ``_package_pathspecs``).

    Returns True (treat as changed) if the SHA is unknown or git fails.
    """
    paths = _package_pathspecs(package_path)
    result = subprocess.run(
        ["git", "diff", "--name-only", f"{short_sha}..HEAD", "--", *map(str, paths)],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return True  # unknown SHA or git error — safe default
    if not result.stdout.strip():
        return False
    # git diff --name-only outputs paths relative to the repo root with
    # forward slashes on all platforms.
    try:
        obs_prefixes = [str((p / "obs").relative_to(_REPO_DIR)) + "/" for p in paths]
    except ValueError:
        return True
    for line in result.stdout.splitlines():
        path = line.strip()
        if path and not any(path.startswith(prefix) for prefix in obs_prefixes):
            return True
    return False


def _has_package_content_changes_since(short_sha: str, package_path: Path) -> bool:
    """Return True if any file under package_path has net content changes since short_sha.

    Uses ``git diff --name-only`` (tree-state comparison) rather than ``git log``
    (commit counting).  This means:
    - Rebased commits with identical content are not counted as changes.
    - Reverted changes cancel out and are not counted.
    - Env-var substitution values baked into obs/ files at upload time do not
      appear here because the local templates still contain the raw ``${VAR}``
      tokens — those never change unless the template itself is edited.

    Symlinked package directories also cover their ``_shared/`` target (see
    ``_package_pathspecs``).

    Returns True (treat as changed) if the SHA is unknown or git fails.
    """
    result = subprocess.run(
        [
            "git",
            "diff",
            "--name-only",
            f"{short_sha}..HEAD",
            "--",
            *map(str, _package_pathspecs(package_path)),
        ],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return True
    return bool(result.stdout.strip())


def _has_package_changes_since(short_sha: str, package_path: Path) -> bool:
    """Return True if the package directory has any git commits since short_sha.

    Checks the entire package directory (obs/, debian/, rpm/, package.yaml, etc.)
    so that changes to any packaging file also trigger a full sync.

    Returns True (treat as changed) if the SHA is unknown, git fails, or any
    commits are found. Returns False only when no commits touch the directory.
    Symlinked package directories also cover their ``_shared/`` target (see
    ``_package_pathspecs``).
    """
    result = subprocess.run(
        [
            "git",
            "log",
            f"{short_sha}..HEAD",
            "--",
            *map(str, _package_pathspecs(package_path)),
        ],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return True  # unknown SHA or git error — safe default: sync normally
    return bool(result.stdout.strip())


def _is_path_dirty(*paths: Path) -> bool:
    """Return True if the working tree has uncommitted changes under any of *paths*.

    Covers staged, unstaged, and untracked files (``git status --porcelain``).
    The branch-decision fast path trusts committed git history, but the upload
    is built from the working tree, so uncommitted edits to inputs that feed a
    package's content must route the decision to the authoritative content check.

    With no paths given it returns False; on git error it returns True
    (safe default).  Symlinked package directories also cover their
    ``_shared/`` target (see ``_package_pathspecs``).
    """
    if not paths:
        return False
    specs = [str(p) for path in paths for p in _package_pathspecs(path)]
    result = subprocess.run(
        ["git", "status", "--porcelain", "--", *specs],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return True  # git error — safe default: treat as dirty
    return bool(result.stdout.strip())


def _inherited_macros_files(package_path: Path) -> list[Path]:
    """Return the macros.yaml files inherited by package_path from ancestor dirs.

    Mirrors ``load_macros``' walk (REPO_ROOT .. package_path) but stops *above*
    the package directory: a macros.yaml inside package_path is already covered
    by the package-directory change checks.  These ancestor files declare macros
    that are substituted into the package's uploaded content.
    """
    files: list[Path] = []
    p = package_path.parent
    while True:
        macro_file = p / "macros.yaml"
        if macro_file.is_file():
            files.append(macro_file)
        if p == _REPO_ROOT or not p.is_relative_to(_REPO_ROOT):
            break
        p = p.parent
    return files


# Memo of ``git show <sha>:<path>`` results keyed (repo, sha, path): the Phase 1
# decision threads resolve the same handful of ancestor macros.yaml files for
# every package under them.  A pinned SHA's content never changes, so entries
# are valid for the life of the process.
_git_show_cache: dict[tuple[str, str, str], str | None] = {}
_git_show_lock = threading.Lock()


def _git_show_at(short_sha: str, rel_path: str) -> str | None:
    """Return the content of *rel_path* at *short_sha*, or None when absent."""
    key = (str(_REPO_DIR), short_sha, rel_path)
    with _git_show_lock:
        if key in _git_show_cache:
            return _git_show_cache[key]
    result = subprocess.run(
        ["git", "show", f"{short_sha}:{rel_path}"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    text = result.stdout if result.returncode == 0 else None
    with _git_show_lock:
        _git_show_cache[key] = text
    return text


def _commit_exists(short_sha: str) -> bool:
    """Return True when *short_sha* names a commit in this repository."""
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{short_sha}^{{commit}}"],
        capture_output=True,
        cwd=_REPO_DIR,
    )
    return result.returncode == 0


def _referenced_macros(package_path: Path) -> set[str]:
    """Return the ``%!{NAME}`` macro names referenced by files under *package_path*.

    Every UTF-8 file in the package directory (obs/, debian/, rpm/) receives
    macro substitution on upload, so this is exactly the set of macros whose
    values can alter the uploaded content.  Built-in date macros are resolved
    from commit time, not macros.yaml, and are excluded.
    """
    from .common import _FILE_DATE_BUILTINS, _MACRO_RE

    names: set[str] = set()
    for f in package_path.rglob("*"):
        if not f.is_file():
            continue
        try:
            text = f.read_text("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        names.update(_MACRO_RE.findall(text))
    return names - _FILE_DATE_BUILTINS


def _macros_changed_since(short_sha: str, package_path: Path) -> bool:
    """Return True if a macro the package references renders differently now than at short_sha.

    Macros are substituted into the package's uploaded content, so a value
    change alters the upload even when no file inside package_path moved.
    The comparison is by *rendered value of referenced macros*, not by which
    macros.yaml files were touched: moving a macro between ancestor files
    with the same value, or bumping a macro this package never uses, must
    not count as a change (each such false positive costs a full
    service-running content check).  The working-tree side includes
    uncommitted edits, because the upload is built from the working tree.

    The referenced set is taken from the working tree, so callers must first
    establish that the package directory itself is unchanged since short_sha
    (``_has_package_changes_since``/``_has_package_content_changes_since``
    plus ``_is_path_dirty``) — both existing callers do.

    Returns True (treat as changed) when the SHA is unknown or a macros.yaml
    on either side cannot be parsed (safe default).
    """
    from .common import (
        _macros_chain_files,
        inject_computed_macros,
        load_macros,
        resolve_macros,
    )

    referenced = _referenced_macros(package_path)
    if not referenced:
        return False
    if not _commit_exists(short_sha):
        return True
    sources: list[tuple[Path, str]] = []
    for macro_file in _macros_chain_files(package_path):
        text = _git_show_at(short_sha, macro_file.relative_to(_REPO_DIR).as_posix())
        if text is not None:
            sources.append((macro_file, text))
    try:
        # Tool-computed macros (PPG_RELEASE) are not in any macros.yaml, so the
        # historical side has to recompute them from the same inputs at the same
        # commit.  Without this the name is present on one side only and every
        # package referencing it compares unequal on every single sync.
        then = inject_computed_macros(
            resolve_macros(sources),
            package_path,
            lambda p: _git_show_at(
                short_sha, _git_tracked_path(p).relative_to(_REPO_DIR).as_posix()
            ),
        )
        now = load_macros(package_path)
    except SystemExit:
        return True
    return any(then.get(name) != now.get(name) for name in referenced)


def _generate_sync_message() -> str:
    """Build the default OBS commit message from the current git state.

    Format: sync: <branch>@<short-sha> (<remote_url> or <hostname>)
    """

    def _git(*args: str) -> str:
        r = subprocess.run(
            ["git"] + list(args), capture_output=True, text=True, cwd=_REPO_DIR
        )
        return r.stdout.strip() if r.returncode == 0 else "unknown"

    short_sha = _git("rev-parse", "--short", "HEAD")
    branch = _git("rev-parse", "--abbrev-ref", "HEAD")

    # Discover which remote contains HEAD rather than assuming "origin".
    # `git branch -r --contains HEAD` returns lines like "  origin/main", "  upstream/main".
    # Pick the first remote name found; fall back to hostname.
    remote_name = ""
    for line in _git("branch", "-r", "--contains", "HEAD").splitlines():
        token = line.strip().split("/")[0]
        if token:
            remote_name = token
            break
    if remote_name:
        detail = _git("remote", "get-url", remote_name)
    else:
        detail = f"local changes on {socket.gethostname()}"

    return f"sync: {branch}@{short_sha} ({detail})"


def _head_short_sha() -> str | None:
    """Return the abbreviated SHA of HEAD, or None on git error."""
    result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def _head_full_sha() -> str | None:
    """Return the full SHA of HEAD, or None on git error."""
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def _head_is_pushed() -> bool:
    """Return True when HEAD is contained in at least one remote branch.

    Uses the same discovery as _generate_sync_message (``git branch -r
    --contains HEAD``).  An unpushed HEAD can be rewritten or reset away, so
    its SHA must never be recorded as durable sync state.  Errors return
    False (conservative: treat as unpushed).
    """
    result = subprocess.run(
        ["git", "branch", "-r", "--contains", "HEAD"],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    if result.returncode != 0:
        return False
    return bool(result.stdout.strip())


def _git_tracked_path(path: Path) -> Path:
    """Return *path* with symlinked directory components replaced by their targets.

    git only tracks a symlink as a blob, so a pathspec that passes *through*
    a symlinked package directory (``staging/19/pkg -> ../_shared/pkg``)
    matches nothing.  Walk the components under the repo and substitute each
    symlink with its lexical target (``os.readlink`` + ``normpath``, as in
    ``_package_pathspecs``) so the result stays inside the worktree's own
    path namespace even when the checkout itself sits under a symlink.
    """
    try:
        rel = path.relative_to(_REPO_DIR)
    except ValueError:
        if path.is_absolute():
            return path
        rel = path
    cur = _REPO_DIR
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            cur = Path(os.path.normpath(cur.parent / os.readlink(cur)))
    return cur


def get_file_commit_time(path: Path) -> float | None:
    """Return the Unix timestamp of the last git commit that touched *path*.

    Returns None if the file has no commits (untracked or new/uncommitted).
    Symlinked package directories are followed to their ``_shared/`` target
    (see ``_git_tracked_path``); otherwise git would report no history for
    any file reached through the link.
    """
    result = subprocess.run(
        ["git", "log", "-1", "--format=%at", "--", str(_git_tracked_path(path))],
        capture_output=True,
        text=True,
        cwd=_REPO_DIR,
    )
    ts = result.stdout.strip()
    return float(ts) if ts else None
