"""Unit tests for services._run_local_services with fake service binaries.

Reproduces the pgAdmin node_modules requirement: a mode="manual" service may
legitimately emit an .obscpio archive (node_modules.obscpio) that OBS unpacks
itself at build time.  _run_local_services used to extract and delete every
*.obscpio in the workdir, which would have exploded that archive into ~1400
loose tarballs and dropped it from the upload.  Only Phase-1 (obs_scm)
archives may be extracted.
"""

import os
import shutil
import stat
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import percona_obs.services as services
from percona_obs.services import _run_local_services

SERVICE_XML = """<services>
  <service name="obs_scm">
    <param name="url">https://example.invalid/foo.git</param>
    <param name="scm">git</param>
    <param name="revision">v1.0</param>
    <param name="filename">foo</param>
  </service>
  <service name="fake_manual" mode="manual">
    <param name="cpio">bar.obscpio</param>
  </service>
</services>
"""

# Fake obs_scm: writes foo.obsinfo (with a commit) and a real cpio archive
# containing foo-1.0/hello.txt into --outdir.
FAKE_OBS_SCM = """#!/bin/sh
set -e
outdir=""
while [ $# -gt 0 ]; do
  if [ "$1" = "--outdir" ]; then outdir="$2"; shift; fi
  shift
done
printf 'name: foo\\nversion: 1.0\\nmtime: 0\\ncommit: %s\\n' "$FAKE_COMMIT" > "$outdir/foo.obsinfo"
tmp=$(mktemp -d)
mkdir -p "$tmp/foo-1.0"
echo hello > "$tmp/foo-1.0/hello.txt"
(cd "$tmp" && find foo-1.0 -depth -print | cpio -o -H newc --quiet) > "$outdir/foo.obscpio"
rm -rf "$tmp"
"""

# Fake manual service: writes bar.obscpio (arbitrary bytes are fine — the
# tool must not open it) and a companion text file into --outdir.
FAKE_MANUAL = """#!/bin/sh
set -e
outdir=""
while [ $# -gt 0 ]; do
  if [ "$1" = "--outdir" ]; then outdir="$2"; shift; fi
  shift
done
printf 'MANUAL-CPIO-BYTES' > "$outdir/bar.obscpio"
printf 'Source10000: x\\n' > "$outdir/bar.spec.inc"
"""

FAIL_IF_RUN = """#!/bin/sh
echo "manual service must not run on a cache hit" >&2
exit 99
"""


def _install(bindir: Path, name: str, body: str) -> None:
    path = bindir / name
    path.write_text(body)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


@pytest.fixture
def fake_services(tmp_path, monkeypatch):
    if shutil.which("cpio") is None:
        pytest.skip("cpio not installed")
    bindir = tmp_path / "obs-service"
    bindir.mkdir()
    _install(bindir, "obs_scm", FAKE_OBS_SCM)
    _install(bindir, "fake_manual", FAKE_MANUAL)
    monkeypatch.setattr(services, "_OBS_SERVICE_DIR", bindir)
    monkeypatch.setenv("FAKE_COMMIT", "0123456789abcdef0123456789abcdef01234567")
    # Point every cache tree at tmp so nothing touches the repo's .cache/.
    cache_dir = tmp_path / ".cache"
    for attr, sub in [
        ("_OBS_SCM_CACHE_DIR", "obs_scm"),
        ("_SVC_CACHE_DIR", "services"),
        ("_DOWNLOAD_URL_CACHE_DIR", "download_url"),
        ("_CARGO_VENDOR_CACHE_DIR", "cargo_vendor"),
    ]:
        monkeypatch.setattr(services, attr, cache_dir / sub)
    # No network: the obs_scm cache key lookup must fall through to _run_one.
    monkeypatch.setattr(services, "_git_head_sha", lambda url, rev: None)
    pkg = tmp_path / "pkg"
    obs_dir = pkg / "obs"
    obs_dir.mkdir(parents=True)
    (obs_dir / "_service").write_text(SERVICE_XML)
    return bindir, obs_dir, cache_dir


