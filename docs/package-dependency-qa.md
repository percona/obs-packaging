# Package dependency QA

Every night, before the Jenkins tests even matter, we ask four simple
questions about the packages in each staging project
(`ppg:staging:14` … `ppg:staging:19`):

1. **Do the RPM and the Debian package ask for the same things?**
2. **Does every extension ask for the PostgreSQL server it belongs to?**
3. **Can every package actually be installed on every OS we check?**
4. **Does every versioned dependency on our packages include the epoch?**

A "no" to any of them is almost always a packaging mistake that a customer
would hit on the very first `dnf install` or `apt install`.

## Why we need this

Our Jenkins tests install packages *by name* and then test them. They never
look at what a package *declares* it needs. So these bugs slipped through:

| Bug we found (Nov 2026) | Question that catches it |
|---|---|
| The PG 17 RPM server required pg_tde, the Debian one did not | 1 |
| `percona-pg-tde17` installs on a machine with no PostgreSQL server (both formats) | 2 |
| `percona-pgaudit17-llvmjit` cannot be installed on any EL version (a missing `Epoch` in its Requires) | 3 |
| `percona-patroni-consul` cannot be installed on any EL version (needs `consul`, which no repository has) | 3 |
| A customer installed `percona-postgis35_18` (built against 18.7.1) next to an 18.6 server and it failed to load (`undefined symbol`): its `Requires: percona-postgresql18-libs >= 18.7.1` has no epoch, so `1:18.6` satisfies it | 4 |
| `percona-ppg-server14`…`18` require `percona-pgaudit<N> >= <server version>`, but pgaudit has its own version (18.1). It only installs because the epoch is missing | 4 |

## How it works

Every package repository publishes an **index**: a list of all its packages
and, for each one, what it needs (RPM: `Requires`/`Recommends`; Debian:
`Depends`/`Recommends`). Checks 1 and 2 only read these indexes. Check 3 also
starts small throw-away containers. Nothing is installed anywhere for real.

### 1. RPM vs Debian parity

The same product is packaged twice: once as RPM (`rpm/*.spec`) and once for
Debian (`debian/control`). When someone changes one file, they can forget the
other.

For each package, we list which *other Percona packages* it depends on, in
the RPM repository and in the Debian repository, and compare the two lists.
Names are compared after removing the differences between the formats
(`percona-pg_tde17` and `percona-pg-tde17` both become `perconapgtde`).

We compare several pairs (Rocky 8/9/10 against Debian 12, and Rocky 9 against
Debian 13 and Ubuntu 22.04/24.04/26.04). The report says where each
difference was seen: in **all** pairs means the two formats differ; in only
one pair means one distribution differs.

### 2. Every extension depends on its server

An extension (pg_tde, pgaudit, PostGIS, pg_stat_monitor, …) is useless
without the server, and must belong to the server of the same major. So every
extension package must depend on:

- RPM: `percona-postgresql<major>-server`
- Debian: `percona-postgresql-<major>` (or `postgresql-<major>`, which it provides)

It may do so indirectly. For example, the PostGIS tiger geocoder depends on
PostGIS, which depends on the server, and that is fine. Depending only on
`libpq` does not count, because the operating system's own libpq also
provides it.

Which packages are "extensions"? Packages whose name contains the major as a
number of its own (`percona-pg_tde17`, `percona-postgresql-17-pgaudit`),
except client tools, documentation, headers, libraries and debug symbols. The
list of exceptions is in the config file.

This check finds bugs that check 1 cannot. When *both* formats forget the
server, they still agree with each other.

### 3. Every package installs

For every OS in the `repos:` list of `.github/package-deps-qa.yaml`, we
start a clean container of that OS, add our OBS repository,
and ask the package manager: "could you install this package?" We do this for
every package in the repository.

- **Rocky Linux 8/9/10:** `dnf repoclosure`, with EPEL and CRB/PowerTools
  enabled, because our install docs ask for them.
  We also run it once *without* EPEL/CRB. Packages that only fail then are
  listed as information ("needs EPEL/CRB") so that we keep the install docs
  right. They are not failures.
- **Debian 12/13, Ubuntu 22.04/24.04/26.04:** `apt-get install --simulate`
  for every package.
- **SUSE (`SLE_*`, `openSUSE_*`):** `zypper install --dry-run` for every
  package. A SLES image is registered with the base product only (the
  registration code comes from `SCC_REGCODE`, passed to the container by name,
  and the container deregisters on exit); Package Hub is never enabled. Leap
  16.0 is checked against the same `SLE_16` repository. The SLES target needs
  the repository secret `SCC_REGCODE` (SUSE subscription code); without it
  that target reports "could not check". The SLES target is not in the config
  yet (it waits for the SUSE side of QA and the secret): today only Leap 16.0
  is checked for `SLE_16`.
  `SLE_15_SP7` (SLE 15 SP7) is not checked here: installation of the SLE 15
  packages is tested in the Jenkins CI instead. Leaving it out also skips the
  parity, server-dependency and epoch checks for that repository.

`installable.images.<repository>` in the config is either an image, or a list
of `{name, image, register?}` with one entry per OS image. A list gives one
result per image, shown as `SLE_16 (SLES 16.0)`; an allowlist entry's `repo:`
is the OBS repository name (`SLE_16`) and covers all of them.

Besides `ok`, a target can end as `no-subscription` (`register: true` but
`SCC_REGCODE` is not set; no container is started) or `registration-failed`.
Both are "could not check", a failure with `--strict`.

### 4. Versioned dependencies include the epoch

