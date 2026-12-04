# percona_obs/release_freeze.py
"""Staging freeze helpers for ``sync release``.

``osc release`` copies whatever binaries the source repos hold at that
instant.  To guarantee a release ships a coherent, fully-built snapshot,
``sync release`` wraps the copy in:

  drain (scheduler idle) -> assert green -> freeze (build disable) ->
  osc release -> restore (exact prior meta)

The green assertion MUST run before the freeze: a disabled project reports
``disabled`` for every package, so it can no longer be verified.

Aggregate sources shared with other releases are handled at package
granularity (``packages`` maps project -> package names): only those
packages are waited on, checked and build-frozen.
"""

import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

import osc.connection
import osc.core

from .common import (
    _decode_obs_response,
    _print_action,
    _print_pending,
    _print_same,
    _print_update,
)
from .obs_api import _edit_project_meta, _fetch_obs_package_names

# Package codes meaning the scheduler is still working on the package.
PENDING_PKG_CODES = frozenset(
    {"building", "scheduled", "dispatching", "blocked", "signing", "finished"}
)
# Repo-level states meaning the repository has not settled yet.
PENDING_REPO_STATES = frozenset(
    {"scheduling", "blocked", "building", "finished", "publishing"}
)
# Package codes accepted as green.
GREEN_PKG_CODES = frozenset({"succeeded", "excluded", "disabled", "locked"})


def fetch_project_results(
    apiurl: str, obs_project: str
) -> "tuple[dict[tuple[str, str, str], str], dict[tuple[str, str], str]]":
    """Return (pkg_codes, repo_states) from the project's _result endpoint.

    pkg_codes:  {(package, repo, arch): code}
    repo_states: {(repo, arch): state}  — state is "dirty" when the result
    carries dirty="true", regardless of the reported state attribute.
    """
    url = osc.core.makeurl(apiurl, ["build", obs_project, "_result"])
    root = ET.fromstring(osc.connection.http_GET(url).read())
    pkg_codes: dict[tuple[str, str, str], str] = {}
    repo_states: dict[tuple[str, str], str] = {}
    for result in root.findall("result"):
        repo = result.get("repository", "")
        arch = result.get("arch", "")
        state = result.get("state", "")
        if result.get("dirty") == "true":
            state = "dirty"
        repo_states[(repo, arch)] = state
        for status in result.findall("status"):
            pkg = status.get("package", "")
            if pkg:
                pkg_codes[(pkg, repo, arch)] = status.get("code", "unknown")
    return pkg_codes, repo_states


def _pending_items(
    apiurl: str,
    obs_projects: "list[str]",
    packages: "dict[str, set[str]] | None" = None,
) -> "list[str]":
    """Return human-readable descriptions of everything still pending.

    Projects listed in *packages* are package-scoped: only those packages
    count and repository-level states are ignored.
    """
    pending: list[str] = []
    for prj in obs_projects:
        only = (packages or {}).get(prj)
        pkg_codes, repo_states = fetch_project_results(apiurl, prj)
        if only is None:
            for (repo, arch), state in sorted(repo_states.items()):
                if state in PENDING_REPO_STATES or state == "dirty":
                    pending.append(f"{prj} {repo}/{arch}: repository {state}")
        for (pkg, repo, arch), code in sorted(pkg_codes.items()):
            if only is not None and pkg not in only:
                continue
            if code in PENDING_PKG_CODES:
                pending.append(f"{prj}/{pkg} {repo}/{arch}: {code}")
    return pending


def _log_waiting(
    headline: str, items: "list[str]", last: "list[str] | None"
) -> "list[str]":
    """Print *headline* and the first few *items* when they differ from *last*.

    ``_print_pending`` shows nothing without a TTY, so a wait loop that only
    uses it is silent in CI.  This prints durable lines, once per change of
    what is being waited for.  Returns *items*, to pass as the next *last*.
    """
    if items != last:
        _print_action(headline)
        for item in items[:5]:
            print(f"      {item}", flush=True)
        if len(items) > 5:
            print(f"      ... and {len(items) - 5} more", flush=True)
    return items


