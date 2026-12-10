# Containers-only Release QA Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-extended-cc:subagent-driven-development (recommended) or superpowers-extended-cc:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A `qa-release-containers` label on a release PR runs only the container QA lanes; `qa-release` keeps running every lane.

**Architecture:** `release_pr.py classify` decides the QA kinds from the event and the PR's labels (pure, table-tested function) and writes `qa_types` / `run_qa` outputs. `obs-release-pr.yml` passes `qa_types` to the existing `qa-fanout.yml` filter instead of a hardcoded value and skips the CDN wait when no package lane runs.

**Tech Stack:** GitHub Actions YAML, Python 3 (stdlib only in `.github/scripts`), pytest.

**Spec:** `docs/superpowers/specs/2026-12-10-release-qa-containers-only-design.md`

## Global Constraints

- Label names, exact: `qa-release` (all lanes), `qa-release-containers` (containers only), `obs-sync` (populate).
- `qa_types` values, exact: `""`, `"containers"`, `"packages,containers"`.
- Dashboard contract: do not rename or remove any job name, label, artifact or output that `tests/test_dashboard_contract.py` pins; every existing assertion there must pass unchanged.
- Do not touch `qa-fanout.yml`, `list_qa_matrix.py` or `percona_obs/`.
- Populate behaviour (`should_populate`) must not change.
- Commits: `git commit -s`, no `Co-Authored-By` line. Work on a branch off `percona/main` (git worktree under `.claude/worktrees/`); do not push or open a PR without asking.
- Test command for the whole suite: `venv/bin/python -m pytest tests -q`.

**User decisions (already made):**
- "option 2": a new `qa-release-containers` label, not reuse of `qa-containers`, not a dispatch input.
- "container lanes only pull from the registry": a containers-only run skips `cdn-wait`.
- The design (including "on a `labeled` event the added label decides; otherwise `qa-release` wins") was approved.

## Review Focus

1. Both labels on the PR and a push arrives: every lane must run (`packages,containers`), not containers only. Test in Task 1.
2. `labeled` event for a QA label that is no longer on the PR when the run reads it (removed in between): the event label must not decide; fall back to the labels actually present. Test in Task 1.
3. `labeled` with `obs-sync` on a PR that carries only `qa-release-containers`: populate runs, then containers-only QA, with `cdn-wait` skipped and `qa` still running. Tests in Tasks 1 and 2.
4. `PR_LABELS` env missing or empty when `classify` runs (e.g. a local invocation): no QA, no crash. Test in Task 1.
5. A PR that is not a release (`kind=none`) with `qa-release-containers`: outputs `qa_types=` and `run_qa=false`. Test in Task 1.

---

### Task 1: QA-kind decision in `release_pr.py`

**Goal:** `classify` writes `qa_types` and `run_qa` outputs computed by a pure function.

**Files:**
- Modify: `.github/scripts/release_pr.py` (new function next to `should_populate`; `_cli_classify`)
- Test: `tests/test_release_pr_script.py`

**Acceptance Criteria:**
- [ ] `release_qa_types` returns the values in the table below.
- [ ] `classify` writes `qa_types=<value>` and `run_qa=true|false` to `GITHUB_OUTPUT` on every path, including the `kind=none` early return (`qa_types=` and `run_qa=false` there).
- [ ] `should_populate` and its tests are unchanged.

**Verify:** `venv/bin/python -m pytest tests/test_release_pr_script.py -q` → all pass

**Steps:**

- [ ] **Step 1: Write the failing table test**

```python
@pytest.mark.parametrize(
    "action,label,labels,want",
    [
        ("labeled", "qa-release", ["qa-release"], "packages,containers"),
        ("labeled", "qa-release-containers", ["qa-release-containers"], "containers"),
        # the added label decides, even next to the wider one
        ("labeled", "qa-release-containers", ["qa-release", "qa-release-containers"], "containers"),
        ("labeled", "qa-release", ["qa-release", "qa-release-containers"], "packages,containers"),
        # event label already removed again: the labels present decide
        ("labeled", "qa-release-containers", ["qa-release"], "packages,containers"),
        ("labeled", "qa-release-containers", [], ""),
        ("labeled", "obs-sync", ["obs-sync", "qa-release-containers"], "containers"),
        ("labeled", "obs-sync", ["obs-sync", "qa-release", "qa-release-containers"], "packages,containers"),
        ("labeled", "obs-sync", ["obs-sync"], ""),
        ("synchronize", "", ["qa-release", "qa-release-containers"], "packages,containers"),
        ("synchronize", "", ["qa-release-containers"], "containers"),
        ("opened", "", ["qa-release"], "packages,containers"),
        ("", "", ["qa-release-containers"], "containers"),  # workflow_dispatch
        ("synchronize", "", ["Ubuntu_26.04"], ""),
        ("synchronize", "", [], ""),
    ],
)
def test_release_qa_types(action, label, labels, want):
    assert _load().release_qa_types(action, label, labels) == want
```