def test_manual_obscpio_kept_and_obs_scm_obscpio_extracted(fake_services):
    _, obs_dir, _ = fake_services
    workdir = _run_local_services(obs_dir, cache=False)
    try:
        names = sorted(p.name for p in workdir.iterdir())
        assert "bar.obscpio" in names
        assert (workdir / "bar.obscpio").read_bytes() == b"MANUAL-CPIO-BYTES"
        assert "bar.spec.inc" in names
        assert "foo.obscpio" not in names
        assert "foo.obsinfo" in names
        assert not any(p.is_dir() for p in workdir.iterdir())
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_manual_obscpio_kept_on_cache_hit(fake_services):
    bindir, obs_dir, cache_dir = fake_services
    commit = "0123456789abcdef0123456789abcdef01234567"
    manual = [
        svc
        for svc in ET.fromstring(SERVICE_XML).findall("service")
        if svc.get("mode") == "manual"
    ]
    entry = cache_dir / "services" / services._manual_cache_key(commit, manual, obs_dir)
    entry.mkdir(parents=True)
    (entry / "bar.obscpio").write_bytes(b"CACHED-CPIO-BYTES")
    (entry / "bar.spec.inc").write_text("Source10000: cached\n")
    _install(bindir, "fake_manual", FAIL_IF_RUN)

    workdir = _run_local_services(obs_dir, cache=True)
    try:
        assert (workdir / "bar.obscpio").read_bytes() == b"CACHED-CPIO-BYTES"
        assert (workdir / "bar.spec.inc").read_text() == "Source10000: cached\n"
        assert not (workdir / "foo.obscpio").exists()
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


SERVICE_XML_SET_VERSION = """<services>
  <service name="obs_scm">
    <param name="url">https://example.invalid/foo.git</param>
    <param name="scm">git</param>
    <param name="revision">v1.0</param>
    <param name="filename">foo</param>
  </service>
  <service mode="buildtime" name="set_version">
    <param name="basename">foo</param>
  </service>
</services>
"""

# Fake set_version: does to every spec in cwd what the real one does
# (obs-service-set_version 0.6.6 line 490): Version from the archive name,
# Release reset to 0, inline rpm macro kept.
FAKE_SET_VERSION = r"""#!/bin/sh
set -e
outdir=""
while [ $# -gt 0 ]; do
  if [ "$1" = "--outdir" ]; then outdir="$2"; shift; fi
  shift
done
for f in *.spec; do
  [ -f "$f" ] || continue
  sed -e 's/^Version:\([ \t]*\)[^%]*/Version:\11.0/' -e 's/^Release:\([ \t]*\)[^%]*/Release:\10/' "$f" > "$outdir/$f"
done
"""


@pytest.fixture
def set_version_pkg(fake_services):
    bindir, obs_dir, _cache = fake_services
    _install(bindir, "set_version", FAKE_SET_VERSION)
    (obs_dir / "_service").write_text(SERVICE_XML_SET_VERSION)
    rpm = obs_dir.parent / "rpm"
    rpm.mkdir()
    (rpm / "foo.spec").write_text(
        "Name:           foo\nVersion:        1.0.0\nRelease:        5%{?dist}\n"
        "Summary:        x\n%package sub\nRelease:        99\n%description\n"
    )
    (rpm / "norelease.spec").write_text("Name:           bar\nVersion:        1.0.0\n")
    return obs_dir


def test_spec_release_survives_set_version(set_version_pkg):
    workdir = _run_local_services(set_version_pkg, cache=False)
    text = (workdir / "foo.spec").read_text()
    assert "Version:        1.0\n" in text  # set_version did run
    assert "Release:        5%{?dist}\n" in text  # restored
    # every Release: line is restored, the %package one included
    assert text.count("Release:") == 2 and "Release:        99\n" in text
    assert (
        workdir / "norelease.spec"
    ).read_text() == "Name:           bar\nVersion:        1.0\n"
    shutil.rmtree(workdir, ignore_errors=True)


def test_manual_services_rerun_when_a_package_file_they_may_read_changes(
    fake_services,
):
    # The outputs of a manual service depend on the package's own obs/ files
    # too (a script run by source_script), not only on the upstream commit.
    bindir, obs_dir, _ = fake_services
    shutil.rmtree(_run_local_services(obs_dir, cache=True), ignore_errors=True)

    _install(bindir, "fake_manual", FAIL_IF_RUN)
    # Same commit, same package files: restored from the cache, not rerun
    shutil.rmtree(_run_local_services(obs_dir, cache=True), ignore_errors=True)

    (obs_dir / "dist.sh").write_text("#!/bin/sh\n")
    with pytest.raises(SystemExit) as exc:
        _run_local_services(obs_dir, cache=True)
    assert "manual service must not run on a cache hit" in str(exc.value)


