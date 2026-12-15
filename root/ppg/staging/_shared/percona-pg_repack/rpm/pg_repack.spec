%define pg_version %!{PG_MAJOR_VERSION}
%define pgminorversion %!{PG_VERSION}
%define pg_name percona-postgresql%{pg_version}
%define pgepoch %!{PG_EPOCH_RPM}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif

%global _default_patch_fuzz 2
%global sname   percona-pg_repack
%global pgmajorversion %{pg_version}
%global pginstdir /usr/pgsql-%{pgmajorversion}

%{!?llvm:%global llvm 1}
%{!?runselftest:%global runselftest 0}

# Propagate %%llvm into the actual build: PGXS decides whether to invoke
# clang/llvm-config based on with_llvm from the installed postgresql*-devel's
# Makefile.global, not from this spec's %%llvm. Without passing with_llvm=no
# through to make, setting %%llvm 0 here only drops the llvm BuildRequires/
# subpackage/files, while the build still tries to run clang regardless.
%if %llvm
%global with_llvm_arg %{nil}
%else
%global with_llvm_arg with_llvm=no
%endif

%if "%{pg_name}" == ""
ExclusiveArch:  do_not_build
%endif

Summary:        Reorganize tables in PostgreSQL databases without any locks
Name:           %{sname}%{pgmajorversion}
Version:        1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Epoch:          1
License:        BSD
Source0:        %{sname}-%{version}.tar.gz
Patch0:         pg_repack-makefile-pgxs.patch
URL:            https://github.com/reorg/pg_repack/
Packager:       Percona Development Team <https://jira.percona.com>
Vendor:         Percona, LLC

%if 0%{?pgminorversion:1}
# pgminorversion is the PostgreSQL minor release that the build servers
# build against (global/Makefile.global): require at least that one, at
# build time and at runtime.
# The other postgresqlNN-* dependencies need no version here: the PostgreSQL
# subpackages require each other's exact version-release (all of them pin
# the client package, which pins -libs), so the server, contrib etc. follow
# -devel at build time and -libs at runtime.
BuildRequires:  %{pg_name}-devel >= %{pgepoch}:%{pgminorversion}, %{pg_name} >= %{pgepoch}:%{pgminorversion}
Requires:	%{pg_name}-libs >= %{pgepoch}:%{pgminorversion}
%endif
%if %{pg_version} >= 19
BuildRequires:  %{pg_name}-static
%endif
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif

BuildRequires:        readline-devel zlib-devel
%if 0%{?suse_version}
BuildRequires:        libnuma-devel
Requires:        libnuma1
%else
BuildRequires:        numactl-devel
Requires:        numactl-libs
%endif
# lz4 dependency
%if 0%{?suse_version} >= 1500
BuildRequires:        liblz4-devel
Requires:        liblz4-1
%endif
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:        lz4-devel
Requires:        lz4-libs
%endif
# zstd dependency
%if 0%{?suse_version} >= 1500
BuildRequires:        libzstd-devel >= 1.4.0
Requires:        libzstd1 >= 1.4.0
%endif
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:        libzstd-devel >= 1.4.0
Requires:        libzstd >= 1.4.0
%endif
%if 0%{?suse_version} >= 1500
Requires:        libopenssl3
BuildRequires:        libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:        openssl-libs >= 1.1.1k
BuildRequires:        openssl-devel
%endif

Requires:       percona-postgresql%{pgmajorversion}
Requires(post):         %{_sbindir}/update-alternatives
Requires(postun):       %{_sbindir}/update-alternatives
%if %runselftest
BuildRequires:  %{pg_name}-server pgdg-srpm-macros >= 2.0.0
%endif
Provides:       pg_repack
Obsoletes:      %{sname}%{pgmajorversion} < 1.4.6-2

%description
PostgreSQL extension which lets you remove bloat from tables and indexes, and
optionally restore the physical order of clustered indexes. Unlike CLUSTER and
VACUUM FULL it works online, without holding an exclusive lock on the
processed tables during processing. pg_repack is efficient to boot, with
performance comparable to using CLUSTER directly.

