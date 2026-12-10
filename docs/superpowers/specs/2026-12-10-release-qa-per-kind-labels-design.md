# Per-kind release QA labels

Supersedes the earlier containers-only design of the same PR (#384), which kept `qa-release`.

## Intent

Release QA should be started one kind at a time. The motivating case: a
release PR first gets `qa-release-containers` and runs the container lanes;
later the operator decides to also run the package lanes, adds one more
label, and only the package lanes run. The container lanes are not re-run
and their results stay as they were.

## Goals

- Three release-PR labels, one per kind:
  `qa-release-packages`, `qa-release-tarballs`, `qa-release-containers`.
- Adding one of them runs only that kind.
- The catch-all `qa-release` label is removed. Running everything means
  adding all three.
- `tarballs` becomes a QA kind of its own, next to `packages` and
  `containers`.

## Non-goals

- Narrowing below a kind (per pipeline, per project, per major).
- Changing which lanes normal PRs or the nightly run.
- Changing the external release dashboard.

## Anti-goals

- A label added later re-running, or replacing the results of, a kind that
  already ran.
- Tarball lanes silently disappearing from normal-PR QA, the nightly or the
  manual QA workflow because of the new kind.

## Constraints

- Dashboard contract (`2026-11-11-dashboard-release-contract-design.md`):
  `qa-release` is a pinned label and "Approve QA" adds it. Removing it is a
  deliberate contract change made here (user decision); the contract spec and
  `tests/test_dashboard_contract.py` are updated in the same PR. Job names,
  check-run names and artifacts stay as they are.
- The `OBS_INSTANCES` repository variable declares which kinds each OBS
  instance hosts (`boo`: `packages`, `labs`: `containers`). Tarball projects
  live on `boo`.

## Approaches

Fate of `qa-release`:
1. Keep it as "everything" beside the per-kind labels. Dashboard unaffected.
2. **Remove it.** Chosen by the user: one vocabulary, no catch-all.
3. Keep now, remove in a follow-up.

Separating tarballs:
1. **A real third kind in the shared classifier.** Chosen by the user.
2. A release-only filter on top of the two existing kinds: a second
   filtering mechanism for one caller.

## Design

### Kinds

`list_qa_matrix.qa_project_type` returns one of three kinds:

| Project name | Kind |
|---|---|
| ends in `:containers` or contains `:containers:` | `containers` |
| ends in `:tarballs` or contains `:tarballs:` | `tarballs` |
| anything else | `packages` |

`containers` is checked first. `qa_types` everywhere (the `qa-fanout.yml`
input, the `QA_TYPES` env of `list_qa_matrix.py`, the `qa_types` field of an
`OBS_INSTANCES` entry) is a comma-separated subset of
`packages,tarballs,containers`.

### Release PR (`release_pr.py`, `obs-release-pr.yml`)

Label to kind: `qa-release-packages` → `packages`, `qa-release-tarballs` →
`tarballs`, `qa-release-containers` → `containers`.

`release_qa_types(action, label, labels)`:

| Event | Result |
|---|---|
| `labeled` with one of the three labels, still on the PR | that label's kind only |
| `labeled` with one of the three labels, removed again before the run starts | no QA |
| any other event (push, reopen, `obs-sync` added, dispatch) | the kinds of every QA label on the PR, in the order `packages,tarballs,containers`; empty if none |

Concurrency: a run started by adding a QA label is in its own concurrency
group per label (`obs-release-pr-<N>-<label>`), so adding several QA labels
runs each kind and none displaces another. (GitHub keeps one running and one
pending run per group and cancels the older pending one; in the shared
`obs-release-pr-<N>` group a per-kind run would be lost that way.) Every
other event keeps the shared group. A QA-label run therefore does not queue
behind a populate or push run of the same PR: QA labels are added once the
pre-release is populated. (Both rules in this paragraph and the "removed
again" row are design calls made after the whole-branch review.)

`qa-release` is no longer recognised anywhere: a PR carrying only it runs no
QA, and adding it starts no run.

Workflow:
- `resolve`'s `if` accepts `obs-sync` and the three labels for `labeled`
  events.
- `cdn-wait` runs unless the run is containers-only
  (`qa_types != 'containers'`, with the existing `run_qa` gate). Package and
  tarball lanes both wait for the CDN (confirmed by the user).
- `qa`'s condition keeps its shape: `cdn-wait` succeeded, or was skipped on a
  containers-only run.

### Other callers keep their behaviour

- `obs-pr-check.yml`: `qa-packages` maps to `packages,tarballs` (it ran
  tarball lanes before, and still does). `qa-containers` is unchanged.
- Nightly and manual QA (`resolve_qa_instance.py`) pick the instance by kind.
  They keep working once `boo` declares `packages,tarballs` (below).

### Rollout

1. Before merge: set `boo`'s `qa_types` in `OBS_INSTANCES` to
   `packages,tarballs`. Harmless on current `main` (it only looks for
   `packages` there).
2. Merge the PR.
3. Create the `qa-release-packages` and `qa-release-tarballs` labels; delete
   the `qa-release` label from the repository.
4. Tell the dashboard owners: "Approve QA" must add the per-kind labels, and
   "Update to latest main" must remove them.

If step 1 is skipped, tarball projects match no instance: PR QA drops them
silently and the nightly drops them with a warning.

### Tests

- `tests/test_list_qa_matrix.py`: `qa_project_type` table including
  `:tarballs` and `:tarballs:x`; the existing assertion that tarballs are
  `packages` changes.
- `tests/test_manual_qa_scripts.py`: a tarballs project resolves to the
  instance declaring `tarballs`, and to none when no instance declares it.
- `tests/test_release_pr_script.py`: the `release_qa_types` table is replaced
  for three labels; `qa-release` alone gives no QA.
- `tests/test_dashboard_contract.py`: pinned labels become `obs-sync` plus
  the three; the `cdn-wait` condition string changes; nothing else.
- A test that `obs-pr-check.yml` maps `qa-packages` to `packages,tarballs`.

### Docs

`docs/PERCONA_OBS_TOOL.md` (instance `qa_types`, release-PR sections, stable
names table), `.github/copilot-instructions.md`, the dashboard contract spec
(labels row, "Approve QA", "Update to latest main"), the pre-release PR
comment sentence, and the docstrings of `list_qa_matrix.py` /
`resolve_qa_instance.py`.

## Known consequences

- The dashboard's "Approve QA" button starts nothing until the dashboard is
  changed. Until then labels are added by hand.
- A unit's kinds are released together on merge whatever was QA'd.
- "Results stay as they were" relies on GitHub keeping the earlier run's lane
  check runs on the commit when a later run does not produce them. To be
  confirmed on the first live release PR.

## Left to the builder

- Exact condition strings and doc wording.
- Whether the label-to-kind map lives as a dict constant in `release_pr.py`
  (expected) and how the canonical order is produced.
