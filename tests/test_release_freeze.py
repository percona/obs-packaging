# tests/test_release_freeze.py
"""Unit tests for percona_obs.release_freeze.

All OBS traffic is faked: fetch_project_results is driven by canned _result
XML via a monkeypatched http_GET, and meta round-trips are captured through
a monkeypatched _edit_project_meta.
"""

import pytest

import percona_obs.release_freeze as rf


def _result_xml(entries, repo_state="published", dirty=False):
    """entries: list of (pkg, repo, arch, code)."""
    by_repo = {}
    for pkg, repo, arch, code in entries:
        by_repo.setdefault((repo, arch), []).append((pkg, code))
    parts = ["<resultlist>"]
    for (repo, arch), pkgs in by_repo.items():
        dirty_attr = ' dirty="true"' if dirty else ""
        parts.append(
            f'<result project="p" repository="{repo}" arch="{arch}" '
            f'state="{repo_state}"{dirty_attr}>'
        )
        for pkg, code in pkgs:
            parts.append(f'<status package="{pkg}" code="{code}"/>')
        parts.append("</result>")
    parts.append("</resultlist>")
    return "".join(parts).encode()


class _Resp:
    def __init__(self, data):
        self._data = data

    def read(self):
        return self._data


def _patch_results(monkeypatch, xml_bytes):
    monkeypatch.setattr(rf.osc.core, "makeurl", lambda *a: "http://x")
    monkeypatch.setattr(rf.osc.connection, "http_GET", lambda url: _Resp(xml_bytes))


def test_fetch_project_results_parses_codes_and_states(monkeypatch):
    _patch_results(
        monkeypatch,
        _result_xml(
            [("a", "R9", "x86_64", "succeeded"), ("b", "R9", "x86_64", "failed")]
        ),
    )
    pkg_codes, repo_states = rf.fetch_project_results("http://obs", "prj")
    assert pkg_codes[("a", "R9", "x86_64")] == "succeeded"
    assert pkg_codes[("b", "R9", "x86_64")] == "failed"
    assert repo_states[("R9", "x86_64")] == "published"


def test_dirty_repo_reports_dirty_state(monkeypatch):
    _patch_results(
        monkeypatch, _result_xml([("a", "R9", "x86_64", "succeeded")], dirty=True)
    )
    _, repo_states = rf.fetch_project_results("http://obs", "prj")
    assert repo_states[("R9", "x86_64")] == "dirty"


def test_wait_for_quiesce_returns_when_idle(monkeypatch):
    _patch_results(monkeypatch, _result_xml([("a", "R9", "x86_64", "succeeded")]))
    rf.wait_for_quiesce("http://obs", ["prj"], timeout_s=1, poll_interval_s=0)


def test_wait_for_quiesce_times_out_on_building(monkeypatch):
    _patch_results(monkeypatch, _result_xml([("a", "R9", "x86_64", "building")]))
    monkeypatch.setattr(rf.time, "sleep", lambda s: None)
    with pytest.raises(SystemExit, match="did not quiesce"):
        rf.wait_for_quiesce("http://obs", ["prj"], timeout_s=0, poll_interval_s=0)


def test_wait_for_quiesce_logs_pending_once_without_tty(monkeypatch, capsys):
    """CI has no TTY: the wait must still say what it is waiting for, once
    per change rather than once per poll."""
    _patch_results(monkeypatch, _result_xml([("a", "R9", "x86_64", "building")]))
    monkeypatch.setattr(rf.time, "sleep", lambda s: None)
    ticks = iter([0, 0, 0, 10])
    monkeypatch.setattr(rf.time, "monotonic", lambda: next(ticks))
    with pytest.raises(SystemExit, match="did not quiesce"):
        rf.wait_for_quiesce("http://obs", ["prj"], timeout_s=5, poll_interval_s=0)
    out = capsys.readouterr().out
    assert out.count("waiting for scheduler to drain (1 pending") == 1
    assert out.count("prj/a R9/x86_64: building") == 1