- [ ] **Step 2: Run it, expect failure**

Run: `venv/bin/python -m pytest tests/test_release_pr_script.py -q -k release_qa_types`
Expected: FAIL, `release_qa_types` not defined.

- [ ] **Step 3: Implement `release_qa_types(action: str, label: str, labels: list[str]) -> str`** in `.github/scripts/release_pr.py`, directly after `should_populate`. Rule: on `action == "labeled"`, if `label` is one of the two QA labels and is in `labels`, it alone decides; in every other case `qa-release` in `labels` gives `packages,containers`, else `qa-release-containers` gives `containers`, else `""`.

- [ ] **Step 4: Write the failing `classify` output tests.** Use the file's existing `_run_classify` helper (read it first; it fakes `gh` and returns the written outputs). Add `PR_LABELS` to the env it is given:
  - release PR, `EVENT_ACTION=synchronize`, `PR_LABELS='["obs-sync","qa-release-containers"]'` → outputs contain `qa_types=containers` and `run_qa=true`.
  - release PR, no `PR_LABELS` in env → `qa_types=` and `run_qa=false`.
  - non-release PR (`kind=none`), `PR_LABELS='["qa-release-containers"]'` → `qa_types=` and `run_qa=false`.

- [ ] **Step 5: Wire it into `_cli_classify`.** Read labels from env `PR_LABELS` (JSON list; missing or empty string means `[]`). Write `qa_types` and `run_qa` (`true` when `qa_types` is non-empty) alongside the existing outputs, and in the `kind == "none"` early return.

- [ ] **Step 6: Run the file's tests**

Run: `venv/bin/python -m pytest tests/test_release_pr_script.py -q`
Expected: all pass.

- [ ] **Step 7: Commit**

```bash
git add .github/scripts/release_pr.py tests/test_release_pr_script.py
git commit -s -m "release-pr: decide QA kinds from qa-release / qa-release-containers"
```

---

### Task 2: Workflow wiring in `obs-release-pr.yml`

**Goal:** The workflow reacts to `qa-release-containers`, passes the decided kinds to the fan-out, and skips the CDN wait for a containers-only run.

**Files:**
- Modify: `.github/workflows/obs-release-pr.yml`
- Test: `tests/test_dashboard_contract.py`

**Interfaces (from Task 1):** `classify` reads env `PR_LABELS` (JSON list of label names) and writes step outputs `qa_types` and `run_qa`.

**Acceptance Criteria:**
- [ ] `resolve`'s job `if` accepts `github.event.label.name == 'qa-release-containers'`.
- [ ] The `ctx` step outputs `labels_json` (`jq -c '[.labels[].name]'`) and no longer writes `run_qa`; the `classify` step gets `PR_LABELS: ${{ steps.ctx.outputs.labels_json }}`.
- [ ] Job outputs: `run_qa: ${{ steps.classify.outputs.run_qa }}` and new `qa_types: ${{ steps.classify.outputs.qa_types }}`. `run_sync` stays on `ctx`.
- [ ] `cdn-wait`'s `if` additionally requires `contains(needs.resolve.outputs.qa_types, 'packages')`.
- [ ] `qa`'s `if` replaces `needs.cdn-wait.result == 'success'` with `(needs.cdn-wait.result == 'success' || (needs.cdn-wait.result == 'skipped' && needs.resolve.outputs.qa_types == 'containers'))`; its populate clause is unchanged.
- [ ] `qa` passes `qa_types: ${{ needs.resolve.outputs.qa_types }}`.
- [ ] Header comment and the comments above `cdn-wait` / `qa` describe the new label and the skipped wait.
- [ ] Every pre-existing assertion in `tests/test_dashboard_contract.py` passes unchanged.

