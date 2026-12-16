# SLE 15 SP7 and SLE 16 build targets (packaging) — design

Date: 2026-12-07. Status: approved 2026-12-11.

This is part 1 of 3 of "official SLES support for Percona Distribution for
PostgreSQL". Part 2 (QA, `ppg-testing`) and part 3 (release, `obs-sync`) get
their own designs. Part 3 is blocked on zypper support in `percona-release` and
an agreed SUSE layout on repo.percona.com, both owned outside these repos.

## Intent

SLES is still widely used, SLE 15 in particular, and PPG has no official
packages for it. Today this repo builds `openSUSE_Tumbleweed` and
`openSUSE_Leap_16` at every tier, but nothing for SLE, and nothing proves the
SUSE packages install. This design makes SLE 15 SP7 and SLE 16 real build
targets whose packages are shown to install, so QA and release can build on
them.

## Decisions (made by Ricardo)

- Official targets: **SLE 15 SP7** and **SLE 16**, built against SLE itself.
- **SLE 16 builds against 16.0**, so packages install on later 16 minors.
- **Leap 16 is replaced** by SLE 16: the `openSUSE_Leap_16` repository goes away.
  No Leap packages are built. Leap 16 stays supported through the SLE 16
  packages, which are compatible with it: `percona-release` on a Leap 16 host
  enables the SLE 16 repositories.
- **Tumbleweed is kept.**
- SLE builds run on **build.opensuse.org only**. The labs instance does not
  build them.
- Approach: SLE 16 first, then port SLE 15 SP7 in layers (see Approaches).
- First official release goes through `percona-release` (part 3 waits for it).
- **No Package Hub.** Packages are built and must install assuming the user
  has no Package Hub access. Anything SLE itself lacks is built by us.
- CI may use Percona's SLE subscription for the installability check.
- **Release suffix `sles15` / `sles16`:** the SLE repositories append it to
  the RPM release through the project config, as the Debian codenames are
  appended, so the two builds of a package differ in file name and version and
  a host migrating from 15 to 16 picks up the 16 build. PGDG does the same
  (currently with the minor: `sles15.7`, `sles16.0`).
  `percona_obs/release_changes.py` parses release counters and must keep
  working. Tumbleweed keeps the OBS default.
- A partly ported `SLE_15_SP7` repository **may be public**: it is published
  and released like any other repository while phase 2 is in progress.

## Calls made while writing this (mine, correct them if wrong)

- **Repository names:** `SLE_16` and `SLE_15_SP7`. `percona_obs/cmd_project.py`
  already treats the `SLE_` prefix as a zypper repository. `SLE_16` follows the
  "one repository per major, built on the oldest minor" precedent of the EL
  repositories.
- **Allowed SLE modules at install time:** the modules included in a normal
  SLES subscription (Basesystem, Server Applications, Python 3, Legacy, Web and
  Scripting). Development Tools is build-only. The docs list the modules users
  must enable. (Ricardo ruled out Package Hub; the module list is my reading of
  that.)
- **Gate between layers:** a layer is done when its packages build on both
  architectures in the pull request and, after merge, the nightly dependency QA
  reports them installable. One pull request per layer. Adding a SLE repository
  to `repos.rpm` also puts it under the server-dependency and epoch checks;
  their findings must be fixed or allow-listed with a reason, as for EL.
- **Tumbleweed keeps its current status:** built, debuginfo on, not part of any
  installability check, not an official target.
- **Scope of packages:** whatever `openSUSE_Leap_16` builds today, same
  PostgreSQL majors (14–19), x86_64 and aarch64. Extras, pgAdmin, tarballs and
  containers stay off on SUSE.
- **No generalisation of repository-name matching.** Project config and
  `package.yaml` keep matching exact repository names.

## Goals

1. `SLE_16` builds everything `openSUSE_Leap_16` builds today, in deps, devel
   and staging, on x86_64 and aarch64.
2. `openSUSE_Leap_16` is removed from the tree.
3. `SLE_15_SP7` builds the same package set, reached in layers.
   (For both targets, "the same set" includes whatever must newly be built in
   the dependency projects because Package Hub is not available.)
4. The package-dependency QA in this repo (`.github/package-deps-qa.yaml`,
   `.github/scripts/package_installable.py`) checks that every SLE package
   installs, for each layer as it lands.
5. Generated docs (`docs/versions/*`) show `zypper addrepo` lines for the SLE
   repositories instead of Leap.

## Non-goals

- QA platforms in the nightly/PR/release QA lanes (`PLATFORMS` lists). They
  need `ppg-testing` support first: part 2.
- Publishing to repo.percona.com, `percona-release`: part 3.
- SLE 15 service packs older than SP7, Leap 15, other architectures.
- Building SLE repositories on the labs instance.

## Anti-goals

- An EL, Debian or Tumbleweed build changing behaviour because of this work.
- SLE 16 being held back by SLE 15 porting.
- A package that builds on SLE but cannot be installed on a registered SLES
  host that has only the allowed modules and no Package Hub.
