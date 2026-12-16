# Adapted from rpm/percona-release.template in
# https://github.com/percona/percona-repositories (built by Jenkins
# percona-release.groovy until the OBS migration).  The %%post/%%preun
# scriptlets are upstream's, including its SUSE handling.
Name:         percona-release
Version:      1.0.0
Release:      %!{PKG_REVISION}%{?dist}
Summary:      Package to install Percona GPG key and YUM/zypper repo
License:      GPL-3.0+
Group:        System Environment/Base
URL:          https://github.com/percona/percona-repositories
BuildArch:    noarch
Source0:      %{name}-%{version}.tar.gz
Requires:     findutils curl grep gawk
Packager:     Percona Development Team <https://jira.percona.com>
Vendor:       Percona, LLC

%description
%{name} package contains Percona GPG public keys and Percona repository configuration for YUM (dnf) and zypper

%prep
%setup -q
# %%doc and %%pubkey take paths relative to the build directory.
%{__cp} -f rpm/PERCONA-PACKAGING-KEY .

%build

%install
%{__rm} -rf %{buildroot}
%{__install} -D -m 0644 rpm/PERCONA-PACKAGING-KEY %{buildroot}%{_sysconfdir}/pki/rpm-gpg/PERCONA-PACKAGING-KEY
%{__install} -D -m 0755 scripts/percona-release.sh %{buildroot}%{_bindir}/percona-release
%{__install} -D -m 0644 rpm/RPM-GPG-KEY-Percona %{buildroot}%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-Percona

%files
%defattr(-, root, root, 0644)
%license LICENSE
%if 0%{?suse_version}
# RHEL's release package owns these directories; on SUSE no package does.
%dir %attr(0755, root, root) %{_sysconfdir}/pki
%dir %attr(0755, root, root) %{_sysconfdir}/pki/rpm-gpg
%endif
%{_sysconfdir}/pki/rpm-gpg/PERCONA-PACKAGING-KEY
%{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-Percona
%attr(755, root, root) %{_bindir}/percona-release

%doc PERCONA-PACKAGING-KEY
%pubkey PERCONA-PACKAGING-KEY

%post
#
# SUSE has no /etc/system-release.
if [ -f /etc/system-release ]; then
    OS=$(cat /etc/system-release | tr -dc '0-9.'|awk -F'.' {'print $1'})
    if [ "x${OS}" = "x7" ]; then
        rpm --import %{_sysconfdir}/pki/rpm-gpg/RPM-GPG-KEY-Percona
    fi
fi
#
if [ -f /etc/default/percona-release ]; then
    . /etc/default/percona-release
fi
if [ "${REPOSITORIES}" == "" ]; then
    REPOSITORIES="prel telemetry"
fi
# Not fatal: the enable fails where the OS is not recognised (e.g. the OBS
# build root, whose installtest check re-runs %%post with errexit).
%{_bindir}/percona-release enable prel release || :
%{_bindir}/percona-release enable telemetry release || :
#
cat << EOF
The percona-release package now contains a percona-release script that can enable additional repositories for our newer products.

Note: currently there are no repositories that contain Percona products or distributions enabled. We recommend you to enable Percona Distribution repositories instead of individual product repositories, because with the Distribution you will get not only the database itself but also a set of other componets that will help you work with your database.

For example, to enable the Percona Distribution for MySQL 8.0 repository use:

  percona-release setup pdps8.0

Note: To avoid conflicts with older product versions, the percona-release setup command may disable our original repository for some products.

For more information, please visit:
  https://docs.percona.com/percona-software-repositories/percona-release.html

EOF

%preun
#
if [ $1 -eq 0 ]; then
  %{_bindir}/percona-release disable all
  for dir in /etc/yum.repos.d /etc/zypp/repos.d; do
    mv $dir/percona-prel-release.repo $dir/percona-prel-release.repo.bak >/dev/null 2>&1 || :
    mv $dir/percona-telemetry-release.repo $dir/percona-telemetry-release.repo.bak >/dev/null 2>&1 || :
  done
fi
#

%changelog
* Fri Dec 11 2026 Percona Development Team <info@percona.com> - 1.1.0-1
- Build on OBS from percona-repositories release-1.1.0; switch to
  semantic versioning
- Build for SLES 15 SP7 and SLES 16 (zypper); openSUSE Leap 16 uses the
  SLES 16 packages

* Wed Oct 24 2018 Alexey Bychko <alexey.bychko@percona.com> - 0.1-8
- Changed rpm keys, added new paths for repositories
- Added percona-release shell utility

* Wed Sep 06 2017 Alexey Bychko <alexey.bychko@percona.com> - 0.1-5
- Changed description and email for keys, rpm refreshed

* Thu Jun 30 2016 Alexey Bychko <alexey.bychko@percona.com> - 0.1-4
- Added new gpg key (SHA512)

* Tue Sep 23 2014 Alexey Bychko <alexey.bychko@percona.com> - 0.1-3
- Disabled source repo by default

* Thu Sep 18 2014 Alexey Bychko <alexey.bychko@percona.com> - 0.1-2
- Fixed bug #1371003 (removed /usr/bin/gpg dependency)

* Thu Sep 04 2014 Alexey Bychko <alexey.bychko@percona.com> - 0.1-1
- Reworked old rpm from Alexander Kuzminsky