**Verify:** `venv/bin/python -m pytest tests/test_dashboard_contract.py tests/test_release_pr_script.py -q` → all pass

**Steps:**

- [ ] **Step 1: Write the failing contract tests** in `tests/test_dashboard_contract.py`:

```python
def test_release_pr_containers_only_qa():
    jobs = PR["jobs"]
    assert "'qa-release-containers'" in jobs["resolve"]["if"]
    assert jobs["resolve"]["outputs"]["qa_types"] == "${{ steps.classify.outputs.qa_types }}"
    assert jobs["resolve"]["outputs"]["run_qa"] == "${{ steps.classify.outputs.run_qa }}"
    assert jobs["qa"]["with"]["qa_types"] == "${{ needs.resolve.outputs.qa_types }}"
    # no package lane, no CDN gate; QA still runs when the gate was skipped
    assert "contains(needs.resolve.outputs.qa_types, 'packages')" in jobs["cdn-wait"]["if"]
    qa_if = " ".join(jobs["qa"]["if"].split())
    assert "needs.cdn-wait.result == 'skipped' && needs.resolve.outputs.qa_types == 'containers'" in qa_if
    assert "needs.cdn-wait.result == 'success'" in qa_if
```

- [ ] **Step 2: Run it, expect failure**

Run: `venv/bin/python -m pytest tests/test_dashboard_contract.py -q -k containers_only`
Expected: FAIL.

- [ ] **Step 3: Edit the workflow** per the acceptance criteria.

- [ ] **Step 4: Run both test files**

Run: `venv/bin/python -m pytest tests/test_dashboard_contract.py tests/test_release_pr_script.py -q`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add .github/workflows/obs-release-pr.yml tests/test_dashboard_contract.py
git commit -s -m "release-pr: qa-release-containers label runs container QA lanes only"
```

---

### Task 3: Docs and PR comment text

**Goal:** Every place that documents `qa-release` on release PRs also documents `qa-release-containers`.

**Files:**
- Modify: `docs/PERCONA_OBS_TOOL.md` (release flow step near line 1265; `obs-release-pr.yml` section near lines 1659-1684; the "Labels" row of the stable-names table near line 1979)
- Modify: `.github/copilot-instructions.md` (line 573; the `obs-release-pr.yml` section near lines 1176-1182, 1196)
- Modify: `.github/scripts/post_pr_comment.py:70` (pre-release comment sentence)
- Modify: `.github/scripts/release_pr.py` (`should_populate` docstring mentions `qa-release` as the example of a QA-only label; add the new one)

**Acceptance Criteria:**
- [ ] Both docs state: `qa-release-containers` runs only the lanes of `:containers` projects; `qa-release` runs all; on a `labeled` event the added label decides, otherwise `qa-release` wins; a containers-only run skips `cdn-wait`; `resolve` outputs `qa_types`.
- [ ] Both docs note that a containers-only QA run still releases the unit's packages on merge.
- [ ] The PR comment sentence reads: "Release QA runs against the pre-release projects below once the `qa-release` label (every lane) or the `qa-release-containers` label (container lanes only) is on the PR; nothing is built in OBS."
- [ ] `grep -rn "qa_types: packages,containers" .github/copilot-instructions.md docs/PERCONA_OBS_TOOL.md` finds nothing describing `obs-release-pr.yml`.
- [ ] Full test suite passes (a test may pin the comment text; update it to the new sentence if so).

**Verify:** `venv/bin/python -m pytest tests -q` → all pass

**Steps:**

- [ ] **Step 1:** Edit the four files per the acceptance criteria.
- [ ] **Step 2:** Run `venv/bin/python -m pytest tests -q`; expected: all pass.
- [ ] **Step 3: Commit**

```bash
git add docs/PERCONA_OBS_TOOL.md .github/copilot-instructions.md .github/scripts/post_pr_comment.py .github/scripts/release_pr.py
git commit -s -m "docs: qa-release-containers label on release PRs"
```

---

## After the code lands (operator, not part of this plan)

- Create the `qa-release-containers` label in the GitHub repository.
- Tell the dashboard owners about the new label (the dashboard only adds `qa-release`).
