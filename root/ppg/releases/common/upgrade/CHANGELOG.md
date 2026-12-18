# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [common-upgrade-6] - 2026-12-18

### Changed
#### Version updates
- percona-distribution-postgresql-upgrade [container image]: update image common-upgrade-5 → common-upgrade-6
  - [ubi8, ubi9, ubi10] updated: curl 8.23.0 → 8.24.0
  - [ubi8, ubi9, ubi10] updated: libcurl 8.23.0 → 8.24.0
- percona-distribution-postgresql-upgrade-18 [container image]: update image common-upgrade-5 → common-upgrade-6
  - [ubi8, ubi9, ubi10] updated: curl 8.23.0 → 8.24.0
  - [ubi8, ubi9, ubi10] updated: libcurl 8.23.0 → 8.24.0

### Security
- Go toolchain 1.26.11 → 1.26.12 (rebuilds of etcd, gosu, percona-telemetry-agent): fixes no CVE ids
  published, plus security fixes in net/http, x/net/idna, net/http
  (https://go.dev/doc/devel/release)
- percona-distribution-postgresql-upgrade [container image]: fixes 7 HIGH CVEs
  - [ubi8] dbus 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-common 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus-common 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus-common 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-daemon 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi8] dbus-libs 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus-libs 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus-libs 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-tools 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi8] expat 2.5.0-10.el8_10 (fix: 2.5.0-12.el8_10): CVE-2026-137992
  - [ubi9] expat 2.5.0-9.el9_9.8 (fix: 2.5.0-9.el9_9.11): CVE-2026-137992
  - [ubi10] expat 2.7.3-2.el10_3.8 (fix: 2.7.3-2.el10_3.11): CVE-2026-137992
  - [ubi8] glibc 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-common 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-common 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-common 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] glibc-devel 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-devel 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-gconv-extra 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-gconv-extra 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-gconv-extra 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] glibc-headers 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi8] glibc-langpack-en 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-langpack-en 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-langpack-en 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-minimal-langpack 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-minimal-langpack 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-minimal-langpack 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] libzstd 1.5.5-1.el9 (fix: 1.5.5-1.el9_9.1): CVE-2026-124851
  - [ubi9] openssl 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi10] openssl 1:3.5.9-1.el10_3 (fix: 1:3.5.10-1.el10_3): CVE-2026-107494, CVE-2026-124709
  - [ubi9] openssl-libs 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi10] openssl-libs 1:3.5.9-1.el10_3 (fix: 1:3.5.10-1.el10_3): CVE-2026-107494, CVE-2026-124709
  - [ubi9] python3 3.9.25-17.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049
  - [ubi9] python3-libs 3.9.25-17.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049
- percona-distribution-postgresql-upgrade-18 [container image]: fixes 7 HIGH CVEs
  - [ubi8] dbus 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-common 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus-common 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus-common 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-daemon 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi8] dbus-libs 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi9] dbus-libs 1:1.12.20-10.el9 (fix: 1:1.12.20-10.el9_9.1): CVE-2026-143951
  - [ubi10] dbus-libs 1:1.14.10-6.el10 (fix: 1:1.14.10-6.el10_3.1): CVE-2026-143951
  - [ubi8] dbus-tools 1:1.12.8-28.el8_10 (fix: 1:1.12.8-29.el8_10): CVE-2026-143951
  - [ubi8] expat 2.5.0-10.el8_10 (fix: 2.5.0-12.el8_10): CVE-2026-137992
  - [ubi9] expat 2.5.0-9.el9_9.8 (fix: 2.5.0-9.el9_9.11): CVE-2026-137992
  - [ubi10] expat 2.7.3-2.el10_3.8 (fix: 2.7.3-2.el10_3.11): CVE-2026-137992
  - [ubi8] glibc 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-common 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-common 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-common 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] glibc-devel 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-devel 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-gconv-extra 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-gconv-extra 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-gconv-extra 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] glibc-headers 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi8] glibc-langpack-en 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-langpack-en 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-langpack-en 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi8] glibc-minimal-langpack 2.28-251.el8_10.53 (fix: 2.28-251.el8_10.55): CVE-2026-136270
  - [ubi9] glibc-minimal-langpack 2.34-290.el9_9 (fix: 2.34-290.el9_9.2): CVE-2026-136270
  - [ubi10] glibc-minimal-langpack 2.39-147.el10_3 (fix: 2.39-147.el10_3.2): CVE-2026-136270
  - [ubi9] libzstd 1.5.5-1.el9 (fix: 1.5.5-1.el9_9.1): CVE-2026-124851
  - [ubi9] openssl 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi10] openssl 1:3.5.9-1.el10_3 (fix: 1:3.5.10-1.el10_3): CVE-2026-107494, CVE-2026-124709
  - [ubi9] openssl-libs 1:3.5.9-1.el9_9 (fix: 1:3.5.10-1.el9_9): CVE-2026-107494, CVE-2026-124709
  - [ubi10] openssl-libs 1:3.5.9-1.el10_3 (fix: 1:3.5.10-1.el10_3): CVE-2026-107494, CVE-2026-124709
  - [ubi9] python3 3.9.25-17.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049
  - [ubi9] python3-libs 3.9.25-17.el9_9 (fix: 3.9.25-17.el9_9.1): CVE-2026-82049

