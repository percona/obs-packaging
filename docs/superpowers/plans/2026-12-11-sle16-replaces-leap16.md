# SLE 16 replaces Leap 16 (SLE packaging, phase 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers-extended-cc:subagent-driven-development (recommended) or superpowers-extended-cc:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `SLE_16` (built against SLE 16.0, no Package Hub) builds everything `openSUSE_Leap_16` builds today, the dependency QA proves the packages install, and `openSUSE_Leap_16` is gone from the tree.

**Architecture:** The repository is declared once in `root/project.yaml` and inherited, so the switch is a rename across project configs and `package.yaml` build maps plus a new `Release:` line. Four build dependencies that Leap 16 took from Package Hub are closed in specs or in `ppg:common:deps:postgis`. `package_installable.py` gets a zypper path that can check one OBS repository on several OS images (SLES 16.0 registered, Leap 16.0 unregistered).

**Tech Stack:** OBS project config, RPM specs, Python 3 (`.github/scripts`, `percona_obs`), pytest, GitHub Actions, docker.

**Spec:** `docs/superpowers/specs/2026-12-07-sle-packaging-design.md`

**Scope:** phase 1 of the spec only. Phase 2 (`SLE_15_SP7` in layers) gets its own plan once phase 1 is merged: each layer's content depends on what the first SLE 15 builds report, and the spec forbids SLE 16 waiting on it.

## Global Constraints

- Repository name is exactly `SLE_16`. Build path, in this order: `common:deps:build` / `SLE_16`, then `${REMOTE_OBS_ORG_INTERCONNECT}SUSE:SLFO:1.2` / `standard`. Nothing else (OBS expands only the last path; `SUSE:SLFO:Products:SLES:16.0` has builds disabled and only paths to `SUSE:SLFO:1.2`). Archs `[x86_64, aarch64]`.
- No `openSUSE:Backports:*` project in any SLE build path. Nothing built here may require a package that only Package Hub ships.
- Release suffix: `Release: <CI_CNT>.<B_CNT>.sles16` in the project config for `SLE_16` (result `3.1.sles16`). Tumbleweed keeps the OBS default.
- EL, Debian and Tumbleweed must not change: every spec edit is inside a `suse_version == 1600` condition; no edit to an existing non-Leap project-config block.
- Specs keep unversioned `llvm-devel clang-devel` on `suse_version >= 1600` (resolves to LLVM 19 on SLE 16). Never pin `llvm19`/`clang19`.
- `root/ppg/releases/**` and `root/tools/releases/**` are not edited by hand (they follow at the next release).
- Project config and `package.yaml` match exact repository names; no generalised matching.
- The SLE subscription code exists only as the GitHub secret `SCC_REGCODE`. It is never written to the tree, a command line, a log or a JSON result.
- After every change under `percona_obs/`: `venv/bin/black percona_obs/` then `venv/bin/pyright` (0 errors). Commits: `git commit -s`, no Claude attribution. No local package builds; OBS builds run from the pull request. Never push or open a pull request without Ricardo's go-ahead; never add the `obs-sync` label.

**User decisions (already made):** SLE 16 built on 16.0 against SLE itself · Leap 16 repository removed, Leap 16 users consume `SLE_16` · Tumbleweed kept · SLE builds on build.opensuse.org only · no Package Hub · CI may use Percona's SLE subscription · release suffix `sles16` · SLE 16 first, SLE 15 SP7 later in layers.

**Facts measured on 2026-12-11** (build.opensuse.org, `_buildinfo` of every package succeeded on `openSUSE_Leap_16` in `common:deps:build`, `ppg:common:deps`, `ppg:common:deps:postgis`, `ppg:staging:18`, `ppg:staging:common:tools`, `tools:staging`; and the binary list of `SUSE:SLFO:1.2`):