# ── obs_scm falls back to its cache when the git remote is unreachable ───────

FAIL_OBS_SCM = """#!/bin/sh
echo "fatal: unable to access remote: 502" >&2
exit 1
"""


def _warm_obs_scm_entry(cache_dir: Path, sha: str, marker: str) -> Path:
    svc = ET.fromstring(SERVICE_XML).findall("service")[0]
    entry = cache_dir / "obs_scm" / services._service_params_cache_key(svc) / sha
    entry.mkdir(parents=True)
    (entry / "foo.obsinfo").write_text(f"name: foo\ncommit: {sha}\n# {marker}\n")
    return entry


def test_obs_scm_restored_from_cache_when_remote_unreachable(
    fake_services, monkeypatch
):
    bindir, obs_dir, cache_dir = fake_services
    old = _warm_obs_scm_entry(cache_dir, "a" * 40, "old")
    os.utime(old, (1, 1))
    _warm_obs_scm_entry(cache_dir, "b" * 40, "newest")
    _install(bindir, "obs_scm", FAIL_OBS_SCM)
    monkeypatch.setattr(services, "_git_remote_reachable", lambda url: False)

    workdir = _run_local_services(obs_dir, cache=True)
    try:
        # the most recently used entry wins, and obs_scm was never run
        assert "# newest" in (workdir / "foo.obsinfo").read_text()
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_obs_scm_fails_when_remote_unreachable_and_cache_cold(
    fake_services, monkeypatch
):
    bindir, obs_dir, _ = fake_services
    _install(bindir, "obs_scm", FAIL_OBS_SCM)
    monkeypatch.setattr(services, "_git_remote_reachable", lambda url: False)
    with pytest.raises(SystemExit) as exc:
        _run_local_services(obs_dir, cache=True)
    assert "502" in str(exc.value)


def test_obs_scm_no_fallback_when_ref_missing_on_reachable_remote(
    fake_services, monkeypatch
):
    # The remote answers but no longer has the revision: that is a real
    # error, not an outage, so the stale cache must not hide it.
    bindir, obs_dir, cache_dir = fake_services
    _warm_obs_scm_entry(cache_dir, "a" * 40, "old")
    _install(bindir, "obs_scm", FAIL_OBS_SCM)
    monkeypatch.setattr(services, "_git_remote_reachable", lambda url: True)
    with pytest.raises(SystemExit):
        _run_local_services(obs_dir, cache=True)


def test_obs_scm_no_fallback_with_no_cache(fake_services, monkeypatch):
    bindir, obs_dir, cache_dir = fake_services
    _warm_obs_scm_entry(cache_dir, "a" * 40, "old")
    _install(bindir, "obs_scm", FAIL_OBS_SCM)
    monkeypatch.setattr(services, "_git_remote_reachable", lambda url: False)
    with pytest.raises(SystemExit):
        _run_local_services(obs_dir, cache=False)


# --- obs/ subdirectories reach the services -----------------------------------

FAKE_CAT = """#!/bin/sh
set -e
outdir=""
while [ $# -gt 0 ]; do
  if [ "$1" = "--outdir" ]; then outdir="$2"; shift; fi
  shift
done
cat upgrade-scripts/a.sh > "$outdir/seen.txt"
"""

CAT_SERVICE_XML = """<services>
  <service name="fake_cat" mode="manual"/>
</services>
"""

SCRIPT_TEXT = "echo ${FOO} %!{BAR}\n"


@pytest.fixture
def cat_services(fake_services):
    bindir, obs_dir, cache_dir = fake_services
    _install(bindir, "fake_cat", FAKE_CAT)
    (obs_dir / "_service").write_text(CAT_SERVICE_XML)
    return bindir, obs_dir, cache_dir


