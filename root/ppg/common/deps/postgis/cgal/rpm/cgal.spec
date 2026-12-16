#
# spec file for package cgal
#
# Copyright (c) 2026 SUSE LLC and contributors
# Copyright (c) 2014 Ioda-Net Sàrl, Charmoille, Switzerland.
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

# Ported from openSUSE:Factory/cgal rev 40 (srcmd5
# 17e11190c637ea6910bdc956e6f7f693, CGAL 6.2.1), built for SLE_16 and SLE_15_SP7
# (package.yaml): SLE 16 builds against SUSE:SLFO:1.2 without Package Hub,
# which is where Leap 16 took cgal-devel from, and sfcgal needs
# libcgal-devel >= 5.6. Changes from Factory: no doc and demo/examples
# subpackages (and no doc tarball), no blas/lapack Requires on -devel (the
# headers sfcgal uses do not need them and SLFO names them libblas3 and
# liblapack3), g++ 14 on SLE 15 (as Factory's Leap 15 branch uses 13).
# On SLE_15_SP7 the Boost >= 1.74 comes from boost-1.78 + boost-defaults.
# CGAL is header-only since 5.0: the build only configures and installs the
# headers, the CMake config and the cgal_create_* scripts.
%define _sourcename CGAL
%if 0%{?suse_version} == 1500
# SLE 15 SP7 gets CGAL 5.6.3, the version production EL8 builds sfcgal 2.3.0
# with (EPEL CGAL-devel 5.6.3 + Boost 1.78 + GCC 14 + -DCGAL_DO_NOT_USE_BOOST_MP).
# CGAL 6's CORE number types need Boost.Multiprecision's mpz_int, which that
# define removes, and Boost 1.78's gmp backend cannot convert to __float128
# under GCC >= 13 without it. sfcgal needs CGAL >= 5.6. Same layout as 6.2.1.
%define cgal_version 5.6.3
%else
%define cgal_version 6.2.1
%endif
Name:           cgal
Version:        %{cgal_version}
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Computational Geometry Algorithms Library
License:        GPL-3.0-or-later AND LGPL-3.0-or-later
Group:          Productivity/Graphics/CAD
URL:            https://www.cgal.org/
Source0:        %{_sourcename}-%{version}.tar.xz
BuildRequires:  blas-devel
BuildRequires:  cmake >= 3.14
BuildRequires:  fdupes
%if 0%{?suse_version} == 1500
# CGAL 6 needs C++17; SLE 15's default GCC is 7
BuildRequires:  gcc14-c++
%else
BuildRequires:  gcc-c++
%endif
BuildRequires:  glu-devel
BuildRequires:  gmp-devel
BuildRequires:  lapack-devel
BuildRequires:  libboost_atomic-devel >= 1.74
BuildRequires:  libboost_thread-devel >= 1.74
BuildRequires:  mpfr-devel
BuildRequires:  xz
BuildRequires:  zlib-devel

%description
CGAL provides geometric algorithms in a C++ library.

The library offers data structures and algorithms like
triangulations, Voronoi diagrams, Boolean operations on polygons and
polyhedra, point set processing, arrangements of curves, surface and
volume mesh generation, geometry processing, alpha shapes, convex
hull algorithms, shape analysis, AABB and KD trees.

%package devel
Summary:        Development files and tools for CGAL applications
License:        BSL-1.0 AND GPL-3.0-or-later AND LGPL-3.0-or-later
Group:          Development/Libraries/C and C++
Requires:       cmake
Requires:       gmp-devel
Requires:       libboost_atomic-devel >= 1.74
Requires:       libboost_thread-devel >= 1.74
Requires:       mpfr-devel
Requires:       zlib-devel
#For compatibility with package looking for our old name
Provides:       libcgal-devel = %{version}

%description devel
This package provides the headers files and tools you may need to
develop applications using CGAL.

%prep
%setup -q -n %{_sourcename}-%{version}

%build
%if 0%{?suse_version} == 1500
export CXX=g++-14
%endif
%cmake -DCGAL_INSTALL_LIB_DIR=%{_lib} \
       -DCGAL_INSTALL_DOC_DIR=%{_docdir}/%{name}-doc

%make_build

%install
%cmake_install

# The install puts AUTHORS, CHANGES.md and the LICENSE files under
# %%{_docdir}/cgal-doc; Factory ships that directory in its -doc subpackage.
# Here %%doc and %%license below take them from the source tree instead.
rm -rf %{buildroot}%{_docdir}/%{name}-doc

%if 0%{?suse_version} == 1500
# CGAL 5.6 still installs this macOS-only helper; 6.x dropped it.
rm -f %{buildroot}%{_bindir}/cgal_make_macosx_app
%endif

%fdupes %{buildroot}%{_includedir}

%files devel
%license LICENSE*
%doc AUTHORS CHANGES.md
%{_includedir}/CGAL
%{_libdir}/cmake/CGAL
%{_bindir}/cgal_create_CMakeLists
%{_bindir}/cgal_create_cmake_script
%{_mandir}/man1/cgal_create_cmake_script.1%{?ext_man}

%changelog