def wait_for_quiesce(
    apiurl: str,
    obs_projects: "list[str]",
    timeout_s: int = 3600,
    poll_interval_s: int = 30,
    packages: "dict[str, set[str]] | None" = None,
) -> None:
    """Block until no project has pending builds or unsettled repositories.

    Raises SystemExit when *timeout_s* elapses first — a source tree that
    never quiesces must be fixed, not released around.
    """
    deadline = time.monotonic() + timeout_s
    reported: "list[str] | None" = None
    while True:
        pending = _pending_items(apiurl, obs_projects, packages)
        if not pending:
            _print_same("source projects quiescent")
            return
        if time.monotonic() >= deadline:
            listing = "\n".join(f"  {p}" for p in pending[:30])
            raise SystemExit(
                f"error: source projects did not quiesce within {timeout_s}s; "
                f"still pending:\n{listing}"
            )
        reported = _log_waiting(
            f"waiting for scheduler to drain ({len(pending)} pending, "
            f"timeout {timeout_s}s)",
            pending,
            reported,
        )
        _print_pending(
            f"waiting for scheduler to drain ({len(pending)} pending, "
            f"retry in {poll_interval_s}s)"
        )
        time.sleep(poll_interval_s)


def assert_all_green(
    apiurl: str,
    obs_projects: "list[str]",
    packages: "dict[str, set[str]] | None" = None,
) -> "list[str]":
    """Return [] when every package is green, else the list of problems.

    Anything not in GREEN_PKG_CODES is a problem — including pending codes,
    which should not appear after wait_for_quiesce.  Projects listed in
    *packages* only have those packages checked, and a listed package with
    no build result at all (absent on OBS) is a problem too.
    """
    problems: list[str] = []
    for prj in obs_projects:
        only = (packages or {}).get(prj)
        pkg_codes, _ = fetch_project_results(apiurl, prj)
        if only is not None:
            seen = {pkg for pkg, _, _ in pkg_codes}
            for pkg in sorted(only - seen):
                problems.append(f"{prj}/{pkg}: not found in build results")
        for (pkg, repo, arch), code in sorted(pkg_codes.items()):
            if only is not None and pkg not in only:
                continue
            if code not in GREEN_PKG_CODES:
                problems.append(f"{prj}/{pkg} {repo}/{arch}: {code}")
    return problems


# Threads of the per-package freeze and restore.
_PACKAGE_WORKERS = 8


def _disabled_meta(raw: str) -> str:
    root = ET.fromstring(raw)
    for build_elem in root.findall("build"):
        root.remove(build_elem)
    ET.SubElement(ET.SubElement(root, "build"), "disable")
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode")


def _restored_meta(current: str, snapshot: str) -> str:
    """*current* meta with its ``<build>`` replaced by the snapshot's.

    The freeze only rewrites ``<build>``; everything else (e.g. release
    targets added and removed inside the freeze window) stays as it is now
    rather than being rolled back to the pre-freeze snapshot.
    """
    root = ET.fromstring(current)
    for build_elem in root.findall("build"):
        root.remove(build_elem)
    for build_elem in ET.fromstring(snapshot).findall("build"):
        root.append(build_elem)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode")


def _meta_to_restore(fetch_current, snapshot: str) -> str:
    """Restore target for *snapshot*; the snapshot itself if the current meta
    cannot be read or parsed (unfreezing beats leaving builds disabled)."""
    try:
        return _restored_meta(_decode_obs_response(fetch_current()), snapshot)
    except Exception as exc:
        print(f"warning: restoring the full pre-freeze meta: {exc}", flush=True)
        return snapshot


def freeze_packages(
    apiurl: str, packages: "dict[str, set[str]]"
) -> "dict[tuple[str, str], str]":
    """Disable builds on the listed packages; return {(project, pkg): prior_meta}.

    Mirrors freeze_builds at package granularity (aggregate sources such as
    ppg:staging:common:tools and ppg:common:deps are shared with other releases, so
    the whole project must not be frozen).  The packages are frozen
    concurrently and every one is tried; if any fails, those that were
    frozen are restored and the first failure (in package order) is raised.
    """
    targets = [(prj, pkg) for prj in sorted(packages) for pkg in sorted(packages[prj])]

    def _freeze(target: "tuple[str, str]") -> str:
        prj, pkg = target
        raw = _decode_obs_response(osc.core.show_package_meta(apiurl, prj, pkg))
        osc.core.edit_meta(
            metatype="pkg",
            path_args=(prj, pkg),
            data=[_disabled_meta(raw)],
            force=True,
            apiurl=apiurl,
        )
        _print_update(f"{prj}/{pkg}  (builds frozen)")
        return raw

    # One read and one write per package: serial, the ~40 aggregated packages
    # of a major take minutes on a distant instance.  Every package is tried;
    # the HTTP throttle is shared by the threads.
    snapshots: dict[tuple[str, str], str] = {}
    failure: "BaseException | None" = None
    with ThreadPoolExecutor(max_workers=_PACKAGE_WORKERS) as pool:
        futures = [pool.submit(_freeze, target) for target in targets]
        for target, future in zip(targets, futures):
            try:
                snapshots[target] = future.result()
            except Exception as exc:
                failure = failure or exc
    if failure is not None:
        if snapshots:
            restore_packages(apiurl, snapshots)
        raise failure
    return snapshots


