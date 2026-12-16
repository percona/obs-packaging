#
# spec file for package hdf5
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

# Ported from openSUSE:Backports:SLE-16.0/hdf5 rev 1 (srcmd5
# 7462d8cf7a9b49ccd5ce53b02fed6472, src.opensuse.org pool/hdf5 leap-16.0
# commit a72f9cd7c11f, HDF5 1.14.6), the package Leap 16 built gdal313
# against. Built for SLE_16 and SLE_15_SP7 (package.yaml): SLE 16 builds against
# SUSE:SLFO:1.2 without Package Hub. gdal313.spec needs hdf5 and
# hdf5-devel; netcdf (this project) needs hdf5-devel.
# Changes from Backports:
# - serial flavour only: no _multibuild, no openmpi/mvapich2 flavours, no
#   mpi macros or my_* prefixes (plain /usr layout, the non-MPI package
#   names), no generated baselibs.conf, no rpmlintrc (its filters were for
#   the examples and the multibuild/HPC packages);
# - no Fortran libraries (HDF5_BUILD_FORTRAN=OFF): gdal313 does not use
#   them, so no libhdf5_fortran310/libhdf5_hl_fortran310, no h5fc/h5hlfc,
#   no Fortran modules;
# - no examples subpackage and no devel-static (static was off already);
# - no test suite (BUILD_TESTING=OFF, no %%check): it is long-running, and
#   without it the libhdf5_test copy hack goes too, so no _constraints;
# - no 32-bit Arm tests patch; Release and the obs/_service source.
%define sonum 310
%define pname hdf5
%define __builder ninja

Name:           hdf5
Version:        1.14.6
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Command-line programs for the HDF5 scientific data format
License:        BSD-3-Clause
Group:          Productivity/Scientific/Other
URL:            https://www.hdfgroup.org/HDF5/
Source0:        %{pname}-%{version}.tar.gz
# PATCH-FIX-UPSTREAM hdf5-cmake-fix-script-paths.patch badshah400@gmail.com -- Fix paths in scripts when built using cmake
Patch0:         hdf5-cmake-fix-script-paths.patch
# not really needed but we want to get noticed if hdf5 doesn' t know our host
Patch2:         hdf5-1.8.11-abort_unknown_host_config.patch
Patch5:         PPC64LE-Fix-long-double-handling.patch

BuildRequires:  cmake
BuildRequires:  fdupes
BuildRequires:  gcc-c++
BuildRequires:  hostname
BuildRequires:  ninja
BuildRequires:  zlib-devel
Requires:       lib%{pname}-%{sonum} = %{version}
Requires:       lib%{pname}_cpp%{sonum} = %{version}
Requires:       lib%{pname}_hl%{sonum} = %{version}
Requires:       lib%{pname}_hl_cpp%{sonum} = %{version}
Requires:       lib%{pname}_tools%{sonum} = %{version}

%description
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the serial version utility functions for working
with HDF5 files.

%package -n     lib%{pname}-%{sonum}
Summary:        Shared libraries for the HDF5 scientific data format
# To avoid unresolvable errors due to multiple providers of the library
Group:          System/Libraries
Provides:       lib%{pname} = %{version}
Obsoletes:      lib%{pname} < %{version}

%description -n lib%{pname}-%{sonum}
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the serial version of the HDF5 runtime libraries.

%package -n     lib%{pname}_hl%{sonum}
Summary:        High-level shared libraries for the HDF5 scientific data format
# To avoid unresolvable errors due to multiple providers of the library
Group:          System/Libraries
Provides:       lib%{pname}_hl = %{version}
Obsoletes:      lib%{pname}_hl < %{version}

%description -n lib%{pname}_hl%{sonum}
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the serial version of the high-level HDF5
runtime libraries.

%package -n     lib%{pname}_cpp%{sonum}
Summary:        Shared libraries for the HDF5 scientific data format
# To avoid unresolvable errors due to multiple providers of the library
Group:          System/Libraries
Provides:       lib%{pname}_cpp = %{version}
Obsoletes:      lib%{pname}_cpp < %{version}

%description -n lib%{pname}_cpp%{sonum}
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the HDF5 runtime libraries.