## [common-upgrade-5] - 2026-12-07

### Changed
- Rebuild only: no version or packaging changes.

### Security
- percona-distribution-postgresql-upgrade [container image]: fixes 21 HIGH CVEs
  - [ubi10] gpgme 1.23.2-6.el10 (fix: 1.23.2-6.el10_3.1): CVE-2026-129975
  - [ubi10] gpgmepp 1.23.2-6.el10 (fix: 1.23.2-6.el10_3.1): CVE-2026-129975
  - [ubi8] json-glib 1.4.4-1.el8 (fix: 1.4.4-2.el8_10): CVE-2026-120194
  - [ubi9] json-glib 1.6.6-1.el9 (fix: 1.6.6-1.el9_9.1): CVE-2026-120194
  - [ubi10] json-glib 1.8.0-5.el10 (fix: 1.8.0-6.el10_3): CVE-2026-120194
  - [ubi8] krb5-libs 1.18.2-34.el8_10 (fix: 1.18.2-34.el8_10.1): CVE-2026-107364, CVE-2026-112315, CVE-2026-112316, CVE-2026-112317, CVE-2026-112318, CVE-2026-112319, CVE-2026-112320, CVE-2026-112321, CVE-2026-112322, CVE-2026-112323, CVE-2026-118380, CVE-2026-119079, CVE-2026-71199, CVE-2026-71200
  - [ubi8] platform-python 3.6.8-80.el8_10 (fix: 3.6.8-82.el8_10): CVE-2026-82049
  - [ubi8] python3-libs 3.6.8-80.el8_10 (fix: 3.6.8-82.el8_10): CVE-2026-82049
  - [ubi9] sqlite-libs 3.34.1-11.el9_8 (fix: 3.34.1-12.el9_9): CVE-2026-119373, CVE-2026-119379, CVE-2026-119586
  - [ubi10] sqlite-libs 3.46.1-6.el10_2 (fix: 3.46.1-7.el10_3): CVE-2026-119373, CVE-2026-119374, CVE-2026-119379, CVE-2026-119586
- Not scanned: percona-distribution-postgresql-upgrade-18 (ubi8, ubi9, ubi10) [container image] (no dashboard scan of the previous image)

## [common-upgrade-4] - 2026-11-30

