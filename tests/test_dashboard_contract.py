"""Pin the names the external release dashboard depends on.

See docs/superpowers/specs/2026-11-11-dashboard-release-contract-design.md § 4.
Renaming any of these strings breaks the dashboard; change the spec first.
"""

from pathlib import Path

import yaml

from percona_obs import cmd_qa, cmd_sync

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"


def _text(name: str) -> str:
    return (WORKFLOWS / name).read_text()


def _load(name: str) -> dict:
    return yaml.safe_load(_text(name))


PR = _load("obs-release-pr.yml")
REL = _load("obs-release.yml")


def test_release_pr_job_names():
    jobs = PR["jobs"]
    assert (
        jobs["populate"]["name"] == "Populate pre-release (${{ matrix.instance.name }})"
    )
    assert (
        jobs["cdn-wait"]["name"]
        == "Wait for download CDN (${{ matrix.instance.name }})"
    )
    assert jobs["qa"]["name"] == "Release"
    assert jobs["qa"]["uses"] == "./.github/workflows/qa-fanout.yml"


def test_qa_lane_context_prefix():
    # qa-fanout names each job by status_context; GitHub joins the caller's
    # job name ("Release") and it: "Release / OBS QA / ...".
    context = cmd_qa._status_context("ppg:releases:18", None, None, "")
    assert context.startswith("OBS QA / ")
    assert f"Release / {context}".startswith("Release / OBS QA / ")


def test_populate_report_artifact_and_format():
    steps = PR["jobs"]["populate"]["steps"]
    uploads = [
        s for s in steps if s.get("uses", "").startswith("actions/upload-artifact")
    ]
    assert [u["with"]["name"] for u in uploads] == [
        "prerelease-report-${{ matrix.instance.name }}"
    ]
    text = _text("obs-release-pr.yml")
    assert (
        "{project: $p, prerelease: $pre, outcome: $o, source_commit: $s, removals: $r}"
        in text
    )


def test_populate_report_outcomes():
    # success | failure | skipped (unit not in the instance's slice); the
    # skip is the tool's exit code, never a log match.
    text = _text("obs-release-pr.yml")
    for outcome in ("outcome=success", "outcome=failure", "outcome=skipped"):
        assert outcome in text
    assert "--check-slice" in text
    assert cmd_sync.OUT_OF_SLICE_EXIT == 3
    assert '[ "$slice_rc" = 3 ]' in text


def test_release_pr_label():
    text = _text("obs-release-pr.yml")
    for label in (
        "'qa-release-packages'",
        "'qa-release-tarballs'",
        "'qa-release-containers'",
    ):
        assert label in text
    assert "'qa-release'" not in text


def test_release_pr_sync_gate():
    # PyYAML loads the bare `on:` key as True; `unlabeled` must stay unsubscribed.
    assert PR[True]["pull_request"]["types"] == [
        "opened",
        "synchronize",
        "reopened",
        "labeled",
    ]
    resolve_if = PR["jobs"]["resolve"]["if"]
    assert "'obs-sync'" in resolve_if
    for label in (
        "'qa-release-packages'",
        "'qa-release-tarballs'",
        "'qa-release-containers'",
    ):
        assert label in resolve_if
    assert PR["jobs"]["populate"]["if"] == "needs.resolve.outputs.populate == 'true'"


def test_obs_release_names():
    assert REL["run-name"] == "Release PR #${{ inputs.pr_number }}"
    jobs = REL["jobs"]
    assert jobs["release"]["name"] == "Release to OBS (${{ matrix.instance.name }})"
    assert (
        jobs["finalize"]["name"] == "Publish GitHub releases and delete the pre-release"
    )
    assert (
        jobs["delete"]["name"] == "Delete the pre-release (${{ matrix.instance.name }})"
    )
    # PyYAML loads the bare `on:` key as True.
    assert set(REL[True]["workflow_dispatch"]["inputs"]) == {"pr_number", "tags"}


def test_unit_list_file_exists():
    assert (ROOT / "docs" / "versions" / "release-units.json").is_file()


CUT = _load("obs-release-cut.yml")


