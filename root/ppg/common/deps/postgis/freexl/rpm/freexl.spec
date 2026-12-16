#
# spec file for package freexl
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

# Ported from openSUSE:Backports:SLE-16.0/freexl rev 1 (srcmd5
# daa86e58bbd9ec6d0e14248cb48bf089, src.opensuse.org pool/freexl leap-16.0
# commit 3d3ad089cc40, FreeXL 2.0.0), the package Leap 16 built gdal313
# against. Built for SLE_16 and SLE_15_SP7 (package.yaml): SLE 16 builds against
# SUSE:SLFO:1.2 without Package Hub. Changes from Backports: Release and
# the source from the obs/_service download only.
%define sover   1
%define libname lib%{name}%{sover}
Name:           freexl
Version:        2.0.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Library to extract valid data from within an Excel
License:        GPL-2.0-or-later OR MPL-1.1 OR LGPL-2.1-or-later
Group:          Development/Libraries/C and C++
URL:            https://www.gaia-gis.it/fossil/freexl/index
Source:         %{name}-%{version}.tar.gz
BuildRequires:  fdupes
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(minizip)

%description
FreeXL is an open source library to extract valid data from within an Excel
(.xls) spreadsheet.

%package -n %{libname}
Summary:        Shared library for FreeXL
Group:          System/Libraries

%description -n %{libname}
FreeXL is an open source library to extract valid data from within an Excel
(.xls) spreadsheet.

%package devel
Summary:        Development files for %{name}
Group:          Development/Libraries/C and C++
Requires:       %{libname} = %{version}
Requires:       glibc-devel
Requires:       pkgconfig

%description devel
This package contains all necessary include files and libraries needed to
compile and develop applications that use libspatialite.

%prep
%setup -q

%build
%configure \
  --disable-static
%make_build

%check
%make_build check

%install
%make_install
find %{buildroot} -type f -name "*.la" -delete -print

%post -n %{libname} -p /sbin/ldconfig
%postun -n %{libname} -p /sbin/ldconfig

%files -n lib%{name}1
%license COPYING
%doc AUTHORS README
%{_libdir}/libfreexl.so.%{sover}*

%files devel
%license COPYING
%doc AUTHORS README
%{_includedir}/freexl.h
%{_libdir}/libfreexl.so
%{_libdir}/pkgconfig/freexl.pc

%changelog