%package -n     lib%{pname}_hl_cpp%{sonum}
Summary:        High-level shared libraries for the HDF5 scientific data format
# To avoid unresolvable errors due to multiple providers of the library
Group:          System/Libraries
Provides:       lib%{pname}_hl_cpp = %{version}
Obsoletes:      lib%{pname}_hl_cpp < %{version}

%description -n lib%{pname}_hl_cpp%{sonum}
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the the high-level HDF5 runtime libraries.

%package -n     lib%{pname}_tools%{sonum}
Summary:        Shared libraries for the HDF5 scientific data format
# To avoid unresolvable errors due to multiple providers of the library
Group:          System/Libraries
Provides:       lib%{pname}_tools = %{version}
Obsoletes:      lib%{pname}_tools < %{version}

%description -n lib%{pname}_tools%{sonum}
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains the HDF5 runtime libraries.

%package -n %{pname}-devel-data
Summary:        Development data files for %{name}
Group:          Development/Libraries/Other
BuildArch:      noarch

%description -n %{pname}-devel-data
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains generic files needed to create projects that use
any version of HDF5.

%package devel
Summary:        Development files for %{name}
Group:          Development/Libraries/C and C++
Requires:       %{name} = %{version}
Requires:       %{pname}-devel-data = %{version}
Requires:       lib%{pname}-%{sonum} = %{version}
Requires:       lib%{pname}_cpp%{sonum} = %{version}
Requires:       lib%{pname}_hl%{sonum} = %{version}
Requires:       lib%{pname}_hl_cpp%{sonum} = %{version}
Requires:       lib%{pname}_tools%{sonum} = %{version}
Requires:       zlib-devel

%description devel
HDF5 is a data model, library, and file format for storing and
managing data. It supports an unlimited variety of datatypes.

This package contains all files needed to create projects that use
the serial version of HDF5.

%prep
%autosetup -N -n %{pname}-%{version}
%patch -P 0 -p1
%patch -P 2 -p0 -b .abort_unknown_host_config
%patch -P 5 -p1

%build
export CFLAGS="%{optflags}"
export CXXFLAGS="%{optflags}"

# NOTE 1: -DALLOW_UNSUPPORTED=ON is required to build the thread-safe C
# library together with the (non-thread-safe) C++ and high-level
# libraries.  Since our users are going to be accessing this through other
# programs, this doesn't matter.

# NOTE 2: It is absolutely critical to set explicitly the CMAKE_<LANG>_COMPILER
# options, especially when ccache is used to speed up builds. Otherwise, the
# scripts `h5cc` and libhdf5.settings embed incorrect values of the compiler
# (e.g. ccache instead of gcc) causing major issues downstream.

%cmake \
  -DCMAKE_C_COMPILER:FILEPATH="%{_bindir}/cc" \
  -DCMAKE_CXX_COMPILER:FILEPATH="%{_bindir}/c++" \
  -DCMAKE_SKIP_INSTALL_RPATH:BOOL=ON \
  -DALLOW_UNSUPPORTED:BOOL=ON \
  -DBUILD_STATIC_LIBS:BOOL=OFF \
  -DBUILD_TESTING:BOOL=OFF \
  -DHDF5_INSTALL_CMAKE_DIR:PATH=%{_lib}/cmake/hdf5 \
  -DHDF5_BUILD_CPP_LIB:BOOL=ON \
  -DHDF5_BUILD_EXAMPLES:BOOL=OFF \
  -DHDF5_BUILD_FORTRAN:BOOL=OFF \
  -DHDF5_BUILD_HL_GIF_TOOLS:BOOL=OFF \
  -DHDF5_BUILD_HL_LIB:BOOL=ON \
  -DHDF5_BUILD_PARALLEL_TOOLS:BOOL=OFF \
  -DHDF5_BUILD_TOOLS:BOOL=ON \
  -DHDF5_ENABLE_DEPRECATED_SYMBOLS:BOOL=ON \
  -DHDF5_ENABLE_PARALLEL:BOOL=OFF \
  -DHDF5_ENABLE_SZIP_SUPPORT:BOOL=OFF \
  -DHDF5_ENABLE_THREADSAFE:BOOL=ON \
  -DHDF5_USE_GNU_DIRS:BOOL=ON \
%{nil}

