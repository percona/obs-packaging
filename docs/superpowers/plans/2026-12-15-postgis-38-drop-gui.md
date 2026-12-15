# PostGIS 3.8: Drop the `-gui` Subpackage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-extended-cc:subagent-driven-development (recommended) or superpowers-extended-cc:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `percona-postgis` builds again on every RPM target of `ppg:devel:19` by not packaging `shp2pgsql-gui` when the PostGIS major is 3.8 or later, while `ppg:staging:19` (PostGIS 3.7.0) keeps its `-gui` subpackage.

**Architecture:** `root/ppg/devel/19/percona-postgis` is a symlink to `root/ppg/staging/19/percona-postgis`, so one spec serves both tiers; the tiers differ only in macros (`POSTGIS_RPM_MAJOR` is 37 in staging:19, 38 in devel:19). The spec's existing `shp2pgsqlgui` switch already guards every GUI piece (`BuildRequires: gtk2-devel`, `%package gui`, `--with-gui`, `%files gui`); the fix changes only its default, keyed on `%!{POSTGIS_RPM_MAJOR}`, which `percona-obs sync` resolves to a literal number before upload.

**Tech Stack:** RPM spec, `percona-obs` `%!{...}` macros, OBS.

**Spec:** none (bugfix). Root cause, established 2026-12-15: upstream PostGIS commit `621b51c38` "Remove shp2pgsql-gui" (2026-12-04, PSC vote on postgis-devel, merge `c90a3b1d1`) deleted the GUI and the `--with-gui` configure option from `master`. `ppg:devel:19` follows `master` (`POSTGIS_REF: master` in `root/ppg/devel/19/macros.yaml`), so since the 2026-12-05 nightly every RPM build ends with `File not found: .../usr/pgsql-19/bin/shp2pgsql-gui`. Debian targets do not package the GUI and still succeed.

## Global Constraints

- Work in a git worktree at `.claude/worktrees/postgis-38-drop-gui`, branch `postgis-38-drop-gui`, created from `percona/main`.
- Commit with `git commit -s`. No `Co-Authored-By` or other Claude attribution in commits or the PR.
- Ask the user before `git push` and before opening the PR. Push the branch to the `percona` remote. Never add the `obs-sync` label.
- Never run `percona-obs sync push`, and never run any write operation with `-P isv` without `--dry-run`.
- No local package builds. `rpmspec` parsing is allowed (it builds nothing); real validation is the OBS build of the PR.
- Do not touch `root/ppg/staging/_shared/percona-postgis/` (PostGIS 3.5.7 for PG 16-18) or any Dockerfile.
- Commit this plan and its `.tasks.json` in the PR.
- No file under `percona_obs/` or `tests/` changes, so `black` and `pyright` are not required for this change.

**User decisions (already made):** "write the implementation plan for option 1" — option 1 is: gate the GUI on PostGIS version in the shared spec, rather than pinning devel:19 to a pre-removal commit.

## Review Focus

1. **staging:19 must not lose `-gui`.** With `POSTGIS_RPM_MAJOR` 37 the spec still yields `percona-postgis37_19-gui`, `--with-gui` and `BuildRequires: gtk2-devel`. Pinned by the 37 half of the parse check in Task 1.
2. **A host that already has `percona-postgis38_19-gui` installed from devel:19.** That package requires the exact old `percona-postgis38_19` EVR, so a plain upgrade would fail on it. Expected: the upgrade removes it. Covered by the `Obsoletes` in Task 1 and checked in the parse check.
3. **The spec edit re-renders staging:19 too.** `ppg:staging:19` `percona-postgis` rebuilds (and whatever OBS rebuilds after it) even though its package set is unchanged. Expected and harmless; say so in the PR body so the reviewer is not surprised.
4. **staging:19 moving to PostGIS 3.8 later.** Three Dockerfiles install `percona-postgis%!{POSTGIS_RPM_MAJOR}_${PPG_MAJOR_VERSION}-gui` and would fail then. Not fixable now without breaking 3.5/3.7 images; Task 1 leaves a comment at the macro that gets bumped.
5. **Someone forcing `--define 'shp2pgsqlgui 1'` on 3.8.** The build fails as it does today. Acceptable: there is nothing to package.

---

### Task 1: Default `shp2pgsqlgui` to 0 for PostGIS >= 3.8

**Goal:** The shared PG 19 PostGIS spec produces no `-gui` subpackage when `POSTGIS_RPM_MAJOR` >= 38 and an unchanged package set when it is 37.