| Taken from Package Hub today | Used by | In `SUSE:SLFO:1.2` | Resolution |
|---|---|---|---|
| LLVM/clang 21 | server, every JIT extension, pgbackrest, gdal313 | LLVM 15/17/19, unversioned metas | none needed; drop the `FileProvides` workaround |
| `uuid-devel` (ossp-uuid 1.6.2) | `percona-postgresql` | `libuuid-devel` | spec already configures `--with-uuid=e2fs`: require `libuuid-devel` |
| `pandoc-cli` 3.5 (+ ~150 `ghc-*`) | `percona-pgbouncer` (man pages) | no | take the man pages from the upstream release tarball |
| `cgal-devel` 5.6.1 | `sfcgal` | no (`eigen3-devel`, boost, gmp, mpfr are there) | new header-only `cgal` package in `ppg:common:deps:postgis` |
| armadillo, arpack-ng, cfitsio, freexl, hdf5, netcdf, muparser, shapelib | `gdal313` | no | build the eight libraries in `ppg:common:deps:postgis` (D1, decided) |

`registry.suse.com/bci/bci-base:16.0` ships `container-suseconnect` and can install `suseconnect-ng` from its unregistered `SLE_BCI` repository.

## Deferred decisions

- **D1, GDAL libraries on SLE 16: decided by Ricardo on 2026-12-11.** Build armadillo, arpack-ng, cfitsio, freexl, hdf5, netcdf, muparser and shapelib in `ppg:common:deps:postgis` for `SLE_16`, so GDAL keeps the features the Leap 16 build had. Task 8.
- **D2, subscription secret.** Ricardo adds the repository secret `SCC_REGCODE` (a SLES 16 registration code). Until it exists the SLES 16.0 target reports `no-subscription`; the Leap 16.0 target needs nothing.

## Review Focus

1. A SLES target with no `SCC_REGCODE` must be reported as "could not check", never as passed or skipped (Task 2).
2. The registration code must not reach `docker run` arguments, the Markdown report or the JSON (Task 2).
3. A container that fails after registering must still deregister (Task 2).
4. A package that installs on Leap 16.0 but not on SLES 16.0 must name the target it failed on, and an allowlist entry with `repo: SLE_16` must cover both targets (Task 2).
5. A release moving from `lp160.3.1` (Leap) to `3.1.sles16` must be classified by its counter, not as a packaging change because the tag moved (Task 1).

---

### Task 1: Release counters with the `sles16` suffix

**Goal:** `percona_obs/release_changes.py` is proven to read `3.1.sles16` and to compare it with the old Leap form.

**Files:**
- Modify: `percona_obs/release_changes.py` (module docstring only, unless a test fails)
- Test: `tests/test_release_changes.py`

**Acceptance Criteria:**
- [ ] `split_versrel("8.23.0-3.1.sles16") == ("8.23.0", "3")` and the same for `sles15`
- [ ] `classify_change("8.23.0-lp160.3.1", "8.23.0-3.1.sles16") == "rebuild"`; with counter `4` it is `"packaging"`
- [ ] Docstring names the SLE form next to the EL and deb ones

**Verify:** `venv/bin/pytest tests/test_release_changes.py -q` → all pass

**Steps:**

- [ ] **Step 1:** Add the three cases above to the existing parametrised tables in `tests/test_release_changes.py` (the ones holding `8.23.0-lp160.3.1`).
- [ ] **Step 2:** Run the tests. They are expected to pass with no code change (the counter is the first dot-separated field); if one fails, fix `split_versrel`.
- [ ] **Step 3:** Docstring: add `SLE ``3.1.sles16``` to the list of release forms. Keep the Leap sentence (release mirrors still carry `lp160`).
- [ ] **Step 4:** `venv/bin/black percona_obs/ && venv/bin/pyright`, then commit `release-changes: cover the sles15/sles16 release suffix`.

### Task 2: zypper path in the installability check

**Goal:** `package_installable.py` checks a SUSE repository with zypper, on one or more OS images per repository, registering a SLES image when asked.

**Files:**
- Modify: `.github/scripts/package_installable.py`
- Modify: `docs/package-dependency-qa.md` (section on check 3)
- Test: `tests/test_package_installable.py`

**Interfaces (used by Task 6):**

```python
def is_zypper(repo: str) -> bool            # repo.startswith(("SLE_", "openSUSE_"))
def targets_for(repo: str, entry) -> list   # [{"key", "repo", "name", "image", "register"}]
def run_container(docker, image, script, env, timeout=3600, pass_env=()) -> str
def check_repo(repo, url, image, docker, register=False) -> dict   # result also carries "repo"
```

