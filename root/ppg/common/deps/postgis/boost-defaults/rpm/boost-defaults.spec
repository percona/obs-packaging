#
# spec file for package boost-defaults
#
# Copyright (c) 2026 SUSE LLC and contributors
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

# Ported from openSUSE:Factory/boost-defaults (rev 29, Boost 1.93.0), built
# for SLE_15_SP7 only (package.yaml). Changes from Factory: version 1.78.0 to
# match the boost-1.78 package, and only the components boost-1.78 builds
# (headers, atomic, chrono, container, date_time, serialization, system,
# thread); no boost-devel, boost-jam or other libraries.
%define boost_version 1_78_0

Name:           boost-defaults
Version:        1.78.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Default Boost C++ Libraries
License:        MIT
Group:          Development/Libraries/C and C++
URL:            https://www.boost.org
BuildArch:      noarch

%description
Boost provides free peer-reviewed portable C++ source libraries. This
package provides the default (unversioned) development package names that
point at the versioned Boost %{version} packages.

%package     -n libboost_headers-devel
Summary:        Development headers for Boost.headers
Group:          Development/Libraries/C and C++
Requires:       libboost_headers%{boost_version}-devel = %{version}

%description -n libboost_headers-devel
Default version of the Boost.headers development package.

%package     -n libboost_atomic-devel
Summary:        Development headers for Boost.atomic
Group:          Development/Libraries/C and C++
Requires:       libboost_atomic%{boost_version}-devel = %{version}

%description -n libboost_atomic-devel
Default version of the Boost.atomic development package.

%package     -n libboost_chrono-devel
Summary:        Development headers for Boost.chrono
Group:          Development/Libraries/C and C++
Requires:       libboost_chrono%{boost_version}-devel = %{version}

%description -n libboost_chrono-devel
Default version of the Boost.chrono development package.

%package     -n libboost_container-devel
Summary:        Development headers for Boost.container
Group:          Development/Libraries/C and C++
Requires:       libboost_container%{boost_version}-devel = %{version}

%description -n libboost_container-devel
Default version of the Boost.container development package.

%package     -n libboost_date_time-devel
Summary:        Development headers for Boost.date_time
Group:          Development/Libraries/C and C++
Requires:       libboost_date_time%{boost_version}-devel = %{version}

%description -n libboost_date_time-devel
Default version of the Boost.date_time development package.

%package     -n libboost_serialization-devel
Summary:        Development headers for Boost.serialization
Group:          Development/Libraries/C and C++
Requires:       libboost_serialization%{boost_version}-devel = %{version}

%description -n libboost_serialization-devel
Default version of the Boost.serialization development package.

%package     -n libboost_system-devel
Summary:        Development headers for Boost.system
Group:          Development/Libraries/C and C++
Requires:       libboost_system%{boost_version}-devel = %{version}

%description -n libboost_system-devel
Default version of the Boost.system development package.

%package     -n libboost_thread-devel
Summary:        Development headers for Boost.thread
Group:          Development/Libraries/C and C++
Requires:       libboost_thread%{boost_version}-devel = %{version}

%description -n libboost_thread-devel
Default version of the Boost.thread development package.

%files

%files -n libboost_headers-devel

%files -n libboost_atomic-devel

%files -n libboost_chrono-devel

%files -n libboost_container-devel

%files -n libboost_date_time-devel

%files -n libboost_serialization-devel

%files -n libboost_system-devel

%files -n libboost_thread-devel

%changelog