**Files:**
- Modify: `root/ppg/staging/19/percona-postgis/rpm/percona-postgis.spec:55` (the `shp2pgsqlgui` default) and the main package header near line 174 (`Obsoletes`)
- Modify: `root/ppg/staging/19/macros.yaml:19-22` (comment above `POSTGIS_MAJOR_VERSION`)
- Create (commit as-is): `docs/superpowers/plans/2026-12-15-postgis-38-drop-gui.md`, `docs/superpowers/plans/2026-12-15-postgis-38-drop-gui.md.tasks.json`

**Acceptance Criteria:**
- [ ] Parsed with `POSTGIS_RPM_MAJOR` = 38, the spec lists exactly `percona-postgis38_19`, `-client`, `-devel`, `-docs`, `-utils`, `-llvmjit`; no `-gui`; no `--with-gui` and no `gtk2-devel` in the expanded spec.
- [ ] Parsed with `POSTGIS_RPM_MAJOR` = 37, the spec still lists `percona-postgis37_19-gui`, and the expanded spec contains `--with-gui` and `gtk2-devel`.
- [ ] With 38, the main package carries `Obsoletes: percona-postgis38_19-gui < <version>-<release>`; with 37 it does not.
- [ ] `git diff --stat percona/main` shows only the spec, `root/ppg/staging/19/macros.yaml` and the two plan files.

**Verify:** the parse check in Step 3 prints `OK 37` and `OK 38`.

**Steps:**

- [ ] **Step 1: Create the worktree**

```bash
git fetch percona main
git worktree add .claude/worktrees/postgis-38-drop-gui -b postgis-38-drop-gui percona/main
```

Copy the two plan files from the main checkout's `docs/superpowers/plans/` into the worktree at the same path.

- [ ] **Step 2: Edit the spec**

Replace line 55 (`%{!?shp2pgsqlgui:%global	shp2pgsqlgui 1}`, tab-separated as in the file) with:

```spec
# PERCONA: upstream removed shp2pgsql-gui in PostGIS 3.8 (postgis 621b51c38,
# PSC vote 2026-12-04), so there is no -gui subpackage from 3.8 on.
%if %!{POSTGIS_RPM_MAJOR} >= 38
%{!?shp2pgsqlgui:%global	shp2pgsqlgui 0}
%else
%{!?shp2pgsqlgui:%global	shp2pgsqlgui 1}
%endif
```

In the main package header, directly after the line `Provides:	%{sname}3_%{pgmajorversion} => %{postgismajorversion}.0`, add:

```spec
%if !%{shp2pgsqlgui}
Obsoletes:	%{name}-gui < %{version}-%{release}
%endif
```

Use `%!{POSTGIS_RPM_MAJOR}`, not `%{postgiscurrmajorversion}`: the latter is a `%(...)` shell expansion, which OBS's own spec parser does not run when it resolves `BuildRequires`.

- [ ] **Step 3: Parse check for both majors**

Run from the worktree root. It stands in for `percona-obs` macro resolution with fixed values, then asks `rpmspec` for the package list.

```bash
T=$(mktemp -d)
python3 - root/ppg/staging/19/percona-postgis/rpm/percona-postgis.spec "$T" <<'EOF'
import re, sys
src = open(sys.argv[1]).read()
for major, dotted in (("37", "3.7"), ("38", "3.8")):
    s = (src.replace("%!{POSTGIS_RPM_MAJOR}", major)
            .replace("%!{POSTGIS_MAJOR_VERSION}", dotted)
            .replace("%!{PG_MAJOR_VERSION}", "19")
            .replace("%!{FILE_MODIFY_DATE}", "Tue Dec 15 2026"))
    open(f"{sys.argv[2]}/p{major}.spec", "w").write(re.sub(r"%!\{[A-Z0-9_]+\}", "1", s))
EOF
q() { rpmspec -q --define 'rhel 9' --define 'dist .el9' "$@"; }
q --qf '%{name}\n' "$T/p37.spec" | grep -qx percona-postgis37_19-gui \
  && rpmspec -P --define 'rhel 9' "$T/p37.spec" | grep -q -- --with-gui \
  && ! q --obsoletes "$T/p37.spec" | grep -q -- -gui && echo "OK 37"
! q --qf '%{name}\n' "$T/p38.spec" | grep -q -- -gui \
  && ! rpmspec -P --define 'rhel 9' "$T/p38.spec" | grep -qE -- '--with-gui|gtk2-devel' \
  && q --obsoletes "$T/p38.spec" | grep -q '^percona-postgis38_19-gui < ' && echo "OK 38"
```

