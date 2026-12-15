#
# spec file for package boost
#
# Copyright (c) 2022 SUSE LLC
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

# Ported from openSUSE:Factory/boost rev 154 (srcmd5
# e9a08e3f504d4275977418402c791755, Boost 1.78.0), built for SLE_15_SP7 only
# (package.yaml): SP7 ships Boost 1.66, and CGAL 6.x / SFCGAL need >= 1.74 /
# >= 1.69. Changes from Factory: only the "base" flavour, reduced to the
# headers and the libraries cgal and sfcgal use (atomic, chrono, container,
# date_time, serialization, system, thread); no MPI, Python, HPC, docs,
# quickbook, Boost.Jam, stacktrace or other libraries; the unversioned
# libboost_*-devel names come from boost-defaults. Library packages are
# versioned (libboost_<lib>1_78_0) so they install next to SLE 15's 1.66
# ones; the -devel packages conflict with the 1.66 ones (same /usr/include/boost).
# Source from the obs/_service download.
%define ver 1.78.0
%define library_version 1_78_0

Name:           boost
Version:        1.78.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Boost C++ Libraries
License:        BSL-1.0
Group:          Development/Libraries/C and C++
URL:            https://www.boost.org
Source0:        boost_%{library_version}.tar.bz2
Patch1:         boost-thread.patch
Patch2:         boost-no_type_punning.patch
Patch4:         boost-pool_check_overflow.patch
Patch5:         boost-strict_aliasing.patch
Patch7:         boost-rpmoptflags-only.patch
Patch9:         boost-aarch64-flags.patch
Patch18:        dynamic_linking.patch
Patch21:        boost-remove-cmakedir.patch
Patch22:        boost-process.patch
Patch23:        0001-b2-fix-install.patch
BuildRequires:  gcc-c++
BuildRequires:  zlib-devel

%description
Boost provides free peer-reviewed portable C++ source libraries. The
emphasis is on libraries that work well with the C++ Standard Library.
This package is a reduced build of Boost %{version}: the headers and the
runtime libraries CGAL and SFCGAL need.

%package     -n libboost_headers%{library_version}-devel
Summary:        Development headers for Boost
Group:          Development/Libraries/C and C++
Requires:       boost-license%{library_version}
Requires:       libstdc++-devel
Conflicts:      libboost_headers-devel < %{version}
Conflicts:      libboost_headers-devel-impl
Conflicts:      libboost_headers1_66_0-devel
Provides:       libboost_headers-devel-impl = %{version}

%description -n libboost_headers%{library_version}-devel
A collection of header-only libraries for Boost.

%package     -n boost-license%{library_version}
Summary:        Boost License
Group:          Development/Libraries/C and C++
Provides:       boost-license = %{version}-%{release}
BuildArch:      noarch

%description -n boost-license%{library_version}
This package contains the license boost is provided under.

%package     -n libboost_atomic%{library_version}
Summary:        Boost.Atomic runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_atomic%{library_version}
Run-time support for Boost.Atomic, atomic data types and operations on them, as well as memory ordering constraints.

%package     -n libboost_atomic%{library_version}-devel
Summary:        Development headers for Boost.atomic
Group:          Development/Libraries/C and C++
Requires:       libboost_atomic%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_atomic-devel-impl
Conflicts:      libboost_atomic1_66_0-devel
Provides:       libboost_atomic-devel-impl = %{version}

%description -n libboost_atomic%{library_version}-devel
Development files for Boost.atomic.

%package     -n libboost_chrono%{library_version}
Summary:        The Boost::Chrono runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_chrono%{library_version}
This package contains the Boost::Chrono runtime library.

%package     -n libboost_chrono%{library_version}-devel
Summary:        Development headers for Boost.chrono
Group:          Development/Libraries/C and C++
Requires:       libboost_chrono%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_chrono-devel-impl
Conflicts:      libboost_chrono1_66_0-devel
Provides:       libboost_chrono-devel-impl = %{version}

%description -n libboost_chrono%{library_version}-devel
Development files for Boost.chrono.

%package     -n libboost_container%{library_version}
Summary:        Boost.Container runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_container%{library_version}
This package contains the Boost.Container runtime library.

%package     -n libboost_container%{library_version}-devel
Summary:        Development headers for Boost.container
Group:          Development/Libraries/C and C++
Requires:       libboost_container%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_container-devel-impl
Conflicts:      libboost_container1_66_0-devel
Provides:       libboost_container-devel-impl = %{version}

