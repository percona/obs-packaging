"""Tests for .github/scripts/package_installable.py (no containers: the
container output is the real output captured on 2026-11-21)."""

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "package_installable.py"
spec = importlib.util.spec_from_file_location("package_installable", SCRIPT)
pi = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pi
spec.loader.exec_module(pi)

import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def no_network_no_docker(monkeypatch):
    """Tests never reach OBS or Docker: every OBS repository is published and
    every image pulls. Tests that need otherwise override these."""
    monkeypatch.setattr(pi, "obs_repo_state", lambda repo, url, attempts=3: "published")
    monkeypatch.setattr(
        pi, "pull_images", lambda docker, images, attempts=3: {i: "" for i in images}
    )


EL9_WITH_EPEL = """Error: Repoclosure ended with unresolved dependencies (2) across 2 packages.
package: percona-patroni-consul-1:4.1.5-5.8.el9.x86_64 from obs
  unresolved deps (1):
    consul
package: percona-pgaudit17-llvmjit-1:17.2-2.2.el9.x86_64 from obs
  unresolved deps (1):
    percona-pgaudit17(x86-64) = 17.2-2.2.el9
RESULT ok checked=144
"""

EL9_BASE_ONLY = EL9_WITH_EPEL.replace(
    "RESULT ok checked=144",
    """package: percona-pgbackrest-1:2.60.1-2.2.el9.x86_64 from obs
  unresolved deps (1):
    libssh2
RESULT ok checked=144""",
)

DEB12 = """package: percona-example
     percona-example : Depends: python3-cdiff but it is not installable
    E: Unable to correct problems, you have held broken packages.
RESULT ok checked=95
"""


def test_repoclosure_output_is_parsed():
    status, checked, fails = pi.parse_output(EL9_WITH_EPEL)
    assert (status, checked) == ("ok", 144)
    assert fails == {
        "percona-patroni-consul": ["consul"],
        "percona-pgaudit17-llvmjit": ["percona-pgaudit17(x86-64) = 17.2-2.2.el9"],
    }


def test_apt_output_is_parsed():
    status, checked, fails = pi.parse_output(DEB12)
    assert (status, checked) == ("ok", 95)
    assert fails["percona-example"][0].startswith(
        "percona-example : Depends: python3-cdiff"
    )


def test_package_names_drop_the_version():
    assert (
        pi.package_name("percona-pgaudit17-llvmjit-1:17.2-2.2.el9.x86_64")
        == "percona-pgaudit17-llvmjit"
    )
    assert pi.package_name("python3.12-ydiff-1.4.2-1.el9.noarch") == "python3.12-ydiff"
    assert pi.package_name("percona-pg-tde17") == "percona-pg-tde17"


def test_el_needs_epel_is_information_and_failures_with_epel_are_failures(monkeypatch):
    outputs = {"1": EL9_WITH_EPEL, "0": EL9_BASE_ONLY}
    monkeypatch.setattr(
        pi,
        "run_container",
        lambda docker, image, script, env, timeout=3600: outputs[str(env["WITH_EPEL"])],
    )
    r = pi.check_repo("RockyLinux_9", "http://x/RockyLinux_9", "rocky:9", "docker")
    assert sorted(r["failures"]) == [
        "percona-patroni-consul",
        "percona-pgaudit17-llvmjit",
    ]
    assert r["needs_epel"] == {"percona-pgbackrest": ["libssh2"]}


