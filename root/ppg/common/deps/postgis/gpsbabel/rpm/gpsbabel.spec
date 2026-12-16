#
# spec file for package gpsbabel
#
# Copyright (c) 2023 SUSE LLC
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

# Ported from openSUSE:Backports:SLE-16.0/gpsbabel rev 1 (srcmd5
# 4bd6f975ac803f3cc71a7d0400f810ca, src.opensuse.org pool/gpsbabel
# leap-16.0 commit f9fca9ed25cf, GPSBabel 1.9.0), the package Leap 16 users
# got. Built for SLE_16 and SLE_15_SP7 (package.yaml): SLE 16 builds against
# SUSE:SLFO:1.2 without Package Hub, and gdal313/gdal313-libs require
# gpsbabel. Changes from Backports:
# - command-line tool only: gpsbabel-no-gui.patch stops CMake from
#   configuring gui/ (gpsbabelfe needs Qt Gui/Widgets/Network/SerialPort/Xml
#   and, for its map preview, Qt WebEngine, which SLFO does not ship); so no
#   gui subpackage, gpsbabelfe, gmapbase.html, desktop file, icon or Qt
#   translations, and no nosolicitation patch (it only touches gui/);
# - BuildRequires cut to what the command-line tool uses: Qt 5 Core
#   (libQt5Core-devel instead of the full libqt5-qtbase-devel), libusb-1.0,
#   zlib and shapelib (libshp-devel from this project, as Backports used the
#   system shapelib); expat and libudev were not used by the 1.9.0 build;
# - Release and the sources from the obs/_service downloads (the PDF manual
#   is upstream's prebuilt one, as in Backports; no doc tools are needed).
Name:           gpsbabel
Version:        1.9.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Converts GPS waypoint, route and track data from one format type to another
License:        GPL-2.0-or-later
Group:          Hardware/Other
URL:            http://www.gpsbabel.org/
Source:         %{name}_1_9_0.tar.gz
Source1:        %{name}-%{version}.pdf
# PATCH-FEATURE-PERCONA gpsbabel-no-gui.patch -- command-line tool only
Patch0:         gpsbabel-no-gui.patch
BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  libQt5Core-devel >= 5.12
BuildRequires:  libusb-1_0-devel
BuildRequires:  pkgconfig
BuildRequires:  pkgconfig(shapelib)
BuildRequires:  pkgconfig(zlib)

%description
GPSBabel converts waypoints, tracks, and routes from one format to
another, whether that format is a common mapping format like Delorme,
Streets and Trips, or even a serial upload or download to a GPS unit
such as those from Garmin and Magellan. By flattening the Tower of
Babel that the authors of various programs for manipulating GPS data
have imposed upon us, it returns to us the ability to freely move our
own waypoint data between the programs and hardware we choose to use.

It contains extensive data manipulation abilities making it a
convenient for server-side processing or as the backend for other
tools.

It does not convert, transfer, send, or manipulate maps. We process
data that may (or may not be) placed on a map, such as waypoints,
tracks, and routes.

%prep
%autosetup -p1 -n gpsbabel-gpsbabel_1_9_0
# Use system shapelib instead of bundled partial shapelib
rm -rf shapelib

# Get rid of bundled zlib
rm -rf zlib/*

%build
%cmake \
  -DGPSBABEL_WITH_LIBUSB=system \
  -DGPSBABEL_WITH_ZLIB=pkgconfig \
  -DGPSBABEL_WITH_SHAPELIB=pkgconfig
%cmake_build
cp %{SOURCE1} ../%{name}.pdf

%install
# Upstream's CMake has no install rules for the tool.
install -m 0755 -d %{buildroot}%{_bindir}
install -m 0755 -p build/gpsbabel %{buildroot}%{_bindir}

%files
%doc AUTHORS README* %{name}.pdf
%license COPYING
%{_bindir}/gpsbabel

%changelog