- A Package Hub (`openSUSE:Backports:*`) project anywhere in a SLE build path.

## Constraints and facts

Verified by reading the tree and by `osc meta prj` on build.opensuse.org on
2026-12-07:

- Base projects exist on build.opensuse.org:
  - SLE 15 SP7: `SUSE:SLE-15-SP7:Update` (repository `standard`, which chains
    the module repositories) and `SUSE:SLE-15-SP7:GA`. Package Hub:
    `openSUSE:Backports:SLE-15-SP7` (and `:Update`).
  - SLE 16.0: `SUSE:SLFO:1.2` (repository `standard`, "the base for openSUSE
    16.0 and SLES 16.0") and `SUSE:SLFO:Products:SLES:16.0`. Package Hub:
    `openSUSE:Backports:SLE-16.0`. `openSUSE:Leap:16.0` itself paths to
    `SUSE:SLFO:1.2`.
- Repositories are declared once in `root/project.yaml` and inherited by devel
  and staging. External projects are written with the
  `${REMOTE_OBS_ORG_INTERCONNECT}` prefix.
- The labs profile's slice keeps only `UBI_*`, `ubi*` and `images`, so new SLE
  repositories are already out of slice there. Nothing to change for labs.
- `openSUSE_Leap_16` is named in 49 `package.yaml` files, in project config
  blocks in `root/project.yaml`, `root/ppg/staging/subprojects.yaml`,
  `_shared/project.pre18.yaml` / `project.post18.yaml` (devel and staging),
  `staging/16/tde/project.yaml`, and in the mirrored
  `root/ppg/releases/**/project.yaml` files.
- Specs key on `suse_version` (1500, 1600, >1600), never on `sle_version` or
  `is_opensuse`. The 1600 branches are exercised by Leap 16 today. The 1500
  branches are inherited from PGDG and have never been built here.
- The Leap 16 project config has one Leap-specific workaround (`FileProvides:
  /usr/bin/clang clang21`, caused by Backports shadowing the SLFO compilers).
  Without Backports in the path this workaround should not be needed on
  `SLE_16`; confirm and drop it.
- `openSUSE:Leap:16.0` is SLFO plus Backports. Leap 16 builds here may
  therefore rely on Backports packages (LLVM 21 is one) that `SLE_16` will not
  see. Phase 1 is a rename plus closing that gap, not a pure rename.
- `package_installable.py` treats anything that is not EL as Debian
  (`is_el()`), and has no SUSE images.
- Known install suspects on SUSE, unproven either way: `pg_oidc_validator`
  (`Requires: libcurl`, `openssl-libs`), `percona-ppg-server-ha`
  (`Requires: python3-etcd` while the SUSE package is `python313-etcd`),
  `percona-postgresql-common` (systemd units packaged only under `%{?rhel}`,
  `useradd -n`).

## Approaches

1. **SLE 16 first, then SLE 15 SP7 in layers — chosen.** SLE 16 is close to a
   rename of the Leap 16 target and can reach QA early. SLE 15 SP7 is real
   porting; enabling it layer by layer keeps each step buildable and the
   failures triageable.
2. **Both targets at once.** Fewest steps, but SLE 16 waits on the slowest
   SLE 15 package and the first build is a wall of failures.
3. **Generalise repository matching first** (match on distro version instead
   of repository name). Cleaner for future minors, but a refactor ahead of
   knowing what SLE 15 needs, and unproven in OBS project config.

Ricardo picked 1.

## Design

### Phase 1 — SLE 16 replaces Leap 16

- Add `SLE_16` to `root/project.yaml`: `common:deps:build`, then SLE 16.0, and
  nothing else; archs `[x86_64, aarch64]`.
- For every build or runtime dependency that Leap 16 got from Backports, either
  switch to what SLE 16 ships or build it in the dependency projects
  (`common:deps:build`, `ppg:common:deps`, `ppg:common:deps:postgis`), enabling
  packages there that are `build: false` on SUSE today where that is enough.
- Everywhere `openSUSE_Leap_16` is named (project config conditionals,
  `debuginfo`, `build:` maps in `package.yaml`, docs, copilot instructions),
  name `SLE_16` instead, then delete the `openSUSE_Leap_16` repository.
- Re-evaluate the Leap-specific config (`FileProvides` for clang, the curl
  package description that says "SUSE (Leap)") against the SLE path; keep only
  what SLE 16 needs.
- Fix whatever fails to build or install on SLE 16, including the three install
  suspects above.
- Extend the dependency QA: add `SLE_16` to `repos:` in
  `.github/package-deps-qa.yaml`, and give `package_installable.py` a zypper
  path that installs on a SLES 16 system registered with Percona's SLE
  subscription (credentials as a CI secret), with only the allowed modules and
  no Package Hub.
- Release projects: the mirrored `root/ppg/releases/**/project.yaml` pick up
  the repository change through the normal release flow, not by hand.

**Consequence to accept:** when a release unit is next released, its Leap 16
repository disappears from the public download area and existing Leap 16 users'
`zypper` repositories stop resolving. The SLE 16 repository is the replacement.
Leap 16 users switch to the SLE 16 repository.

Because Leap 16 is a supported way to consume the SLE 16 packages, the
installability check also installs the `SLE_16` packages on a Leap 16.0 image
(my call; it needs no subscription).

### Phase 2 — SLE 15 SP7 in layers

Add `SLE_15_SP7` to `root/project.yaml` (SLE 15 SP7 with updates, no Package
Hub), with **every package `build: false` on it** to start. The repository is
published and released as it fills; the generated docs will show it from the
first layer on. Then enable in this
order, each layer green (builds and installs) before the next:

1. Dependency projects needed by the server (`common:deps:build`,
   `ppg:common:deps`), deciding per package whether SLE 15 uses the distro
   version or ours.
2. `percona-postgresql` 14–19 and `percona-postgresql-common`.
3. Server extensions (pg_tde, pg_stat_monitor, pgaudit, set_user, pg_cron,
   pg_repack, pgvector, credcheck, wal2json, pg_gather, pg_oidc_validator).
4. Tools and HA stack (pgbackrest, pgbouncer, pgpool-II, haproxy, etcd,
   patroni and its Python dependencies), then the meta-packages.
5. PostGIS and the GIS dependency stack.

Each layer adds its packages to the installability check for `SLE_15_SP7`.

## Acceptance

- Phase 1: on build.opensuse.org, every package that was `succeeded` on
  `openSUSE_Leap_16` in devel and staging is `succeeded` on `SLE_16` for both
  architectures; the dependency QA job passes for `SLE_16`; no
  `openSUSE_Leap_16` string remains outside release mirrors and history; EL,
  Debian and Tumbleweed build results are unchanged.
- Phase 2, per layer: the layer's packages are `succeeded` on `SLE_15_SP7` for
  both architectures and pass the installability check.

## Left to the builder

- The exact repository paths for each SLE target: `:Update` versus `:GA`, and
  `SUSE:SLFO:1.2` versus `SUSE:SLFO:Products:SLES:16.0`. Pick the path closest
  to what a registered SLES host with the allowed modules sees. Note that the
  `standard` repository of `SUSE:SLE-15-SP7:Update` chains every module,
  including a Package Hub subpackages one; the installability check, not the
  build path, is what enforces the module list.
- Which toolchain SLE 15 SP7 uses for JIT and for Python (the specs currently
  say llvm17 and python311 for `suse_version` 1500); use what SP7 ships.
- How the installability check registers (base image, how the subscription
  secret is passed, deregistration afterwards). Ask Ricardo for the
  subscription details; never write them into the tree or logs.
- Whether `SLE_16` keeps debuginfo enabled (default: yes, as Leap 16 had).
- How to split the phases into pull requests.

## Risks

- Without Package Hub, the dependency projects grow on both targets. The GIS
  stack for PostGIS is the largest unknown, and the size of the gap is not
  known until the first `SLE_16` build shows what is unresolvable.
- The 1500 spec branches are unexercised; expect spec changes in most packages.
- SLE 16 no longer follows Leap 16 for free: phase 1 may take noticeably
  longer than a rename, and Leap 16 users lose their repository when it lands.

## Phase 2 amendments (2026-12-15)

These decisions were made while phase 2 was carried out and override the
older text above where they differ.

- One pull request (#397) enables `SLE_15_SP7` and carries the fixes. It does
  not start with every package `build: false`, and it is not split into one
  pull request per layer. The five layers stay as the order in which failures
  were fixed.
- No SLE 15 install check in this repository. `SLE_15_SP7` is left out of
  `repos.rpm` in `.github/package-deps-qa.yaml`, so `package-deps-qa` also
  skips its parity, server-dependency and epoch checks for that repository.
  Installation is tested in the Jenkins CI.
- Feature parity: nothing is disabled on SLE 15. When SLE 15 SP7 lacks a
  dependency in an allowed module, the dependency is packaged here. Newly
  packaged: boost-1.78, boost-defaults, hdf, libdeflate, superlu, perl-DBD-Pg
  (also built for SLE 16), perl-Text-CSV_XS. Switched on for SP7 although they
  are off or unneeded on SLE 16: qhull, nlohmann-json, python3-systemd. CGAL
  5.6.3 is built on SLE 15 (6.2.1 on SLE 16).
- The Python stack on SLE 15 is python311 (patroni and every Python
  dependency are named `python311-*` there).
- Where the SLE 15 defaults are too old, the specs use LLVM 19 (JIT) and
  GCC 14 (C++23 and newer C++), pinned only for `suse_version == 1500`.

Known accepted items, pending owner confirmation:

- The server `-devel` packages require `llvm19-devel` and `clang19-devel`,
  which come from the Development Tools module (not an allowed install-time
  module).
- Our Boost 1.78 `-devel` packages conflict with SLE's Boost 1.66 `-devel`
  (this matters in build roots only).
- Our `python311-dateutil` and `python311-dns` replace SUSE's differently named
  `python311-python-dateutil` and `python311-dnspython` (Provides and Obsoletes).