%description -n libboost_container%{library_version}-devel
Development files for Boost.container.

%package     -n libboost_date_time%{library_version}
Summary:        Boost.DateTime runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_date_time%{library_version}
This package contains the Boost.DateTime runtime library.

%package     -n libboost_date_time%{library_version}-devel
Summary:        Development headers for Boost.date_time
Group:          Development/Libraries/C and C++
Requires:       libboost_date_time%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_date_time-devel-impl
Conflicts:      libboost_date_time1_66_0-devel
Provides:       libboost_date_time-devel-impl = %{version}

%description -n libboost_date_time%{library_version}-devel
Development files for Boost.date_time.

%package     -n libboost_serialization%{library_version}
Summary:        Boost.Serialization runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_serialization%{library_version}
This package contains the Boost.Serialization runtime library (narrow and wide character variants).

%package     -n libboost_serialization%{library_version}-devel
Summary:        Development headers for Boost.serialization
Group:          Development/Libraries/C and C++
Requires:       libboost_serialization%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_serialization-devel-impl
Conflicts:      libboost_serialization1_66_0-devel
Provides:       libboost_serialization-devel-impl = %{version}

%description -n libboost_serialization%{library_version}-devel
Development files for Boost.serialization.

%package     -n libboost_system%{library_version}
Summary:        Boost.System runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_system%{library_version}
This package contains the Boost.System stub library.

%package     -n libboost_system%{library_version}-devel
Summary:        Development headers for Boost.system
Group:          Development/Libraries/C and C++
Requires:       libboost_system%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_system-devel-impl
Conflicts:      libboost_system1_66_0-devel
Provides:       libboost_system-devel-impl = %{version}

%description -n libboost_system%{library_version}-devel
Development files for Boost.system.

%package     -n libboost_thread%{library_version}
Summary:        Boost.Thread runtime library
Group:          System/Libraries
Requires:       boost-license%{library_version}

%description -n libboost_thread%{library_version}
This package contains the Boost.Thread runtime library.

%package     -n libboost_thread%{library_version}-devel
Summary:        Development headers for Boost.thread
Group:          Development/Libraries/C and C++
Requires:       libboost_thread%{library_version} = %{version}
Requires:       libboost_headers%{library_version}-devel = %{version}
Requires:       libboost_chrono%{library_version}-devel = %{version}
Requires:       libboost_container%{library_version}-devel = %{version}
Requires:       libboost_date_time%{library_version}-devel = %{version}
Requires:       libstdc++-devel
Conflicts:      boost-devel < 1.63
Conflicts:      libboost_thread-devel-impl
Conflicts:      libboost_thread1_66_0-devel
Provides:       libboost_thread-devel-impl = %{version}

%description -n libboost_thread%{library_version}-devel
Development files for Boost.thread.

%prep
%setup -q -n boost_%{library_version}
# everything in the tarball has the executable flag set ...
find -type f ! \( -name \*.sh -o -name \*.py -o -name \*.pl \) -exec chmod -x {} +
%patch1 -p1
%patch2
%patch4
%patch5
%patch7
%patch9 -p1
%patch18 -p1
%patch21 -p1
%patch22 -p2
%patch23 -p1

%build
find . -type f -exec chmod u+w {} +

cat << EOF >user-config.jam
import os ;
local RPM_OPT_FLAGS = [ os.environ RPM_OPT_FLAGS ] ;
using gcc : : : <compileflags>\$(RPM_OPT_FLAGS) ;
project user-config ;
EOF

./bootstrap.sh \
    --prefix=%{_prefix} --exec-prefix=%{_bindir} \
    --libdir=%{_libdir} --includedir=%{_includedir} \
    --with-toolset=gcc

./b2 -d+2 -q --user-config=./user-config.jam \
    --debug-configuration \
    --build-type=minimal --build-dir=./build \
    --stagedir=./stage %{?_smp_mflags} \
    --with-atomic --with-chrono --with-container --with-date_time \
    --with-serialization --with-system --with-thread \
    threading=multi link=shared runtime-link=shared stage

%install
./b2 -d+2 -q \
     --debug-configuration \
     --build-type=minimal --build-dir=./build --stagedir=./stage \
     --prefix=%{buildroot}%{_prefix} --exec-prefix=%{buildroot}%{_bindir} \
     --libdir=%{buildroot}%{_libdir} --includedir=%{buildroot}%{_includedir} \
     --user-config=./user-config.jam \
     --with-atomic --with-chrono --with-container --with-date_time \
     --with-serialization --with-system --with-thread \
     threading=multi link=shared runtime-link=shared install