# Remove timestamp/buildhost/kernel version
export SDE_DATE=$(date -d @${SOURCE_DATE_EPOCH} -u)
export UNAME_M_O=$(uname -m -o)
sed -i -e "s/\(Configured on: \).*/\1 $SDE_DATE/" \
       -e "s#\(Uname information: \).*#\1 $UNAME_M_O#" \
       -e "s/\(Configured by: \).*/\1 abuild@OBS/" \
       src/libhdf5.settings

%cmake_build

%install
%cmake_install
find %{buildroot} -type f -name "*.la" -delete -print

# Delete %%doc files from all possible combinations of dirs
rm -rf %{buildroot}%{_prefix}/share/COPYING \
       %{buildroot}%{_docdir}/%{name}/ \
%{nil}

sed -Ei "1{s@/usr/bin/env bash@%{_bindir}/bash@}" %{buildroot}%{_bindir}/h5fuse

# rpm macro for version checking
mkdir -p %{buildroot}%{_rpmconfigdir}/macros.d/
cat > %{buildroot}%{_rpmconfigdir}/macros.d/macros.hdf5 <<EOF
#
# RPM macros for hdf5 packaging
#
%_hdf5_sonum  %{sonum}
%_hdf5_version  %{version}
EOF

%fdupes %{buildroot}/%{_includedir}/
%fdupes -s %{buildroot}/%{_datadir}

%ldconfig_scriptlets -n lib%{pname}-%{sonum}
%ldconfig_scriptlets -n lib%{pname}_cpp%{sonum}
%ldconfig_scriptlets -n lib%{pname}_hl%{sonum}
%ldconfig_scriptlets -n lib%{pname}_hl_cpp%{sonum}
%ldconfig_scriptlets -n lib%{pname}_tools%{sonum}

%files -n %{pname}-devel-data
%{_rpmconfigdir}/macros.d/macros.hdf5

%files -n %{name}
%{_bindir}/h5clear
%{_bindir}/h5copy
%{_bindir}/h5debug
%{_bindir}/h5delete
%{_bindir}/h5diff
%{_bindir}/h5dump
%{_bindir}/h5format_convert
%{_bindir}/h5fuse
%{_bindir}/h5import
%{_bindir}/h5jam
%{_bindir}/h5ls
%{_bindir}/h5mkgrp
%{_bindir}/h5perf_serial
%{_bindir}/h5repack
%{_bindir}/h5repart
%{_bindir}/h5stat
%{_bindir}/h5unjam
%{_bindir}/h5watch
%{_bindir}/mirror_server*

%files -n lib%{pname}-%{sonum}
%doc ACKNOWLEDGMENTS README.md
%license COPYING
%doc release_docs/HISTORY-1_14.txt
%doc release_docs/RELEASE.txt
%defattr(0755,root,root)
%{_libdir}/libhdf5.so.%{sonum}
%{_libdir}/libhdf5.so.%{sonum}.*

%files -n lib%{pname}_hl%{sonum}
%license COPYING
%defattr(0755,root,root)
%{_libdir}/libhdf5_hl.so.%{sonum}
%{_libdir}/libhdf5_hl.so.%{sonum}.*

%files -n lib%{pname}_cpp%{sonum}
%license COPYING
%defattr(0755,root,root)
%{_libdir}/libhdf5_cpp.so.%{sonum}
%{_libdir}/libhdf5_cpp.so.%{sonum}.*

%files -n lib%{pname}_hl_cpp%{sonum}
%license COPYING
%defattr(0755,root,root)
%{_libdir}/libhdf5_hl_cpp.so.%{sonum}
%{_libdir}/libhdf5_hl_cpp.so.%{sonum}.*

%files -n lib%{pname}_tools%{sonum}
%license COPYING
%defattr(0755,root,root)
%{_libdir}/libhdf5_tools.so.%{sonum}
%{_libdir}/libhdf5_tools.so.%{sonum}.*

%files devel
%doc release_docs/HISTORY-1_14.txt
%doc release_docs/RELEASE.txt
%doc ACKNOWLEDGMENTS README.md
%doc release_docs/USING_HDF5_CMake.txt
%{_bindir}/h5c++
%{_bindir}/h5cc
%{_bindir}/h5hlc++
%{_bindir}/h5hlcc
%{_includedir}/*.h
%{_libdir}/*.so
%{_libdir}/*.settings
%{_libdir}/pkgconfig/*.pc
%dir %{_libdir}/cmake
%{_libdir}/cmake/hdf5/

%changelog