def test_report_allowlist_and_unpublished_and_broken():
    results = {
        "RockyLinux_9": {
            "status": "ok",
            "checked": 144,
            "needs_epel": {"percona-pgbackrest": ["libssh2"]},
            "failures": {
                "percona-patroni-consul": ["consul"],
                "percona-pgaudit17-llvmjit": [
                    "percona-pgaudit17(x86-64) = 17.2-2.2.el9"
                ],
            },
        },
        "Debian_12": {
            "status": "not-published",
            "checked": 0,
            "failures": {},
            "needs_epel": {},
        },
        "Ubuntu_26.04": {
            "status": "container-failed",
            "checked": 0,
            "failures": {},
            "needs_epel": {},
        },
    }
    md, new, broken = pi.report_markdown(
        "isv:percona:ppg:staging:17",
        "17",
        results,
        [{"package": "percona-patroni-consul", "reason": "test"}],
    )
    assert list(new) == ["percona-pgaudit17-llvmjit"] and broken == {
        "Ubuntu_26.04": "container-failed"
    }
    assert "**1 package(s) cannot be installed**, 1 allowlisted" in md
    assert "Not published: Debian_12" in md and "Could not check" in md
    assert "| percona-pgbackrest | RockyLinux_9 | libssh2 |" in md


def test_main_fails_strict_and_writes_json(tmp_path, monkeypatch):
    monkeypatch.setattr(
        pi,
        "run_container",
        lambda docker, image, script, env, timeout=3600: (
            EL9_WITH_EPEL if "WITH_EPEL" in env else DEB12
        ),
    )
    out = tmp_path / "r.json"
    rc = pi.main(
        [
            "--project",
            "isv:percona:ppg:staging:17",
            "--repos",
            "RockyLinux_9,Debian_12",
            "--config",
            str(ROOT / ".github/package-deps-qa.yaml"),
            "--json",
            str(out),
            "--strict",
        ]
    )
    assert rc == 1
    data = json.loads(out.read_text())
    assert (
        set(data) == {"RockyLinux_9", "Debian_12"}
        and "percona-example" in data["Debian_12"]["failures"]
    )


def test_every_configured_repository_has_an_image():
    import yaml

    cfg = yaml.safe_load((ROOT / ".github/package-deps-qa.yaml").read_text())
    images = dict(pi.DEFAULT_IMAGES, **cfg["installable"]["images"])
    assert all(r in images for r in cfg["repos"]["rpm"] + cfg["repos"]["deb"])
    # both entry forms (image string, list of {name, image, register?}) are valid
    for repo, entry in images.items():
        assert pi.targets_for(repo, entry)


def test_a_run_that_checks_nothing_fails_even_in_report_only_mode(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        pi,
        "run_container",
        lambda docker, image, script, env, timeout=3600: "RESULT not-published checked=0",
    )
    summary = tmp_path / "s.md"
    rc = pi.main(
        [
            "--project",
            "isv:percona:ppg:staging:17",
            "--repos",
            "RockyLinux_9,Debian_12",
            "--config",
            str(ROOT / ".github/package-deps-qa.yaml"),
            "--summary",
            str(summary),
        ]
    )
    assert rc == 2
    assert "**Nothing was checked**" in summary.read_text()


def test_unpublished_repositories_are_skipped_and_unreachable_ones_fail(
    tmp_path, monkeypatch
):
    states = {
        "RockyLinux_9": "published",
        "Debian_12": "not-published",
        "Ubuntu_24.04": "obs-unreachable",
    }
    monkeypatch.setattr(
        pi, "obs_repo_state", lambda repo, url, attempts=3: states[repo]
    )
    ran = []
    monkeypatch.setattr(
        pi,
        "run_container",
        lambda docker, image, script, env, timeout=3600: ran.append(image)
        or "RESULT ok checked=10",
    )
    summary = tmp_path / "s.md"
    rc = pi.main(
        [
            "--project",
            "isv:percona:ppg:staging:17",
            "--repos",
            ",".join(states),
            "--config",
            str(ROOT / ".github/package-deps-qa.yaml"),
            "--summary",
            str(summary),
            "--strict",
        ]
    )
    md = summary.read_text()
    assert rc == 1  # the unreachable repository fails with --strict
    assert (
        ran == ["docker.io/rockylinux/rockylinux:9"] * 2
    )  # no container for the other two
    assert "Not published: Debian_12" in md and "Ubuntu_24.04 (obs-unreachable)" in md


