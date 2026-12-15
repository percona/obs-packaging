%define pg_version %!{PG_MAJOR_VERSION}
%define pg_name percona-postgresql%{pg_version}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif
%define pgmajorversion %{pg_version}
%define pginstdir /usr/pgsql-%{pgmajorversion}/
%global pname pg_tde
%global sname percona-pg_tde%{pgmajorversion}

%global pgrel %{pg_version}

%ifarch ppc64 ppc64le s390 s390x armv7hl
 %if 0%{?rhel} && 0%{?rhel} == 7
  %{!?llvm:%global llvm 0}
 %else
  %{!?llvm:%global llvm 1}
 %endif
%else
 %{!?llvm:%global llvm 1}
%endif

%if "%{pg_name}" == ""
ExclusiveArch:  do_not_build
%endif

Name:           %{sname}
Version:        1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        PostgreSQL extension for transparent data encryption.
License:        PostgreSQL
URL:            https://github.com/percona/pg_tde
Source0:        %{sname}-%{version}.tar.gz

BuildRequires:  %{pg_name}-devel chrpath openssl-devel libcurl-devel zlib-devel libzstd-devel libxml2-devel libxslt-devel libselinux-devel pam-devel krb5-devel readline-devel meson cmake
Requires:	%{pg_name}-server %{pg_name}-libs
# meson links the client tools against PostgreSQL's static helper libraries
# (libpgport.a, libpgcommon.a, libpgfeutils.a). The server packaging ships
# libpgfeutils.a (and on PG 19 all three) in the -static subpackage.
%if %{pg_version} >= 17
BuildRequires:  %{pg_name}-static
%endif
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif
%if 0%{?suse_version} >= 1500
BuildRequires:  libjson-c-devel liblz4-devel libnuma-devel
# The C++ KMIP client needs a C++ compiler. Without gcc-c++ in the chroot
# meson falls back to clang++ (pulled in via the llvm BuildRequires) while
# C is compiled by gcc; with SUSE's default -flto=auto the mixed toolchain
# produces archives/objects the linker cannot combine.
BuildRequires:  gcc-c++
%if 0%{?suse_version} == 1500
# The KMIP client is C++ and GCC 7 (the SLE 15 default) is too old for it:
# build C and C++ with GCC 14 from the Development Tools module.
BuildRequires:  gcc14 gcc14-c++
%endif
%else
BuildRequires:  json-c-devel lz4-devel numactl-devel
%endif
%if 0%{?suse_version} == 1500
BuildRequires:  clang19 llvm19
%else
BuildRequires:  clang llvm
%endif
%if 0%{?suse_version} >= 1500
Requires:       libjson-c5 curl libopenssl3 libnuma1
%else
Requires:       json-c curl openssl numactl-libs
%endif

Packager:       Percona Development Team <https://jira.percona.com>
Vendor:         Percona, Inc

%description
pg_tde is a PostgreSQL extension enabling transparent data encryption.
It seamlessly encrypts and decrypts data in PostgreSQL databases, ensuring security and compliance.

%if %llvm
%package llvmjit
Summary:        Just-in-time compilation support for pg_tde
Requires:       %{name}%{?_isa} = %{version}-%{release}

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
This packages provides JIT support for pg_tde
%endif

%package devel
Summary:        Development files for %{name}
Requires:       %{name} = %{version}-%{release}

%description devel
Development and testing support files for pg_tde, including Perl test modules.

%prep
%setup -q -n %{sname}-%{version}

%build
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
%if 0%{?suse_version} == 1500
export CC=gcc-14
export CXX=g++-14
%endif
%meson -Dpg_config=%{pginstdir}/bin/pg_config
%meson_build

%install
%if 0%{?suse_version} == 1500
# The extensions carry the deliberate RUNPATH /usr/pgsql-N/lib (PGDG layout, no
# ld.so.conf.d); SLE 15's brp-35-rpath rejects it unless told otherwise.
export NO_BRP_CHECK_RPATH=true
%endif
%{__rm} -rf %{buildroot}
%meson_install
find %{buildroot}%{pginstdir} -type f \( -name '*.so' -o -name 'pg_tde_*' \) -exec chrpath --delete {} \; 2>/dev/null || true
mkdir -p %{buildroot}/%{pginstdir}/lib/pgxs/src/test/perl/PostgreSQL/Test
install -m 644 ci_scripts/perl/PostgreSQL/Test/TdeCluster.pm %{buildroot}/%{pginstdir}/lib/pgxs/src/test/perl/PostgreSQL/Test/

%files
%doc README.md
%license COPYRIGHT
%dir %{pginstdir}
%dir %{pginstdir}/bin
%dir %{pginstdir}/lib
%dir %{pginstdir}/share
%dir %{pginstdir}/share/extension
%{pginstdir}/bin/pg_tde_change_key_provider
%{pginstdir}/bin/pg_tde_archive_decrypt
%{pginstdir}/bin/pg_tde_restore_encrypt
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension//%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%{pginstdir}/bin/pg_tde_basebackup
%{pginstdir}/bin/pg_tde_checksums
%{pginstdir}/bin/pg_tde_resetwal
%{pginstdir}/bin/pg_tde_rewind
%{pginstdir}/bin/pg_tde_waldump
%{pginstdir}/bin/pg_tde_upgrade

%files devel
%dir %{pginstdir}/lib/pgxs/src/test/perl
%dir %{pginstdir}/lib/pgxs/src/test/perl/PostgreSQL
%dir %{pginstdir}/lib/pgxs/src/test/perl/PostgreSQL/Test
%{pginstdir}/lib/pgxs/src/test/perl/PostgreSQL/Test/TdeCluster.pm

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PG_TDE_VERSION}-1
- Update to upstream version %!{PG_TDE_VERSION}