`installable.images.<repo>` is either an image string (as today: one target, `key == repo`) or a list of `{name, image, register?}` (one target each, `key == "<repo> (<name>)"`).

**Acceptance Criteria:**
- [ ] A string entry behaves exactly as before; result keys for EL and Debian repositories are unchanged
- [ ] A list entry yields one result per target, keyed `SLE_16 (SLES 16.0)`, `SLE_16 (Leap 16.0)`; the report's Repositories column shows those keys
- [ ] Allowlist `repo:` is matched against the OBS repository name (`SLE_16`), so one entry covers every target of it
- [ ] `obs_repo_state` looks for `repodata/repomd.xml` on zypper repositories
- [ ] `register: true` with `SCC_REGCODE` unset → status `no-subscription`, no container started, listed under "Could not check", exit 1 with `--strict`
- [ ] `SCC_REGCODE` is passed as `-e SCC_REGCODE` (name only); its value appears in no argv, report or JSON
- [ ] `ZYPPER_SCRIPT` deregisters in an `EXIT` trap set before registering
- [ ] Live: the Leap 16.0 target reports `ok` with `checked > 0` against today's published Leap 16 repository

**Verify:** `venv/bin/pytest tests/test_package_installable.py -q` → all pass; then the live command in Step 5.

**Steps:**

- [ ] **Step 1: Write the failing tests** (names fixed; follow the monkeypatch style already in the file):

```python
def test_string_image_is_one_target_keyed_by_repo():
    assert pi.targets_for("Debian_12", "img") == [
        {"key": "Debian_12", "repo": "Debian_12", "name": "", "image": "img", "register": False}]

def test_list_of_images_gives_one_target_per_os():
    t = pi.targets_for("SLE_16", [{"name": "SLES 16.0", "image": "a", "register": True},
                                  {"name": "Leap 16.0", "image": "b"}])
    assert [x["key"] for x in t] == ["SLE_16 (SLES 16.0)", "SLE_16 (Leap 16.0)"]
    assert [x["register"] for x in t] == [True, False]

def test_zypper_output_is_parsed():           # "package: foo" + 4-space reason lines + "RESULT ok checked=2"
def test_suse_repository_index_is_repomd(monkeypatch):      # urlopen called with .../repodata/repomd.xml
def test_register_without_regcode_is_could_not_check(monkeypatch):
    # SCC_REGCODE unset, run_container must not be called; status == "no-subscription";
    # main(["--strict", ...]) returns 1 and the report says "Could not check"
def test_regcode_is_passed_by_name_only(monkeypatch):
    # SCC_REGCODE="s3cret"; capture subprocess.run argv: contains "-e", "SCC_REGCODE";
    # "s3cret" in no argv element, not in the report, not in the JSON file
def test_zypper_script_deregisters_on_exit():
    assert pi.ZYPPER_SCRIPT.index("trap") < pi.ZYPPER_SCRIPT.index('suseconnect -r')
    assert "suseconnect -d" in pi.ZYPPER_SCRIPT
def test_allowlist_repo_matches_every_target_of_the_repository():
    # failures under both SLE_16 keys, allowlist repo: SLE_16 -> new == {}
```

- [ ] **Step 2:** Run them: expect failures on missing `targets_for` / `ZYPPER_SCRIPT`.
- [ ] **Step 3: Implement.** `main` flattens `targets_for` over the repositories, pulls each distinct image once, and keys `results` by `target["key"]`. `report_markdown` uses `results[k].get("repo", k)` when calling `allowed`. The container script (exact commands, since tests do not determine them):

