%global         debug_package %{nil}

%if 0%{?suse_version} == 1500
%global __ospython %{_bindir}/python3.11
%global systemd_pkgname python311-systemd
%global systemd_pyver 311
%global systemd_pydot 3.11
%else
%global __ospython %{_bindir}/python3.12
%global systemd_pkgname python3.12-systemd
%global systemd_pyver 3.12
%global systemd_pydot 3.12
%endif

Name:           %{systemd_pkgname}
Version:        235
Release:        %!{PKG_REVISION}%{?dist}
Summary:        Python interface for libsystemd
License:        LGPL-2.1-or-later
URL:            https://github.com/systemd/python-systemd
Source0:        python3-systemd-%{version}.tar.gz

BuildRequires:  gcc
BuildRequires:  pkgconfig
BuildRequires:  systemd-devel
BuildRequires:  python%{systemd_pyver}-devel
BuildRequires:  python%{systemd_pyver}-setuptools

%if 0%{?suse_version} != 1500
Provides:       python3-systemd = %{version}-%{release}
%endif

%description
Python module for native access to libsystemd facilities: sending
structured messages to the journal, reading journal files, and querying
machine/boot identifiers. Needed by percona-patroni for systemd notify
support under the python%{systemd_pydot} interpreter stream.

%prep
%setup -q -n python3-systemd-%{version}

%build
%{__ospython} setup.py build

%install
%{__ospython} setup.py install --single-version-externally-managed -O1 --root=%{buildroot} --record=INSTALLED_FILES
%if 0%{?suse_version} == 1500
# SLE 15 requires every directory to be owned (--record lists files only)
sitearch=$(%{__ospython} -Esc "import sysconfig; print(sysconfig.get_path('platlib', vars={'platbase': '/usr', 'base': '/usr'}))")
find %{buildroot}$sitearch -mindepth 1 -type d | sed "s|%{buildroot}||" >> INSTALLED_FILES
%endif

%files -f INSTALLED_FILES
%license LICENSE.txt

%changelog
%if 0%{?suse_version} == 1500
* Tue Dec 15 2026 Percona Build/Release Team <eng-build@percona.com> - 235-1
- Build python-systemd 235 for python3.11 on SLE 15 SP7 (percona-patroni requires python311-systemd)

%endif
* Tue Sep 01 2026 Percona Development Team <info@percona.com> - 235-1
- Initial build of python-systemd 235 for python3.12 (needed by percona-patroni)