%if %llvm
%package llvmjit
Summary:        Just-in-time compilation support for pg_repack
Requires:       %{name}%{?_isa} = %{?epoch:%{epoch}:}%{version}-%{release}
%if 0%{?suse_version} == 1500
BuildRequires:  llvm19-devel clang19-devel
Requires:       libLLVM19
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:  llvm-devel clang-devel
%endif
%if 0%{?amzn}
BuildRequires:  llvm-devel >= 15.0 clang-devel >= 15.0
Requires:       llvm >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:  llvm-devel >= 19.0 clang-devel >= 19.0
Requires:       llvm >= 19.0
%endif

%description llvmjit
This package provides JIT support for pg_repack
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0
# Since the November 2026 minor releases (CVE-2026-6460), PostgreSQL 14-18
# store a "pg_attver=N" column version in pg_attribute.attoptions, so the
# column options check of the repack-check test sees it. Leave it out of the
# query, in both the test and its expected outputs, so that the test still
# checks that pg_repack keeps the column options, on old and new minors.
# Upstream does the same after 1.5.3 (the devel tier builds master), so only
# rewrite a source that does not handle pg_attver yet:
if ! grep -q "attver" regress/sql/repack-check.sql; then
sed -i "s/^SELECT attname, nullif(attstattarget, -1) as attstattarget, attoptions$/SELECT attname, nullif(attstattarget, -1) as attstattarget, nullif(array(SELECT o FROM unnest(attoptions) o WHERE o NOT LIKE 'pg_attver=%%'), '{}') AS attoptions/" \
	regress/sql/repack-check.sql regress/expected/repack-check*.out
test $(grep -l "pg_attver=" regress/sql/repack-check.sql regress/expected/repack-check*.out | wc -l) -eq 5
fi

%build
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%if 0%{?suse_version} == 1500
# The extensions carry the deliberate RUNPATH /usr/pgsql-N/lib (PGDG layout, no
# ld.so.conf.d); SLE 15's brp-35-rpath rejects it unless told otherwise.
export NO_BRP_CHECK_RPATH=true
%endif
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{with_llvm_arg} DESTDIR=%{buildroot} install

%check
%if %runselftest
# The regression tests are in regress/
%pgdg_check_init
pgdg_check_start main
# The tablespace test expects these tablespaces to exist, see
# regress/create_tablespaces.sh
for ts in testts 1testts 'test ts' 'test"ts'; do
	mkdir -p "$PGDG_CHECK_DIR/$ts"
	psql -d postgres -c "CREATE TABLESPACE \"${ts//\"/\"\"}\" LOCATION '$PGDG_CHECK_DIR/$ts'"
done
cd regress
pgdg_installcheck %{with_llvm_arg}
%endif

%post
update-alternatives --install /usr/bin/pg_repack pg_repack %{pginstdir}/bin/pg_repack 100

%postun
# Only on erase: on upgrade, the old package's %%postun runs after the new
# package's %%post and would remove the alternative the new one just set up.
if [ "$1" -eq 0 ]; then
    update-alternatives --remove pg_repack %{pginstdir}/bin/pg_repack
fi

%files
%defattr(644,root,root)
%doc COPYRIGHT doc/pg_repack.rst
%dir %{pginstdir}
%dir %{pginstdir}/bin
%dir %{pginstdir}/lib
%dir %{pginstdir}/share
%dir %{pginstdir}/share/extension
%attr (755,root,root) %{pginstdir}/bin/pg_repack
%attr (755,root,root) %{pginstdir}/lib/pg_repack.so
%{pginstdir}/share/extension/pg_repack--*.sql
%{pginstdir}/share/extension/pg_repack.control

%if %llvm
%files llvmjit
  %dir %{pginstdir}/lib/bitcode
  %dir %{pginstdir}/lib/bitcode/pg_repack
  %dir %{pginstdir}/lib/bitcode/pg_repack/pgut
  %{pginstdir}/lib/bitcode/pg_repack*.bc
  %{pginstdir}/lib/bitcode/pg_repack/*.bc
  %{pginstdir}/lib/bitcode/pg_repack/pgut/*.bc
%endif

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PG_REPACK_VERSION}-1
- Update to upstream version %!{PG_REPACK_VERSION}
