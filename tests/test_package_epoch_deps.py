"""Tests for .github/scripts/package_epoch_deps.py (no network: repository
indexes are small extracts shaped like the real staging ones, Nov 2026)."""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "package_epoch_deps.py"
spec = importlib.util.spec_from_file_location("package_epoch_deps", SCRIPT)
assert spec is not None and spec.loader is not None
ped = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ped
spec.loader.exec_module(ped)

import pytest  # noqa: E402


def rpm_pkg(name, epoch, ver, rel, srpm, requires=(), provides=()):
    req = "".join(
        '<rpm:entry name="%s"%s/>'
        % (
            n,
            (
                (' flags="%s" ver="%s"' % (f, v) + (' epoch="%s"' % e if e else ""))
                if f
                else ""
            ),
        )
        for n, f, v, e in requires
    )
    prov = "".join('<rpm:entry name="%s"/>' % n for n in provides)
    return (
        '<package type="rpm"><name>%s</name><arch>x86_64</arch>'
        '<version epoch="%s" ver="%s" rel="%s"/>'
        "<format><rpm:sourcerpm>%s</rpm:sourcerpm>"
        "<rpm:provides>%s</rpm:provides><rpm:requires>%s</rpm:requires>"
        "</format></package>" % (name, epoch, ver, rel, srpm, prov, req)
    )


def primary(*pkgs):
    return (
        '<metadata xmlns="http://linux.duke.edu/metadata/common" '
        'xmlns:rpm="http://linux.duke.edu/metadata/rpm">%s</metadata>' % "".join(pkgs)
    ).encode()


LIBS = rpm_pkg(
    "percona-postgresql18-libs",
    "1",
    "18.6",
    "1.1.el9",
    "percona-postgresql18-18.6-1.1.el9.src.rpm",
    provides=["percona-postgresql18-libs(x86-64)"],
)


def postgis(epoch=None):
    """The customer bug: PostGIS built against 18.7.1 asks for libs >= 18.7.1
    without the epoch, so the 1:18.6 libs satisfy it."""
    return rpm_pkg(
        "percona-postgis35_18",
        "1",
        "3.5.4",
        "2.el9",
        "percona-postgis35_18-3.5.4-2.el9.src.rpm",
        requires=[("percona-postgresql18-libs(x86-64)", "GE", "18.7.1", epoch)],
    )


def test_customer_postgis_bug_is_found():
    found = ped.rpm_findings(primary(LIBS, postgis()))
    assert len(found) == 1
    f = found[0]
    assert (f["package"], f["source"], f["op"], f["wanted"]) == (
        "percona-postgis35_18",
        "percona-postgis35_18",
        ">=",
        "18.7.1",
    )
    assert f["target_epoch"] == "1"
    assert f["verdict"] == "bug"


def test_requirement_with_the_epoch_is_fine():
    assert ped.rpm_findings(primary(LIBS, postgis(epoch="1"))) == []


def test_target_without_an_epoch_is_ignored():
    libs0 = LIBS.replace('epoch="1"', 'epoch="0"')
    assert ped.rpm_findings(primary(libs0, postgis())) == []


@pytest.mark.parametrize(
    "op, wanted, expected",
    [
        (">=", "18.7.1", "bug"),  # a real minimum, not enforced
        ("=", "18.7.1-1.el9", "bug"),  # exact: can never be met
        ("<", "19", "bug"),
        (">=", "9.0~", "harmless"),  # Debian's automatic libpq5 floor
        (">=", "18", "harmless"),  # only a major: no minimum to miss
        (">=", "18.7", "wrong"),  # pgaudit 18.1 asked as >= 18.7
    ],
)
def test_verdict(op, wanted, expected):
    # staging has the new server (18.7.1); pgaudit stays at 18.1
    target = ["1:18.7.1-1.el9"] if expected != "wrong" else ["1:18.1-1.el9"]
    if wanted == "9.0~":
        target = ["2:18.6-1.pgdg12"]
    assert ped.verdict(op, wanted, target) == expected


def test_ppg_server_pgaudit_is_a_wrong_version():
    pgaudit = rpm_pkg(
        "percona-pgaudit18",
        "1",
        "18.1",
        "1.el9",
        "percona-pgaudit18-18.1-1.el9.src.rpm",
    )
    meta = rpm_pkg(
        "percona-ppg-server18",
        "1",
        "18.6",
        "1.el9",
        "percona-ppg-server18-18.6-1.el9.src.rpm",
        requires=[("percona-pgaudit18", "GE", "18.6", None)],
    )
    (f,) = ped.rpm_findings(primary(pgaudit, meta))
    assert f["verdict"] == "wrong"


