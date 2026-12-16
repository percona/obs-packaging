#
# spec file for package arpack-ng
#
# Copyright (c) 2024 SUSE LLC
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

# Ported from openSUSE:Backports:SLE-16.0/arpack-ng rev 1 (srcmd5
# 862378d64d883c49397275defb2fb30e, src.opensuse.org pool/arpack-ng
# leap-16.0 commit a9895dc54b4d, arpack-ng 3.9.1), the package Leap 16
# built armadillo (gdal313) against. Built for SLE_16 and SLE_15_SP7 (package.yaml):
# SLE 16 builds against SUSE:SLFO:1.2 without Package Hub. Changes from
# Backports: Release, the source from the obs/_service download; the serial
# flavour only (no _multibuild, no openmpi parpack flavours, no
# baselibs.conf); no python3-arpack-ng module (PYTHON3=OFF, so no boost
# python/numpy, no eigen3, no python-module-installdir patch and no
# _constraints: the 9 GB memory constraint was for arpackmm/pyarpack, which
# are not built without PYTHON3/EIGEN).
%define so_ver 2
%define libname libarpack%{so_ver}
Name:           arpack-ng
Version:        3.9.1
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Fortran77 subroutines for solving large scale eigenvalue problems
License:        BSD-3-Clause
Group:          System/Libraries
URL:            https://github.com/opencollab/arpack-ng
Source0:        arpack-ng-%{version}.tar.gz
BuildRequires:  blas-devel
BuildRequires:  cmake >= 3.12
BuildRequires:  gcc-c++
BuildRequires:  gcc-fortran
BuildRequires:  lapack-devel
BuildRequires:  libopenblas_pthreads-devel
BuildRequires:  libtool
BuildRequires:  pkg-config

%description
ARPACK is a collection of Fortran77 subroutines designed to solve
large scale eigenvalue problems.

Arpack-ng is the successor of the legacy Arpack. It is fully compatible
with Arpack.

%package        devel
Summary:        Development files for %{name}
Group:          Development/Libraries/Other
Obsoletes:      arpack-devel < %{version}
Provides:       arpack-devel = %{version}
Requires:       %{libname} = %{version}-%{release}
Requires:       blas-devel
Requires:       gcc-fortran
Requires:       lapack-devel

%description    devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%package     -n %{libname}
Summary:        Files needed for developing arpack based applications
Group:          System/Libraries

%description -n %{libname}
ARPACK is a collection of Fortran77 subroutines designed to solve
large scale eigenvalue problems. This package contains the so
library links used for building arpack based applications.

%prep
%autosetup -p1 -n arpack-ng-%{version}

%build
# Force -fPIC, otherwise linking of the test binaries fails
# on aarch64 an ppc64
export FFLAGS="%{optflags} -fPIC"
export FCFLAGS="%{optflags} -fPIC"
export CFLAGS="%{optflags} -fPIC"
export CXXFLAGS="%{optflags} -fPIC"

%cmake \
  -DCMAKE_INSTALL_PREFIX:PATH=%{_prefix} \
  -DCMAKE_INSTALL_LIBDIR:PATH=%{_libdir} \
  -DCMAKE_SKIP_RPATH:BOOL=OFF \
  -DCMAKE_SKIP_INSTALL_RPATH:BOOL=ON \
  -DCMAKE_CXX_COMPILER_VERSION=$(gcc -dumpfullversion) \
  -DMPI:BOOL=OFF \
  -DPYTHON3:BOOL=OFF

%cmake_build

%install
%cmake_install
find %{buildroot} -type f -name "*.la" -delete -print

ln -s EXAMPLES examples

%check
# Need to run with -j1, see https://github.com/opencollab/arpack-ng/issues/439
%define _smp_mflags -j1
%ctest

%post   -n %{libname}           -p /sbin/ldconfig
%postun -n %{libname}           -p /sbin/ldconfig

%files -n %{libname}
%license COPYING
%{_libdir}/*.so.*

%files devel
%doc examples
%doc CHANGES README.md
%{_libdir}/*.so
%{_includedir}/arpack/
%{_libdir}/pkgconfig/*.pc
%{_libdir}/cmake/arpackng

%changelog