### Added
- percona-distribution-postgresql-upgrade-18 [container image]: add image common-upgrade-4
  - [ubi8, ubi9, ubi10] SFCGAL 2.3.0
  - [ubi8, ubi9] blas 3.9.0
  - [ubi9] boost-serialization 1.75.0
  - [ubi10] boost-serialization 1.83.0
  - [ubi8, ubi9, ubi10] curl 8.23.0
  - [ubi9] flexiblas 3.0.4
  - [ubi9] flexiblas-netlib 3.0.4
  - [ubi9] flexiblas-netlib64 3.0.4
  - [ubi9] flexiblas-openblas-threads 3.0.4
  - [ubi9, ubi10] gdal313-libs 3.13.3
  - [ubi8] gdal38-libs 3.8.5
  - [ubi8, ubi9, ubi10] geos315 3.15.0
  - [ubi8, ubi9] lapack 3.9.0
  - [ubi8, ubi9, ubi10] libcurl 8.23.0
  - [ubi8, ubi9, ubi10] libgeotiff17 1.7.4
  - [ubi9] libicu 67.1
  - [ubi9] libproxy 0.4.15
  - [ubi9] libqhull_r 7.2.1
  - [ubi8, ubi9, ubi10] librttopo 1.1.0
  - [ubi8, ubi9, ubi10] libspatialite50 5.1.0
  - [ubi9] libusbx 1.0.30
  - [ubi8] llvm 21.1.8
  - [ubi8] llvm-filesystem 21.1.8
  - [ubi8] llvm-libs 21.1.8
  - [ubi8, ubi9, ubi10] percona-credcheck14 6.0
  - [ubi8, ubi9, ubi10] percona-credcheck15 6.0
  - [ubi8, ubi9, ubi10] percona-credcheck16 6.0
  - [ubi8, ubi9, ubi10] percona-credcheck17 6.0
  - [ubi8, ubi9, ubi10] percona-credcheck18 6.0
  - [ubi8, ubi9, ubi10] percona-pg_cron_14 1.6.8
  - [ubi8, ubi9, ubi10] percona-pg_cron_15 1.6.8
  - [ubi8, ubi9, ubi10] percona-pg_cron_16 1.6.8
  - [ubi8, ubi9, ubi10] percona-pg_cron_17 1.6.8
  - [ubi8, ubi9, ubi10] percona-pg_cron_18 1.6.8
  - [ubi8, ubi9, ubi10] percona-pg_oidc_validator18 1.1.0
  - [ubi8, ubi9, ubi10] percona-pg_repack14 1.5.3
  - [ubi8, ubi9, ubi10] percona-pg_repack15 1.5.3
  - [ubi8, ubi9, ubi10] percona-pg_repack16 1.5.3
  - [ubi8, ubi9, ubi10] percona-pg_repack17 1.5.3
  - [ubi8, ubi9, ubi10] percona-pg_repack18 1.5.3
  - [ubi8, ubi9, ubi10] percona-pg_stat_monitor14 2.4.0
  - [ubi8, ubi9, ubi10] percona-pg_stat_monitor15 2.4.0
  - [ubi8, ubi9, ubi10] percona-pg_stat_monitor16 2.4.0
  - [ubi8, ubi9, ubi10] percona-pg_stat_monitor17 2.4.0
  - [ubi8, ubi9, ubi10] percona-pg_stat_monitor18 2.4.0
  - [ubi8, ubi9, ubi10] percona-pg_tde17 2.2.2
  - [ubi8, ubi9, ubi10] percona-pg_tde18 2.2.2
  - [ubi8, ubi9, ubi10] percona-pgaudit14 1.6.4
  - [ubi8, ubi9, ubi10] percona-pgaudit14_set_user 4.3.0
  - [ubi8, ubi9, ubi10] percona-pgaudit15 1.7.2
  - [ubi8, ubi9, ubi10] percona-pgaudit15_set_user 4.3.0
  - [ubi8, ubi9, ubi10] percona-pgaudit16 16.2
  - [ubi8, ubi9, ubi10] percona-pgaudit16_set_user 4.3.0
  - [ubi8, ubi9, ubi10] percona-pgaudit17 17.2
  - [ubi8, ubi9, ubi10] percona-pgaudit17_set_user 4.3.0
  - [ubi8, ubi9, ubi10] percona-pgaudit18 18.1
  - [ubi8, ubi9, ubi10] percona-pgaudit18_set_user 4.3.0
  - [ubi8, ubi9, ubi10] percona-pgvector_14 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_14-llvmjit 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_15 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_15-llvmjit 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_16 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_16-llvmjit 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_17 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_17-llvmjit 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_18 0.8.7
  - [ubi8, ubi9, ubi10] percona-pgvector_18-llvmjit 0.8.7
  - [ubi8, ubi9, ubi10] percona-postgis35_14 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_14-llvmjit 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_15 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_15-llvmjit 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_16 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_16-llvmjit 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_17 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_17-llvmjit 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_18 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_18-client 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_18-gui 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_18-llvmjit 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgis35_18-utils 3.5.7
  - [ubi8, ubi9, ubi10] percona-postgresql-client-common 297
  - [ubi8, ubi9, ubi10] percona-postgresql-common 297
  - [ubi8, ubi9, ubi10] percona-postgresql14 14.25
  - [ubi8, ubi9, ubi10] percona-postgresql14-contrib 14.25
  - [ubi8, ubi9, ubi10] percona-postgresql14-libs 14.25
  - [ubi8, ubi9, ubi10] percona-postgresql14-llvmjit 14.25
  - [ubi8, ubi9, ubi10] percona-postgresql14-server 14.25
  - [ubi8, ubi9, ubi10] percona-postgresql15 15.20
  - [ubi8, ubi9, ubi10] percona-postgresql15-contrib 15.20
  - [ubi8, ubi9, ubi10] percona-postgresql15-libs 15.20
  - [ubi8, ubi9, ubi10] percona-postgresql15-llvmjit 15.20
  - [ubi8, ubi9, ubi10] percona-postgresql15-server 15.20
  - [ubi8, ubi9, ubi10] percona-postgresql16 16.16
  - [ubi8, ubi9, ubi10] percona-postgresql16-contrib 16.16
  - [ubi8, ubi9, ubi10] percona-postgresql16-libs 16.16
  - [ubi8, ubi9, ubi10] percona-postgresql16-llvmjit 16.16
  - [ubi8, ubi9, ubi10] percona-postgresql16-server 16.16
  - [ubi8, ubi9, ubi10] percona-postgresql17 17.12.1
  - [ubi8, ubi9, ubi10] percona-postgresql17-contrib 17.12.1
  - [ubi8, ubi9, ubi10] percona-postgresql17-libs 17.12.1
  - [ubi8, ubi9, ubi10] percona-postgresql17-llvmjit 17.12.1
  - [ubi8, ubi9, ubi10] percona-postgresql17-server 17.12.1
  - [ubi8, ubi9, ubi10] percona-postgresql18 18.7.1
  - [ubi8, ubi9, ubi10] percona-postgresql18-contrib 18.7.1
  - [ubi8, ubi9, ubi10] percona-postgresql18-ecpg-libs 18.7.1
  - [ubi8, ubi9, ubi10] percona-postgresql18-libs 18.7.1
  - [ubi8, ubi9, ubi10] percona-postgresql18-llvmjit 18.7.1
  - [ubi8, ubi9, ubi10] percona-postgresql18-server 18.7.1
  - [ubi8, ubi9, ubi10] percona-wal2json14 2.7
  - [ubi8, ubi9, ubi10] percona-wal2json15 2.7
  - [ubi8, ubi9, ubi10] percona-wal2json16 2.7
  - [ubi8, ubi9, ubi10] percona-wal2json17 2.7
  - [ubi8, ubi9, ubi10] percona-wal2json18 2.7
  - [ubi8] perl-DBD-Pg 3.7.4
  - [ubi8] perl-IO-Socket-SSL 2.066
  - [ubi8, ubi9] perl-JSON 4.03
  - [ubi10] perl-JSON 4.10
  - [ubi8] perl-Mozilla-CA 20160104
  - [ubi8] perl-Net-SSLeay 1.88
  - [ubi8] proj96 9.6.2
  - [ubi9, ubi10] proj98 9.8.1
  - [ubi9] qt5-qtbase 5.15.9
  - [ubi9] qt5-qtbase-common 5.15.9
  - [ubi9] snappy 1.1.8
  - [ubi10] snappy 1.1.10