%post -n libboost_atomic%{library_version} -p /sbin/ldconfig
%post -n libboost_chrono%{library_version} -p /sbin/ldconfig
%post -n libboost_container%{library_version} -p /sbin/ldconfig
%post -n libboost_date_time%{library_version} -p /sbin/ldconfig
%post -n libboost_serialization%{library_version} -p /sbin/ldconfig
%post -n libboost_system%{library_version} -p /sbin/ldconfig
%post -n libboost_thread%{library_version} -p /sbin/ldconfig

%postun -n libboost_atomic%{library_version} -p /sbin/ldconfig
%postun -n libboost_chrono%{library_version} -p /sbin/ldconfig
%postun -n libboost_container%{library_version} -p /sbin/ldconfig
%postun -n libboost_date_time%{library_version} -p /sbin/ldconfig
%postun -n libboost_serialization%{library_version} -p /sbin/ldconfig
%postun -n libboost_system%{library_version} -p /sbin/ldconfig
%postun -n libboost_thread%{library_version} -p /sbin/ldconfig

%files -n libboost_headers%{library_version}-devel
%dir %{_libdir}/cmake
%dir %{_libdir}/cmake/Boost-%{version}
%dir %{_libdir}/cmake/boost_headers-%{version}
%dir %{_includedir}/boost
%{_libdir}/cmake/BoostDetectToolset-%{version}.cmake
%{_libdir}/cmake/Boost-%{version}/*
%{_libdir}/cmake/boost_headers-%{version}/*
%{_includedir}/boost/*

%files -n boost-license%{library_version}
%license LICENSE_1_0.txt

%files -n libboost_atomic%{library_version}
%{_libdir}/libboost_atomic.so.%{version}

%files -n libboost_atomic%{library_version}-devel
%dir %{_libdir}/cmake/boost_atomic-%{version}
%{_libdir}/cmake/boost_atomic-%{version}/*
%{_libdir}/libboost_atomic.so

%files -n libboost_chrono%{library_version}
%{_libdir}/libboost_chrono.so.%{version}

%files -n libboost_chrono%{library_version}-devel
%dir %{_libdir}/cmake/boost_chrono-%{version}
%{_libdir}/cmake/boost_chrono-%{version}/*
%{_libdir}/libboost_chrono.so

%files -n libboost_container%{library_version}
%{_libdir}/libboost_container.so.%{version}

%files -n libboost_container%{library_version}-devel
%dir %{_libdir}/cmake/boost_container-%{version}
%{_libdir}/cmake/boost_container-%{version}/*
%{_libdir}/libboost_container.so

%files -n libboost_date_time%{library_version}
%{_libdir}/libboost_date_time.so.%{version}

%files -n libboost_date_time%{library_version}-devel
%dir %{_libdir}/cmake/boost_date_time-%{version}
%{_libdir}/cmake/boost_date_time-%{version}/*
%{_libdir}/libboost_date_time.so

%files -n libboost_serialization%{library_version}
%{_libdir}/libboost_serialization.so.%{version}
%{_libdir}/libboost_wserialization.so.%{version}

%files -n libboost_serialization%{library_version}-devel
%dir %{_libdir}/cmake/boost_serialization-%{version}
%dir %{_libdir}/cmake/boost_wserialization-%{version}
%{_libdir}/cmake/boost_serialization-%{version}/*
%{_libdir}/cmake/boost_wserialization-%{version}/*
%{_libdir}/libboost_serialization.so
%{_libdir}/libboost_wserialization.so

%files -n libboost_system%{library_version}
%{_libdir}/libboost_system.so.%{version}

%files -n libboost_system%{library_version}-devel
%dir %{_libdir}/cmake/boost_system-%{version}
%{_libdir}/cmake/boost_system-%{version}/*
%{_libdir}/libboost_system.so

%files -n libboost_thread%{library_version}
%{_libdir}/libboost_thread.so.%{version}

%files -n libboost_thread%{library_version}-devel
%dir %{_libdir}/cmake/boost_thread-%{version}
%{_libdir}/cmake/boost_thread-%{version}/*
%{_libdir}/libboost_thread.so

%changelog