def test_a_mirror_failure_inside_the_container_is_a_failure_not_unpublished():
    out = "    Error: Failed to download metadata for repo 'epel'\nRESULT repo-unreachable checked=0"
    md, new, broken = pi.report_markdown(
        "p",
        "17",
        {
            "RockyLinux_9": dict(
                zip(
                    ("status", "checked", "failures", "needs_epel"),
                    (pi.parse_output(out)[0], 0, {}, {}),
                )
            )
        },
        [],
    )
    assert broken == {"RockyLinux_9": "repo-unreachable"} and "Not published" not in md


def test_each_image_is_pulled_once_and_a_failed_pull_is_reported(tmp_path, monkeypatch):
    pulls = []
    monkeypatch.setattr(
        pi,
        "pull_images",
        lambda docker, images, attempts=3: pulls.append(sorted(set(images)))
        or {
            i: ("toomanyrequests: rate limit" if "debian" in i else "") for i in images
        },
    )
    monkeypatch.setattr(
        pi,
        "run_container",
        lambda docker, image, script, env, timeout=3600: "RESULT ok checked=5",
    )
    summary = tmp_path / "s.md"
    pi.main(
        [
            "--project",
            "isv:percona:ppg:staging:17",
            "--repos",
            "RockyLinux_9,Debian_12",
            "--config",
            str(ROOT / ".github/package-deps-qa.yaml"),
            "--summary",
            str(summary),
        ]
    )
    assert pulls == [
        ["docker.io/library/debian:12", "docker.io/rockylinux/rockylinux:9"]
    ]
    assert (
        "Debian_12 (image-pull-failed: toomanyrequests: rate limit)"
        in summary.read_text()
    )


def test_allowlist_entry_without_package_is_refused():
    with pytest.raises(SystemExit, match="has no package"):
        pi.check_allowlist(
            [{"reason": "typo: packages instead of package", "packages": "x"}],
            "cfg.yaml",
        )


def test_reason_for_could_not_check_comes_from_the_container(monkeypatch):
    out = (
        "REASON Error: Failed to download metadata for repo 'epel': Cannot download repomd.xml\n"
        "RESULT repo-unreachable checked=0"
    )
    monkeypatch.setattr(
        pi, "run_container", lambda docker, image, script, env, timeout=3600: out
    )
    r = pi.check_repo("RockyLinux_9", "http://x/RockyLinux_9", "rocky:9", "docker")
    assert (
        r["status"] == "repo-unreachable"
        and "Failed to download metadata for repo 'epel'" in r["why"]
    )
    md, new, broken = pi.report_markdown("p", "17", {"RockyLinux_9": r}, [])
    assert "RockyLinux_9 (repo-unreachable: Error: Failed to download metadata" in md


def test_container_scripts_guard_epel_and_the_second_apt_update():
    assert (
        "could not install epel-release" in pi.EL_SCRIPT
        and "could not enable CRB/PowerTools" in pi.EL_SCRIPT
    )
    assert (
        'grep -qF "$URL"' in pi.DEB_SCRIPT
        and "RESULT repo-unreachable" in pi.DEB_SCRIPT
    )


ZYPPER16 = """package: percona-example
    nothing provides libfoo.so.1()(64bit) needed by percona-example-1.0-1.x86_64
    Problem: conflicts with something
package: percona-other
    nothing provides bar needed by percona-other-2-1.noarch
RESULT ok checked=2
"""


def test_string_image_is_one_target_keyed_by_repo():
    assert pi.targets_for("Debian_12", "img") == [
        {
            "key": "Debian_12",
            "repo": "Debian_12",
            "name": "",
            "image": "img",
            "register": False,
        }
    ]