def test_log_waiting_truncates_and_reports_changes(capsys):
    items = [f"p{i}" for i in range(7)]
    assert rf._log_waiting("waiting", items, None) == items
    out = capsys.readouterr().out
    assert "p4" in out and "p5" not in out and "... and 2 more" in out
    rf._log_waiting("waiting", items, items)
    assert capsys.readouterr().out == ""
    rf._log_waiting("waiting", items[:1], items)
    assert "p0" in capsys.readouterr().out


def test_assert_all_green_accepts_disabled_and_excluded(monkeypatch):
    _patch_results(
        monkeypatch,
        _result_xml(
            [
                ("a", "R9", "x86_64", "succeeded"),
                ("b", "R9", "x86_64", "excluded"),
                ("c", "R9", "x86_64", "disabled"),
            ]
        ),
    )
    assert rf.assert_all_green("http://obs", ["prj"]) == []


def test_assert_all_green_reports_failures(monkeypatch):
    _patch_results(monkeypatch, _result_xml([("b", "R9", "aarch64", "failed")]))
    problems = rf.assert_all_green("http://obs", ["prj"])
    assert problems == ["prj/b R9/aarch64: failed"]


def test_freeze_snapshots_and_restores_exact_meta(monkeypatch):
    orig = (
        '<project name="prj"><title/><description/>'
        '<publish><disable repository="R8"/></publish>'
        '<repository name="R8"/></project>'
    )
    written = []
    monkeypatch.setattr(
        rf.osc.core, "show_project_meta", lambda apiurl, prj: orig.encode()
    )
    monkeypatch.setattr(
        rf,
        "_edit_project_meta",
        lambda apiurl, prj, meta, force: written.append((prj, meta, force)),
    )
    snaps = rf.freeze_builds("http://obs", ["prj"])
    assert snaps == {"prj": orig}
    assert len(written) == 1
    assert "<disable" in written[0][1] and "<build>" in written[0][1]
    # publish flags survive inside the frozen meta too
    assert 'repository="R8"' in written[0][1]

    rf.restore_builds("http://obs", snaps)
    prj, restored, force = written[-1]
    assert prj == "prj" and force
    assert "<build" not in restored and 'repository="R8"' in restored


def test_restore_builds_keeps_changes_made_while_frozen(monkeypatch):
    """Only <build> is restored: a release target removed inside the freeze
    window must not come back from the pre-freeze snapshot."""
    store = {
        "prj": '<project name="prj"><title/><description/>'
        '<build><disable repository="R9"/></build>'
        '<repository name="R8">'
        '<releasetarget project="deleted" repository="deleted" trigger="manual"/>'
        "</repository></project>"
    }

    def fake_edit(apiurl, prj, meta, force):
        store[prj] = meta

    monkeypatch.setattr(
        rf.osc.core, "show_project_meta", lambda apiurl, prj: store[prj].encode()
    )
    monkeypatch.setattr(rf, "_edit_project_meta", fake_edit)
    snaps = rf.freeze_builds("http://obs", ["prj"])
    assert "<disable />" in store["prj"]
    # the release hop cleans the targets while the project is frozen
    store["prj"] = store["prj"].replace(
        '<releasetarget project="deleted" repository="deleted" trigger="manual" />',
        "",
    )
    assert "releasetarget" not in store["prj"]
    rf.restore_builds("http://obs", snaps)
    assert "releasetarget" not in store["prj"]
    assert '<disable repository="R9" />' in store["prj"]
    assert "<disable />" not in store["prj"]


def test_freeze_partial_failure_restores_already_frozen_projects(monkeypatch):
    origs = {
        "p1": '<project name="p1"><title/><description/>'
        '<repository name="R8"/></project>',
        "p2": '<project name="p2"><title/><description/>'
        '<repository name="R8"/></project>',
    }
    written = []

    def fake_show_meta(apiurl, prj):
        return origs[prj].encode()

    def fake_edit(apiurl, prj, meta, force):
        written.append((prj, meta, force))
        if prj == "p2":
            raise RuntimeError("obs down mid-freeze")

    monkeypatch.setattr(rf.osc.core, "show_project_meta", fake_show_meta)
    monkeypatch.setattr(rf, "_edit_project_meta", fake_edit)

    with pytest.raises(RuntimeError, match="obs down mid-freeze"):
        rf.freeze_builds("http://obs", ["p1", "p2"])

    # p1 was frozen then restored; p2's failed edit is the second write.
    assert [w[0] for w in written] == ["p1", "p2", "p1"]
    assert "<disable" in written[0][1]  # p1 frozen
    assert written[2][0] == "p1" and "<build" not in written[2][1]  # p1 unfrozen


