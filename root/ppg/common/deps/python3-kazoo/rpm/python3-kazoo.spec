%global debug_package %{nil}

%if 0%{?rhel} && 0%{?rhel} >= 8
%global __ospython        %{_bindir}/python3.12
%global python3_pkgprefix python3.12
%global python3_buildversion 3.12
%global __requires_exclude ^python3\\.12dist
%else
%if 0%{?suse_version} == 1500
%global __ospython        %{_bindir}/python3.11
%global python3_pkgprefix python311
%global python3_buildversion 311
%else
%global __ospython        %{_bindir}/python3
%global python3_pkgprefix python3
%global python3_buildversion 3
%endif
%endif
%{expand: %%global py3ver %(echo `%{__ospython} -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')" `)}
%global python3_sitelib %(%{__ospython} -Esc "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

%global srcname python3-kazoo

Summary:        High-level Zookeeper client
Name:           %{python3_pkgprefix}-kazoo
Version:        1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Source0:        %{srcname}-%{version}.tar.gz
License:        Apache-2.0
BuildArch:      noarch
Vendor:         Percona, LLC
Packager:       Percona Development Team <https://jira.percona.com>
Url:            https://kazoo.readthedocs.io/

BuildRequires:  python%{python3_buildversion}-devel
BuildRequires:  python%{python3_buildversion}-setuptools
%if 0%{?suse_version} == 1600
# SUSE names Python modules after the interpreter flavour, and
# percona-patroni-zookeeper requires python313-kazoo. SLE 16 has no kazoo of
# its own; this package is built with /usr/bin/python3, Python 3.13 there.
Provides:       python313-kazoo = %{version}-%{release}
%endif

%description
Kazoo is a Python library designed to make working with Zookeeper a more hassle-free
experience that is less prone to errors.

%prep
%setup -n %{srcname}-%{version}

%build
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%{__ospython} setup.py build

%install
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%{__ospython} setup.py install --single-version-externally-managed -O1 --root=$RPM_BUILD_ROOT --record=INSTALLED_FILES
# Own egg-info directories (not recorded by --record)
find %{buildroot}%{python3_sitelib} -mindepth 1 -type d | sed "s|%{buildroot}||" >> INSTALLED_FILES

%files -f INSTALLED_FILES
%defattr(-,root,root)
%dir %{python3_sitelib}/kazoo
%dir %{python3_sitelib}/kazoo/__pycache__

%changelog
* Mon Mar 30 2026 Percona Build/Release Team <eng-build@percona.com> - 2.8.0-1
- Initial build of python3-kazoo 2.8.0