def test_list_of_images_gives_one_target_per_os():
    t = pi.targets_for(
        "SLE_16",
        [
            {"name": "SLES 16.0", "image": "a", "register": True},
            {"name": "Leap 16.0", "image": "b"},
        ],
    )
    assert [x["key"] for x in t] == ["SLE_16 (SLES 16.0)", "SLE_16 (Leap 16.0)"]
    assert [x["register"] for x in t] == [True, False]
    assert {x["repo"] for x in t} == {"SLE_16"}


def test_zypper_output_is_parsed():
    status, checked, fails = pi.parse_output(ZYPPER16)
    assert (status, checked) == ("ok", 2)
    assert list(fails) == ["percona-example", "percona-other"]
    assert fails["percona-example"][0].startswith("nothing provides libfoo.so.1()")
    assert pi.is_zypper("SLE_16") and pi.is_zypper("openSUSE_Tumbleweed")
    assert not pi.is_zypper("Debian_12") and not pi.is_zypper("RockyLinux_9")


def test_suse_repository_index_is_repomd(monkeypatch):
    seen = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    monkeypatch.undo()  # the autouse fixture stubs obs_repo_state
    monkeypatch.setattr(
        pi.urllib.request, "urlopen", lambda u, timeout=0: seen.append(u) or Resp()
    )
    assert pi.obs_repo_state("SLE_16", "http://x/SLE_16") == "published"
    assert seen == ["http://x/SLE_16/repodata/repomd.xml"]


def _main_args(tmp_path, *extra):
    return [
        "--project",
        "isv:percona:ppg:staging:18",
        "--repos",
        "SLE_16",
        "--config",
        str(tmp_path / "cfg.yaml"),
        *extra,
    ]


def _sle_config(tmp_path, allowed=""):
    (tmp_path / "cfg.yaml").write_text(
        "installable:\n  images:\n    SLE_16:\n"
        "      - {name: SLES 16.0, image: registry.suse.com/bci/bci-base:16.0, register: true}\n"
        "      - {name: Leap 16.0, image: registry.opensuse.org/opensuse/leap:16.0}\n"
        + allowed
    )


def test_register_without_regcode_is_could_not_check(tmp_path, monkeypatch):
    monkeypatch.delenv("SCC_REGCODE", raising=False)
    _sle_config(tmp_path)
    calls = []

    def run(docker, image, script, env, timeout=3600, pass_env=()):
        calls.append(image)
        return "RESULT ok checked=3"

    monkeypatch.setattr(pi, "run_container", run)
    summary, out = tmp_path / "s.md", tmp_path / "r.json"
    rc = pi.main(
        _main_args(tmp_path, "--strict", "--summary", str(summary), "--json", str(out))
    )
    data = json.loads(out.read_text())
    assert data["SLE_16 (SLES 16.0)"]["status"] == "no-subscription"
    assert data["SLE_16 (Leap 16.0)"]["status"] == "ok"
    assert calls == ["registry.opensuse.org/opensuse/leap:16.0"]  # SLES never started
    assert "Could not check" in summary.read_text()
    assert "SLE_16 (SLES 16.0) (no-subscription" in summary.read_text()
    assert rc == 1


def test_regcode_is_passed_by_name_only(tmp_path, monkeypatch):
    monkeypatch.setenv("SCC_REGCODE", "s3cret")
    _sle_config(tmp_path)
    argvs = []

    def fake_run(cmd, **kw):
        argvs.append(cmd)

        class P:
            returncode = 0
            stderr = ""
            # only the registered container can see (and so echo) the code
            stdout = (
                "REASON registration said s3cret\nRESULT registration-failed checked=0"
                if "SCC_REGCODE" in cmd
                else "RESULT ok checked=1"
            )

        return P()

    monkeypatch.setattr(pi.subprocess, "run", fake_run)
    summary, out = tmp_path / "s.md", tmp_path / "r.json"
    pi.main(_main_args(tmp_path, "--summary", str(summary), "--json", str(out)))
    runs = [c for c in argvs if "run" in c]
    assert runs
    sles = [c for c in runs if "registry.suse.com/bci/bci-base:16.0" in c]
    assert sles and all(
        "-e" in c and "SCC_REGCODE" in c and "SCC_REGCODE=s3cret" not in c for c in sles
    )
    assert not any("s3cret" in part for c in argvs for part in c)
    assert "s3cret" not in summary.read_text()
    assert "s3cret" not in out.read_text()