def test_restore_never_raises(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("obs down")

    monkeypatch.setattr(rf.osc.core, "show_project_meta", boom)
    monkeypatch.setattr(rf, "_edit_project_meta", boom)
    rf.restore_builds("http://obs", {"prj": "<project/>"})  # must not raise


def test_restore_falls_back_to_snapshot_when_meta_unreadable(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("obs down")

    written = []
    monkeypatch.setattr(rf.osc.core, "show_project_meta", boom)
    monkeypatch.setattr(
        rf, "_edit_project_meta", lambda a, prj, meta, force: written.append(meta)
    )
    rf.restore_builds("http://obs", {"prj": "<project/>"})
    assert written == ["<project/>"]


def test_verify_release_landed_ok(monkeypatch):
    sets = {"src": {"a", "b"}, "rel": {"a", "b", "extra"}}
    monkeypatch.setattr(
        rf,
        "_fetch_obs_package_names",
        lambda apiurl, prj: sets["src" if "src" in prj else "rel"],
    )
    rf.verify_release_landed(
        "http://obs", "x:src", "x:rel", timeout_s=1, poll_interval_s=0
    )


def test_verify_release_landed_timeout(monkeypatch):
    monkeypatch.setattr(
        rf,
        "_fetch_obs_package_names",
        lambda apiurl, prj: {"a", "b"} if "src" in prj else {"a"},
    )
    monkeypatch.setattr(rf.time, "sleep", lambda s: None)
    with pytest.raises(SystemExit, match="missing in x:rel"):
        rf.verify_release_landed(
            "http://obs", "x:src", "x:rel", timeout_s=0, poll_interval_s=0
        )


def test_assert_all_green_package_scoped(monkeypatch):
    _patch_results(
        monkeypatch,
        _result_xml(
            [("etcd", "R9", "x86_64", "succeeded"), ("krb5", "R9", "x86_64", "failed")]
        ),
    )
    problems = rf.assert_all_green("http://obs", ["deps"], packages={"deps": {"etcd"}})
    assert problems == []
    problems = rf.assert_all_green("http://obs", ["deps"])
    assert problems == ["deps/krb5 R9/x86_64: failed"]


def test_assert_all_green_reports_scoped_package_absent_from_results(monkeypatch):
    _patch_results(monkeypatch, _result_xml([("etcd", "R9", "x86_64", "succeeded")]))
    problems = rf.assert_all_green(
        "http://obs", ["deps"], packages={"deps": {"etcd", "ghost"}}
    )
    assert problems == ["deps/ghost: not found in build results"]


def test_pending_items_package_scoped_ignores_repo_state(monkeypatch):
    _patch_results(
        monkeypatch,
        _result_xml(
            [
                ("etcd", "R9", "x86_64", "succeeded"),
                ("krb5", "R9", "x86_64", "building"),
            ],
            repo_state="building",
        ),
    )
    assert rf._pending_items("http://obs", ["deps"], packages={"deps": {"etcd"}}) == []
    assert rf._pending_items("http://obs", ["deps"], packages={"deps": {"krb5"}}) == [
        "deps/krb5 R9/x86_64: building"
    ]


def test_freeze_packages_round_trip(monkeypatch):
    metas = {("deps", "etcd"): '<package name="etcd" project="deps"><title/></package>'}
    edits = []
    monkeypatch.setattr(
        rf.osc.core,
        "show_package_meta",
        lambda api, prj, pkg: [metas[(prj, pkg)].encode()],
    )
    monkeypatch.setattr(
        rf, "_decode_obs_response", lambda data: b"".join(data).decode()
    )

    def fake_edit(metatype, path_args, data, force, apiurl):
        edits.append((metatype, path_args, data[0]))

    monkeypatch.setattr(rf.osc.core, "edit_meta", fake_edit)
    snaps = rf.freeze_packages("http://obs", {"deps": {"etcd"}})
    assert snaps == {("deps", "etcd"): metas[("deps", "etcd")]}
    assert edits[0][0] == "pkg" and edits[0][1] == ("deps", "etcd")
    assert "<disable" in edits[0][2]
    rf.restore_packages("http://obs", snaps)
    assert "<build" not in edits[1][2] and 'name="etcd"' in edits[1][2]


def test_freeze_packages_restores_on_partial_failure(monkeypatch):
    metas = {("deps", "a"): '<package name="a" project="deps"/>'}
    edits = []

    def fake_show(api, prj, pkg):
        if (prj, pkg) not in metas:
            raise RuntimeError("boom")
        return [metas[(prj, pkg)].encode()]

    monkeypatch.setattr(rf.osc.core, "show_package_meta", fake_show)
    monkeypatch.setattr(
        rf, "_decode_obs_response", lambda data: b"".join(data).decode()
    )
    monkeypatch.setattr(
        rf.osc.core,
        "edit_meta",
        lambda metatype, path_args, data, force, apiurl: edits.append(
            (path_args, data[0])
        ),
    )
    with pytest.raises(RuntimeError):
        rf.freeze_packages("http://obs", {"deps": {"a", "b"}})
    # a was frozen then restored
    assert edits[0][0] == ("deps", "a") and "<disable" in edits[0][1]
    assert edits[-1][0] == ("deps", "a") and "<build" not in edits[-1][1]


def _many_packages(monkeypatch, failing=()):
    """20 packages in two projects; freeze/restore edits are recorded."""
    import threading
    import time

    names = [f"p{i:02d}" for i in range(10)]
    packages = {"deps": set(names), "tools": set(names)}
    edits = []
    lock = threading.Lock()

    def fake_show(api, prj, pkg):
        # the first packages answer last
        time.sleep(0.001 * (10 - int(pkg[1:])))
        return [f'<package name="{pkg}" project="{prj}"/>'.encode()]

    def fake_edit(metatype, path_args, data, force, apiurl):
        if path_args in failing and "<disable" in data[0]:
            raise RuntimeError(f"boom {path_args}")
        with lock:
            edits.append((path_args, "<disable" in data[0]))

    monkeypatch.setattr(rf.osc.core, "show_package_meta", fake_show)
    monkeypatch.setattr(
        rf, "_decode_obs_response", lambda data: b"".join(data).decode()
    )
    monkeypatch.setattr(rf.osc.core, "edit_meta", fake_edit)
    return packages, edits


def test_freeze_packages_concurrent_freezes_all_in_package_order(monkeypatch):
    packages, edits = _many_packages(monkeypatch)
    snaps = rf.freeze_packages("http://obs", packages)
    expected = [(prj, f"p{i:02d}") for prj in ("deps", "tools") for i in range(10)]
    assert list(snaps) == expected
    assert sorted(edits) == sorted((t, True) for t in expected)
    assert snaps[("tools", "p03")] == '<package name="p03" project="tools"/>'


def test_freeze_packages_concurrent_failure_restores_every_frozen_one(monkeypatch):
    failing = {("deps", "p04"), ("tools", "p07")}
    packages, edits = _many_packages(monkeypatch, failing)
    with pytest.raises(RuntimeError, match=r"boom \('deps', 'p04'\)"):
        rf.freeze_packages("http://obs", packages)
    frozen = {t for t, disabled in edits if disabled}
    restored = {t for t, disabled in edits if not disabled}
    assert len(frozen) == 18 and not frozen & failing
    assert restored == frozen


def test_restore_packages_continues_after_a_failure(monkeypatch, capsys):
    packages, edits = _many_packages(monkeypatch)
    snaps = rf.freeze_packages("http://obs", packages)
    del edits[:]

    def fake_edit(metatype, path_args, data, force, apiurl):
        if path_args == ("deps", "p00"):
            raise RuntimeError("nope")
        edits.append(path_args)

    monkeypatch.setattr(rf.osc.core, "edit_meta", fake_edit)
    rf.restore_packages("http://obs", snaps)
    assert len(edits) == 19
    assert "failed to restore build flags on deps/p00" in capsys.readouterr().out
