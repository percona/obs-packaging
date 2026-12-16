"""SLE_15_SP7 is defined, with the same shape as SLE_16, in every project that
inherits the root repositories; flag maps only name repositories the project
has, and a package that is off on SLE_16 states its SLE_15_SP7 state."""

import re

import pytest

import percona_obs.common as common
from percona_obs.project_config import RepositoryFilter, resolve_project_config

_ENV = {"REMOTE_OBS_ORG_INTERCONNECT": "", "OBS_ROOTPRJ": "isv:percona"}
_REPO = "SLE_15_SP7"
_INHERITING = [
    "ppg/staging/18",
    "ppg/devel/19",
    "ppg/common/deps",
    "ppg/common/deps/postgis",
    "common/deps/build",
    "ppg/staging/common/tools",
]


def _cfg(rel):
    return resolve_project_config(common.REPO_ROOT / rel, _ENV, RepositoryFilter.EMPTY)


@pytest.mark.parametrize("rel", _INHERITING)
def test_repository_defined_with_two_paths(rel):
    cfg = _cfg(rel)
    repo = next(r for r in cfg["repositories"] if r["name"] == _REPO)
    paths = [
        (p.get("subproject") or p.get("project"), p["repository"])
        for p in repo["paths"]
    ]
    # Tier path-prefix rules may prepend sibling projects; the tail is fixed.
    assert paths[-2:] == [
        ("common:deps:build", _REPO),
        ("SUSE:SLE-15-SP7:Update", "standard"),
    ]
    assert paths.count(("SUSE:SLE-15-SP7:Update", "standard")) == 1
    assert repo["archs"] == ["x86_64", "aarch64"]


def test_tools_staging_has_no_repository():
    for rel in ("tools/staging", "tools/staging/percona-release"):
        assert (common.REPO_ROOT / rel).exists(), rel
        names = [r["name"] for r in _cfg(rel)["repositories"]]
        assert _REPO not in names


def _all_projects():
    for yaml_path in sorted(common.REPO_ROOT.rglob("project.yaml")):
        proj = yaml_path.parent
        if "_shared" in proj.parts:
            continue
        yield proj.relative_to(common.REPO_ROOT)


def test_flag_maps_only_name_own_repositories():
    """Permanent: OBS rejects a flag naming a repository the project lacks, so
    every per-repository build/publish/debuginfo map key must be one of the
    project's repositories (an opt-out project resets an inherited map with
    ``build: null``)."""
    checked = 0
    for rel in _all_projects():
        cfg = _cfg(rel.as_posix())
        names = {r["name"] for r in cfg["repositories"]}
        for key in ("build", "publish", "debuginfo"):
            value = cfg.get(key)
            if not isinstance(value, dict) or set(value) <= {"enable", "disable"}:
                continue
            assert set(value) <= names, (str(rel), key, sorted(set(value) - names))
        checked += 1
    assert checked > 50


def test_packages_off_on_sle16_are_off_on_sle15():
    # A package that does not build on SLE 16 (EL-only toolchains and
    # libraries) is not built on SLE 15 either, unless its build map says so.
    checked = 0
    for pkg_yaml in common.REPO_ROOT.glob("**/package.yaml"):
        rel = pkg_yaml.relative_to(common.REPO_ROOT).as_posix()
        if "/releases/" in rel:
            continue
        # Read as text: package.yaml files carry macros that only resolve
        # per major, so they do not load as plain YAML.
        text = pkg_yaml.read_text()
        if re.search(r"^\s+SLE_16: false", text, re.M):
            checked += 1
            assert re.search(rf"^\s+{_REPO}: (false|true)", text, re.M), rel
    assert checked > 10