DEB = """Package: percona-postgresql-18
Source: percona-postgresql-18
Version: 2:18.6-1.bookworm
Provides: postgresql-18

Package: percona-pg-repack18
Source: percona-pg-repack (1.5.3-1)
Version: 1:1.5.3-1.bookworm
Depends: postgresql-18 (>> 18.6), libc6 (>= 2.34), libpq5 (>= 9.0~)

Package: libpq5
Source: percona-postgresql-18
Version: 2:18.6-1.bookworm
"""


def test_debian_virtual_provide_is_found():
    """postgresql-18 is only provided (no version): the provide carries the
    package's epoch, and a >> minimum without it is a bug."""
    found = ped.deb_findings(DEB)
    by_dep = {f["dependency"]: f for f in found}
    assert set(by_dep) == {"postgresql-18", "libpq5"}  # libc6 has no epoch
    assert by_dep["postgresql-18"]["verdict"] == "bug"
    assert by_dep["postgresql-18"]["source"] == "percona-pg-repack"
    assert by_dep["postgresql-18"]["op"] == ">"
    assert by_dep["libpq5"]["verdict"] == "harmless"


def test_debian_dependency_with_epoch_is_fine():
    assert not [
        f
        for f in ped.deb_findings(DEB.replace("(>> 18.6)", "(>> 2:18.6)"))
        if f["dependency"] == "postgresql-18"
    ]


def test_same_line_on_many_repos_and_arches_is_one_cause():
    el9 = ped.rpm_findings(primary(LIBS, postgis()))
    el8 = [
        dict(f, wanted="18.7.1-2.el8", package=f["package"] + "(x86-64)") for f in el9
    ]
    causes = ped.group({"RockyLinux_9": el9, "RockyLinux_8": el8})
    assert len(causes) == 1
    (c,) = causes.values()
    assert c["repos"] == {"RockyLinux_8", "RockyLinux_9"}
    assert c["wanted"] == {"18.7.1"}


def test_report_hides_harmless_and_respects_allowlist():
    causes = ped.group({"Debian_12": ped.deb_findings(DEB)})
    md, new = ped.report_markdown("p", causes, ["Debian_12"], {}, [])
    assert len(new) == 1 and "libpq5" not in md
    assert "percona-pg-repack" in md and "**1 bug(s)**" in md
    allow = [{"package": "percona-pg-repack18", "dependency": "*", "reason": "x"}]
    md, new = ped.report_markdown("p", causes, ["Debian_12"], {}, allow)
    assert new == {} and "1 allowlisted" in md


def _run(tmp_path, monkeypatch, index, cfg="epoch:\n  allowed: []\n", extra=()):
    conf = tmp_path / "c.yaml"
    conf.write_text(cfg)
    monkeypatch.setattr(
        ped.pdp,
        "fetch",
        lambda url, attempts=4: index.encode() if url.endswith("/Packages") else None,
    )
    out = tmp_path / "o.json"
    rc = ped.main(
        [
            "--project",
            "isv:percona:ppg:staging:18",
            "--rpm-repos",
            "",
            "--deb-repos",
            "Debian_12",
            "--config",
            str(conf),
            "--json",
            str(out),
            *extra,
        ]
    )
    return rc, out


def test_main_report_only_and_strict(tmp_path, monkeypatch):
    rc, out = _run(tmp_path, monkeypatch, DEB)
    assert rc == 0
    data = json.loads(out.read_text())
    assert data["new"] == ["percona-pg-repack18: postgresql-18 >"]
    assert all(f["verdict"] != "harmless" for f in data["findings"]["Debian_12"])
    rc, _ = _run(tmp_path, monkeypatch, DEB, extra=["--strict"])
    assert rc == 1


def test_nothing_read_is_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(ped.pdp, "fetch", lambda url, attempts=4: None)
    conf = tmp_path / "c.yaml"
    conf.write_text("{}\n")
    rc = ped.main(
        ["--project", "p", "--rpm-repos", "", "--deb-repos", "Debian_12"]
        + ["--config", str(conf)]
    )
    assert rc == 2


def test_allowlist_entry_without_package_is_refused(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as e:
        _run(
            tmp_path,
            monkeypatch,
            DEB,
            cfg="epoch:\n  allowed:\n    - reason: forgot the package\n",
        )
    assert e.value.code == 2