### Changed
#### Version updates
- percona-distribution-postgresql-upgrade [container image]: update image common-upgrade-3 → common-upgrade-4
  - [ubi9] added: boost-serialization 1.75.0

## [common-upgrade-3] - 2026-11-26

### Added
<!-- TODO: fill in manually -->

### Changed
<!-- TODO: fill in manually -->

### Security
- Go toolchain 1.26.10 → 1.26.11 (rebuilds of etcd, gosu, percona-telemetry-agent): fixes
  CVE-2026-97033, CVE-2026-97034, CVE-2026-97035, CVE-2026-97036, CVE-2026-97037, CVE-2026-97038,
  CVE-2026-97039, CVE-2026-97040, CVE-2026-97041, CVE-2026-97042, CVE-2026-97043, CVE-2026-97054,
  plus security fixes in security (https://go.dev/doc/devel/release)
- percona-distribution-postgresql-upgrade [container image]: fixes 4 HIGH CVEs
  - [ubi8] expat 2.5.0-6.el8_10 (fix: 2.5.0-10.el8_10): CVE-2026-115506
  - [ubi9] expat 2.5.0-9.el9_9.4 (fix: 2.5.0-9.el9_9.8): CVE-2026-115506
  - [ubi10] expat 2.7.3-2.el10_3.4 (fix: 2.7.3-2.el10_3.8): CVE-2026-115506
  - [ubi10] liblerc 4.0.0-8.el10 (fix: 4.3.0-1.el10_3): CVE-2026-10758
  - [ubi8] sqlite-libs 3.26.0-21.el8_10 (fix: 3.26.0-28.el8_10): CVE-2026-119373, CVE-2026-119586

## [common-upgrade-2] - 2026-11-19

### Added
<!-- TODO: fill in manually -->

### Changed
<!-- TODO: fill in manually -->

### Security
- UBI base-image package CVEs are not covered by this scan.

## [common-upgrade-1] - 2026-11-12

### Added
<!-- TODO: fill in manually -->

### Changed
<!-- TODO: fill in manually -->

### Security
- UBI base-image package CVEs are not covered by this scan.

