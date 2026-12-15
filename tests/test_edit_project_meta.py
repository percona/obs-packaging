"""Unit tests for the retries of obs_api._edit_project_meta."""

import io
import urllib.error
import xml.etree.ElementTree as ET

import pytest

import percona_obs.obs_api as obs_api

_META = (
    '<project name="P"><title>t</title><description>d</description>'
    '<repository name="SLE_16"><path project="Q" repository="SLE_16"/>'
    "<arch>x86_64</arch></repository></project>"
)


def _http_error(code: str) -> urllib.error.HTTPError:
    body = f'<status code="{code}"><summary>s</summary></status>'.encode()
    return urllib.error.HTTPError("u", 400, "Bad Request", None, io.BytesIO(body))  # type: ignore[arg-type]


def _fake_edit_meta(monkeypatch, errors):
    """Make edit_meta raise ``errors`` in turn (None = accept); record the calls."""
    calls = []
    pending = list(errors)

    def edit_meta(metatype, path_args, data, force, apiurl):
        calls.append({"meta": data[0], "force": force})
        err = pending.pop(0)
        if err is not None:
            raise _http_error(err)

    monkeypatch.setattr(obs_api.osc.core, "edit_meta", edit_meta)
    return calls


def _paths(meta: str) -> int:
    return len(ET.fromstring(meta).findall("repository/path"))


def test_repo_dependency_retries_with_force(monkeypatch):
    calls = _fake_edit_meta(monkeypatch, ["repo_dependency", None])
    assert obs_api._edit_project_meta("http://obs", "P", _META, force=False) is False
    assert [c["force"] for c in calls] == [False, True]
    assert _paths(calls[1]["meta"]) == 1


@pytest.mark.parametrize("missing", ["project_save_error", "repository_access_failure"])
def test_forced_retry_strips_paths_when_a_path_target_is_missing(monkeypatch, missing):
    # A repository rename (openSUSE_Leap_16 -> SLE_16): OBS first refuses to
    # drop the old repository (repo_dependency), and the forced retry then
    # fails because the project it paths to has no SLE_16 repository yet.
    calls = _fake_edit_meta(monkeypatch, ["repo_dependency", missing, None])
    assert obs_api._edit_project_meta("http://obs", "P", _META, force=False) is True
    assert [c["force"] for c in calls] == [False, True, True]
    assert _paths(calls[2]["meta"]) == 0
    assert ET.fromstring(calls[2]["meta"]).find("repository").get("name") == "SLE_16"  # type: ignore[union-attr]


def test_forced_retry_other_error_is_raised(monkeypatch):
    _fake_edit_meta(monkeypatch, ["repo_dependency", "some_other_error"])
    with pytest.raises(BaseException):
        obs_api._edit_project_meta("http://obs", "P", _META, force=False)
