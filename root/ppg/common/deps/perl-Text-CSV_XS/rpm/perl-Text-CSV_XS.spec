#
# spec file for package perl-Text-CSV_XS
#
# Copyright (c) 2017 SUSE LINUX GmbH, Nuernberg, Germany.
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.

# Please submit bugfixes or comments via http://bugs.opensuse.org/
#

# Ported from SUSE:SLE-15-SP7:GA/perl-Text-CSV_XS (1.34 with SUSE's CVE
# patches), built for SLE_15_SP7 only (package.yaml): on SP7 the package is in
# the Development Tools module (not an allowed runtime source) and
# percona-pgbadger requires it; SLE 16 (SLFO 1.2) ships it itself. Changes:
# Release, the source from the obs/_service download, no Source1 (cpanspec.yml).
Name:           perl-Text-CSV_XS
Version:        1.34
Release:        %!{PKG_REVISION}%{?dist}
%define cpan_name Text-CSV_XS
Summary:        Comma-Separated Values Manipulation Routines
License:        Artistic-1.0 OR GPL-1.0-or-later
Group:          Development/Libraries/Perl
URL:            https://metacpan.org/release/%{cpan_name}
Source0:        %{cpan_name}-%{version}.tgz
# CVE-2026-7111 (bsc#1690)
Patch0:         perl-Text-CSV_XS-CVE-2026-7111.patch
# CVE-2026-110755 (bsc#1286198)
Patch1:         perl-Text-CSV_XS-CVE-2026-110755.patch
# CVE-2026-110757 (bsc#1286191)
Patch2:         perl-Text-CSV_XS-CVE-2026-110757.patch
# CVE-2026-110756 (bsc#1286130)
Patch3:         perl-Text-CSV_XS-CVE-2026-110756.patch
# CVE-2026-110759 (bsc#1286128)
Patch4:         perl-Text-CSV_XS-CVE-2026-110759.patch
# CVE-2026-110754 (bsc#1286188)
Patch5:         perl-Text-CSV_XS-CVE-2026-110754.patch
# CVE-2026-110752 (bsc#1286138)
Patch6:         perl-Text-CSV_XS-CVE-2026-110752.patch
# CVE-2026-110758 (bsc#1286137)
Patch7:         perl-Text-CSV_XS-CVE-2026-110758.patch
BuildRequires:  perl
BuildRequires:  perl-macros
Recommends:     perl(Encode) >= 2.93
%{perl_requires}

%description
Text::CSV_XS provides facilities for the composition and decomposition of
comma-separated values. An instance of the Text::CSV_XS class will combine
fields into a 'CSV' string and parse a 'CSV' string into fields.

The module accepts either strings or files as input and support the use of
user-specified characters for delimiters, separators, and escapes.

%prep
%autosetup -p1 -n %{cpan_name}-%{version}
find . -type f ! -name \*.pl -print0 | xargs -0 chmod 644
sed -i -e 's,/pro/bin/perl,/usr/bin/perl,' examples/*

%build
%{__perl} Makefile.PL INSTALLDIRS=vendor OPTIMIZE="%{optflags}"
%{__make} %{?_smp_mflags}

%check
%{__make} test

%install
%perl_make_install
%perl_process_packlist
%perl_gen_filelist

%files -f %{name}.files
%defattr(-,root,root,755)
%doc ChangeLog CONTRIBUTING.md examples README

%changelog
* Tue Dec 15 2026 Percona Build/Release Team <eng-build@percona.com> - 1.34-1
- Initial build of perl-Text-CSV_XS 1.34 for SLE 15 SP7, ported from SUSE:SLE-15-SP7:GA
  (percona-pgbadger requires it; SP7 ships it in the Development Tools module only)
