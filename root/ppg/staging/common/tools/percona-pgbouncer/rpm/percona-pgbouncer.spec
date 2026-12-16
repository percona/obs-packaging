%global sname pgbouncer

%{!?runselftest:%global runselftest 0}

Name:		percona-pgbouncer
Version:	1.0.0
Release:        %!{PKG_REVISION}%{?dist}
Summary:	Lightweight connection pooler for PostgreSQL
License:	MIT and BSD
URL:		https://www.pgbouncer.org/
Packager:       Percona Development Team <https://jira.percona.com>
Vendor:         Percona, LLC
Source0:	%{name}-%{version}.tar.gz
Source2:	%{sname}.sysconfig
Source3:	%{sname}.logrotate
Source4:	%{sname}.service
Source5:	%{sname}-sysusers.conf
Source6:        %{sname}-tmpfiles.d
Patch0:		%{sname}-ini.patch

BuildRequires:	gcc make libevent-devel >= 2.0 libtool systemd-devel
%if 0%{?suse_version} == 1600
# SLE 16 has no pandoc (only Package Hub ships it, with ~150 ghc packages):
# %%build renders the man pages with go-md2man from SUSE:SLFO:1.2 instead.
# python3 runs upstream's doc/filter.py, which prepares the Markdown.
BuildRequires:	go-md2man python3
%else
BuildRequires:	pandoc
%endif
Requires:	libevent >= 2.0
%if 0%{?rhel} >= 8
Requires:	python3.12 python3.12-psycopg2
%else
%if 0%{?suse_version} == 1500
# SLE 15: the stack runs on python311 (our python311-psycopg2); the system
# python3 is 3.6
Requires:	python311 python311-psycopg2
%else
Requires:	python3 python3-psycopg2
%endif
%endif
BuildRequires:	pam-devel

%if %runselftest
%if 0%{?fedora} || 0%{?rhel} >= 10
BuildRequires:        postgresql%{pgmajorversion}-server postgresql%{pgmajorversion}-contrib
BuildRequires:        python3-pytest python3-pytest-asyncio python3-pytest-timeout
BuildRequires:        python3-pytest-xdist python3-psycopg3 python3-filelock
BuildRequires:        openssl socat
%endif
%if 0%{?fedora}
BuildRequires:        openldap-servers openldap-clients
%endif
%endif

%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

%if 0%{?fedora} >= 43 || 0%{?rhel} >= 9
BuildRequires:	c-ares-devel >= 1.13
Requires:	c-ares >= 1.13
%endif
%if 0%{?suse_version} >= 1500
BuildRequires:	c-ares-devel >= 1.13
Requires:	libcares2 >= 1.19
%endif

%if 0%{?suse_version} == 1500
BuildRequires:	openldap2-devel
Requires:	libldap-2_4-2
%endif
%if 0%{?suse_version} == 1600
BuildRequires:	openldap2-devel
Requires:	libldap-2
%endif
%if 0%{?suse_version} > 1600
BuildRequires:	openldap2-devel
Requires:	libldap-2_5-0
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8
BuildRequires:	openldap-devel
Requires:	openldap
%endif
%if 0%{?rhel} >= 8
BuildRequires:	python3.12
%endif

BuildRequires:		systemd
Requires:		systemd
%if !0%{?suse_version}
Requires(post):		systemd-sysv
%endif
Requires(post):		systemd
Requires(preun):	systemd
Requires(postun):	systemd

%if 0%{?suse_version}
# openSUSE's rpm drops the sysusers.d provides generator; sysuser-tools
# brings it back, so the build emits user(pgbouncer)/group(pgbouncer) to
# satisfy the Requires rpm >= 4.19 derives from the pgbouncer-owned files.
BuildRequires:	sysuser-tools
Requires(pre):	shadow
%else
Requires:	/usr/sbin/useradd
%endif
Provides:   pgbouncer
Epoch:		1

%description
pgbouncer is a lightweight connection pooler for PostgreSQL.
pgbouncer uses libevent for low-level socket handling.


%prep
%setup -q
%patch -P 0 -p0


%build
./autogen.sh
sed -i.fedora \
 -e 's|-fomit-frame-pointer||' \
 -e '/BININSTALL/s|-s||' \
 configure

# RHEL 8 ships c-ares 1.13, which ignores ARES_OPT_RESOLVCONF (added in
# c-ares 1.15), so the resolv_conf setting would be silently ignored there.
# Use libevent's evdns on RHEL 8 only, and c-ares everywhere else (including
# SUSE), as PGDG does.
%configure \
        --datadir=%{_datadir} \
%if 0%{?rhel} == 8
        --without-cares \
%else
        --with-cares --disable-evdns \
%endif
        --with-systemd \
        --with-ldap \
        --with-pam

