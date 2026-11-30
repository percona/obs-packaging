"""Shared package sources: ``_shared/`` directories and symlinked package dirs.

One copy of a package's packaging lives in ``root/<tier>/_shared/<pkg>/`` and
each per-major subproject holds a relative git symlink to it.  Discovery must
ignore ``_shared/`` itself, follow the symlink for content, and resolve macros
from the symlink's lexical location.  Git change detection must see edits to
the symlink target (git scopes ``diff``/``log``/``status`` to the link blob
otherwise).
"""

import os
import subprocess
from pathlib import Path

import pytest

import percona_obs.common as common
import percona_obs.git_utils as git_utils
from percona_obs.common import (
    SHARED_SOURCE_DIRNAME,
    find_packages,
    find_projects,
    is_shared_source_dir,
    load_macros,
)
from percona_obs.git_utils import (
    _has_non_obs_package_changes_since,
    _has_package_changes_since,
    _has_package_content_changes_since,
    _is_path_dirty,
    _macros_changed_since,
    _package_pathspecs,
)

GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(GIT + list(args), cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def _write(repo: Path, rel: str, text: str) -> None:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def _commit(repo: Path, msg: str) -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)


SHARED_PKG = f"root/ppg/staging/{SHARED_SOURCE_DIRNAME}/pkg"