```bash
ZYPPER_SCRIPT = r"""
if [ "$REGISTER" = 1 ]; then
  zypper -n -q install suseconnect-ng >/tmp/setup.log 2>&1 ||
    { tail -3 /tmp/setup.log | sed "s/^/REASON /"; echo "RESULT base-setup-failed checked=0"; exit 0; }
  trap 'suseconnect -d >/dev/null 2>&1' EXIT
  suseconnect -r "$SCC_REGCODE" >/tmp/reg.log 2>&1 ||
    { tail -2 /tmp/reg.log | sed -e "s/$SCC_REGCODE/***/g" -e "s/^/REASON /"; echo "RESULT registration-failed checked=0"; exit 0; }
fi
zypper -n -q addrepo --no-gpgcheck "$URL" obs >/tmp/add.log 2>&1 && zypper -n -q refresh >>/tmp/add.log 2>&1 ||
  { tail -3 /tmp/add.log | sed "s/^/REASON /"; echo "RESULT repo-unreachable checked=0"; exit 0; }
zypper -n --no-refresh packages -r obs 2>/dev/null |
  awk -F'|' 'NR>2 && $5 ~ /x86_64|noarch/ {gsub(/ /,"",$3); print $3}' | sort -u > /tmp/pkgs
n=$(wc -l < /tmp/pkgs)
[ "$n" -eq 0 ] && { echo "RESULT no-packages checked=0"; exit 0; }
while read -r p; do
  if ! out=$(zypper -n --no-refresh install --dry-run "$p" 2>&1); then
    echo "package: $p"
    echo "$out" | grep -E "nothing provides|conflicts with|not installable|Problem:" | sed "s/^/    /"
  fi
done < /tmp/pkgs
echo "RESULT ok checked=$n"
"""
```

- [ ] **Step 4:** Tests pass. Update the module docstring and `docs/package-dependency-qa.md`: SUSE row (zypper `install --dry-run` per package; SLES registered with the base product only, Package Hub never enabled; Leap 16.0 checked against the same `SLE_16` repository), the two image forms, and the `no-subscription` / `registration-failed` statuses.
- [ ] **Step 5: Live run** against what is published today (no subscription needed). Temporary config in the scratchpad with `repos: {rpm: [openSUSE_Leap_16], deb: []}` and `installable.images.openSUSE_Leap_16: registry.opensuse.org/opensuse/leap:16.0`:

```bash
python3 .github/scripts/package_installable.py --project isv:percona:ppg:staging:18 \
  --config <scratchpad>/leap16-qa.yaml --json <scratchpad>/leap16-18.json
```

Expected: status `ok`, `checked` near 150. Keep the JSON: its failures are the input of Task 5.
- [ ] **Step 6:** Commit `package-deps: zypper installability check, several OS images per repository`.

### Task 3: `SLE_16` in, `openSUSE_Leap_16` out

**Goal:** The tree declares `SLE_16` and names it everywhere it named `openSUSE_Leap_16`.

**Files:**
- Modify: `root/project.yaml` (repository entry; delete the `FileProvides: /usr/bin/clang clang21` block; add the `Release:` block next to the Debian ones)
- Modify: `root/ppg/staging/16/tde/project.yaml` (repository, `debuginfo`, config condition, and its own copy of the `Release:` lines: it does not inherit the root config)
- Modify: `root/ppg/staging/subprojects.yaml`, `root/ppg/staging/_shared/project.{pre18,post18}.yaml`, `root/ppg/devel/_shared/project.{pre18,post18}.yaml`, `root/tools/staging/project.yaml`
- Modify: every `package.yaml` from `git grep -l openSUSE_Leap_16 -- root ':!root/ppg/releases' ':!root/tools/releases'` (key rename in `build:` maps)
- Modify: `root/ppg/common/deps/curl/package.yaml` only if its description says "SUSE (Leap)"; `.github/copilot-instructions.md` (2 lines)