%if 0%{?suse_version} == 1600
# Upstream renders doc/pgbouncer.{1,5} with "pandoc -s -t man" from
# doc/pgbouncer_{1,5}.md, which doc/filter.py assembles from the man fragment
# and usage.md/config.md. Build those with upstream's rules, then render them
# with go-md2man, so make finds the pages and never calls pandoc. go-md2man
# copies the pandoc title block "%% PGBOUNCER(1) <version> | Databases" into
# .TH verbatim; rewrite it to the .TH arguments pandoc would produce
# (title, section, empty date, footer <version>, header Databases).
%{__make} -C doc pgbouncer_1.md pgbouncer_5.md
for s in 1 5; do
  sed -E '1s/^%% ([^(]+)\(([0-9])\) ([^|]*[^| ]) *\| *(.*)$/%% \1 \2 "" "\3" "\4"/' \
    doc/pgbouncer_$s.md > doc/pgbouncer_$s.go-md2man.md
  go-md2man -in doc/pgbouncer_$s.go-md2man.md -out doc/pgbouncer.$s
done
%endif

%{__make} %{?_smp_mflags} V=1

%check
%if %runselftest
# The unit tests of the HBA parser
%{__make} -C test check
%if 0%{?fedora} || 0%{?rhel} >= 10
# The pytest suite starts PostgreSQL servers of its own, with the initdb and
# pg_ctl it finds in PATH. It needs psycopg 3, which RHEL 8 does not have for
# its Python, and the psycopg 3.3 published for RHEL 9 cannot be imported with
# its Python 3.9, so it does not run on RHEL 8 and 9 for now.
# The LDAP test needs slapd, which cannot be installed on RHEL 10.
PATH=%{pginstdir}/bin:$PATH PYTHONIOENCODING=utf8 \
	%{__python3} -m pytest -n %{_smp_build_ncpus} -r s -p no:cacheprovider \
%if 0%{?rhel}
	-k 'not test_ldap_auth' \
%endif
	;
%endif
%endif

%install
%{__rm} -rf %{buildroot}
%{__make} install DESTDIR=%{buildroot}
%{__install} -p -d %{buildroot}%{_sysconfdir}/%{sname}/
%{__install} -p -d %{buildroot}%{_sysconfdir}/sysconfig
%{__install} -p -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/sysconfig/%{sname}
%{__install} -p -m 644 etc/pgbouncer.ini %{buildroot}%{_sysconfdir}/%{sname}
%{__install} -p -m 700 etc/mkauth.py %{buildroot}%{_sysconfdir}/%{sname}/
%if 0%{?rhel} >= 8
sed -i 's|/usr/bin/env python3|/usr/bin/python3.12|' %{buildroot}%{_sysconfdir}/%{sname}/mkauth.py
%endif
%if 0%{?suse_version} == 1500
sed -i 's|/usr/bin/env python3|/usr/bin/python3.11|' %{buildroot}%{_sysconfdir}/%{sname}/mkauth.py
%endif

%{__install} -d %{buildroot}%{_unitdir}
%{__install} -m 644 %{SOURCE4} %{buildroot}%{_unitdir}/%{sname}.service

%{__mkdir} -p %{buildroot}%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE6} %{buildroot}/%{_tmpfilesdir}/%{sname}.conf

# Install sysusers.d config file to allow rpm to create users/groups automatically.
%{__install} -m 0644 -D %{SOURCE5} %{buildroot}%{_sysusersdir}/%{name}.conf

%{__install} -d -m 755 %{buildroot}/var/run/%{sname}
%{__install} -p -d %{buildroot}%{_sysconfdir}/logrotate.d
%{__install} -p -m 644 %{SOURCE3} %{buildroot}%{_sysconfdir}/logrotate.d/%{sname}


%post
%systemd_post %{sname}.service
if [ ! -d %{_localstatedir}/log/pgbouncer ] ; then
%{__mkdir} -m 700 %{_localstatedir}/log/pgbouncer
fi
%{__chown} -R pgbouncer:pgbouncer %{_localstatedir}/log/pgbouncer
%{__chown} -R pgbouncer:pgbouncer %{_rundir}/%{sname} >/dev/null 2>&1 || :

%pre
%sysusers_create_package %{sname} %SOURCE5

%preun
%systemd_preun %{sname}.service

%postun
if [ $1 -eq 0 ]; then
%{__rm} -rf %{_rundir}/%{sname}
fi
%systemd_postun_with_restart %{sname}.service

%clean
%{__rm} -rf %{buildroot}

%files
%doc /usr/share/doc/%{sname}
%license COPYRIGHT
%dir %{_sysconfdir}/%{sname}
%{_bindir}/%{sname}
%config(noreplace) %{_sysconfdir}/%{sname}/%{sname}.ini
%ghost %{_rundir}/%{sname}
%{_tmpfilesdir}/%{sname}.conf
%{_sysusersdir}/%{name}.conf
%attr(644,root,root) %{_unitdir}/%{sname}.service
%config(noreplace) %{_sysconfdir}/sysconfig/%{sname}
%config(noreplace) %{_sysconfdir}/logrotate.d/%{sname}
%{_mandir}/man1/%{sname}.*
%{_mandir}/man5/%{sname}.*
%{_sysconfdir}/%{sname}/mkauth.py*
%attr(755,pgbouncer,pgbouncer) %dir /var/run/%{sname}

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PGBOUNCER_VERSION}-1
- Update to upstream version %!{PGBOUNCER_VERSION}
