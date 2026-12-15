%global pgmajor %!{PG_MAJOR_VERSION}
%define pgminorversion %!{PG_VERSION}
%define pgepoch %!{PG_EPOCH_RPM}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif

%global debug_package %{nil}
%global __strip /bin/true
%define _enable_debug_packages 0
%define _unpackaged_files_terminate_build 0

%define pgmajorversion %{pgmajor}
%define pginstdir /usr/pgsql-%{pgmajorversion}/
%global pname pg_oidc_validator
%global sname percona-pg_oidc_validator%{pgmajorversion}

Name:           %{sname}
Version:        1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        PostgreSQL OAuth/OIDC token validator extension

License:        Apache-2.0
URL:            https://github.com/Percona-Lab/pg_oidc_validator
Source0:        %{name}-%{version}.tar.gz

%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif

%if 0%{?pgminorversion:1}
# pgminorversion is the PostgreSQL minor release that the build servers
# build against (global/Makefile.global): require at least that one, at
# build time and at runtime.
# The other postgresqlNN-* dependencies need no version here: the PostgreSQL
# subpackages require each other's exact version-release (all of them pin
# the client package, which pins -libs), so the server, contrib etc. follow
# -devel at build time and -libs at runtime.
BuildRequires:  percona-postgresql%{pgmajorversion}-devel >= %{pgepoch}:%{pgminorversion}
Requires:	percona-postgresql%{pgmajorversion}-libs >= %{pgepoch}:%{pgminorversion}
%endif
BuildRequires:  libcurl-devel
BuildRequires:  openssl-devel
BuildRequires:  krb5-devel
BuildRequires:  gcc-c++
%if 0%{?suse_version} == 1500
# The sources are built with -std=c++23; the default SLE 15 compiler is GCC 7.
# GCC 14 comes from the Development Tools module (gcc14-c++ in SUSE:SLE-15:Update).
BuildRequires:  gcc14-c++
%endif
%if 0%{?rhel} >= 10
BuildRequires:  libstdc++-static
%endif

Requires:       percona-postgresql%{pgmajorversion} percona-postgresql%{pgmajorversion}-server
# SUSE names the runtime libraries libcurl4/libopenssl3; libcurl and
# openssl-libs exist only on RHEL-family distributions.
%if 0%{?suse_version}
Requires:       libcurl4
Requires:       libopenssl3
%else
Requires:       libcurl
Requires:       openssl-libs
%endif

%description
pg_oidc_validator is a PostgreSQL extension that implements OIDC (OpenID Connect)
token validation. It validates JWT tokens from OIDC providers, enabling OAuth-based
authentication for PostgreSQL connections.

%prep
%setup -q

%build
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
export PG_CONFIG=%{pginstdir}/bin/pg_config
%if 0%{?suse_version} == 1500
make USE_PGXS=1 %{?_smp_mflags} with_llvm=no CXX=g++-14 COMPILER='g++-14 $(CXXFLAGS)'
%else
make USE_PGXS=1 %{?_smp_mflags} with_llvm=no COMPILER='g++ $(CXXFLAGS)'
%endif

%install
%if 0%{?suse_version} == 1500
# The extensions carry the deliberate RUNPATH /usr/pgsql-N/lib (PGDG layout, no
# ld.so.conf.d); SLE 15's brp-35-rpath rejects it unless told otherwise.
export NO_BRP_CHECK_RPATH=true
%endif
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
export PG_CONFIG=%{pginstdir}/bin/pg_config
%if 0%{?suse_version} == 1500
make USE_PGXS=1 install DESTDIR=%{buildroot} with_llvm=no CXX=g++-14 COMPILER='g++-14 $(CXXFLAGS)'
%else
make USE_PGXS=1 install DESTDIR=%{buildroot} with_llvm=no COMPILER='g++ $(CXXFLAGS)'
%endif

%files
%license LICENSE.txt
%doc README.md
%{pginstdir}/lib/%{pname}.so

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PG_OIDC_VALIDATOR_VERSION}-1
- Update to upstream version %!{PG_OIDC_VALIDATOR_VERSION}