**Acceptance Criteria:**
- [ ] `git grep -l openSUSE_Leap_16 -- . ':!root/ppg/releases' ':!root/tools/releases' ':!docs/superpowers' ':!docs/versions'` prints nothing
- [ ] `git diff --stat` touches no file under `root/*/releases/`
- [ ] `SLE_16` paths are exactly the two of Global Constraints; in `staging/16/tde` the last path is `SUSE:SLFO:1.2` / `standard`
- [ ] `Release: <CI_CNT>.<B_CNT>.sles16` under `%if "%_repository" == "SLE_16"` in the root config and in the tde copy
- [ ] The number of `SLE_16` occurrences equals the previous number of `openSUSE_Leap_16` occurrences minus the deleted `FileProvides` condition, plus the two `Release` conditions
- [ ] `venv/bin/pytest -q` passes; `./percona-obs project verify --offline` reports no error (worktrees have no `.profile/`: symlink the main checkout's for the run, remove it after)

**Verify:** the `git grep` above → empty; `venv/bin/pytest -q` → pass

**Steps:**

- [ ] **Step 1:** Record `git grep -c openSUSE_Leap_16 -- root ':!root/ppg/releases' ':!root/tools/releases' | awk -F: '{s+=$2} END{print s}'`.
- [ ] **Step 2:** Replace the string in the files listed (a scripted replace limited to that `git grep -l` list is fine), then hand-edit `root/project.yaml` and the tde file for the path, `FileProvides` and `Release` changes. Fix comments that say "Leap" where they now describe SLE 16; a comment explaining a Backports workaround goes with the workaround.
- [ ] **Step 3:** Run the acceptance checks; commit `SLE_16 replaces openSUSE_Leap_16 (built against SUSE:SLFO:1.2, no Package Hub)`.

### Task 4: Close the Package Hub build gap

**Goal:** No package needs a Package Hub build dependency on `SLE_16`.

**Files:**
- Modify: `root/ppg/staging/{14,15,16,17,18,19}/percona-postgresql/rpm/percona-postgresql.spec` and `root/ppg/staging/16/extras/percona-postgresql/rpm/percona-postgresql.spec` (devel links to staging)
- Modify: `root/ppg/staging/common/tools/percona-pgbouncer/rpm/percona-pgbouncer.spec`, `.../obs/_service`
- Create: `root/ppg/common/deps/postgis/cgal/{package.yaml,rpm/cgal.spec,obs/_service}`
- Modify: `root/ppg/common/deps/postgis/sfcgal/rpm/sfcgal.spec` only if the CGAL package name differs

**Acceptance Criteria:**
- [ ] `percona-postgresql`: `BuildRequires: libuuid-devel` when `suse_version == 1600`; Tumbleweed and 1500 still get `uuid-devel`; `--with-uuid=e2fs` untouched
- [ ] `percona-pgbouncer`: no `pandoc` build requirement when `suse_version == 1600`; `%{_mandir}/man1` and `man5` pages still packaged, taken from the upstream release tarball `https://www.pgbouncer.org/downloads/files/<version>/pgbouncer-<version>.tar.gz` fetched by a `download_url` service (pattern: `root/common/containers/ubi8/llvm/obs/_service`) keyed on `PGBOUNCER_VERSION`; other distributions still run pandoc
- [ ] `cgal`: header-only, version 5.6.x or newer 5.x/6.x accepted by `sfcgal` (`>= 5.6`), binary package `libcgal-devel` (what `sfcgal.spec` requires on SUSE), `build:` true only on `SLE_16`, spec ported from openSUSE:Factory `cgal` with the source reference in the header
- [ ] `git grep -nE 'llvm19|clang19|llvm21|clang21' -- 'root/**/*.spec' ':!root/ppg/releases' ':!root/tools/releases'` shows no line inside a `suse_version == 1600` / `>= 1600` condition
- [ ] No edit outside a `suse_version == 1600` condition, apart from the new `cgal` directory

**Verify:** `venv/bin/pytest -q` → pass; `./percona-obs project verify --offline` → no error. Build proof is Task 7.

**Steps:**

- [ ] **Step 1:** `percona-postgresql` specs: change the `%if 0%{?suse_version} >= 1500` around `uuid-devel` so 1600 takes the `libuuid-devel` branch. Same edit in all seven files.
- [ ] **Step 2:** `percona-pgbouncer`: add the release tarball as a second source through `download_url`; on 1600 copy `doc/pgbouncer.1` and `doc/pgbouncer.5` from it into the build tree before `make` so the doc rule finds them up to date, and make the `pandoc` requirement conditional.
- [ ] **Step 3:** `cgal`: create the package as described; add it to nothing else (it is found through the `ppg:common:deps:postgis` path that `sfcgal` already builds in).
- [ ] **Step 4:** One commit per package: `percona-postgresql: libuuid-devel on SLE 16`, `percona-pgbouncer: man pages from the release tarball on SLE 16`, `ppg:common:deps:postgis/cgal: CGAL headers for SLE 16`.

### Task 5: Fix what does not install

**Goal:** Every finding of Task 2's live run, and the spec's three install suspects, is fixed in the spec or shown not to be a problem.

**Files:**
- Modify: `root/ppg/staging/_shared/percona-ppg-server-ha/rpm/ppg-server-ha.spec` (`Requires: python3-etcd`)
- Modify: `root/ppg/staging/_shared/percona-pg_oidc_validator/rpm/*.spec` (`Requires: libcurl`, `openssl-libs`)
- Modify: `root/ppg/staging/_shared/percona-postgresql-common/rpm/percona-postgresql-common.spec` (systemd units only under `%{?rhel}`, `useradd -n`)
- Modify: any other spec named in `<scratchpad>/leap16-18.json`

**Acceptance Criteria:**
- [ ] For each package failing in `leap16-18.json`: a spec change inside a SUSE condition that removes the cause, using the names SLE 16 ships (`python313-etcd`, `libcurl4`, `libopenssl3`), or a note in the commit message saying why the finding is not real
- [ ] The three suspects are each either fixed or recorded as "installs" with the dry-run line that shows it
- [ ] `useradd -n` (a Red Hat option) is not run on SUSE
- [ ] No allowlist entry is added for a bug

**Verify:** `venv/bin/pytest -q` → pass. Install proof is Task 7 (re-run of the check on the pull request's repositories).

**Steps:**

- [ ] **Step 1:** List failures: `python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); [print(p, w) for r in d.values() for p, w in r["failures"].items()]' <scratchpad>/leap16-18.json`. Repeat the live run for majors 14 and 19 (oldest and newest; their package sets differ most).
- [ ] **Step 2:** Fix each cause in the owning spec, SUSE-conditional. One commit per package, subject `<package>: <what> on SUSE`.

### Task 6: Dependency QA covers `SLE_16`

**Goal:** The nightly "Package deps" job checks `SLE_16` in all four checks, on SLES 16.0 and Leap 16.0.

**Files:**
- Modify: `.github/package-deps-qa.yaml` (`repos.rpm`, `installable.images`, header comment that calls openSUSE out of scope)
- Modify: `.github/workflows/obs-nightly-qa.yml` (step 3 only: `env: SCC_REGCODE: ${{ secrets.SCC_REGCODE }}`)
- Test: `tests/test_package_installable.py::test_every_configured_repository_has_an_image`

**Acceptance Criteria:**
- [ ] `repos.rpm: [RockyLinux_8, RockyLinux_9, RockyLinux_10, SLE_16]`
- [ ] `installable.images.SLE_16` is the two-target list: `SLES 16.0` → `registry.suse.com/bci/bci-base:16.0`, `register: true`; `Leap 16.0` → `registry.opensuse.org/opensuse/leap:16.0`
- [ ] The secret is set as `env` on the installable step only, never interpolated into `run:`
- [ ] `parity.pairs` unchanged (no SUSE pair: parity compares one RPM flavour with Debian)
- [ ] Server-dependency and epoch checks run on `SLE_16` without crashing on unpublished or SUSE-named packages (`python313-*`): run both scripts against `--project isv:percona:ppg:staging:18` with `repos.rpm` temporarily pointing at `openSUSE_Leap_16`; findings are fixed in Task 5's style or allow-listed with a reason only if intended
- [ ] The existing "every configured repository has an image" test accepts the list form

**Verify:** `venv/bin/pytest tests/test_package_installable.py tests/test_package_server_dep.py tests/test_package_epoch_deps.py -q` → pass

**Steps:**

- [ ] **Step 1:** Edit the config and the workflow; adapt the image test to both entry forms.
- [ ] **Step 2:** Run the two other checks against the Leap 16 repository as described; act on findings.
- [ ] **Step 3:** Commit `package-deps: check SLE_16 on SLES 16.0 and Leap 16.0`.

### Task 7: Build on OBS, compare with Leap 16, finish

**Goal:** Phase 1 acceptance from the spec is met on build.opensuse.org and the pull request is ready to merge.

**Files:**
- Modify: whatever specs/configs the OBS results require (same rules as Tasks 4 and 5)
- Modify: `docs/versions/*.md` only through their generator

**Acceptance Criteria:**
- [ ] Ricardo has approved the push and the pull request; he adds `obs-sync`
- [ ] In the pull request's branch projects, every package that is `succeeded` on `openSUSE_Leap_16` in the production project is `succeeded` on `SLE_16`, x86_64 and aarch64, for `common:deps:build`, `ppg:common:deps`, `ppg:common:deps:postgis`, `ppg:devel:14`–`19`, `ppg:staging:14`–`19`, `ppg:staging:16:tde`, `ppg:staging:common:tools`, `tools:staging`
- [ ] `_buildinfo` of `percona-postgresql`, `percona-pgbouncer`, `sfcgal`, `gdal313`, `gpsbabel`, the eight Task 8 packages and `percona-postgis` on `SLE_16` lists no `bdep` with `project="openSUSE:Backports…"`
- [ ] Built RPMs are named `…-<n>.<m>.sles16.<arch>.rpm`
- [ ] `package_installable.py --repos SLE_16` on the branch staging projects: Leap 16.0 target `ok` with no new failure; SLES 16.0 target the same once `SCC_REGCODE` exists (D2), otherwise reported open in the hand-over
- [ ] EL, Debian and Tumbleweed result counts in the branch projects equal production's
- [ ] After merge: the `openSUSE_Leap_16` repository is gone from the project metas, and regenerated `docs/versions/*` show `zypper addrepo` lines for `SLE_16`

**Verify:** the comparison script of Step 2 prints `0 missing` per project and architecture.

**Steps:**

- [ ] **Step 1:** Ask Ricardo for the go-ahead; push `sle-packaging` to the `percona` remote; open the pull request (no labels).
- [ ] **Step 2:** When the build settles, compare per project and arch: packages `succeeded` in `/build/<prod project>/_result?repository=openSUSE_Leap_16&arch=<arch>` minus packages `succeeded` in `/build/<branch project>/_result?repository=SLE_16&arch=<arch>` (`osc api`, read-only). Print the missing ones with their state and, for `unresolvable`, the detail text.
- [ ] **Step 3:** Fix, commit per package, push; repeat Step 2 until `0 missing`. An unresolvable that names a Package Hub-only package is resolved as in Task 4 (use what SLE ships, or build it in a dependency project with `build:` true only on `SLE_16`), never by adding a Backports path.
- [ ] **Step 4:** Run the installability check on the branch repositories; fix findings as in Task 5.
- [ ] **Step 5:** Hand over: results table, anything still open (D2), and the consequence the spec asks to accept (Leap 16 repositories disappear from each release unit at its next release).

### Task 8: GDAL's Package Hub libraries for SLE 16 (runs after Task 4, before Task 5)

**Goal:** `ppg:common:deps:postgis` builds, on `SLE_16` only, the eight libraries `gdal313` took from Package Hub, so GDAL needs no spec change to keep its features.

**Files:**
- Create: `root/ppg/common/deps/postgis/{armadillo,arpack-ng,cfitsio,freexl,hdf5,netcdf,muparser,shapelib}/{package.yaml,rpm/<name>.spec,obs/_service}`
- Modify: `root/ppg/common/deps/postgis/gdal313/rpm/*.spec` only where a `suse_version == 1600` requirement names a package the new specs do not produce

**Acceptance Criteria:**
- [ ] Each of the eight packages follows the layout of an existing package in `root/ppg/common/deps/postgis/` (take `qhull` or `libgeotiff17` as the model for `package.yaml` and `obs/_service`)
- [ ] `build:` is `false` for every repository of `root/project.yaml` except `SLE_16`
- [ ] Specs are ported from openSUSE:Factory (or the `openSUSE:Backports:SLE-16.0` package Leap 16 used), source named in the spec header; versions at least those measured on 2026-12-11: armadillo 14.0.1, hdf5 1.14.6, netcdf 4.9.2; the others at the Backports SLE-16.0 version or newer
- [ ] The binary package names satisfy every `suse_version == 1600` / `>= 1600` `BuildRequires` and `Requires` of `gdal313` as written today (`armadillo-devel`, `arpack-ng-devel`, `cfitsio-devel`, `freexl-devel`, `hdf5`, `hdf5-devel`, `netcdf-devel >= 4.7`, `muparser-devel`, `libmuparser2_3_4`, `libshp-devel`), listed one by one in the report against the spec that provides each
- [ ] hdf5 and netcdf are the serial flavour only: no MPI/HPC flavours, no `lua-lmod`/`hpc` macros dependency; every `BuildRequires` of the eight specs exists in `SUSE:SLFO:1.2` or in this tree (check against `/tmp/claude-1000/s/528309269537/scratchpad/slfo.names`, the binary list of `SUSE:SLFO:1.2`), and a missing one is reported, not papered over
- [ ] Build order needs no cycle: arpack-ng before armadillo; hdf5 before netcdf

**Verify:** `venv/bin/pytest -q` → pass; `./percona-obs project verify --offline` → no error. Build proof is Task 7.

**Steps:**

- [ ] **Step 1:** Fetch each source package read-only with `osc -A https://api.opensuse.org api /source/openSUSE:Factory/<name>` (file list, then the spec); record project and revision.
- [ ] **Step 2:** Port each spec, trimming flavours and anything needing a package SLE 16 lacks; write `package.yaml` and `obs/_service` after the model package.
- [ ] **Step 3:** Check every `BuildRequires` name against `slfo.names` and the tree; fix or report.
- [ ] **Step 4:** One commit per package: `ppg:common:deps:postgis/<name>: <Name> <version> for SLE 16`.

### Task 9: gpsbabel for SLE 16 (decided by Ricardo on 2026-12-11; runs before Task 7)

**Goal:** `gdal313` keeps its `gpsbabel` requirement on SLE 16 because `ppg:common:deps:postgis` builds gpsbabel there and staging publishes it.

**Files:**
- Create: `root/ppg/common/deps/postgis/gpsbabel/{package.yaml,rpm/gpsbabel.spec,obs/_service}`
- Create: `root/ppg/staging/_shared/gpsbabel/{package.yaml,obs/_aggregate}` and links `root/ppg/staging/{14,15,16,17,18,19}/gpsbabel`
- Modify: `root/ppg/common/deps/postgis/gdal313/rpm/gdal313.spec` (remove the `suse_version != 1600` guards around `Requires: gpsbabel` added by commit 6dfbd1d9)

**Acceptance Criteria:**
- [ ] `gpsbabel` builds only on `SLE_16`; command-line tool only (no GUI front end, no Qt WebEngine); ported from `openSUSE:Backports:SLE-16.0` (the package Leap 16 users got), origin in the spec header
- [ ] Every `BuildRequires` and `Requires` is in `SUSE:SLFO:1.2` or built in this tree; the binary package is named `gpsbabel`
- [ ] `gdal313.spec` requires `gpsbabel` on every distribution again; its diff against the state before 6dfbd1d9 is empty for those lines
- [ ] `gpsbabel` is aggregated into staging 14–19 on `SLE_16`, like the seven libraries of Task 8
- [ ] Runtime libraries gpsbabel needs on SLE 16 are in `SUSE:SLFO:1.2` (listed in the report)

**Verify:** `venv/bin/pytest -q` → pass; `project verify --offline` → no error. Build and install proof is Task 7.

**Steps:**

- [ ] **Step 1:** Read the Backports SLE-16.0 `gpsbabel` spec; drop the GUI sub-package and whatever needs Qt WebEngine or a package missing from SLFO.
- [ ] **Step 2:** Create the package and the aggregate; restore the gdal313 requirement.
- [ ] **Step 3:** Commits: `ppg:common:deps:postgis/gpsbabel: GPSBabel <version> for SLE 16`, `gdal313: require gpsbabel on SLE 16 again (built in ppg:common:deps:postgis)`, `staging: aggregate gpsbabel on SLE_16`.
