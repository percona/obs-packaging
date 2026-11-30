# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [common-upgrade-4] - 2026-11-30

### Added
- percona-distribution-postgresql-upgrade-18 [container image]: add image common-upgrade-4
  - [ubi8] SFCGAL 2.3.0-3.7.el8
  - [ubi9] SFCGAL 2.3.0-3.6.el9
  - [ubi10] SFCGAL 2.3.0-3.5.el10
  - [ubi8] blas 3.9.0-2.8.el8
  - [ubi9] blas 3.9.0-2.6.el9
  - [ubi9] boost-serialization 1.75.0-2.6.el9
  - [ubi10] boost-serialization 1.83.0-2.9.el10
  - [ubi8] curl 8.23.0-3.7.el8
  - [ubi9] curl 8.23.0-3.5.el9
  - [ubi10] curl 8.23.0-3.5.el10
  - [ubi9] flexiblas 3.0.4-1.25.el9
  - [ubi9] flexiblas-netlib 3.0.4-1.25.el9
  - [ubi9] flexiblas-netlib64 3.0.4-1.25.el9
  - [ubi9] flexiblas-openblas-threads 3.0.4-1.25.el9
  - [ubi9] gdal313-libs 3.13.3-3.20.el9
  - [ubi10] gdal313-libs 3.13.3-3.19.el10
  - [ubi8] gdal38-libs 3.8.5-8.5.el8
  - [ubi8] geos315 3.15.0-2.8.el8
  - [ubi9] geos315 3.15.0-2.6.el9
  - [ubi10] geos315 3.15.0-2.9.el10
  - [ubi8] lapack 3.9.0-2.8.el8
  - [ubi9] lapack 3.9.0-2.6.el9
  - [ubi8] libcurl 8.23.0-3.7.el8
  - [ubi9] libcurl 8.23.0-3.5.el9
  - [ubi10] libcurl 8.23.0-3.5.el10
  - [ubi8] libgeotiff17 1.7.4-2.11.el8
  - [ubi9] libgeotiff17 1.7.4-2.9.el9
  - [ubi10] libgeotiff17 1.7.4-2.10.el10
  - [ubi9] libicu 67.1-11.7.el9
  - [ubi9] libproxy 0.4.15-36.9.el9
  - [ubi9] libqhull_r 7.2.1-12.6.el9
  - [ubi8] librttopo 1.1.0-46.8.el8
  - [ubi9] librttopo 1.1.0-46.6.el9
  - [ubi10] librttopo 1.1.0-46.8.el10
  - [ubi8] libspatialite50 5.1.0-9.2.el8
  - [ubi9] libspatialite50 5.1.0-9.2.el9
  - [ubi10] libspatialite50 5.1.0-9.2.el10
  - [ubi9] libusbx 1.0.30-1.16.el9
  - [ubi8] llvm 21.1.8-1.11.el8
  - [ubi8] llvm-filesystem 21.1.8-1.11.el8
  - [ubi8] llvm-libs 21.1.8-1.11.el8
  - [ubi8] percona-credcheck14 6.0-2.8.el8
  - [ubi9] percona-credcheck14 6.0-2.7.el9
  - [ubi10] percona-credcheck14 6.0-2.6.el10
  - [ubi8] percona-credcheck15 6.0-2.8.el8
  - [ubi9] percona-credcheck15 6.0-2.7.el9
  - [ubi10] percona-credcheck15 6.0-2.6.el10
  - [ubi8] percona-credcheck16 6.0-2.9.el8
  - [ubi9] percona-credcheck16 6.0-2.7.el9
  - [ubi10] percona-credcheck16 6.0-2.7.el10
  - [ubi8] percona-credcheck17 6.0-2.9.el8
  - [ubi9] percona-credcheck17 6.0-2.7.el9
  - [ubi10] percona-credcheck17 6.0-2.7.el10
  - [ubi8] percona-credcheck18 6.0-2.9.el8
  - [ubi9] percona-credcheck18 6.0-2.7.el9
  - [ubi10] percona-credcheck18 6.0-2.7.el10
  - [ubi8] percona-pg_cron_14 1.6.8-5.8.el8
  - [ubi9] percona-pg_cron_14 1.6.8-5.7.el9
  - [ubi10] percona-pg_cron_14 1.6.8-5.6.el10
  - [ubi8] percona-pg_cron_15 1.6.8-5.8.el8
  - [ubi9] percona-pg_cron_15 1.6.8-5.6.el9
  - [ubi10] percona-pg_cron_15 1.6.8-5.6.el10
  - [ubi8] percona-pg_cron_16 1.6.8-5.9.el8
  - [ubi9] percona-pg_cron_16 1.6.8-5.7.el9
  - [ubi10] percona-pg_cron_16 1.6.8-5.7.el10
  - [ubi8] percona-pg_cron_17 1.6.8-5.9.el8
  - [ubi9] percona-pg_cron_17 1.6.8-5.7.el9
  - [ubi10] percona-pg_cron_17 1.6.8-5.7.el10
  - [ubi8] percona-pg_cron_18 1.6.8-5.9.el8
  - [ubi9] percona-pg_cron_18 1.6.8-5.7.el9
  - [ubi10] percona-pg_cron_18 1.6.8-5.7.el10
  - [ubi8] percona-pg_oidc_validator18 1.1.0-6.7.el8
  - [ubi9] percona-pg_oidc_validator18 1.1.0-6.5.el9
  - [ubi10] percona-pg_oidc_validator18 1.1.0-6.5.el10
  - [ubi8] percona-pg_repack14 1.5.3-11.6.el8
  - [ubi9] percona-pg_repack14 1.5.3-11.4.el9
  - [ubi10] percona-pg_repack14 1.5.3-11.4.el10
  - [ubi8] percona-pg_repack15 1.5.3-11.6.el8
  - [ubi9] percona-pg_repack15 1.5.3-11.4.el9
  - [ubi10] percona-pg_repack15 1.5.3-11.4.el10
  - [ubi8] percona-pg_repack16 1.5.3-11.6.el8
  - [ubi9] percona-pg_repack16 1.5.3-11.4.el9
  - [ubi10] percona-pg_repack16 1.5.3-11.4.el10
  - [ubi8] percona-pg_repack17 1.5.3-11.6.el8
  - [ubi9] percona-pg_repack17 1.5.3-11.4.el9
  - [ubi10] percona-pg_repack17 1.5.3-11.4.el10
  - [ubi8] percona-pg_repack18 1.5.3-11.6.el8
  - [ubi9] percona-pg_repack18 1.5.3-11.4.el9
  - [ubi10] percona-pg_repack18 1.5.3-11.4.el10
  - [ubi8] percona-pg_stat_monitor14 2.4.0-5.4.el8
  - [ubi9] percona-pg_stat_monitor14 2.4.0-5.5.el9
  - [ubi10] percona-pg_stat_monitor14 2.4.0-5.3.el10
  - [ubi8] percona-pg_stat_monitor15 2.4.0-5.4.el8
  - [ubi9] percona-pg_stat_monitor15 2.4.0-5.5.el9
  - [ubi10] percona-pg_stat_monitor15 2.4.0-5.3.el10
  - [ubi8] percona-pg_stat_monitor16 2.4.0-5.4.el8
  - [ubi9] percona-pg_stat_monitor16 2.4.0-5.4.el9
  - [ubi10] percona-pg_stat_monitor16 2.4.0-5.3.el10
  - [ubi8] percona-pg_stat_monitor17 2.4.0-5.4.el8
  - [ubi9] percona-pg_stat_monitor17 2.4.0-5.4.el9
  - [ubi10] percona-pg_stat_monitor17 2.4.0-5.3.el10
  - [ubi8] percona-pg_stat_monitor18 2.4.0-5.4.el8
  - [ubi9] percona-pg_stat_monitor18 2.4.0-5.4.el9
  - [ubi10] percona-pg_stat_monitor18 2.4.0-5.3.el10
  - [ubi8] percona-pg_tde17 2.2.2-9.7.el8
  - [ubi9] percona-pg_tde17 2.2.2-9.5.el9
  - [ubi10] percona-pg_tde17 2.2.2-9.5.el10
  - [ubi8] percona-pg_tde18 2.2.2-9.7.el8
  - [ubi9] percona-pg_tde18 2.2.2-9.5.el9
  - [ubi10] percona-pg_tde18 2.2.2-9.5.el10
  - [ubi8] percona-pgaudit14 1.6.4-3.6.el8
  - [ubi9] percona-pgaudit14 1.6.4-3.4.el9
  - [ubi10] percona-pgaudit14 1.6.4-3.4.el10
  - [ubi8] percona-pgaudit14_set_user 4.3.0-2.12.el8
  - [ubi9] percona-pgaudit14_set_user 4.3.0-2.11.el9
  - [ubi10] percona-pgaudit14_set_user 4.3.0-2.9.el10
  - [ubi8] percona-pgaudit15 1.7.2-3.6.el8
  - [ubi9] percona-pgaudit15 1.7.2-3.4.el9
  - [ubi10] percona-pgaudit15 1.7.2-3.4.el10
  - [ubi8] percona-pgaudit15_set_user 4.3.0-2.12.el8
  - [ubi9] percona-pgaudit15_set_user 4.3.0-2.11.el9
  - [ubi10] percona-pgaudit15_set_user 4.3.0-2.9.el10
  - [ubi8] percona-pgaudit16 16.2-3.7.el8
  - [ubi9] percona-pgaudit16 16.2-3.5.el9
  - [ubi10] percona-pgaudit16 16.2-3.5.el10
  - [ubi8] percona-pgaudit16_set_user 4.3.0-2.13.el8
  - [ubi9] percona-pgaudit16_set_user 4.3.0-2.12.el9
  - [ubi10] percona-pgaudit16_set_user 4.3.0-2.10.el10
  - [ubi8] percona-pgaudit17 17.2-3.7.el8
  - [ubi9] percona-pgaudit17 17.2-3.5.el9
  - [ubi10] percona-pgaudit17 17.2-3.5.el10
  - [ubi8] percona-pgaudit17_set_user 4.3.0-2.12.el8
  - [ubi9] percona-pgaudit17_set_user 4.3.0-2.11.el9
  - [ubi10] percona-pgaudit17_set_user 4.3.0-2.9.el10
  - [ubi8] percona-pgaudit18 18.1-3.7.el8
  - [ubi9] percona-pgaudit18 18.1-3.5.el9
  - [ubi10] percona-pgaudit18 18.1-3.5.el10
  - [ubi8] percona-pgaudit18_set_user 4.3.0-2.12.el8
  - [ubi9] percona-pgaudit18_set_user 4.3.0-2.11.el9
  - [ubi10] percona-pgaudit18_set_user 4.3.0-2.9.el10
  - [ubi8] percona-pgvector_14 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_14 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_14 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_14-llvmjit 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_14-llvmjit 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_14-llvmjit 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_15 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_15 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_15 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_15-llvmjit 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_15-llvmjit 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_15-llvmjit 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_16 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_16 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_16 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_16-llvmjit 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_16-llvmjit 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_16-llvmjit 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_17 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_17 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_17 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_17-llvmjit 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_17-llvmjit 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_17-llvmjit 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_18 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_18 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_18 0.8.7-5.2.el10
  - [ubi8] percona-pgvector_18-llvmjit 0.8.7-5.3.el8
  - [ubi9] percona-pgvector_18-llvmjit 0.8.7-5.3.el9
  - [ubi10] percona-pgvector_18-llvmjit 0.8.7-5.2.el10
  - [ubi8] percona-postgis35_14 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_14 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_14 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_14-llvmjit 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_14-llvmjit 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_14-llvmjit 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_15 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_15 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_15 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_15-llvmjit 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_15-llvmjit 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_15-llvmjit 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_16 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_16 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_16 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_16-llvmjit 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_16-llvmjit 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_16-llvmjit 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_17 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_17 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_17 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_17-llvmjit 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_17-llvmjit 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_17-llvmjit 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_18 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_18 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_18 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_18-client 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_18-client 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_18-client 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_18-gui 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_18-gui 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_18-gui 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_18-llvmjit 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_18-llvmjit 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_18-llvmjit 3.5.7-7.6.el10
  - [ubi8] percona-postgis35_18-utils 3.5.7-7.8.el8
  - [ubi9] percona-postgis35_18-utils 3.5.7-7.6.el9
  - [ubi10] percona-postgis35_18-utils 3.5.7-7.6.el10
  - [ubi8] percona-postgresql-client-common 297-1.5.el8
  - [ubi9] percona-postgresql-client-common 297-1.4.el9
  - [ubi10] percona-postgresql-client-common 297-1.4.el10
  - [ubi8] percona-postgresql-common 297-1.5.el8
  - [ubi9] percona-postgresql-common 297-1.4.el9
  - [ubi10] percona-postgresql-common 297-1.4.el10
  - [ubi8] percona-postgresql14 14.25-4.3.el8
  - [ubi9] percona-postgresql14 14.25-4.3.el9
  - [ubi10] percona-postgresql14 14.25-4.2.el10
  - [ubi8] percona-postgresql14-contrib 14.25-4.3.el8
  - [ubi9] percona-postgresql14-contrib 14.25-4.3.el9
  - [ubi10] percona-postgresql14-contrib 14.25-4.2.el10
  - [ubi8] percona-postgresql14-libs 14.25-4.3.el8
  - [ubi9] percona-postgresql14-libs 14.25-4.3.el9
  - [ubi10] percona-postgresql14-libs 14.25-4.2.el10
  - [ubi8] percona-postgresql14-llvmjit 14.25-4.3.el8
  - [ubi9] percona-postgresql14-llvmjit 14.25-4.3.el9
  - [ubi10] percona-postgresql14-llvmjit 14.25-4.2.el10
  - [ubi8] percona-postgresql14-server 14.25-4.3.el8
  - [ubi9] percona-postgresql14-server 14.25-4.3.el9
  - [ubi10] percona-postgresql14-server 14.25-4.2.el10
  - [ubi8] percona-postgresql15 15.20-4.3.el8
  - [ubi9] percona-postgresql15 15.20-4.3.el9
  - [ubi10] percona-postgresql15 15.20-4.2.el10
  - [ubi8] percona-postgresql15-contrib 15.20-4.3.el8
  - [ubi9] percona-postgresql15-contrib 15.20-4.3.el9
  - [ubi10] percona-postgresql15-contrib 15.20-4.2.el10
  - [ubi8] percona-postgresql15-libs 15.20-4.3.el8
  - [ubi9] percona-postgresql15-libs 15.20-4.3.el9
  - [ubi10] percona-postgresql15-libs 15.20-4.2.el10
  - [ubi8] percona-postgresql15-llvmjit 15.20-4.3.el8
  - [ubi9] percona-postgresql15-llvmjit 15.20-4.3.el9
  - [ubi10] percona-postgresql15-llvmjit 15.20-4.2.el10
  - [ubi8] percona-postgresql15-server 15.20-4.3.el8
  - [ubi9] percona-postgresql15-server 15.20-4.3.el9
  - [ubi10] percona-postgresql15-server 15.20-4.2.el10
  - [ubi8] percona-postgresql16 16.16-5.3.el8
  - [ubi9] percona-postgresql16 16.16-5.3.el9
  - [ubi10] percona-postgresql16 16.16-5.2.el10
  - [ubi8] percona-postgresql16-contrib 16.16-5.3.el8
  - [ubi9] percona-postgresql16-contrib 16.16-5.3.el9
  - [ubi10] percona-postgresql16-contrib 16.16-5.2.el10
  - [ubi8] percona-postgresql16-libs 16.16-5.3.el8
  - [ubi9] percona-postgresql16-libs 16.16-5.3.el9
  - [ubi10] percona-postgresql16-libs 16.16-5.2.el10
  - [ubi8] percona-postgresql16-llvmjit 16.16-5.3.el8
  - [ubi9] percona-postgresql16-llvmjit 16.16-5.3.el9
  - [ubi10] percona-postgresql16-llvmjit 16.16-5.2.el10
  - [ubi8] percona-postgresql16-server 16.16-5.3.el8
  - [ubi9] percona-postgresql16-server 16.16-5.3.el9
  - [ubi10] percona-postgresql16-server 16.16-5.2.el10
  - [ubi8] percona-postgresql17 17.12.1-4.3.el8
  - [ubi9] percona-postgresql17 17.12.1-4.3.el9
  - [ubi10] percona-postgresql17 17.12.1-4.2.el10
  - [ubi8] percona-postgresql17-contrib 17.12.1-4.3.el8
  - [ubi9] percona-postgresql17-contrib 17.12.1-4.3.el9
  - [ubi10] percona-postgresql17-contrib 17.12.1-4.2.el10
  - [ubi8] percona-postgresql17-libs 17.12.1-4.3.el8
  - [ubi9] percona-postgresql17-libs 17.12.1-4.3.el9
  - [ubi10] percona-postgresql17-libs 17.12.1-4.2.el10
  - [ubi8] percona-postgresql17-llvmjit 17.12.1-4.3.el8
  - [ubi9] percona-postgresql17-llvmjit 17.12.1-4.3.el9
  - [ubi10] percona-postgresql17-llvmjit 17.12.1-4.2.el10
  - [ubi8] percona-postgresql17-server 17.12.1-4.3.el8
  - [ubi9] percona-postgresql17-server 17.12.1-4.3.el9
  - [ubi10] percona-postgresql17-server 17.12.1-4.2.el10
  - [ubi8] percona-postgresql18 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18 18.7.1-4.2.el10
  - [ubi8] percona-postgresql18-contrib 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18-contrib 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18-contrib 18.7.1-4.2.el10
  - [ubi8] percona-postgresql18-ecpg-libs 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18-ecpg-libs 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18-ecpg-libs 18.7.1-4.2.el10
  - [ubi8] percona-postgresql18-libs 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18-libs 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18-libs 18.7.1-4.2.el10
  - [ubi8] percona-postgresql18-llvmjit 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18-llvmjit 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18-llvmjit 18.7.1-4.2.el10
  - [ubi8] percona-postgresql18-server 18.7.1-4.3.el8
  - [ubi9] percona-postgresql18-server 18.7.1-4.3.el9
  - [ubi10] percona-postgresql18-server 18.7.1-4.2.el10
  - [ubi8] percona-wal2json14 2.7-3.12.el8
  - [ubi9] percona-wal2json14 2.7-3.11.el9
  - [ubi10] percona-wal2json14 2.7-3.9.el10
  - [ubi8] percona-wal2json15 2.7-3.12.el8
  - [ubi9] percona-wal2json15 2.7-3.11.el9
  - [ubi10] percona-wal2json15 2.7-3.9.el10
  - [ubi8] percona-wal2json16 2.7-3.13.el8
  - [ubi9] percona-wal2json16 2.7-3.12.el9
  - [ubi10] percona-wal2json16 2.7-3.10.el10
  - [ubi8] percona-wal2json17 2.7-3.12.el8
  - [ubi9] percona-wal2json17 2.7-3.11.el9
  - [ubi10] percona-wal2json17 2.7-3.9.el10
  - [ubi8] percona-wal2json18 2.7-3.12.el8
  - [ubi9] percona-wal2json18 2.7-3.11.el9
  - [ubi10] percona-wal2json18 2.7-3.9.el10
  - [ubi8] perl-DBD-Pg 3.7.4-1.27.el8
  - [ubi8] perl-IO-Socket-SSL 2.066-1.11.el8
  - [ubi8] perl-JSON 4.03-2.2.el8
  - [ubi9] perl-JSON 4.03-2.2.el9
  - [ubi10] perl-JSON 4.10-1.24.el10
  - [ubi8] perl-Mozilla-CA 20160104-1.12.el8
  - [ubi8] perl-Net-SSLeay 1.88-1.30.el8
  - [ubi8] proj96 9.6.2-3.12.el8
  - [ubi9] proj98 9.8.1-3.12.el9
  - [ubi10] proj98 9.8.1-3.10.el10
  - [ubi9] qt5-qtbase 5.15.9-12.9.el9
  - [ubi9] qt5-qtbase-common 5.15.9-12.9.el9
  - [ubi9] snappy 1.1.8-9.6.el9
  - [ubi10] snappy 1.1.10-1.22.el10

### Changed
#### Version updates
- percona-distribution-postgresql-upgrade [container image]: update image common-upgrade-3 → common-upgrade-4
  - [ubi9] added: boost-serialization 1.75.0-2.6.el9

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