def test_zypper_script_deregisters_on_exit():
    assert pi.ZYPPER_SCRIPT.index("trap") < pi.ZYPPER_SCRIPT.index("suseconnect -r")
    assert "suseconnect -d" in pi.ZYPPER_SCRIPT


def test_zypper_script_has_no_sed_mask_of_the_code_and_installs_from_obs():
    # the code is masked in Python (run_container); a sed mask would put the
    # secret on sed's command line and break on regex characters
    for line in pi.ZYPPER_SCRIPT.splitlines():
        assert not ("sed" in line and "SCC_REGCODE" in line)
    assert 'addrepo --no-gpgcheck "$URL" obs' in pi.ZYPPER_SCRIPT
    assert 'install --dry-run --from obs "$p"' in pi.ZYPPER_SCRIPT


def test_allowlist_repo_matches_every_target_of_the_repository():
    fail = {
        "status": "ok",
        "checked": 1,
        "failures": {"percona-x": ["nothing provides y"]},
        "needs_epel": {},
        "why": "",
    }
    results = {
        "SLE_16 (SLES 16.0)": dict(fail, repo="SLE_16"),
        "SLE_16 (Leap 16.0)": dict(fail, repo="SLE_16"),
    }
    md, new, broken = pi.report_markdown(
        "p", "18", results, [{"package": "percona-x", "repo": "SLE_16"}]
    )
    assert new == {}
    md, new, _ = pi.report_markdown("p", "18", results, [])
    assert set(new["percona-x"]["repos"]) == set(results)


def _timeout_runner(calls):
    def fake_run(cmd, **kw):
        calls.append(cmd)
        if "run" in cmd[:2]:
            raise pi.subprocess.TimeoutExpired(cmd, 1)

        class P:
            returncode = 0
            stdout = stderr = ""

        return P()

    return fake_run


def test_timed_out_registering_container_is_deregistered_and_removed(monkeypatch):
    monkeypatch.setenv("SCC_REGCODE", "s3cret")
    calls: list = []
    monkeypatch.setattr(pi.subprocess, "run", _timeout_runner(calls))
    r = pi.check_repo("SLE_16", "http://x/SLE_16", "img", "docker", register=True)
    assert r["status"] == "timeout"
    run = calls[0]
    name = run[run.index("--name") + 1]
    assert calls[1:] == [
        ["docker", "exec", name, "suseconnect", "-d"],
        ["docker", "rm", "-f", name],
    ]
    assert not any("s3cret" in part for c in calls for part in c)


def test_timed_out_plain_container_still_returns_timeout(monkeypatch):
    calls: list = []
    monkeypatch.setattr(pi.subprocess, "run", _timeout_runner(calls))
    r = pi.check_repo("Debian_12", "http://x/Debian_12", "img", "docker")
    assert r["status"] == "timeout" and len(calls) == 1
    assert "--name" not in calls[0]


def test_image_list_entry_needs_name_and_image():
    for bad in ({"image": "a"}, {"name": "x"}):
        with pytest.raises(SystemExit, match="SLE_16"):
            pi.targets_for("SLE_16", [bad])


def test_image_list_names_must_be_unique_per_repository():
    with pytest.raises(SystemExit, match="SLE_16"):
        pi.targets_for(
            "SLE_16", [{"name": "x", "image": "a"}, {"name": "x", "image": "b"}]
        )


def test_register_must_be_a_real_boolean():
    with pytest.raises(SystemExit, match="SLE_16"):
        pi.targets_for("SLE_16", [{"name": "x", "image": "a", "register": "false"}])
