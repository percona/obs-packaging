%global pgmajor %!{PG_MAJOR_VERSION}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif

%define pgmajorversion %{pgmajor}
%define pginstdir /usr/pgsql-%{pgmajorversion}
%global sname address_standardizer

%{!?llvm:%global llvm 1}

Summary:	Parse a street address into its components
Name:		percona-address-standardizer%{pgmajorversion}
Version:	1.0.0
Release:        %!{PKG_REVISION}%{?dist}
License:	MIT
Source0:	%{name}-%{version}.tar.gz
URL:		https://github.com/postgis/address_standardizer
BuildRequires:	percona-postgresql%{pgmajorversion}-devel pcre2-devel
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif
Requires:	postgresql%{pgmajorversion}-server
# Follows PGDG: the extension was split out of PostGIS 3.7 and is meant to be
# used alongside it; the postgis3_%{pgmajor} virtual provide survives renames.
Requires:	postgis3_%{pgmajorversion} >= 3.7
# PostGIS <= 3.6 bundled this extension: same control/SQL file names, and the
# compat library link below has the same path as 3.5's real library.
Conflicts:	percona-postgis35_%{pgmajorversion}

%description
The address_standardizer PostgreSQL extension parses a street address
into its components (house number, street name, suffix, ...). It is a
single-line address parser derived from the PAGC address standardizer,
formerly distributed as part of PostGIS and now maintained as a
standalone extension. The companion address_standardizer_data_us
extension provides the US dataset used by the parser.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for address_standardizer
Requires:	%{name}%{?_isa} = %{version}-%{release}

BuildRequires:	llvm-devel clang-devel clang llvm

%description llvmjit
This package provides JIT support for address_standardizer
%endif

%prep
%setup -q

%build
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} install DESTDIR=%{buildroot}
# Databases created with the PostGIS-bundled extension (PostGIS <= 3.6) call
# $libdir/address_standardizer-3; keep that name loadable.
ln -s %{sname}.so %{buildroot}%{pginstdir}/lib/%{sname}-3.so
# Upstream ships only ANY--<version> upgrade scripts. An empty <old>--ANY step
# per PostGIS-bundled version gives ALTER EXTENSION ... UPDATE a path:
# <old> -> ANY -> %{version}. A stub for a version that never existed is harmless.
for mm in 2.2 2.3 2.4 2.5 3.0 3.1 3.2 3.3 3.4 3.5 3.6; do
  for micro in $(seq 0 15); do
    for ext in %{sname} %{sname}_data_us; do
      echo "-- upgrade path from PostGIS-bundled ${ext} ${mm}.${micro}" \
        > %{buildroot}%{pginstdir}/share/extension/${ext}--${mm}.${micro}--ANY.sql
    done
  done
done

%files
%defattr(-,root,root,-)
%doc README.md NEWS.md
%license COPYING
%dir %{pginstdir}/lib
%dir %{pginstdir}/share
%dir %{pginstdir}/share/extension
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/lib/%{sname}-3.so
%{pginstdir}/share/extension/%{sname}*.control
%{pginstdir}/share/extension/%{sname}*.sql

%if %llvm
%files llvmjit
   %dir %{pginstdir}/lib
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %dir %{pginstdir}/lib/bitcode/%{sname}
   %dir %{pginstdir}/lib/bitcode/%{sname}/src
   %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{ADDRESS_STANDARDIZER_VERSION}-1
- Initial packaging of the standalone address_standardizer extension
