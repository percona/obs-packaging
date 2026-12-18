# Freeze Shared Aggregate Sources With Release Units — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-extended-cc:subagent-driven-development (recommended) or superpowers-extended-cc:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `project freeze` of a release unit also freezes the shared projects the unit aggregates from (`ppg:common:deps` and friends), and `project unfreeze` releases a shared project only when no other frozen unit still aggregates from it.

**Architecture:** The shared projects of a unit are derived from the git tree: the local projects named in the unit's `obs/_aggregate` files that are not part of any release unit. The freeze marker stays what it is today (`rebuild="local"` on every repository), and the "when to unfreeze" decision is stateless: it is read from the live freeze state of the other units on the same OBS instance. `release_unit_states` grows to include the shared projects, so `sync push` propagation and `build propagate` cover a frozen shared project with no change of their own.

**Tech Stack:** Python 3 (`percona_obs/`), pytest, `osc` API wrappers. No new dependency.

**Spec:** `docs/superpowers/specs/2026-11-26-release-unit-build-freeze-design.md` — Task 5 adds a "Shared aggregate sources" section to it; the rule below is the content of that section.

## Background (why)

On 2026-12-18 the release units were frozen at 03:27 UTC. `ppg:common:deps` is not a release unit, so it was not frozen. A base-package update rebuilt it in two waves (07h and 14h UTC), and the pre-release of `ppg:staging:15` (run 50303315798) sat in the scheduler drain waiting for the 37 packages the major aggregates from it. The drain scope is `collect_release_scope` in `percona_obs/release_scope.py`: aggregate sources are package-scoped members of it by design.

## Global Constraints

