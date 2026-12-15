#
# spec file for package superlu
#
# Copyright (c) 2021 SUSE LLC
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

# Ported from openSUSE:Backports:SLE-15-SP3/superlu (5.2.2), built for
# SLE_15_SP7 only (package.yaml): SP7 ships libsuperlu5 in Package Hub only,
# which is not an allowed repository. Changes: Release, the source from the
# obs/_service (git tag without mc64ad.c), the serial flavor only (no HPC
# flavors, no _multibuild), no baselibs.conf.

%define _sover 5
%define libname lib%{name}%{_sover}

Name:           superlu
Summary:        A general purpose library for the direct solution of linear equations
License:        BSD-3-Clause
Group:          Productivity/Scientific/Math
Version:        5.2.2
Release:        %!{PKG_REVISION}%{?dist}
URL:            https://portal.nersc.gov/project/sparse/superlu/
Source0:        superlu-%{version}.tar.gz
Source2:        README.SUSE
# PATCH-FIX-OPENSUSE superlu-5.2-remove-mc64ad.patch [bnc#796236]
# The Harwell Subroutine Library (HSL) routine mc64ad.c have been removed
# from the original sources for legal reasons. This patch disables the inclusion of
# this routine in the library which, however, remains fully functional
Patch3:         superlu-5.2-remove-mc64ad.patch
Patch4:         superlu-examples_Makefile_remove_itersol.patch
Patch5:         superlu-make.linux.patch
BuildRequires:  blas-devel
BuildRequires:  cmake >= 2.8.12
BuildRequires:  fdupes
BuildRequires:  gcc-fortran
BuildRequires:  tcsh

%description
SuperLU is an algorithm that uses group theory to optimize LU
decomposition of sparse matrices.

%package -n %libname
Summary:        SuperLU matrix solver
Group:          System/Libraries

%description -n %libname
SuperLU is an algorithm that uses group theory to optimize LU
decomposition of sparse matrices.

%package        devel
Summary:        Headers and development library for lib%{name}%{_sover}
Group:          Development/Libraries/C and C++
Requires:       %libname = %version

%description    devel
SuperLU headers and libraries files needed for development

%prep
%setup -q -n superlu-%{version}
%patch3 -p1
%patch4 -p1
%patch5 -p1
cp %SOURCE2 ./

%build
%cmake \
  -DCMAKE_BUILD_TYPE=Release -DUSE_XSDK_DEFAULTS='TRUE' -Denable_tests=OFF
make %{?_smp_mflags}

%install
%cmake_install
#fix permissions
chmod 644 MATLAB/*
cp FORTRAN/README README.fortran

%post -n %libname -p /sbin/ldconfig
%postun -n %libname -p /sbin/ldconfig

%files -n %libname
%doc README MATLAB README.SUSE
%{_libdir}/*.so.*

%files devel
%doc README.fortran
%{_includedir}/*
%{_libdir}/*.so
%dir %{_libdir}/cmake/
%dir %{_libdir}/cmake/superlu/
%{_libdir}/cmake/superlu/*.cmake
%{_libdir}/pkgconfig/superlu.pc

%changelog
