%define pgmajorversion %!{PG_MAJOR_VERSION}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif

%define pginstdir /usr/pgsql-%{pgmajorversion}/
%global pname vector
%global sname percona-pgvector_%{pgmajorversion}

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

# Build portable binaries: releases up to 0.8.x default to -march=native,
# which makes the result depend on the build host CPU. Later upstream
# defaults to an empty OPTFLAGS, so this is a no-op there.
%global optflags_arg OPTFLAGS=""

Name:		%{sname}
Version:	1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:	Open-source vector similarity search for Postgres
License:	PostgreSQL
URL:		https://github.com/pgvector/pgvector/
Source0:	%{name}-%{version}.tar.gz

BuildRequires:	percona-postgresql%{pgmajorversion}-devel
%if %llvm && ( 0%{?rhel} || 0%{?fedora} )
BuildRequires:	clang llvm
%endif
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	percona-postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
Open-source vector similarity search for Postgres.

Store your vectors with the rest of your data. Supports:

* exact and approximate nearest neighbor search
* single-precision, half-precision, binary, and sparse vectors
* L2 distance, inner product, cosine distance, L1 distance, Hamming distance,
  and Jaccard distance
* any language with a Postgres client

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pgvector
Requires:	%{name}%{?_isa} = %{version}-%{release}

%if 0%{?suse_version} == 1500
BuildRequires:	llvm19-devel clang19-devel
Requires:	libLLVM19
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:	llvm-devel clang-devel
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
Requires:	llvm >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
Requires:	llvm >= 19.0
%endif

%description llvmjit
This package provides JIT support for pgvector
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} %{optflags_arg}

%install
%if 0%{?suse_version} == 1500
# The extensions carry the deliberate RUNPATH /usr/pgsql-N/lib (PGDG layout, no
# ld.so.conf.d); SLE 15's brp-35-rpath rejects it unless told otherwise.
export NO_BRP_CHECK_RPATH=true
%endif
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} %{optflags_arg} install DESTDIR=%{buildroot}

#Remove header file, we don't need it right now:
%{__rm} %{buildroot}%{pginstdir}/include/server/extension/%{pname}/%{pname}.h

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%doc README.md
%license LICENSE
%dir /usr/pgsql-%{pgmajorversion}
%dir /usr/pgsql-%{pgmajorversion}/lib
%dir /usr/pgsql-%{pgmajorversion}/share
%dir /usr/pgsql-%{pgmajorversion}/share/extension
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension//%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%dir %{pginstdir}/include/server/extension/vector/
%{pginstdir}/include/server/extension/vector/*.h

%if %llvm
%files llvmjit
   %dir /usr/pgsql-%{pgmajorversion}/lib
   %dir /usr/pgsql-%{pgmajorversion}/lib/bitcode
   %dir /usr/pgsql-%{pgmajorversion}/lib/bitcode/%{pname}
   %dir /usr/pgsql-%{pgmajorversion}/lib/bitcode/%{pname}/src
   %{pginstdir}/lib/bitcode/%{pname}*.bc
   %{pginstdir}/lib/bitcode/%{pname}/src/*.bc
%endif

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PGVECTOR_VERSION}-1
- Update to upstream version %!{PGVECTOR_VERSION}
