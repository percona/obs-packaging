#
# spec file for package armadillo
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

# Ported from openSUSE:Backports:SLE-16.0/armadillo rev 1 (srcmd5
# 15fe5e12536e78204d23fe4c440f05a7, src.opensuse.org pool/armadillo
# leap-16.0 commit 5a2c38d3653a, Armadillo 14.0.1), the package Leap 16
# built gdal313 against. Built for SLE_16 and SLE_15_SP7 (package.yaml): SLE 16
# builds against SUSE:SLFO:1.2 without Package Hub. arpack-ng-devel comes
# from this project (arpack-ng); blas-devel, lapack-devel and superlu-devel
# from SLFO. Changes from Backports: Release, the source from the
# obs/_service download, no doc subpackage (and no Recommends on it), no
# baselibs.conf.
# Armadillo's CMake only enables SuperLU 5.x (ARMA_FindSuperLU5); with
# SLFO's SuperLU 6 the wrapper is built without it, as on Leap 16.
%define soname libarmadillo14
Name:           armadillo
Version:        14.0.1
Release:        %!{PKG_REVISION}%{?dist}
Summary:        C++ matrix library with interfaces to LAPACK and ATLAS
License:        Apache-2.0
Group:          Development/Libraries/C and C++
URL:            https://arma.sourceforge.net/
Source:         %{name}-%{version}.tar.xz
BuildRequires:  arpack-ng-devel
BuildRequires:  blas-devel
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  lapack-devel
BuildRequires:  pkgconfig
BuildRequires:  superlu-devel >= 5.2

%description
Armadillo is a C++ linear algebra library (matrix maths).
Integer, floating point and complex numbers are supported,
as well as a subset of trigonometric and statistics functions.

%package     -n %{soname}
Summary:        C++ matrix library with interfaces to LAPACK and ATLAS
Group:          System/Libraries

%description -n %{soname}
Armadillo is a C++ linear algebra library (matrix maths).
Integer, floating point and complex numbers are supported,
as well as a subset of trigonometric and statistics functions.
Various matrix decompositions are provided through optional
integration with LAPACK and ATLAS libraries.
A delayed evaluation approach is employed (during compile time)
to combine several operations into one and reduce (or eliminate)
the need for temporaries. This is accomplished through recursive
templates and template meta-programming.

This package provides the shared libraries for armadillo.

%package        devel
Summary:        Development headers and documentation for the Armadillo C++ library
Group:          Development/Libraries/C and C++
Requires:       %{soname} = %{version}
Requires:       arpack-ng-devel
Requires:       blas-devel
Requires:       lapack-devel
Requires:       libstdc++-devel
Requires:       superlu-devel >= 4.3

%description    devel
Armadillo is a C++ linear algebra library (matrix maths).
Integer, floating point and complex numbers are supported,
as well as a subset of trigonometric and statistics functions.

This package contains files necessary for development using the
Armadillo C++ library. It contains header files.

%prep
%setup -q
#Convert DOS end-of-line to UNIX end-of-line
sed -i 's/\r$//' README.md
sed -i 's/\r$//' LICENSE.txt
sed -i 's/\r$//' NOTICE.txt

%build
%cmake -DBUILD_SMOKE_TEST:BOOL=ON
%cmake_build

%install
%cmake_install

%check
export LD_LIBRARY_PATH=%{buildroot}%{_libdir}
%ctest

%post -n %{soname} -p /sbin/ldconfig
%postun -n %{soname} -p /sbin/ldconfig

%files -n %{soname}
%license LICENSE.txt NOTICE.txt
%{_libdir}/*.so.*

%files devel
%doc README.md
%{_libdir}/*.so
%{_libdir}/pkgconfig/%{name}.pc
%{_includedir}/armadillo
%{_includedir}/armadillo_bits/
%{_datadir}/Armadillo/

%changelog