@pytest.fixture
def tree(monkeypatch, tmp_path):
    """root/ppg/staging/{_shared/pkg, 14/pkg -> link, 17/pkg -> link} in a git repo.

    Returns (repo, sha) with the initial layout committed.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _write(repo, "root/ppg/staging/macros.yaml", "- PG_STAT_MONITOR_VERSION: 2.4.0\n")
    _write(repo, "root/ppg/staging/14/macros.yaml", "- PG_MAJOR_VERSION: 14\n")
    _write(repo, "root/ppg/staging/17/macros.yaml", "- PG_MAJOR_VERSION: 17\n")
    _write(repo, f"{SHARED_PKG}/obs/_service", "<services/>\n")
    _write(repo, f"{SHARED_PKG}/debian/pgversions", "%!{PG_MAJOR_VERSION}\n")
    _write(
        repo,
        f"{SHARED_PKG}/rpm/pkg.spec",
        "%global pgmajorversion %!{PG_MAJOR_VERSION}\n",
    )
    for v in ("14", "17"):
        os.symlink(
            f"../{SHARED_SOURCE_DIRNAME}/pkg", repo / f"root/ppg/staging/{v}/pkg"
        )
    # An ordinary (non-shared) package so discovery still finds real dirs.
    _write(repo, "root/ppg/staging/17/plain/obs/_service", "<services/>\n")
    _commit(repo, "initial")
    sha = _git(repo, "rev-parse", "--short", "HEAD")

    monkeypatch.setattr(common, "REPO_ROOT", repo / "root")
    monkeypatch.setattr(git_utils, "_REPO_DIR", repo)
    monkeypatch.setattr(git_utils, "_REPO_ROOT", repo / "root")
    return repo, sha


# --- discovery ---------------------------------------------------------------


def test_discovery_is_shared_source_dir(tree):
    repo, _ = tree
    assert is_shared_source_dir(repo / "root/ppg/staging" / SHARED_SOURCE_DIRNAME)
    assert not is_shared_source_dir(repo / "root/ppg/staging/17")


def test_discovery_find_packages_skips_shared_and_follows_links(tree):
    repo, _ = tree
    found = list(find_packages(repo / "root/ppg/staging", "X:ppg:staging"))
    projects = {p for p, _ in found}
    assert not any(SHARED_SOURCE_DIRNAME in p for p in projects)
    assert ("X:ppg:staging:14", repo / "root/ppg/staging/14/pkg") in found
    assert ("X:ppg:staging:17", repo / "root/ppg/staging/17/pkg") in found
    assert ("X:ppg:staging:17", repo / "root/ppg/staging/17/plain") in found
    assert not any(SHARED_SOURCE_DIRNAME in path.parts for _, path in found)


def test_discovery_find_projects_skips_shared(tree):
    repo, _ = tree
    names = [
        name for name, _ in find_projects(repo / "root/ppg/staging", "X:ppg:staging")
    ]
    assert "X:ppg:staging:14" in names
    assert "X:ppg:staging:17" in names
    assert not any(SHARED_SOURCE_DIRNAME in n for n in names)


def test_discovery_symlinked_package_resolves_macros_lexically(tree):
    repo, _ = tree
    assert load_macros(repo / "root/ppg/staging/14/pkg")["PG_MAJOR_VERSION"] == "14"
    assert load_macros(repo / "root/ppg/staging/17/pkg")["PG_MAJOR_VERSION"] == "17"
    # Content is reachable through the link.
    assert (repo / "root/ppg/staging/17/pkg/debian/pgversions").is_file()


# --- git change detection ----------------------------------------------------


def test_git_pathspecs_plain_dir(tree):
    repo, _ = tree
    plain = repo / "root/ppg/staging/17/plain"
    assert _package_pathspecs(plain) == [plain]


def test_git_pathspecs_symlink_adds_lexical_target(tree):
    repo, _ = tree
    link = repo / "root/ppg/staging/17/pkg"
    assert _package_pathspecs(link) == [
        link,
        repo / "root/ppg/staging" / SHARED_SOURCE_DIRNAME / "pkg",
    ]


def test_git_no_change_all_false(tree):
    repo, sha = tree
    link = repo / "root/ppg/staging/17/pkg"
    assert _has_package_changes_since(sha, link) is False
    assert _has_package_content_changes_since(sha, link) is False
    assert _has_non_obs_package_changes_since(sha, link) is False
    assert _is_path_dirty(link) is False


def test_git_committed_shared_debian_edit_is_seen_via_link(tree):
    repo, sha = tree
    _write(repo, f"{SHARED_PKG}/debian/pgversions", "%!{PG_MAJOR_VERSION}\n# bump\n")
    _commit(repo, "edit shared debian")
    link = repo / "root/ppg/staging/17/pkg"
    assert _has_package_changes_since(sha, link) is True
    assert _has_package_content_changes_since(sha, link) is True
    assert _has_non_obs_package_changes_since(sha, link) is True


def test_git_committed_shared_obs_only_edit_is_obs_only(tree):
    repo, sha = tree
    _write(repo, f"{SHARED_PKG}/obs/_service", "<services>\n</services>\n")
    _commit(repo, "edit shared obs")
    link = repo / "root/ppg/staging/17/pkg"
    assert _has_package_changes_since(sha, link) is True
    assert _has_non_obs_package_changes_since(sha, link) is False


def test_git_dirty_shared_edit_is_seen_via_link(tree):
    repo, _ = tree
    _write(
        repo,
        f"{SHARED_PKG}/rpm/pkg.spec",
        "%global pgmajorversion %!{PG_MAJOR_VERSION}\n# dirty\n",
    )
    assert _is_path_dirty(repo / "root/ppg/staging/17/pkg") is True
    assert _is_path_dirty(repo / "root/ppg/staging/17/plain") is False


def test_git_macros_changed_since_is_per_subproject(tree):
    repo, sha = tree
    # A macro the package never references: not a change.
    _write(
        repo,
        "root/ppg/staging/17/macros.yaml",
        "- PG_MAJOR_VERSION: 17\n- PG_STAT_MONITOR_VERSION: 2.5.0\n",
    )
    _commit(repo, "bump unreferenced macro on 17")
    assert _macros_changed_since(sha, repo / "root/ppg/staging/17/pkg") is False
    # The referenced macro changes on 17 only.
    _write(repo, "root/ppg/staging/17/macros.yaml", "- PG_MAJOR_VERSION: 170\n")
    _commit(repo, "change referenced macro on 17")
    assert _macros_changed_since(sha, repo / "root/ppg/staging/17/pkg") is True
    assert _macros_changed_since(sha, repo / "root/ppg/staging/14/pkg") is False


# --- nested subprojects (staging/NN/tarballs/<pkg> -> ../../_shared/<pkg>) ----


def test_discovery_and_macros_for_link_in_nested_subproject(tree):
    """A _shared symlink may sit one level deeper, inside a subproject of a
    major (the tarballs layout: staging/17/tarballs/<pkg>).  Discovery must
    yield it under the subproject's OBS name, macros must resolve from the
    link's lexical chain (through staging/17/macros.yaml), and the git
    pathspecs must cover the _shared target."""
    repo, _ = tree
    _write(repo, "root/ppg/staging/17/tarballs/project.yaml", "title: t\n")
    os.symlink(
        f"../../{SHARED_SOURCE_DIRNAME}/pkg",
        repo / "root/ppg/staging/17/tarballs/pkg",
    )
    _commit(repo, "nested subproject link")

    found = list(find_packages(repo / "root/ppg/staging", "X:ppg:staging"))
    link = repo / "root/ppg/staging/17/tarballs/pkg"
    assert ("X:ppg:staging:17:tarballs", link) in found
    assert not any(SHARED_SOURCE_DIRNAME in path.parts for _, path in found)

    macros = load_macros(link)
    assert macros.get("PG_MAJOR_VERSION") == "17"

    paths = _package_pathspecs(link)
    assert link in paths
    assert repo / f"root/ppg/staging/{SHARED_SOURCE_DIRNAME}/pkg" in [
        Path(p) for p in paths
    ]


def test_shared_target_may_sit_in_a_subdir_of_shared(tree):
    """The _shared library may group packages by subproject
    (staging/_shared/containers/<pkg>) when the bare package name is already
    taken at _shared/ top level (e.g. the percona-pgbouncer image vs the
    percona-pgbouncer RPM/deb package).  The subdirectory is never a project
    or a package; the link is discovered under staging/17/containers with 17's
    macros, and git change detection follows it into the nested target."""
    repo, sha = tree
    nested = f"root/ppg/staging/{SHARED_SOURCE_DIRNAME}/containers/pkg"
    _write(repo, "root/ppg/staging/17/containers/project.yaml", "title: c\n")
    _write(repo, f"{nested}/obs/Dockerfile", "FROM x\nENV V %!{PG_MAJOR_VERSION}\n")
    os.symlink(
        f"../../{SHARED_SOURCE_DIRNAME}/containers/pkg",
        repo / "root/ppg/staging/17/containers/pkg",
    )
    _commit(repo, "nested shared subdir")
    sha2 = _git(repo, "rev-parse", "--short", "HEAD")

    found = list(find_packages(repo / "root/ppg/staging", "X:ppg:staging"))
    link = repo / "root/ppg/staging/17/containers/pkg"
    assert ("X:ppg:staging:17:containers", link) in found
    assert not any(SHARED_SOURCE_DIRNAME in path.parts for _, path in found)
    projects = [
        name for name, _ in find_projects(repo / "root/ppg/staging", "X:ppg:staging")
    ]
    assert "X:ppg:staging:17:containers" in projects
    assert not any(SHARED_SOURCE_DIRNAME in name for name in projects)

    assert load_macros(link).get("PG_MAJOR_VERSION") == "17"
    assert repo / nested in [Path(p) for p in _package_pathspecs(link)]

    assert not _has_package_content_changes_since(sha2, link)
    _write(repo, f"{nested}/obs/Dockerfile", "FROM y\n")
    assert _is_path_dirty(link)
    _commit(repo, "edit nested shared Dockerfile")
    assert _has_package_content_changes_since(sha2, link)


def test_shared_subdir_may_mirror_a_two_level_subproject(tree):
    """staging/_shared/extras/containers/<pkg> is linked from
    staging/17/extras/containers/<pkg>, three levels below the major: the
    link target climbs ../../../ and the macro chain includes the extras
    project's own macros.yaml (which overrides a major-level macro)."""
    repo, _ = tree
    nested = f"root/ppg/staging/{SHARED_SOURCE_DIRNAME}/extras/containers/img"
    _write(repo, "root/ppg/staging/17/extras/project.yaml", "title: e\n")
    _write(repo, "root/ppg/staging/17/extras/macros.yaml", "- IMG_EXTRA:\n")
    _write(repo, "root/ppg/staging/17/extras/containers/project.yaml", "title: c\n")
    _write(
        repo,
        "root/ppg/staging/17/macros.yaml",
        "- PG_MAJOR_VERSION: 17\n- IMG_EXTRA: tde\n",
    )
    _write(repo, f"{nested}/obs/Dockerfile", "FROM x\nRUN echo %!{IMG_EXTRA}\n")
    os.symlink(
        f"../../../{SHARED_SOURCE_DIRNAME}/extras/containers/img",
        repo / "root/ppg/staging/17/extras/containers/img",
    )
    _commit(repo, "three-level link")

    found = list(find_packages(repo / "root/ppg/staging", "X:ppg:staging"))
    link = repo / "root/ppg/staging/17/extras/containers/img"
    assert ("X:ppg:staging:17:extras:containers", link) in found
    assert not any(SHARED_SOURCE_DIRNAME in path.parts for _, path in found)

    macros = load_macros(link)
    assert macros.get("PG_MAJOR_VERSION") == "17"
    assert macros.get("IMG_EXTRA") == ""  # extras override wins over the major
    assert repo / nested in [Path(p) for p in _package_pathspecs(link)]