def test_obs_subdir_reaches_services_verbatim(cat_services):
    _, obs_dir, _ = cat_services
    (obs_dir / "upgrade-scripts").mkdir()
    (obs_dir / "upgrade-scripts" / "a.sh").write_text(SCRIPT_TEXT)
    workdir = _run_local_services(
        obs_dir, cache=False, env_vars={"FOO": "x"}, macros={"BAR": "y"}
    )
    try:
        assert (workdir / "seen.txt").read_text() == SCRIPT_TEXT
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_obs_symlinked_subdir_reaches_services(cat_services):
    _, obs_dir, _ = cat_services
    shared = obs_dir.parent.parent / "shared" / "upgrade-scripts"
    shared.mkdir(parents=True)
    (shared / "a.sh").write_text(SCRIPT_TEXT)
    (obs_dir / "upgrade-scripts").symlink_to(
        os.path.relpath(shared, obs_dir), target_is_directory=True
    )
    workdir = _run_local_services(
        obs_dir, cache=False, env_vars={"FOO": "x"}, macros={"BAR": "y"}
    )
    try:
        assert (workdir / "seen.txt").read_text() == SCRIPT_TEXT
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_obs_subdir_not_left_in_workdir(cat_services):
    _, obs_dir, _ = cat_services
    (obs_dir / "upgrade-scripts").mkdir()
    (obs_dir / "upgrade-scripts" / "a.sh").write_text(SCRIPT_TEXT)
    workdir = _run_local_services(obs_dir, cache=False)
    try:
        assert not [p for p in workdir.iterdir() if p.is_dir()]
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_dangling_obs_subdir_link_fails_clearly(cat_services):
    _, obs_dir, _ = cat_services
    (obs_dir / "upgrade-scripts").symlink_to("../nowhere")
    with pytest.raises(SystemExit) as exc:
        _run_local_services(obs_dir, cache=False)
    assert "upgrade-scripts" in str(exc.value)


def test_obs_files_reach_workdir_with_macros_expanded(fake_services):
    """Plain obs/ files left in the workdir are uploaded over the caller's own
    substituted copies, so they must carry the same %!{} and {{FOR}}
    expansion — otherwise a Dockerfile in a package with a _service reaches
    OBS with raw macro tokens."""
    _, obs_dir, _ = fake_services
    (obs_dir / "Dockerfile").write_text(
        "ENV V %!{PG_MAJOR_VERSION}\n"
        "{{FOR v IN 17,16}}\nRUN install pg${v}\n{{ENDFOR}}\n"
        "ENV OS ${RHEL_VER}\n"
    )
    workdir = _run_local_services(
        obs_dir, cache=False, macros={"PG_MAJOR_VERSION": "19"}, env_vars={}
    )
    try:
        assert (workdir / "Dockerfile").read_text() == (
            "ENV V 19\nRUN install pg17\nRUN install pg16\nENV OS ${RHEL_VER}\n"
        )
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def test_nested_dangling_obs_link_fails_clearly(cat_services):
    _, obs_dir, _ = cat_services
    (obs_dir / "upgrade-scripts").mkdir()
    (obs_dir / "upgrade-scripts" / "lib").symlink_to("../../nowhere")
    with pytest.raises(SystemExit) as exc:
        _run_local_services(obs_dir, cache=False)
    assert "upgrade-scripts/lib" in str(exc.value)
    assert "does not exist" in str(exc.value)


def test_obs_link_loop_fails_clearly(cat_services):
    _, obs_dir, _ = cat_services
    (obs_dir / "upgrade-scripts").mkdir()
    (obs_dir / "upgrade-scripts" / "again").symlink_to(".")
    with pytest.raises(SystemExit) as exc:
        _run_local_services(obs_dir, cache=False)
    assert "upgrade-scripts/again" in str(exc.value)
    assert "loops" in str(exc.value)


def test_obs_tree_reaching_one_dir_twice_is_not_a_loop(cat_services):
    _, obs_dir, _ = cat_services
    shared = obs_dir.parent.parent / "shared" / "upgrade-scripts"
    shared.mkdir(parents=True)
    (shared / "a.sh").write_text(SCRIPT_TEXT)
    (obs_dir / "upgrade-scripts").symlink_to(
        os.path.relpath(shared, obs_dir), target_is_directory=True
    )
    (obs_dir / "more").symlink_to(
        os.path.relpath(shared, obs_dir), target_is_directory=True
    )
    workdir = _run_local_services(obs_dir, cache=False)
    try:
        assert (workdir / "seen.txt").read_text() == SCRIPT_TEXT
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
