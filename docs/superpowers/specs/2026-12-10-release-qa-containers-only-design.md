# Containers-only release QA

## Intent

Some releases exist only to ship container images. Today the `qa-release`
label on a release PR runs every QA lane of every released project and
subproject (packages, tarballs, containers). The operator needs a way to run
only the container-image lanes, the ones declared in `:containers`
subprojects.

## Goals

- A release PR label, `qa-release-containers`, that runs only the container
  QA lanes against the PR's pre-release.
- `qa-release` keeps its exact meaning: every lane.

## Non-goals

- Any other narrowing (per pipeline, per project, packages-only).
- Changes to `qa-fanout.yml`, `list_qa_matrix.py` or the `percona_obs/`
  package: the `qa_types` filter they already implement is reused as is.
- Changes to the external release dashboard.

## Anti-goals

- Renaming or changing the behaviour of anything in the dashboard contract
  (`qa-release`, `obs-sync`, job names, check-run names, artifacts).

## Constraints

- Dashboard contract (`2026-11-11-dashboard-release-contract-design.md` § 4,
  pinned by `tests/test_dashboard_contract.py`). The new label is additive.
- "Containers" is what `list_qa_matrix.qa_project_type` says it is: a project
  whose name ends in `:containers` or contains `:containers:`.

## Approaches

1. Reuse `qa-containers` / `qa-packages` (the normal-PR labels) on release
   PRs. One vocabulary, but mixes the two PR kinds' label namespaces.
2. **A new `qa-release-containers` label.** Chosen by the user: keeps the
   release labels explicit and separate from the normal-PR ones.
3. A `workflow_dispatch` input for `qa_types`. No label, so the dashboard
   cannot see or set it.

## Design

### Which lanes run

`release_pr.py` gets a pure function, table-tested like `should_populate`:

    release_qa_types(action, label, labels) -> str   # "", "containers", "packages,containers"

| Event | Result |
|---|---|
| `labeled` with `qa-release` | `packages,containers` |
| `labeled` with `qa-release-containers` | `containers` |
| any other event (`labeled` with `obs-sync`, push, reopen, dispatch) | `packages,containers` if the PR carries `qa-release`; else `containers` if it carries `qa-release-containers`; else empty |

So on a `labeled` event the label just added decides, which makes
remove-then-add of `qa-release-containers` a containers-only re-run even on a
PR that also carries `qa-release`. On every other event the wider label wins.
(Design call, not a user decision.)

### Workflow (`obs-release-pr.yml`)

- `resolve`'s job-level `if` also accepts `qa-release-containers` for
  `labeled` events.
- `resolve` passes the PR's label list to `classify`, which writes a
  `qa_types` output. `run_qa` stays as an output and becomes
  `qa_types != ''`, so the `cdn-wait` and `qa` conditions keep reading it.
- `qa` passes `qa_types: ${{ needs.resolve.outputs.qa_types }}` to
  `qa-fanout.yml` instead of the hardcoded `packages,containers`.
- `cdn-wait` runs only when `qa_types` includes `packages`; the `qa` job
  accepts `cdn-wait` being skipped in the containers-only case. The CDN gate
  protects lanes that install packages from download.opensuse.org; container
  lanes pull images from the registry only (confirmed by the user).
- Populate is untouched: `should_populate` already ignores every label but
  `obs-sync`.

Check-run names are unchanged (`Release / OBS QA / <project> / ...`); a
containers-only run simply produces fewer of them.

### Tests

- `tests/test_release_pr_script.py`: table for `release_qa_types`.
- `tests/test_dashboard_contract.py`: `resolve`'s `if` names
  `qa-release-containers`; existing assertions unchanged.

### Docs

`docs/PERCONA_OBS_TOOL.md`, `.github/copilot-instructions.md`, the header
comment of `obs-release-pr.yml`, and the pre-release PR comment text in
`post_pr_comment.py` mention the new label next to `qa-release`.

## Known consequence

`:containers` is a subproject of a release unit, not a unit. A PR QA'd with
only `qa-release-containers` still populates and, on merge, releases the
unit's packages and tarballs untested by this PR. That is the operator's
judgement to make; nothing enforces it.

The dashboard's "Approve QA" still adds `qa-release`. Until the dashboard
learns the new label, it is added by hand, and the dashboard may show QA as
not approved for such a PR.

## Left to the builder

- How `classify` receives the label list (env var from the `ctx` step).
- Exact wording of docs and notices.