def restore_packages(apiurl: str, snapshots: "dict[tuple[str, str], str]") -> None:
    """Restore the snapshotted ``<build>`` flags on each package.  Never raises."""

    def _restore(item: "tuple[tuple[str, str], str]") -> None:
        (prj, pkg), snapshot = item
        try:
            meta = _meta_to_restore(
                lambda: osc.core.show_package_meta(apiurl, prj, pkg), snapshot
            )
            osc.core.edit_meta(
                metatype="pkg",
                path_args=(prj, pkg),
                data=[meta],
                force=True,
                apiurl=apiurl,
            )
            _print_update(f"{prj}/{pkg}  (builds restored)")
        except Exception as exc:
            print(
                f"warning: failed to restore build flags on {prj}/{pkg}: {exc}",
                flush=True,
            )

    with ThreadPoolExecutor(max_workers=_PACKAGE_WORKERS) as pool:
        list(pool.map(_restore, snapshots.items()))


def freeze_builds(apiurl: str, obs_projects: "list[str]") -> "dict[str, str]":
    """Disable builds on every project; return {project: prior_meta_xml}.

    The snapshot is the exact meta XML fetched before modification;
    restore_builds puts back only its ``<build>`` element (per-repo partial
    build enables included), the one element the freeze rewrites.

    If freezing any project fails partway through, every project frozen so
    far is restored before the exception propagates — otherwise the earlier
    projects would stay build-disabled forever (the caller never receives
    the snapshots dict on an exception).
    """
    snapshots: dict[str, str] = {}
    try:
        for prj in obs_projects:
            raw = _decode_obs_response(osc.core.show_project_meta(apiurl, prj))
            _edit_project_meta(apiurl, prj, _disabled_meta(raw), force=True)
            snapshots[prj] = raw
            _print_update(f"{prj}  (builds frozen)")
    except Exception:
        if snapshots:
            restore_builds(apiurl, snapshots)
        raise
    return snapshots


def restore_builds(apiurl: str, snapshots: "dict[str, str]") -> None:
    """Restore the snapshotted ``<build>`` flags on each project.  Never
    raises: a restore failure is printed as a warning so the caller's
    finally-block does not mask the primary exception, and the remaining
    projects are still restored."""
    for prj, snapshot in snapshots.items():
        try:
            meta = _meta_to_restore(
                lambda: osc.core.show_project_meta(apiurl, prj), snapshot
            )
            _edit_project_meta(apiurl, prj, meta, force=True)
            _print_update(f"{prj}  (builds restored)")
        except Exception as exc:
            print(f"warning: failed to restore build flags on {prj}: {exc}", flush=True)


def verify_release_landed(
    apiurl: str,
    source_obs_project: str,
    release_obs_project: str,
    timeout_s: int = 600,
    poll_interval_s: int = 15,
) -> None:
    """Poll until the release project's package set covers the source's.

    ``osc release`` creates one target package per released source package;
    package-set coverage is therefore the observable that the copy landed.
    Raises SystemExit (listing missing packages) on timeout — the run is
    recoverable by re-running ``sync release``, which is idempotent.
    """
    expected = _fetch_obs_package_names(apiurl, source_obs_project)
    if not expected:
        _print_same(f"{source_obs_project}: no packages to verify")
        return
    deadline = time.monotonic() + timeout_s
    reported: "list[str] | None" = None
    while True:
        got = _fetch_obs_package_names(apiurl, release_obs_project)
        missing = sorted(expected - got)
        if not missing:
            _print_same(f"{release_obs_project}: all {len(expected)} packages landed")
            return
        if time.monotonic() >= deadline:
            listing = "\n".join(f"  {m}" for m in missing[:30])
            raise SystemExit(
                f"error: release verification timed out after {timeout_s}s; "
                f"packages missing in {release_obs_project}:\n{listing}\n"
                "Re-run 'sync release' to retry (idempotent)."
            )
        reported = _log_waiting(
            f"waiting for {len(missing)} package(s) to land in "
            f"{release_obs_project} (timeout {timeout_s}s)",
            missing,
            reported,
        )
        _print_pending(
            f"waiting for {len(missing)} package(s) to land in "
            f"{release_obs_project} (retry in {poll_interval_s}s)"
        )
        time.sleep(poll_interval_s)
