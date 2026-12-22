# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [common-upgrade-extras-2] - 2026-12-22

### Changed
#### Version updates
- percona-distribution-postgresql-upgrade-custom [container image]: update image common-upgrade-extras-1 → common-upgrade-extras-2
  - [ubi9] removed: boost-serialization
  - [ubi9] updated: curl 8.23.0 → 8.24.0
  - [ubi9] updated: libcurl 8.23.0 → 8.24.0
  - [ubi9] removed: percona-pg_tde17

### Security
- Go toolchain 1.26.11 → 1.26.12 (rebuilds of etcd, gosu, percona-telemetry-agent): fixes no CVE ids
  published, plus security fixes in net/http, x/net/idna, net/http
  (https://go.dev/doc/devel/release)
- percona-distribution-postgresql-upgrade-custom [container image]: fixes 11 HIGH CVEs
  - [ubi9] dbus 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi9] dbus-common 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi9] dbus-libs 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi9] expat 2.5.0-9.el9_9.8 (fix: 2.5.0-9.el9_9.11): CVE-2026-137992
  - [ubi9] glibc 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-common 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-devel 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-gconv-extra 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-headers 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-langpack-en 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] glibc-minimal-langpack 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi9] json-glib 1.6.6-1.el9 (fix: 1.6.6-1.el9_9.1): CVE-2026-120194
  - [ubi9] libzstd 1.5.5-1.el9 (fix: 1.5.5-1.el9_9.1): CVE-2026-124851
  - [ubi9] openssl 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi9] openssl-libs 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi9] python3 3.9.25-16.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049
  - [ubi9] python3-libs 3.9.25-16.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049
  - [ubi9] sqlite-libs 3.34.1-11.el9_8 (fix: 3.34.1-12.el9_9): CVE-2026-119373, CVE-2026-119379, CVE-2026-119586

## [common-upgrade-extras-1] - 2026-11-23

### Added
<!-- TODO: fill in manually -->

### Changed
<!-- TODO: fill in manually -->

### Security
- UBI base-image package CVEs are not covered by this scan.

