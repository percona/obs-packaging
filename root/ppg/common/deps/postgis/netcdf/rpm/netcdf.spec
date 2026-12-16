#
# spec file for package netcdf
#
# Copyright (c) 2025 SUSE LLC
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.

# Please submit bugfixes or comments via https://bugs.opensuse.org/
#

# Ported from openSUSE:Backports:SLE-16.0/netcdf rev 1 (srcmd5
# 30dc793a939f3e35f7932b30164e654c, src.opensuse.org pool/netcdf leap-16.0
# commit d0075bb3822f, NetCDF-C 4.9.2), the package Leap 16 built gdal313
# against. Built for SLE_16 and SLE_15_SP7 (package.yaml): SLE 16 builds against
# SUSE:SLFO:1.2 without Package Hub. gdal313.spec needs netcdf-devel >= 4.7
# (build) and netcdf >= 4.7 (gdal313-libs); hdf5-devel comes from this
# project (hdf5).
# Changes from Backports:
# - serial flavour only: no _multibuild, no openmpi/mvapich2 flavours, no
#   mpi prefixes, environment-module files or hpc flags, no generated
#   baselibs.conf; plain /usr layout with the non-MPI package names;
# - no devel-static subpackage (--disable-static, no fat LTO objects);
# - no gcc-fortran: netcdf-c has no Fortran code (that is netcdf-fortran);
# - no valgrind checks; nc-config.1 shipped uncompressed (brp compresses
#   man pages); Release and the obs/_service source.
%define pname netcdf
%define sonum   19

# Keep disabled until properly set up on HDF5 library side
%bcond_with plugins

ExcludeArch:    s390 s390x i586 %arm

Name:           netcdf
Summary:        Command-line programs for the NetCDF scientific data format
License:        NetCDF
Group:          Productivity/Scientific/Other
Version:        4.9.2
Release:        %!{PKG_REVISION}%{?dist}
URL:            https://www.unidata.ucar.edu/software/netcdf/
Source:         %{pname}-c-%{version}.tar.gz
Source1:        nc-config.1
Patch6:         parseServers-Fix-uninitialized-variable-simplify-error-path.patch
Patch8:         val_NC_check_voff-Fix-uninitialized-variable-warning.patch
Patch9:         pr_att-Fix-uninitialized-variable.patch
Patch10:        NCD4_dumpbytes-Add-missing-initialization-of-float-types.patch
Patch11:        NCZ_def_var_chunking-make-sure-cs-is-set-before-used.patch
Patch12:        Fix-spurious-uninitialized-variable-warning.patch

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  gawk
BuildRequires:  gcc-c++
BuildRequires:  hdf5-devel
BuildRequires:  libcurl-devel >= 7.18.0
BuildRequires:  libhdf5_hl
BuildRequires:  libtool
BuildRequires:  pkg-config
BuildRequires:  unzip
BuildRequires:  zlib-devel >= 1.2.5
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(libzstd)
Requires:       lib%{pname}%{sonum} = %{version}

%description
NetCDF is a set of software libraries and self-describing,
machine-independent data formats that support the creation, access,
and sharing of array-oriented scientific data.

This package contains utility functions for working with NetCDF files.

%package -n     lib%{pname}%{sonum}
Summary:        Shared libraries for the NetCDF scientific data format
Group:          Productivity/Scientific/Other
# To avoid unresolvable errors due to multiple providers of the library
%{requires_eq \--whatprovides libhdf5}
%{requires_eq \--whatprovides libhdf5_hl}

%description -n lib%{pname}%{sonum}
NetCDF is a set of software libraries and self-describing,
machine-independent data formats that support the creation, access,
and sharing of array-oriented scientific data.

NetCDF (network Common Data Form) is an interface for array-oriented
data access and a collection of software libraries
for C, Fortran, C++, and Perl that provides an implementation of the
interface. The NetCDF library also defines a machine-independent
format for representing scientific data. Together, the interface,
library, and format support the creation, access, and sharing of
scientific data.