# --- file commit time through a symlinked package dir -----------------------


def test_get_file_commit_time_follows_symlinked_package_dir(tree):
    """git does not track paths beneath a symlinked directory, so a lookup via
    staging/17/pkg/debian/pgversions must be redirected to the _shared/ target
    instead of silently returning None (which made the FILE_MODIFY_DATE macros
    fall back to the checkout mtime and churn the changelog on every sync)."""
    repo, _ = tree
    through_link = repo / "root/ppg/staging/17/pkg/debian/pgversions"
    direct = repo / f"{SHARED_PKG}/debian/pgversions"
    expected = git_utils.get_file_commit_time(direct)
    assert expected is not None
    assert git_utils.get_file_commit_time(through_link) == expected


def test_file_modify_date_macro_is_stable_through_symlink(tree):
    """Rendering through the link must use the commit date, not the mtime."""
    repo, _ = tree
    through_link = repo / "root/ppg/staging/17/pkg/debian/pgversions"
    # Make the checkout mtime obviously different from the commit time.
    os.utime(through_link, (0, 0))
    rendered = common.apply_macro_substitution(
        "%!{FILE_MODIFY_DATE_RFC5322}", {}, source=through_link
    )
    assert "1970" not in rendered


def test_git_pathspecs_obs_symlink_adds_lexical_target(tmp_path):
    shared = tmp_path / "root/ppg/staging/common/upgrade/_shared/upgrade-scripts"
    shared.mkdir(parents=True)
    obs = tmp_path / "root/ppg/staging/common/upgrade/containers/img/obs"
    obs.mkdir(parents=True)
    (obs / "upgrade-scripts").symlink_to("../../../_shared/upgrade-scripts")
    assert _package_pathspecs(obs.parent) == [obs.parent, shared]