- Freeze marker is unchanged: `rebuild="local"` on every `<repository>` (`unit_freeze.REBUILD_FROZEN`).
- A partly frozen unit counts as frozen everywhere (`unit_freeze.REBUILD_LOCAL_STATES`).
- Shared projects are derived from the tree, never hardcoded. Today's tree gives: `ppg:common:deps` and `ppg:common:deps:postgis` for every major, plus `common:deps:build` for `ppg:staging:18` and `ppg:staging:19`.
- A project that belongs to any release unit is never a shared project (its own unit's freeze owns it). `ppg:staging:common:tools` stays out for that reason.
- An aggregate project id that is not a directory with a `project.yaml` under `root/` is ignored. This drops ids with unexpanded macros such as `ppg:%!{OBS_PROJECT_TIER}:common:tools`, which resolve to a release unit anyway.
- Derivation is not sliced per instance: a shared project absent on an instance is reported as `absent` by `apply_freeze`, as unit projects already are.
- OBS project name of a shared project: `name:` of its `project.yaml` when set, otherwise `<rootprj>:<project id>` (the rule `unit_obs_projects` uses).
- `project` subcommands load osc config themselves (`osc.conf.get_config(override_apiurl=args.apiurl)`); unit validation must still fail before any OBS call.
- No workflow change: `obs-freeze.yml` already serializes per instance (`concurrency: obs-freeze-<instance>`), which is what makes the unfreeze check race-free.
- After every code change: `venv/bin/black percona_obs/ tests/` then `venv/bin/pyright` (0 errors). Commits with `git commit -s`, no Claude attribution.
- Work in a worktree `.claude/worktrees/freeze-shared-aggregate-sources` off `percona/main`; ask before pushing or opening the PR. This plan file is committed in the PR.
- Never run a write against `-P isv` without `--dry-run`.

**User decisions (already made):**
- "Can we also freeze ppg:common whenever we freeze one of the release units?" — yes, on every unit freeze.
- Unfreeze rule accepted as proposed: a shared project stays frozen while any frozen unit depends on it.

## Review Focus

1. **Unfreeze of one unit while another is still frozen** — `ppg:common:deps` must stay frozen and the output must say which unit holds it. (Task 3 test.)
2. **Several units unfrozen in one command** — the units named on the command line must not count as holders of each other, or the shared project would never be released. (Task 2 and Task 3 tests.)
3. **Holder is only partly frozen** — it still holds the shared project. (Task 2 test.)
4. **Shared project frozen with no frozen unit** (a unit removed from the tree, a manual edit) — `freeze-status` must show it so the nightly warning catches it. (Task 4 test.)
5. **Fix pushed to a frozen shared project** — its dependents inside the shared project and the aggregates in frozen units must be triggered, in that order. (Task 2 test on `release_unit_states`, Task 5 planner test.)

---

### Task 1: Derive a unit's aggregate source projects

**Goal:** A pure tree function that returns the local project ids a release unit aggregates from.

**Files:**
- Modify: `percona_obs/release_scope.py` (next to `_local_aggregates`)
- Test: `tests/test_release_scope.py`

**Acceptance Criteria:**
- [ ] Returns the project ids of `${OBS_ROOTPRJ}:<id>` aggregates of every package of the unit root and its bundled children.
- [ ] Leaves out the unit's own members, ids without `root/<id>/project.yaml`, and external aggregates.
- [ ] Applies no slice filter.

**Verify:** `venv/bin/python -m pytest tests/test_release_scope.py -q` → all pass

**Steps:**

- [ ] **Step 1: Write the failing tests** in `tests/test_release_scope.py`, using the file's `_mk_root`, `_pkg` and `_AGG` helpers. `_proj(root, "a:b")` below stands for "create `root/a/b/project.yaml`"; write it as a local helper.

```python
def test_aggregate_source_projects(tmp_path, monkeypatch):
    root = _mk_root(tmp_path, monkeypatch)
    for pid in ("ppg:staging:18", "ppg:staging:18:containers", "ppg:common:deps",
                "ppg:common:deps:postgis"):
        _proj(root, pid)
    unit = root / "ppg" / "staging" / "18"
    _pkg(unit / "etcd", {"_aggregate": _AGG.format(prj="ppg:common:deps", pkg="etcd")})
    _pkg(unit / "gdal", {"_aggregate": _AGG.format(prj="ppg:common:deps:postgis", pkg="gdal")})
    # own member, unexpanded macro id, missing project: all ignored
    _pkg(unit / "containers" / "img", {"_aggregate": _AGG.format(prj="ppg:staging:18", pkg="x")})
    _pkg(unit / "tools", {"_aggregate": _AGG.format(prj="ppg:%!{OBS_PROJECT_TIER}:common:tools", pkg="t")})
    _pkg(unit / "gone", {"_aggregate": _AGG.format(prj="ppg:nowhere", pkg="g")})
    # external aggregate (no ${OBS_ROOTPRJ} prefix)
    _pkg(unit / "ext", {"_aggregate": '<aggregatelist><aggregate project="openSUSE:Factory"><package>z</package></aggregate></aggregatelist>'})
    assert rs.aggregate_source_projects(unit, "ppg:staging:18", root) == {
        "ppg:common:deps", "ppg:common:deps:postgis"}


def test_aggregate_source_projects_none(tmp_path, monkeypatch):
    root = _mk_root(tmp_path, monkeypatch)
    _proj(root, "ppg:staging:common:upgrade")
    unit = root / "ppg" / "staging" / "common" / "upgrade"
    _pkg(unit / "p", {"p.spec": ""})
    assert rs.aggregate_source_projects(unit, "ppg:staging:common:upgrade", root) == set()
```

- [ ] **Step 2: Run** `venv/bin/python -m pytest tests/test_release_scope.py -q -k aggregate_source_projects` → FAIL (`aggregate_source_projects` missing).

- [ ] **Step 3: Implement** `aggregate_source_projects(source_path: Path, source_project_id: str, root: Path = REPO_ROOT) -> "set[str]"` in `percona_obs/release_scope.py`, built on `unit_packages`, `release_unit_members` and `_local_aggregates`. Do not touch `collect_release_scope`.

- [ ] **Step 4: Run** the Verify command → PASS. Run black and pyright.

- [ ] **Step 5: Commit** `release_scope: list the projects a release unit aggregates from`

---

### Task 2: Shared projects in `unit_freeze`

**Goal:** `unit_freeze` knows each unit's shared projects, includes them in `release_unit_states`, and reports which frozen units hold each shared project.

**Files:**
- Modify: `percona_obs/unit_freeze.py`
- Test: `tests/test_unit_freeze.py`

**Interfaces (used by Tasks 3 and 4):**

```python
def shared_projects_by_unit(
    root: Path = REPO_ROOT, *, units: "list[dict] | None" = None
) -> "dict[str, set[str]]":
    """{unit: project ids it aggregates from that belong to no release unit}.
    *units* is a list_release_units() result; listed here when None."""

def shared_obs_projects(
    units: "Iterable[str]", rootprj: str, root: Path = REPO_ROOT
) -> "list[str]":
    """Sorted OBS names of the shared projects of *units* (tree only, no OBS)."""

def shared_holders(
    apiurl: str, rootprj: str, root: Path = REPO_ROOT
) -> "dict[str, tuple[str, list[str]]]":
    """{shared OBS project: (freeze_state, sorted units that aggregate from it
    and have a project in REBUILD_LOCAL_STATES)}; projects absent on OBS are
    omitted.  One frozen_projects() call for everything."""
```

`release_unit_states` keeps its name and signature and additionally returns the state of every shared project of every unit. Update its docstring and the module docstring.

**Acceptance Criteria:**
- [ ] `shared_projects_by_unit` removes every project id that is a member of any release unit.
- [ ] `release_unit_states` lists the tree once and reads OBS once (existing test `test_release_unit_states_lists_units_once` keeps that guarantee; extend its expected project list).
- [ ] `shared_holders` counts a partly frozen unit as a holder and an unfrozen unit as none.

**Verify:** `venv/bin/python -m pytest tests/test_unit_freeze.py -q` → all pass

**Steps:**

- [ ] **Step 1: Write the failing tests.** Add a tree helper next to `_unit_tree`: units `ppg:staging:17` and `ppg:staging:18` (each with `containers`), a non-unit project `ppg:common:deps` with a `project.yaml`, a unit `ppg:staging:common:tools` with one package, and in each major one package aggregating from `ppg:common:deps` and one aggregating from `ppg:staging:common:tools`. Call it `_shared_tree(tmp_path)`.

```python
def test_shared_projects_by_unit_excludes_units(tmp_path):
    _shared_tree(tmp_path)
    got = uf.shared_projects_by_unit(tmp_path)
    assert got["ppg:staging:18"] == {"ppg:common:deps"}
    assert got["ppg:staging:17"] == {"ppg:common:deps"}
    assert got["ppg:staging:common:tools"] == set()


def test_shared_obs_projects_union_and_name_override(tmp_path):
    _shared_tree(tmp_path)
    assert uf.shared_obs_projects(["ppg:staging:18", "ppg:staging:17"], "r", tmp_path) == [
        "r:ppg:common:deps"]
    (tmp_path / "ppg/common/deps/project.yaml").write_text("name: custom:deps\n")
    assert uf.shared_obs_projects(["ppg:staging:18"], "r", tmp_path) == ["custom:deps"]


def test_release_unit_states_includes_shared(tmp_path, monkeypatch):
    _shared_tree(tmp_path)
    read = []
    monkeypatch.setattr(uf, "frozen_projects",
                        lambda apiurl, projects: read.append(list(projects)) or {})
    uf.release_unit_states("api", "r", root=tmp_path)
    assert len(read) == 1 and "r:ppg:common:deps" in read[0]
    assert read[0] == sorted(read[0])


def test_shared_holders(tmp_path, monkeypatch):
    _shared_tree(tmp_path)
    states = {
        "r:ppg:common:deps": "frozen",
        "r:ppg:staging:18": "unfrozen", "r:ppg:staging:18:containers": "partial",
        "r:ppg:staging:17": "unfrozen", "r:ppg:staging:17:containers": "unfrozen",
    }
    monkeypatch.setattr(uf, "frozen_projects",
                        lambda apiurl, projects: {p: states[p] for p in projects if p in states})
    assert uf.shared_holders("api", "r", tmp_path) == {
        "r:ppg:common:deps": ("frozen", ["ppg:staging:18"])}


def test_shared_holders_omits_absent(tmp_path, monkeypatch):
    _shared_tree(tmp_path)
    monkeypatch.setattr(uf, "frozen_projects", lambda apiurl, projects: {})
    assert uf.shared_holders("api", "r", tmp_path) == {}
```

Update `test_release_unit_states_lists_units_once`: `_unit_tree` has no aggregates, so its expected list is unchanged; keep the `len(calls) == 1` assertion.

- [ ] **Step 2: Run** `venv/bin/python -m pytest tests/test_unit_freeze.py -q` → the new tests FAIL.

- [ ] **Step 3: Implement** the three functions and extend `release_unit_states`. `list_release_units` entries carry `unit` and `members`; pass the one listing to both `unit_obs_projects(..., units=...)` and `shared_projects_by_unit(..., units=...)`. Import `aggregate_source_projects` from `release_scope`.

- [ ] **Step 4: Run** the Verify command → PASS. Also run `venv/bin/python -m pytest tests/test_sync_push_propagation.py tests/test_propagate_run.py -q` → PASS (callers of `release_unit_states`). Run black and pyright.

- [ ] **Step 5: Commit** `unit_freeze: shared aggregate sources and their holders`

---

### Task 3: `project freeze` / `project unfreeze` handle shared projects

**Goal:** Freezing a unit freezes its shared projects first; unfreezing a unit unfreezes each of its shared projects only when no unit outside the command line still holds it.

**Files:**
- Modify: `percona_obs/cmd_project.py` (`cmd_project_freeze`, ~line 3456), `percona_obs/cli.py` (help text of `freeze`/`unfreeze`, ~line 1020)
- Test: `tests/test_project_freeze_cmd.py`

**Behaviour (exact):**

- `freeze U…`: one `apply_freeze(apiurl, shared + unit_projects, True, dry_run)` call, `shared = shared_obs_projects(args.units, rootprj)` first, duplicates removed, order kept. Output lines unchanged (`<project>  frozen` / `already frozen` / `absent`).
- `unfreeze U…`:
  1. `apply_freeze(apiurl, unit_projects, False, dry_run)`, lines as today.
  2. `holders = shared_holders(apiurl, rootprj)`. For each `p` in `shared_obs_projects(args.units, rootprj)`: `held = [u for u in holders.get(p, ("", []))[1] if u not in args.units]`.
  3. Projects with empty `held` go through `apply_freeze(apiurl, release, False, dry_run)`, lines as today.
  4. For the others print exactly: `{p}  kept frozen (held by {', '.join(held)})`.
- Unit validation (the `ValueError` → `sys.exit`) and `shared_obs_projects` run before `osc.conf.get_config`.
- CLI help: `freeze` → `"Freeze release units and the shared projects they aggregate from (rebuild=local on every repository)."`; `unfreeze` → `"Unfreeze release units; a shared project is unfrozen when no other frozen unit aggregates from it."`

**Acceptance Criteria:**
- [ ] Freeze passes shared projects before unit projects in a single `apply_freeze` call.
- [ ] Unfreeze keeps a shared project frozen while a unit not named on the command line holds it, and prints the `kept frozen (held by …)` line.
- [ ] Units named on the command line never count as holders.
- [ ] `--dry-run` reaches every `apply_freeze` call.

**Verify:** `venv/bin/python -m pytest tests/test_project_freeze_cmd.py -q` → all pass

**Steps:**

- [ ] **Step 1: Adapt the existing tests.** In the autouse fixture `_fake_osc`, default the new lookups to "no shared project" so today's assertions hold unchanged:

```python
    monkeypatch.setattr(unit_freeze, "shared_obs_projects", lambda units, r: [])
    monkeypatch.setattr(unit_freeze, "shared_holders", lambda api, r: {})
```

`test_dry_run_reaches_apply_freeze` for `unfreeze` now sees a second `apply_freeze` call only when there is something to release; with no shared project, make no second call (keeps `calls` as asserted).

- [ ] **Step 2: Write the failing tests.**

```python
def _shared(monkeypatch, holders):
    monkeypatch.setattr(unit_freeze, "unit_obs_projects", lambda u, r: [f"r:{u}"])
    monkeypatch.setattr(unit_freeze, "shared_obs_projects", lambda units, r: ["r:ppg:common:deps"])
    monkeypatch.setattr(unit_freeze, "shared_holders",
                        lambda api, r: {"r:ppg:common:deps": ("frozen", holders)})
    calls = []
    monkeypatch.setattr(unit_freeze, "apply_freeze",
                        lambda api, prjs, frozen, dry: calls.append((list(prjs), frozen, dry))
                        or [(p, "changed") for p in prjs])
    return calls


def test_freeze_puts_shared_first(monkeypatch, capsys):
    calls = _shared(monkeypatch, [])
    _run(["-R", "r", "project", "freeze", "ppg:staging:18", "ppg:staging:17"])
    assert calls == [(["r:ppg:common:deps", "r:ppg:staging:18", "r:ppg:staging:17"], True, False)]
    assert "r:ppg:common:deps  frozen" in capsys.readouterr().out


def test_unfreeze_keeps_shared_held_by_other_unit(monkeypatch, capsys):
    calls = _shared(monkeypatch, ["ppg:staging:17", "ppg:staging:18"])
    _run(["-R", "r", "project", "unfreeze", "ppg:staging:18"])
    assert calls == [(["r:ppg:staging:18"], False, False)]
    assert "r:ppg:common:deps  kept frozen (held by ppg:staging:17)" in capsys.readouterr().out


def test_unfreeze_releases_shared_when_last(monkeypatch, capsys):
    calls = _shared(monkeypatch, ["ppg:staging:17", "ppg:staging:18"])
    _run(["-R", "r", "project", "unfreeze", "ppg:staging:18", "ppg:staging:17", "--dry-run"])
    assert calls == [(["r:ppg:staging:18", "r:ppg:staging:17"], False, True),
                     (["r:ppg:common:deps"], False, True)]
    assert "r:ppg:common:deps  unfrozen" in capsys.readouterr().out


def test_unfreeze_shared_absent_on_obs_is_released(monkeypatch):
    calls = _shared(monkeypatch, [])
    monkeypatch.setattr(unit_freeze, "shared_holders", lambda api, r: {})
    _run(["-R", "r", "project", "unfreeze", "ppg:staging:18"])
    assert calls[1] == (["r:ppg:common:deps"], False, False)  # apply_freeze reports "absent"
```

- [ ] **Step 3: Run** the Verify command → the new tests FAIL.

- [ ] **Step 4: Implement** the behaviour above in `cmd_project_freeze` and update the two help strings in `cli.py`.

- [ ] **Step 5: Run** the Verify command → PASS. Run black and pyright.

- [ ] **Step 6: Commit** `project freeze/unfreeze: shared aggregate sources follow the units`

---

### Task 4: `freeze-status` lists frozen shared projects

**Goal:** The status command and the nightly `--github-warning` show frozen shared projects and who holds them, including one left frozen with no frozen unit.

**Files:**
- Modify: `percona_obs/cmd_project.py` (`cmd_project_freeze_status`, ~line 3475), `percona_obs/cli.py` (help of `freeze-status`)
- Test: `tests/test_project_freeze_cmd.py`

**Behaviour (exact):** after the unit lines, for each `(project, (state, holders))` of `shared_holders(apiurl, rootprj)` in sorted order with `state in REBUILD_LOCAL_STATES`, append one entry to `found`:
- holders present: `{project} (shared, held by {', '.join(holders)})`
- none: `{project} (shared, no frozen unit)`

The entries are printed and joined into the `::warning::Frozen release units: …` line like the unit entries. Unit lines are unchanged. CLI help → `"List release units and shared projects that are frozen or partially frozen."`

**Acceptance Criteria:**
- [ ] A frozen shared project appears with its holders.
- [ ] A frozen shared project with no frozen unit appears as `(shared, no frozen unit)` and is in the warning line.
- [ ] Nothing frozen → no output (existing test).

**Verify:** `venv/bin/python -m pytest tests/test_project_freeze_cmd.py -q` → all pass

**Steps:**

- [ ] **Step 1: Write the failing tests** (reusing `_status_setup`):

```python
def test_freeze_status_lists_held_shared(monkeypatch, capsys):
    _status_setup(monkeypatch, {"r:ppg:staging:18": "frozen"})
    monkeypatch.setattr(unit_freeze, "shared_holders",
                        lambda api, r: {"r:ppg:common:deps": ("frozen", ["ppg:staging:18"]),
                                        "r:common:deps:build": ("unfrozen", [])})
    _run(["-R", "r", "project", "freeze-status"])
    out = capsys.readouterr().out
    assert "r:ppg:common:deps (shared, held by ppg:staging:18)" in out
    assert "common:deps:build" not in out


def test_freeze_status_warns_on_orphan_shared(monkeypatch, capsys):
    _status_setup(monkeypatch, {})
    monkeypatch.setattr(unit_freeze, "shared_holders",
                        lambda api, r: {"r:ppg:common:deps": ("partial", [])})
    _run(["-R", "r", "project", "freeze-status", "--github-warning"])
    out = capsys.readouterr().out
    assert "r:ppg:common:deps (shared, no frozen unit)" in out
    assert out.count("::warning::") == 1 and "no frozen unit" in out.splitlines()[-1]
```

- [ ] **Step 2: Run** the Verify command → the new tests FAIL.
- [ ] **Step 3: Implement** in `cmd_project_freeze_status`; update the help string.
- [ ] **Step 4: Run** the Verify command → PASS. Run black and pyright.
- [ ] **Step 5: Commit** `freeze-status: list frozen shared projects and their holders`

---

### Task 5: Pin propagation through a frozen shared project, and document

**Goal:** A regression test proves the planner already handles a frozen shared project, and the spec and tool reference describe the new rule.

**Files:**
- Test: `tests/test_propagate_plan.py`
- Modify: `docs/superpowers/specs/2026-11-26-release-unit-build-freeze-design.md`, `docs/PERCONA_OBS_TOOL.md` ("Freezing a release unit" ~line 2067, "Unfreezing" ~line 2236), `.github/copilot-instructions.md` (the `unit_freeze.py` description, if it has one)

**Acceptance Criteria:**
- [ ] The planner test below passes with no change to `percona_obs/propagate.py` (checked on 2026-12-18: it does).
- [ ] Spec has a "Shared aggregate sources" section stating: derivation rule, freeze order (shared first), unfreeze rule, holder definition (partly frozen counts; units named in the same command do not), the `kept frozen (held by …)` and `(shared, no frozen unit)` output lines, and the consequences below.
- [ ] Tool reference shows the same rule with one example for each of freeze, held unfreeze and last unfreeze, and how to clear an orphan (`project unfreeze` of any unit that aggregates from it).

**Consequences to document (spec and tool reference):**
- While any major is frozen, `ppg:common:deps`, `ppg:common:deps:postgis` (and `common:deps:build` while 18 or 19 is frozen) get no base-update rebuilds; `ppg:devel:*` builds against the same frozen copies.
- The last unfreeze starts the postponed rebuilds of the shared projects together with the unit's.
- A source push to a frozen shared project still builds; `sync push` and `build propagate` trigger its dependents, because `release_unit_states` now includes it.
- Not covered: projects reached only through repository paths (`ppg:common:deps:tarballs`, `common:deps:runtime`). Record the open observation from 2026-12-18: `percona-postgresql-tarball` rebuilt in the `ssl3.5` repository of frozen `:tarballs` projects for changes in path projects; cause not established, labs reproduction pending.

**Verify:** `venv/bin/python -m pytest tests -q` → all pass; `venv/bin/black --check percona_obs/ tests/` → unchanged; `venv/bin/pyright` → 0 errors

**Steps:**

- [ ] **Step 1: Add the planner test** to `tests/test_propagate_plan.py` (constants `R`, `D`, `ORDER` exist there):

```python
def test_seed_in_frozen_shared_project_triggers_it_then_the_unit():
    fwd = {(D, "mid"): {(D, "lib")}, (R, "agg"): {(D, "mid")}, (R, "b"): {(R, "agg")}}
    st = pp.plan_stages({(D, "lib")}, fwd, {D, R}, ORDER, {(R, "agg")})
    assert [s.trigger for s in st] == [{D: ["mid"]}, {R: ["agg"]}, {R: ["b"]}]
    assert (D, "mid") in st[1].wait_for
```

- [ ] **Step 2: Run** `venv/bin/python -m pytest tests/test_propagate_plan.py -q` → PASS. If it fails, stop and report: the planner needs a change this plan did not foresee.
- [ ] **Step 3: Write the spec section and the tool reference changes** as listed in the acceptance criteria.
- [ ] **Step 4: Run** the full Verify line.
- [ ] **Step 5: Commit** `docs: shared aggregate sources freeze with the release units` (include this plan file and its `.tasks.json`).

---

### Task 6: Labs rehearsal (maintainer-run, after merge or from the PR branch)

**Goal:** Confirm the rule against a real OBS before relying on it for a production cut.

**Files:** none

**Acceptance Criteria:**
- [ ] Dry-run on production prints the expected projects and writes nothing.
- [ ] On labs: freezing two units freezes the shared projects once; unfreezing the first prints `kept frozen (held by …)`; unfreezing the second unfreezes them.
- [ ] `freeze-status` on labs shows the shared lines while frozen and nothing after.

**Verify:** the command outputs below, read by the maintainer.

**Steps:**

- [ ] **Step 1:** `./percona-obs -P isv project freeze ppg:staging:18 --dry-run` → lists `isv:percona:ppg:common:deps`, `isv:percona:ppg:common:deps:postgis`, `isv:percona:common:deps:build`, then the unit projects. No write.
- [ ] **Step 2:** `./percona-obs -P labsmain project freeze ppg:staging:18 ppg:staging:17` → shared projects `frozen` (or `absent` when labs does not carry them), then units.
- [ ] **Step 3:** `./percona-obs -P labsmain project freeze-status` → `… (shared, held by ppg:staging:17, ppg:staging:18)`.
- [ ] **Step 4:** `./percona-obs -P labsmain project unfreeze ppg:staging:18` → `kept frozen (held by ppg:staging:17)` for the shared projects 17 uses; `common:deps:build` is unfrozen if only 18 and 19 use it and 19 is not frozen.
- [ ] **Step 5:** `./percona-obs -P labsmain project unfreeze ppg:staging:17` → shared projects `unfrozen`; `freeze-status` prints nothing.
- [ ] **Step 6:** Tell the dashboard owner that the OBS Freeze run output has new lines (`kept frozen (held by …)`) in case anything reads it.

## Out of scope

- Unfreeze ordering in obs-dashboard (it unfroze `ppg:staging:18` while common-tools was mid-release).
- The `ssl3.5` tarball rebuild inside frozen `:tarballs` projects.
- Narrowing the whole-project drain of cross-version units (`ppg:staging:common:tools` waits on every package of the majors).
