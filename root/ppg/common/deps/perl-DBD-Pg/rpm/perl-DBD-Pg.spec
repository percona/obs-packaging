#
# spec file for package perl-DBD-Pg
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

# Ported from SUSE:SLE-15-SP7:GA/perl-DBD-Pg (3.18.0; identical to
# openSUSE:Backports:SLE-16.0/perl-DBD-Pg), built for SLE_15_SP7 and
# SLE_16 only (package.yaml): perl-DBD-Pg is in the Development Tools
# module on SP7, absent from SLFO 1.2, and percona-postgis-utils requires
# it. It links against the distribution's own libpq5 (postgresql-devel of
# SUSE, this project cannot see percona-postgresql). Changes: Release, the
# source from the obs/_service download, no %%check (the test suite starts
# a temporary PostgreSQL server) and no Recommends on perl(Module::Signature)
# (Package Hub only on SP7).
%define cpan_name DBD-Pg
Name:           perl-DBD-Pg
Version:        3.18.0
Release:        %!{PKG_REVISION}%{?dist}
License:        Artistic-1.0 OR GPL-1.0-or-later
Summary:        DBI PostgreSQL interface
URL:            https://metacpan.org/release/%{cpan_name}
Source0:        %{cpan_name}-%{version}.tar.gz
BuildRequires:  perl
BuildRequires:  perl-macros
BuildRequires:  perl(DBI) >= 1.614
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(version)
Requires:       perl(DBI) >= 1.614
Requires:       perl(version)
%{perl_requires}
BuildRequires:  openssl-devel
%if 0%{?suse_version} >= 1600
# SLFO 1.2: the unversioned postgresql-server-devel expands to
# postgresql15-server-devel, which conflicts with postgresql18-devel-mini
BuildRequires:  postgresql18-devel
BuildRequires:  postgresql18-server-devel
%else
BuildRequires:  postgresql-devel >= 8.1
BuildRequires:  postgresql-server-devel
%endif

%description
DBD::Pg is a Perl module that works with the DBI module to provide access
to PostgreSQL databases.

%prep
%autosetup  -n %{cpan_name}-%{version} -p1

%build
# https://github.com/bucardo/dbdpg/issues/135
perl Makefile.PL INSTALLDIRS=vendor OPTIMIZE="%{optflags} -std=gnu11"
%make_build

%install
%perl_make_install
%perl_process_packlist
%perl_gen_filelist

%files -f %{name}.files
%doc Changes CONTRIBUTING.md README README.dev README.win32 TODO win32.mak

%changelog
* Tue Dec 15 2026 Percona Build/Release Team <eng-build@percona.com> - 3.18.0-1
- Initial build of perl-DBD-Pg 3.18.0 for SLE 15 SP7 and SLE 16, ported from SUSE:SLE-15-SP7:GA
  (percona-postgis-utils requires it)