def test_git_pathspecs_symlinked_package_with_obs_link(tmp_path):
    base = tmp_path / "root/ppg/staging"
    pkg_target = base / "_shared/pkg"
    (pkg_target / "obs").mkdir(parents=True)
    scripts = base / "_shared/scripts"
    scripts.mkdir()
    (pkg_target / "obs/scripts").symlink_to("../../scripts")
    proj = base / "17"
    proj.mkdir()
    link = proj / "pkg"
    link.symlink_to("../_shared/pkg")
    assert _package_pathspecs(link) == [link, pkg_target, scripts]


def test_git_pathspecs_follow_links_nested_in_obs(tmp_path):
    upgrade = tmp_path / "root/ppg/staging/common/upgrade"
    shared = upgrade / "_shared/upgrade-scripts"
    shared.mkdir(parents=True)
    lib = upgrade / "_shared/lib"
    lib.mkdir()
    # a link inside the shared tree is relative to the tree's real location
    (shared / "lib").symlink_to("../lib")
    obs = upgrade / "containers/img/obs"
    (obs / "extra").mkdir(parents=True)
    (obs / "extra/other").symlink_to("../../../../_shared/lib")
    (obs / "upgrade-scripts").symlink_to("../../../_shared/upgrade-scripts")
    assert _package_pathspecs(obs.parent) == [obs.parent, lib, shared]


def test_git_pathspecs_tolerate_broken_obs_links(tmp_path):
    obs = tmp_path / "root/ppg/staging/17/pkg/obs"
    (obs / "sub").mkdir(parents=True)
    (obs / "sub/loop").symlink_to("..")
    (obs / "gone").symlink_to("../../nowhere")
    assert _package_pathspecs(obs.parent) == [
        obs.parent,
        tmp_path / "root/ppg/staging/17/nowhere",
        obs,
    ]
