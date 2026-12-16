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

%global srcname python3-dns

Summary:        DNS toolkit for Python
Name:           %{python3_pkgprefix}-dns
Version:        1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Source0:        %{srcname}-%{version}.tar.gz
Patch0:         python3-dns-setuptools-build.patch
License:        ISC
BuildArch:      noarch
Vendor:         Percona, LLC
Packager:       Percona Development Team <https://jira.percona.com>
Url:            https://www.dnspython.org/

BuildRequires:  python%{python3_buildversion}-devel
BuildRequires:  python%{python3_buildversion}-setuptools
%if 0%{?suse_version} == 1500
# SUSE ships the same module as python311-dnspython (2.6.1 on SLE 15 SP7);
# both would install site-packages/dns, so replace it.
Provides:       python311-dnspython = %{version}-%{release}
Obsoletes:      python311-dnspython < %{version}-%{release}
%endif

%description
dnspython is a DNS toolkit for Python. It supports almost all record types. It can
be used for queries, zone transfers, and dynamic updates. It supports TSIG
authenticated messages and EDNS0.

%prep
%setup -n %{srcname}-%{version}
# dnspython 2.9 builds with uv_build, which isn't available for python3.12 on EL8/9.
# Patch0 drops the uv_build build-system, turns the PEP 639 license string back into a
# table and drops license-files (EL setuptools predates 77 and rejects both); add
# a minimal setup.py for the setuptools build below.
%patch -P 0 -p0
cat > setup.py <<'EOF'
from setuptools import setup, find_packages
setup(packages=find_packages(include=["dns", "dns.*"]), package_data={"dns": ["py.typed"]})
EOF

%build
%{__ospython} setup.py build

%install
%{__ospython} setup.py install --single-version-externally-managed -O1 --root=$RPM_BUILD_ROOT --record=INSTALLED_FILES
# Own egg-info directories (not recorded by --record)
find %{buildroot}%{python3_sitelib} -mindepth 1 -type d | sed "s|%{buildroot}||" >> INSTALLED_FILES

%files -f INSTALLED_FILES
%defattr(-,root,root)
%dir %{python3_sitelib}/dns
%dir %{python3_sitelib}/dns/__pycache__

%changelog
* Tue Nov 17 2026 Percona Build/Release Team <eng-build@percona.com> - 2.9.2-1
- Update to dnspython 2.9.2 (fixes CVE-2026-128089)

* Wed Oct 28 2026 Percona Build/Release Team <eng-build@percona.com> - 2.9.0-1
- Update to dnspython 2.9.0 (fixes CVE-2026-114605)

* Tue Sep 29 2026 Percona Build/Release Team <eng-build@percona.com> - 2.8.0-1
- Update to dnspython 2.8.0 (fixes CVE-2023-29483)

* Mon Mar 30 2026 Percona Build/Release Team <eng-build@percona.com> - 1.15.0-1
- Initial build of python3-dns 1.15.0