NetCDF data is:
   - Self-Describing: A NetCDF file includes information about the
     data it contains.
   - Network-transparent:  A NetCDF file is represented in a form that
     can be accessed by computers with different ways of storing
     integers, characters, and floating-point numbers.
   - Direct-access:  A small subset of a large dataset may be accessed
     efficiently, without first reading through all the preceding
     data.
   - Appendable:  Data can be appended to a NetCDF dataset along one
     dimension without copying the dataset or redefining its
     structure. The structure of a NetCDF dataset can be changed,
     though this sometimes causes the dataset to be copied.
   - Sharable:  One writer and multiple readers may simultaneously
     access the same NetCDF file.

This package contains the NetCDF runtime libraries.

%package   devel-data
Summary:        Development data files for %{name}
Group:          Development/Libraries/C and C++
Provides:       %{pname}-rpm-macros = %version
Conflicts:      otherproviders(%{pname}-rpm-macros)

%description devel-data
NetCDF is a set of software libraries and self-describing,
machine-independent data formats that support the creation, access,
and sharing of array-oriented scientific data.

This package contains generic files needed to create projects that use
any version of NetCDF.

%package devel
Summary:        Development files for %{name}
Group:          Development/Libraries/C and C++
Requires:       lib%{pname}%{sonum} = %{version}
Requires:       %{pname}-devel-data = %{version}
Requires:       libcurl-devel >= 7.18.0
Requires:       pkgconfig
Requires:       zlib-devel >= 1.2.5
%{requires_eq hdf5-devel}

%description devel
NetCDF is a set of software libraries and self-describing,
machine-independent data formats that support the creation, access,
and sharing of array-oriented scientific data.

This package contains all files needed to create projects that use NetCDF.

%prep
%setup -q -n %{pname}-c-%{version}
%autopatch -p1

# Fix spurious-executable-perm RPMLINT warning
chmod a-x RELEASE_NOTES.md

%build
export CC=gcc CXX=g++
autoreconf -fv
export CFLAGS="%{optflags}"
export CXXFLAGS="%{optflags}"
%configure \
    --enable-shared \
    --enable-netcdf-4 \
    --enable-dap \
    --enable-extra-example-tests \
    --disable-dap-remote-tests \
    --with-pic \
    --disable-doxygen \
    --disable-static \
%if %{with plugins}
    --enable-plugins \
    --with-plugin-dir=%{_libdir}/hdf5/plugin/
%else
    --disable-plugins \
%endif
#    --enable-logging \

%make_build
# Build tests without executing
%make_build check TESTS=""

%install
make install DESTDIR="%{buildroot}"

mkdir -p %{buildroot}%{_mandir}/man1
install -m644 %{S:1} %{buildroot}%{_mandir}/man1
rm -f %{buildroot}%{_libdir}/*.la

# install netcdf_par.h which is skipped when mpicc in not detected
install -m644 include/netcdf_par.h %{buildroot}%{_includedir}/netcdf_par.h

# rpm macro for version checking
mkdir -p %{buildroot}%{_rpmmacrodir}
cat > %{buildroot}%{_rpmmacrodir}/macros.netcdf <<EOF
#
# RPM macros for hdf5 packaging
#
%_netcdf_sonum  %{sonum}
%_netcdf_version  %{version}
EOF

%check
make check

%post -n lib%{pname}%{sonum} -p /sbin/ldconfig
%postun -n lib%{pname}%{sonum} -p /sbin/ldconfig

%files
%license COPYRIGHT
%doc README.md RELEASE_NOTES.md
%{_bindir}/*
%exclude %{_bindir}/nc-config
%{_mandir}/man1/*

%files -n lib%{pname}%{sonum}
%{_libdir}/libnetcdf.so.%{sonum}*

%files devel-data
%{_rpmmacrodir}/macros.netcdf

%files devel
%{_bindir}/nc-config
%{_includedir}/*
%{_libdir}/*.so
%{_libdir}/pkgconfig/netcdf.pc
%{_mandir}/man3/*
%{_libdir}/libnetcdf.settings

%changelog
