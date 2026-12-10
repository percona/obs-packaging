# Per-kind Release QA Labels Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-extended-cc:subagent-driven-development (recommended) or superpowers-extended-cc:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Release PRs start QA per kind with `qa-release-packages`, `qa-release-tarballs` and `qa-release-containers`; the catch-all `qa-release` is removed; `tarballs` is a QA kind of its own.

**Architecture:** The shared classifier `list_qa_matrix.qa_project_type` gains a third kind, so the existing `qa_types` filter (fan-out input, instance field) separates tarballs with no new mechanism. `release_pr.py` maps three labels to kinds; the release workflow consumes its `qa_types` output as it does today. Normal PRs keep their behaviour by mapping `qa-packages` to `packages,tarballs`.

**Tech Stack:** GitHub Actions YAML, Python 3 (stdlib only in `.github/scripts`), pytest.

**Spec:** `docs/superpowers/specs/2026-12-10-release-qa-per-kind-labels-design.md`

**Starting point:** branch `release-qa-containers-only` at `83176edc` (PR #384). It already has `release_qa_types`, the `qa_types`/`run_qa` outputs of `classify`, and the workflow wiring for two labels (`qa-release`, `qa-release-containers`). This plan changes that code; it does not start over.

## Global Constraints

- Kinds, exact, canonical order: `packages`, `tarballs`, `containers`.
- Release labels, exact: `qa-release-packages` → `packages`, `qa-release-tarballs` → `tarballs`, `qa-release-containers` → `containers`. `obs-sync` (populate) is unchanged.
- `qa-release` must not be recognised anywhere in code or workflows after this plan: not in `release_pr.py`, not in `obs-release-pr.yml`'s `resolve` `if`.
- Classifier: a project is `containers` if its name ends in `:containers` or contains `:containers:` (checked first); `tarballs` if it ends in `:tarballs` or contains `:tarballs:`; otherwise `packages`.
- `cdn-wait` runs unless the run is containers-only; packages and tarballs both wait.
- Normal PRs and the nightly must run the same lanes as before.
- Dashboard contract: job names, check-run names, workflow file names and artifacts pinned by `tests/test_dashboard_contract.py` do not change. Only the pinned label set changes (deliberately).
- Populate behaviour (`should_populate`, the `populate` job's `if`) must not change.
- Do not touch `percona_obs/`.
- Commits: `git commit -s`, no `Co-Authored-By` line. Do not push; the controller pushes at the end.
- No `venv/` in the worktree: use `/home/rdias/Work/percona-obs-packaging/venv/bin/python -m pytest tests -q` from the worktree.

**User decisions (already made):**
- "1B": remove `qa-release`; three per-kind labels only.
- "2A": `tarballs` is a real third kind in the shared classifier.
- "tarball lanes also need the CDN wait"; container lanes do not (confirmed earlier).
- Design approved, including: `qa-packages` on normal PRs maps to `packages,tarballs`; no normal-PR tarballs label; the contract spec and test are edited in this PR.

## Review Focus

1. A tarballs project on an instance that declares only `packages` (the `OBS_INSTANCES` variable not yet updated): it must resolve to no instance, loudly in the manual/nightly resolver, never to the wrong one. Test in Task 1.
2. A project named like `ppg:releases:17:tarballs:containers` or `...:tarballs-extra`: the first is `containers` (containers checked first), the second is `packages` (no `:tarballs` component). Test in Task 1.
3. A release PR that still carries the old `qa-release` label, alone or next to a new label: `qa-release` contributes nothing. Test in Task 2.
4. All three labels on the PR and a push arrives: `packages,tarballs,containers` in that order, whatever the label order. Test in Task 2.
5. `qa_types` is `tarballs` or `packages,tarballs`: `cdn-wait` must run and `qa` must require its success; only exactly `containers` skips it. Test in Task 3.

---

### Task 1: `tarballs` as a QA kind

**Goal:** The shared classifier returns `tarballs` for tarball projects, and normal-PR QA keeps running tarball lanes under `qa-packages`.

**Files:**
- Modify: `.github/scripts/list_qa_matrix.py` (`qa_project_type`, module docstring's `QA_TYPES` entry)
- Modify: `.github/scripts/resolve_qa_instance.py` (module docstring only: the kinds sentence)
- Modify: `.github/workflows/obs-pr-check.yml` (the `qa-packages` mapping in the `ctx` step, and any comment describing it)
- Modify: `.github/workflows/qa-fanout.yml` (the `qa_types` input description and the header comment listing the kinds; no logic)
- Test: `tests/test_list_qa_matrix.py`, `tests/test_manual_qa_scripts.py`

**Acceptance Criteria:**
- [ ] `qa_project_type` follows the classifier rule in Global Constraints.
- [ ] `obs-pr-check.yml` sets `QA_TYPES="packages,tarballs"` for `qa-packages`; with both normal-PR labels the output is `packages,tarballs,containers`.
- [ ] `resolve_instance` picks the instance whose `qa_types` contains `tarballs` for a tarballs project, and fails (SystemExit) when no instance declares it.
- [ ] No logic change in `qa-fanout.yml` or `resolve_qa_instance.py`.

**Verify:** `/home/rdias/Work/percona-obs-packaging/venv/bin/python -m pytest tests/test_list_qa_matrix.py tests/test_manual_qa_scripts.py -q` → all pass

**Steps:**

- [ ] **Step 1: Failing tests.** In `tests/test_list_qa_matrix.py`, change the existing tarballs assertion in `test_qa_project_type` and add cases:

```python
    assert m.qa_project_type("x:ppg:staging:17:tarballs") == "tarballs"
    assert m.qa_project_type("x:ppg:releases:17:tarballs:ssl3") == "tarballs"
    assert m.qa_project_type("x:ppg:releases:17:tarballs:containers") == "containers"
    assert m.qa_project_type("x:ppg:staging:17:tarballs-extra") == "packages"
    assert m.qa_project_type("x:tarballs") == "tarballs"
```

Add a workflow test in the same file (read the YAML text; the mapping is a shell line):

```python
def test_pr_check_qa_packages_includes_tarballs():
    text = (Path(__file__).parent.parent / ".github/workflows/obs-pr-check.yml").read_text()
    assert 'QA_TYPES="packages,tarballs"; fi' in text
    assert 'QA_TYPES="packages"; fi' not in text
```

In `tests/test_manual_qa_scripts.py` (read its existing fixtures and `test_resolve_*` tests first, reuse their helpers):
  - `test_resolve_picks_tarballs_instance`: instances `a` (`qa_types: "packages,tarballs"`) and `b` (`"containers"`); project `ppg:staging:17:tarballs` resolves to `a`.
  - `test_resolve_tarballs_without_declaring_instance_fails`: instances `a` (`"packages"`) and `b` (`"containers"`); the same project raises `SystemExit`.

- [ ] **Step 2:** Run the verify command; expect the new and changed assertions to FAIL. Existing tests in these files whose fixtures put a tarballs project on a `packages`-only instance (e.g. around `tests/test_list_qa_matrix.py:484-514`) will also fail after Step 3: update those fixtures to `"packages,tarballs"`, which is what the real variable will hold.

- [ ] **Step 3:** Implement the classifier change, the `obs-pr-check.yml` mapping, and the docstring/comment/description updates.

- [ ] **Step 4:** Run the full suite; expect all pass.

- [ ] **Step 5: Commit**

```bash
git add .github/scripts/list_qa_matrix.py .github/scripts/resolve_qa_instance.py .github/workflows/obs-pr-check.yml .github/workflows/qa-fanout.yml tests/test_list_qa_matrix.py tests/test_manual_qa_scripts.py
git commit -s -m "qa: tarballs is a QA kind of its own"
```

---

### Task 2: Three release labels in `release_pr.py`

**Goal:** `release_qa_types` maps the three per-kind labels and no longer knows `qa-release`.

**Files:**
- Modify: `.github/scripts/release_pr.py` (`_QA_LABELS`, `release_qa_types`, `should_populate` docstring's example label)
- Test: `tests/test_release_pr_script.py`

**Acceptance Criteria:**
- [ ] `release_qa_types` returns the values in the table below.
- [ ] The string `qa-release` appears in `release_pr.py` only as part of the three label names.
- [ ] `classify` output tests pass with the new labels; `should_populate` behaviour and the result column of its table are unchanged (rows using `qa-release` as "some other label" switch to `qa-release-packages`).

**Verify:** `/home/rdias/Work/percona-obs-packaging/venv/bin/python -m pytest tests/test_release_pr_script.py -q` → all pass

**Steps:**

- [ ] **Step 1: Replace the `test_release_qa_types` table** with:

```python
P, T, C = "qa-release-packages", "qa-release-tarballs", "qa-release-containers"

@pytest.mark.parametrize(
    "action,label,labels,want",
    [
        ("labeled", P, [P], "packages"),
        ("labeled", T, [T], "tarballs"),
        ("labeled", C, [C], "containers"),
        # the added label decides, whatever else is on the PR
        ("labeled", P, [C, P], "packages"),
        ("labeled", T, [P, T, C], "tarballs"),
        # event label already removed again: the labels present decide
        ("labeled", P, [C], "containers"),
        ("labeled", P, [], ""),
        # every other event: all kinds labelled, canonical order
        ("labeled", "obs-sync", ["obs-sync", C, P], "packages,containers"),
        ("labeled", "obs-sync", ["obs-sync"], ""),
        ("synchronize", "", [C, T, P], "packages,tarballs,containers"),
        ("synchronize", "", [T], "tarballs"),
        ("opened", "", [T, P], "packages,tarballs"),
        ("", "", [C], "containers"),  # workflow_dispatch
        # the removed catch-all is not a QA label any more
        ("synchronize", "", ["qa-release"], ""),
        ("synchronize", "", ["qa-release", C], "containers"),
        ("labeled", "qa-release", ["qa-release"], ""),
        ("labeled", "qa-release", ["qa-release", P], "packages"),
        ("synchronize", "", ["Ubuntu_26.04"], ""),
    ],
)
def test_release_qa_types(action, label, labels, want):
    assert _load().release_qa_types(action, label, labels) == want
```

Update the three `classify` output tests to use the new labels (e.g. `PR_LABELS='["obs-sync","qa-release-tarballs"]'` → `qa_types=tarballs`, `run_qa=true`).

- [ ] **Step 2:** Run the verify command; expect FAIL.
- [ ] **Step 3:** Implement: `_QA_LABELS` becomes an ordered label→kind mapping in canonical kind order; `release_qa_types` keeps its signature `(action: str, label: str, labels: list[str]) -> str`.
- [ ] **Step 4:** Run the verify command; expect all pass. (`tests/test_dashboard_contract.py` is expected to still pass here: the workflow is untouched until Task 3.)
- [ ] **Step 5: Commit**

```bash
git add .github/scripts/release_pr.py tests/test_release_pr_script.py
git commit -s -m "release-pr: per-kind QA labels (packages, tarballs, containers); drop qa-release"
```

---

### Task 3: Release workflow and dashboard contract test

**Goal:** `obs-release-pr.yml` reacts to the three labels, not to `qa-release`, and waits for the CDN unless the run is containers-only.

**Files:**
- Modify: `.github/workflows/obs-release-pr.yml`
- Test: `tests/test_dashboard_contract.py`

**Acceptance Criteria:**
- [ ] `resolve`'s job `if` accepts exactly `obs-sync`, `qa-release-packages`, `qa-release-tarballs`, `qa-release-containers` for `labeled` events; `'qa-release'` (with closing quote) no longer appears in the file.
- [ ] `cdn-wait`'s `if` replaces `contains(needs.resolve.outputs.qa_types, 'packages')` with `needs.resolve.outputs.qa_types != 'containers'`; its other clauses (`run_qa`, `kind`, populate) are unchanged.
- [ ] `qa`'s `if` is unchanged.
- [ ] Header comment and the comments above `cdn-wait` / `qa` describe the three labels.
- [ ] In `tests/test_dashboard_contract.py` only the label assertions and the `cdn-wait` assertion change; every other pre-existing assertion passes untouched.

**Verify:** `/home/rdias/Work/percona-obs-packaging/venv/bin/python -m pytest tests/test_dashboard_contract.py tests/test_release_pr_script.py -q` → all pass

**Steps:**

- [ ] **Step 1: Change the contract tests** (failing first):
  - `test_release_pr_label`: assert each of `'qa-release-packages'`, `'qa-release-tarballs'`, `'qa-release-containers'` is in the workflow text and `"'qa-release'" not in` it.
  - `test_release_pr_sync_gate`: `resolve_if` contains `'obs-sync'` and the three labels.
  - `test_release_pr_containers_only_qa`: replace the `cdn-wait` assertion with

```python
    cdn_if = " ".join(jobs["cdn-wait"]["if"].split())
    assert "needs.resolve.outputs.qa_types != 'containers'" in cdn_if
    assert "needs.resolve.outputs.run_qa == 'true'" in cdn_if
    assert "contains(needs.resolve.outputs.qa_types" not in cdn_if
```

    and keep the grouped `qa_if` assertion as it is.
- [ ] **Step 2:** Run the verify command; expect FAIL.
- [ ] **Step 3:** Edit the workflow per the acceptance criteria.
- [ ] **Step 4:** Run the full suite; expect all pass.
- [ ] **Step 5: Commit**

```bash
git add .github/workflows/obs-release-pr.yml tests/test_dashboard_contract.py
git commit -s -m "release-pr: workflow reacts to the per-kind QA labels"
```

---

### Task 4: Docs, contract spec, PR comment

**Goal:** Everything written about release QA labels and QA kinds matches the code.

**Files:**
- Modify: `docs/PERCONA_OBS_TOOL.md` (the `OBS_INSTANCES` `qa_types` description and its example; every release-PR passage mentioning `qa-release`; the "Labels" row of the stable-names table; the `qa-packages` description for normal PRs if it lists kinds)
- Modify: `.github/copilot-instructions.md` (same passages)
- Modify: `docs/superpowers/specs/2026-11-11-dashboard-release-contract-design.md` (§ 4 "Labels" row; the "Approve QA" and "Update to latest main" rows; add one dated line saying the label set changed on 2026-12-10 with PR #384. Leave the rest of that historical spec alone.)
- Modify: `.github/scripts/post_pr_comment.py` (the pre-release comment sentence)

**Acceptance Criteria:**
- [ ] Both docs state: the three labels and their kinds; adding one runs only its kind (while still on the PR); on every other event all labelled kinds run; `cdn-wait` is skipped only for a containers-only run; tarballs is a kind of its own; `qa_types` is a subset of `packages,tarballs,containers`; `qa-packages` on normal PRs runs `packages,tarballs`.
- [ ] Both docs carry the rollout note: an instance hosting tarball projects must list `tarballs` in its `qa_types`, or tarball lanes are dropped.
- [ ] Both docs note that a unit's kinds are released together on merge whatever was QA'd.
- [ ] The PR comment sentence reads: "Release QA runs against the pre-release projects below once a `qa-release-packages`, `qa-release-tarballs` or `qa-release-containers` label is on the PR (each runs its own kind of lane); nothing is built in OBS."
- [ ] `grep -rnE "qa-release([^-]|$)" docs/PERCONA_OBS_TOOL.md .github/copilot-instructions.md .github/scripts .github/workflows` finds nothing (the only allowed mention of the old label is the dated line in the contract spec).
- [ ] Full suite passes.

**Verify:** `/home/rdias/Work/percona-obs-packaging/venv/bin/python -m pytest tests -q` → all pass; the grep above prints nothing

**Steps:**

- [ ] **Step 1:** Read `release_qa_types` in `.github/scripts/release_pr.py`, the `resolve`/`cdn-wait`/`qa` jobs in `obs-release-pr.yml` and `qa_project_type` in `list_qa_matrix.py`, then edit the four files so every statement is true of that code.
- [ ] **Step 2:** Run the verify command and the grep.
- [ ] **Step 3: Commit**

```bash
git add docs/PERCONA_OBS_TOOL.md .github/copilot-instructions.md docs/superpowers/specs/2026-11-11-dashboard-release-contract-design.md .github/scripts/post_pr_comment.py
git commit -s -m "docs: per-kind release QA labels and the tarballs QA kind"
```

---

## After the code lands (operator, not part of this plan)

1. Before merge: set `boo`'s `qa_types` in the `OBS_INSTANCES` repository variable to `packages,tarballs`.
2. After merge: create the `qa-release-packages` and `qa-release-tarballs` labels; delete `qa-release`.
3. Tell the dashboard owners about the label change.
4. On the first live release PR, confirm that adding a second kind's label leaves the first kind's lane checks as they were.