def test_release_cut_workflow():
    # PyYAML loads the bare `on:` key as True.
    assert CUT["run-name"] == "Cut ${{ inputs.branch }}"
    assert list(CUT[True]) == ["workflow_dispatch"]
    inputs = CUT[True]["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"units", "branch"}
    assert all(i["required"] for i in inputs.values())
    assert CUT["concurrency"] == {
        "group": "obs-release-cut-${{ inputs.branch }}",
        "cancel-in-progress": False,
    }
    perms = CUT["jobs"]["cut"]["permissions"]
    assert perms == {"contents": "write", "actions": "read", "packages": "read"}
    steps = CUT["jobs"]["cut"]["steps"]
    upload = [
        s for s in steps if s.get("with", {}).get("name") == "generated-changelogs"
    ]
    assert len(upload) == 1 and "if" not in upload[0]
    names = [s.get("name") for s in steps]
    assert names.index("Push the release branch") < steps.index(upload[0])
    assert names.index("Squash into one commit and summarize") < names.index(
        "Push the release branch"
    )
    assert "gh pr create" not in _text("obs-release-cut.yml")


def test_release_cut_annotates_a_failed_unit():
    text = _text("obs-release-cut.yml")
    assert "::error::${unit}: project release failed" in text


def test_release_cut_hardening():
    text = _text("obs-release-cut.yml")
    assert 'release_cut.py check -- "${UNIT_LIST[@]}"' in text
    assert "--out /tmp/changelogs.json -- " in text
    assert "if-no-files-found: error" in text
    assert "git check-ref-format" in text
    assert "::error::missing secret" in text


def test_populate_annotates_a_failed_prerelease_sync():
    assert (
        "::error::${proj}: sync prerelease failed (${OBS_INSTANCE}); see the log"
        in _text("obs-release-pr.yml")
    )


def test_release_pr_containers_only_qa():
    jobs = PR["jobs"]
    assert "'qa-release-containers'" in jobs["resolve"]["if"]
    assert (
        jobs["resolve"]["outputs"]["qa_types"]
        == "${{ steps.classify.outputs.qa_types }}"
    )
    assert (
        jobs["resolve"]["outputs"]["run_qa"] == "${{ steps.classify.outputs.run_qa }}"
    )
    assert jobs["qa"]["with"]["qa_types"] == "${{ needs.resolve.outputs.qa_types }}"
    # no package lane, no CDN gate; QA still runs when the gate was skipped
    cdn_if = " ".join(jobs["cdn-wait"]["if"].split())
    assert "needs.resolve.outputs.qa_types != 'containers'" in cdn_if
    assert "needs.resolve.outputs.run_qa == 'true'" in cdn_if
    assert "contains(needs.resolve.outputs.qa_types" not in cdn_if
    qa_if = " ".join(jobs["qa"]["if"].split())
    assert (
        "(needs.cdn-wait.result == 'success' || (needs.cdn-wait.result == 'skipped' && needs.resolve.outputs.qa_types == 'containers'))"
        in qa_if
    )


def test_release_pr_qa_label_runs_have_own_group():
    conc = PR["concurrency"]
    assert conc["cancel-in-progress"] is False
    group = conc["group"]
    assert group.startswith(
        "obs-release-pr-${{ inputs.pr_number || github.event.number }}"
    )
    assert (
        "github.event.action == 'labeled' && startsWith(github.event.label.name, 'qa-release-')"
        in group
    )
    assert "format('-{0}', github.event.label.name)" in group


def test_release_pr_qa_kinds_job():
    # The dashboard reads the kinds a run tests from this job's name and counts
    # the job only when it succeeded.  It must exist as soon as the run has
    # decided to do QA: before the CDN wait, and whatever the wait or the
    # fan-out do afterwards.
    job = PR["jobs"]["qa-kinds"]
    assert job["name"] == "Release QA kinds: ${{ needs.resolve.outputs.qa_types }}"
    assert job["needs"] == ["resolve", "populate"]
    cond = " ".join(job["if"].split())
    assert cond == (
        "${{ !cancelled() && needs.resolve.outputs.kind == 'release'"
        " && needs.resolve.outputs.run_qa == 'true'"
        " && (needs.populate.result == 'success'"
        " || (github.event.action == 'labeled' && needs.populate.result == 'skipped')) }}"
    )
    assert "cdn-wait" not in cond and "qa_types" not in cond