Expected: `OK 37` and `OK 38`. Before Step 2 the same check prints `OK 37` only.

- [ ] **Step 4: Leave the follow-up note at the macro**

In `root/ppg/staging/19/macros.yaml`, extend the comment block above `POSTGIS_MAJOR_VERSION` with:

```yaml
# From PostGIS 3.8 there is no -gui subpackage (the spec stops building it):
# when POSTGIS_RPM_MAJOR reaches 38 here, the container Dockerfiles that
# install percona-postgis<major>_<pg>-gui must stop doing so for PG 19.
```

- [ ] **Step 5: Commit**

```bash
git add root/ppg/staging/19/percona-postgis/rpm/percona-postgis.spec root/ppg/staging/19/macros.yaml docs/superpowers/plans/2026-12-15-postgis-38-drop-gui.md docs/superpowers/plans/2026-12-15-postgis-38-drop-gui.md.tasks.json
git commit -s -m "percona-postgis 19: no -gui subpackage from PostGIS 3.8 on" -m "Upstream removed shp2pgsql-gui and --with-gui from master (postgis 621b51c38, PSC vote 2026-12-04). devel:19 follows master, so every RPM build has failed in %files gui since 2026-12-05. shp2pgsqlgui now defaults to 0 when POSTGIS_RPM_MAJOR >= 38 and the main package obsoletes the old -gui; staging:19 (3.7.0) is unchanged."
```

---

### Task 2: Pull request and OBS validation

**Goal:** The fix is in a PR on `percona/obs-packaging` and the OBS build of the PR shows `percona-postgis` succeeding on the RPM targets of devel:19, with staging:19 still producing `-gui`.

**Files:** none modified.

**Acceptance Criteria:**
- [ ] The user approved the push and the PR before either happened.
- [ ] PR is open against `main` on `percona/obs-packaging` from branch `postgis-38-drop-gui`; no `obs-sync` label was added by the agent.
- [ ] In the PR's OBS project for `ppg:devel:19`, `percona-postgis` is `succeeded` on RockyLinux_8, RockyLinux_9, RockyLinux_9.6, RockyLinux_10, SLE_16 and openSUSE_Tumbleweed (x86_64 and aarch64), and stays `succeeded` on the Debian/Ubuntu targets.
- [ ] The devel:19 RockyLinux_9 binary list has no `percona-postgis38_19-gui-*.rpm`; the staging:19 RockyLinux_9 binary list has `percona-postgis37_19-gui-*.rpm`.

**Verify:** `venv/bin/osc -A https://api.opensuse.org results <PR project>:ppg:devel:19 percona-postgis` → no `failed` row; `venv/bin/osc -A https://api.opensuse.org ls -b <PR project>:ppg:devel:19 percona-postgis RockyLinux_9 x86_64 | grep -c -- -gui` → `0`; the same `ls -b` on `<PR project>:ppg:staging:19` → `1`.

**Steps:**

- [ ] **Step 1: Ask the user, then push and open the PR**

Ask: "Push postgis-38-drop-gui to the percona remote and open the PR?" On yes:

```bash
git push -u percona postgis-38-drop-gui
gh pr create --repo percona/obs-packaging --base main --head postgis-38-drop-gui \
  --title "percona-postgis 19: no -gui subpackage from PostGIS 3.8 on" --body-file <body>
```

PR body states: the upstream removal (commit, vote link `https://lists.osgeo.org/pipermail/postgis-devel/2026-December/030937.html`), that devel:19 RPM builds have failed since 2026-12-05, what the gate does, that staging:19 rebuilds with an unchanged package set, and the follow-up for staging:19's future move to 3.8 (Dockerfiles). No Claude attribution line.

- [ ] **Step 2: Wait for the OBS sync of the PR**

The user adds the `obs-sync` label. Take the PR's OBS project name from the sync workflow's PR comment.

- [ ] **Step 3: Check results**

Run the three **Verify** commands. If an RPM target still fails, read its log with `osc remotebuildlog` and return to root-cause analysis before changing anything — in particular the SLE_16 log has a separate, so far non-fatal `Couldn't exec .../postgis3-filter-requires-perl-Pg.sh: Permission denied` that this plan does not address.

- [ ] **Step 4: Report**

Give the user the PR URL and the per-target result table. After the PR is confirmed MERGED (not before), remove the worktree and branch.