All our server packages have an epoch (RPM: `1`, Debian: `2` or `3`). The
package managers compare the epoch first, and a dependency without one means
epoch 0. So `Requires: percona-postgresql18-libs >= 18.7` is read as
`>= 0:18.7`, and every `1:…` version, `1:18.6` included, satisfies it. The
minimum version is simply not checked. An exact or upper bound (`=`, `<=`,
`<`) without the epoch can never be met.

We read the repository indexes only (no containers, about a minute). For every
versioned dependency without an epoch, on a package of the same repository
that has one, the result is:

- **Bug:** the version check does not work. Fix: write the epoch, e.g.
  `>= 1:%{pgminorversion}` (RPM) or `(>= 2:18.7)` (Debian).
- **Wrong version:** the required version is higher than every version of the
  target (`percona-pgaudit18 >= 18.6`, while pgaudit is `18.1`). It installs
  only *because* the epoch is missing. Adding the epoch alone would break the
  install, so the version must be fixed too.
- Not reported: minimums below the whole line, such as Debian's automatic
  `libpq5 (>= 9.0~)`. They change nothing.

The same dependency line on several OSes, architectures or releases is shown
once, with the list of repositories. The summary starts with a table "What to
fix, by source package", which is usually what the build team needs.

## When it runs

It runs as part of **OBS Nightly QA**, in the job
**`Package deps / ppg:staging:<major>`**. There is one job per major, and it
follows the same schedule as the rest of the nightly (Monday PG 14 …
Saturday PG 19; a manual run with `all` checks every major). It needs no
Jenkins and no OBS login. It takes about 30 minutes per major, mostly for
check 3.

## How to read the result

Open the job and look at its **Summary**. There is one section per check:

- **1.** A table of differences: *package* requires *dependency*, declared in
  one format and missing in the other, and in which repository pairs.
- **2.** A table of extensions that do not depend on the server, and in which
  repositories.
- **3.** A table of packages that cannot be installed, with what is missing.
  Below it is the "needs EPEL/CRB" list, collapsed.
- **4.** "What to fix, by source package", then the bugs and the wrong
  versions, one row per dependency line.

The raw results (JSON) are attached to the run as the `package-deps-<major>`
artifact.

## Strict mode

The job is **strict**: the repository variable `PACKAGE_DEPS_STRICT` is
`true`, so a finding that is not allowlisted makes the job red. It was
report-only until every finding was fixed or allowlisted (December 2026).

What makes the job red:

- a finding that is not in the check's `allowed:` list;
- check 3: a repository it **could not check** (repository unreachable, image
  pull or container failed). Re-run the job; if it stays red, look at the
  reason in the summary;
- in both modes, a check that **checked nothing**, for example no repository
  could be read, or the server package is missing from every repository. That
  is a broken run, not a pass, and the summary says "Nothing was checked".

A red job also means Nightly QA runs the full Jenkins QA for that major again
the next time its day comes round, because it skips a major only when nothing
changed since its last *successful* run. So fix or allowlist a finding
promptly.

To go back to report-only (findings in the summary, job green), set
`PACKAGE_DEPS_STRICT` to `false` or delete it.

## What to do with a finding

1. **Is it a real bug?** In most cases yes. File a ticket for the build team,
   and paste the row from the summary. Don't allowlist it: once the job is
   strict, red is the reminder until the fix reaches OBS.
2. **Is it intended?** For example, Debian packages depend on
   `postgresql-common` and RPM packages do not, by design. Add an entry under
   that check's `allowed:` list in `.github/package-deps-qa.yaml`, **with a
   reason**. Never allowlist a bug just to make the job green.
3. **Not checked?** The summary lists each repository it could not check,
   with the reason. "Not published" or "no … package in the repository" means
   the project does not build that for this OS (for example, no Debian 12 for
   PG 16 tde). That is fine. "Could not check" means the container or the
   download failed. Re-run the job.

## Run it yourself

You need Python 3 with `pyyaml`. For check 3 you also need Docker.

```bash
P=isv:percona:ppg:staging:17
python3 .github/scripts/package_dep_parity.py  --project $P     # 1, about a minute
python3 .github/scripts/package_server_dep.py  --project $P     # 2, about a minute
python3 .github/scripts/package_installable.py --project $P     # 3, about 30 minutes
python3 .github/scripts/package_epoch_deps.py  --project $P     # 4, about a minute
```

Each one prints the same report that the nightly job shows. The exit code
is 0, or 2 when it checked nothing. Add `--strict` to get exit code 1 on
findings, and `--repos RockyLinux_9,Debian_12` (for check 3) to try fewer
OSes.

## Limits

- Only amd64 is checked. arm64 packages usually have the same dependencies,
  but this is not checked.
- Check 1 only compares dependencies on packages from the *same* OBS
  repository. Dependencies on OS packages, such as `python3-cdiff`, are not
  compared. Check 3 still catches them when they cannot be installed.
- UBI repositories (container images) and openSUSE Tumbleweed are not checked.

## Files

| File | What it is |
|---|---|
| `.github/package-deps-qa.yaml` | OS lists, exceptions and the allowlists (with reasons) |
| `.github/scripts/package_dep_parity.py` | Check 1 |
| `.github/scripts/package_server_dep.py` | Check 2 |
| `.github/scripts/package_installable.py` | Check 3 |
| `.github/scripts/package_epoch_deps.py` | Check 4 |
| `.github/workflows/obs-nightly-qa.yml` | The `package-deps` job |
| `tests/test_package_*.py` | Unit tests, built from the real bugs above |
