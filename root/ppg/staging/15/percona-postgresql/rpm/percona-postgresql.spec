%undefine _package_note_file
%global _default_patch_fuzz 2

%global pgmajorversion %!{PG_MAJOR_VERSION}

# These are macros to be used with find_lang and other stuff
%global packageversion %!{PG_MAJOR_VERSION}0
%global pgpackageversion %!{PG_MAJOR_VERSION}
%global prevmajorversion %!{PG_PREV_MAJOR_VERSION}
%global sname postgresql
%global vname postgresql%!{PG_MAJOR_VERSION}
%global pgbaseinstdir   /usr/pgsql-%{pgmajorversion}

%global beta 0
%{?beta:%global __os_install_post /usr/lib/rpm/brp-compress}

# Macros that define the configure parameters:
%{!?kerbdir:%global kerbdir "/usr"}
%{!?disablepgfts:%global disablepgfts 0}

%if 0%{?suse_version} >= 1315
%{!?enabletaptests:%global enabletaptests 0}
%else
%{!?enabletaptests:%global enabletaptests 1}
%endif

%{!?icu:%global icu 1}
%{!?kerberos:%global kerberos 1}
%{!?ldap:%global ldap 1}
%{!?nls:%global nls 1}
%{!?pam:%global pam 1}

# All Fedora releases now use Python3
# Support Python3 on RHEL 7.7+ natively
# RHEL 8+ use Python3
%{!?plpython3:%global plpython3 1}

%if 0%{?suse_version}
%if 0%{?suse_version} >= 1315
# Disable PL/Python 3 on SLES 12
%{!?plpython3:%global plpython3 0}
%endif
%endif

%{!?pltcl:%global pltcl 1}
%{!?plperl:%global plperl 1}
%{!?ssl:%global ssl 1}
%if 0%{?fedora} >= 43
%{!?sysuserd:%global sysuserd 1}
%else
%{!?sysuserd:%global sysuserd 0}
%endif
%{!?test:%global test 1}
%{!?runselftest:%global runselftest 0}
%{!?uuid:%global uuid 1}
%{!?xml:%global xml 1}

%{!?systemd_enabled:%global systemd_enabled 1}

%ifarch ppc64 ppc64le s390 s390x armv7hl
%{!?sdt:%global sdt 0}
%else
 %{!?sdt:%global sdt 1}
%endif

%{!?selinux:%global selinux 1}

%ifarch ppc64 ppc64le s390 s390x armv7hl
 %if 0%{?rhel} && 0%{?rhel} == 7
  %{!?llvm:%global llvm 0}
 %else
  %{!?llvm:%global llvm 1}
 %endif
%else
 %{!?llvm:%global llvm 1}
%endif

%if 0%{?fedora} > 30
%global _hardened_build 1
%endif

%if 0%{?rhel} && 0%{?rhel} <= 9
%global gts_version 14
%endif

%if ! %{defined _rpmmacrodir}
%define _rpmmacrodir %{_rpmconfigdir}/macros.d
%endif

#Filter out some Perl "dependencies"
%global __requires_exclude ^perl\\((PostgresVersion|PostgresNode|RecursiveCopy|SimpleTee|TestLib)
%global __provides_exclude ^perl\\((PostgresVersion|PostgresNode|RecursiveCopy|SimpleTee|TestLib)


Summary:        PostgreSQL client programs and libraries
Name:           percona-postgresql%{pgmajorversion}
Version:        1.0
Epoch:          1
%if 0%{?suse_version} >= 1315
# SuSE upstream packages have release numbers like 150200.5.19.1
# which overrides our packages. Increase our release number on SuSE.
Release:        %!{PKG_REVISION}%{?dist}
%else
Release:        %!{PKG_REVISION}%{?dist}
%endif
License:        PostgreSQL
Url:            https://www.postgresql.org/
Vendor:         Percona, LLC

Source0:        percona-postgresql-%{version}.tar.gz
Source4:        %{sname}-Makefile.regress
Source5:        %{sname}-pg_config.h
Source6:        %{sname}-README-systemd.rpm-dist
Source7:        %{sname}-ecpg_config.h
Source9:        %{sname}-%{pgmajorversion}-libs.conf
Source12:       %{sname}-A4.pdf
%if 0%{?suse_version}
Source14:       %{sname}.pam.suse
%else
Source14:       %{sname}.pam
%endif
Source17:	%{sname}-setup
Source20:       percona-postgresql-extensions-macros
Source30:       percona-postgresql-rpmlintrc

%if %{systemd_enabled}
Source10:       %{sname}-check-db-dir
Source18:       %{sname}.service
Source19:       %{sname}-tmpfiles.d
%endif
%if %sysuserd
Source21:        %{sname}-sysusers.conf
%endif
Source40:        %{sname}-%{pgmajorversion}-sshd-selinux.te

Patch1:         %{sname}-rpm-pgsql.patch
Patch3:         %{sname}-conf.patch
Patch5:         %{sname}-var-run-socket.patch
Patch6:         %{sname}-perl-rpath.patch
Patch7:         llvm_static_linking.patch

%if 0%{?suse_version}
BuildRequires:  update-alternatives
%endif

BuildRequires:  perl glibc-devel bison flex >= 2.5.31
BuildRequires:  gcc-c++
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  readline-devel zlib-devel >= 1.0.4
BuildRequires:  chrpath
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif

# lz4 dependency
%if 0%{?suse_version} >= 1315
BuildRequires:	liblz4-devel
Requires:	liblz4-1
%endif
%if 0%{?rhel} >= 8 || 0%{?fedora}
BuildRequires:	lz4-devel
Requires:	lz4-libs
%endif
%if 0%{?rhel} == 7
BuildRequires:	lz4-devel
Requires:	lz4
%endif

# zstd dependency
%if 0%{?suse_version} >= 1499
BuildRequires:	libzstd-devel >= 1.4.0
Requires:	libzstd1 >= 1.4.0
%endif
%if 0%{?rhel} >= 8 || 0%{?fedora}
BuildRequires:	libzstd-devel >= 1.4.0
Requires:	libzstd >= 1.4.0
%endif

# This dependency is needed for Source 16:
%if 0%{?fedora} || 0%{?rhel} > 7
BuildRequires:  perl-generators
%endif

Requires:       /sbin/ldconfig

%if %icu
BuildRequires:  libicu-devel
Requires:       libicu
%endif

%if %llvm
%if 0%{?rhel} && 0%{?rhel} == 7
# Packages come from EPEL and SCL:
%ifarch aarch64
BuildRequires:        llvm-toolset-7.0-llvm-devel >= 7.0.1 llvm-toolset-7.0-clang >= 7.0.1
%else
BuildRequires:        llvm5.0-devel >= 5.0 llvm-toolset-7-clang >= 4.0.1
%endif
%endif
%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
BuildRequires:        llvm6-devel clang6-devel
%endif
%if 0%{?suse_version} >= 1500 && 0%{?suse_version} < 1600
BuildRequires:        llvm19-devel clang19-devel clang19 llvm19
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:        llvm-devel clang-devel
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
BuildRequires:        llvm-devel >= 19.0 clang-devel >= 19.0
%endif
%endif

%if %kerberos
BuildRequires:  krb5-devel
BuildRequires:  e2fsprogs-devel
%endif

%if %ldap
%if 0%{?suse_version}
%if 0%{?suse_version} >= 1315
BuildRequires:        openldap2-devel
%endif
%else
BuildRequires:        openldap-devel
%endif
%endif

%if %nls
BuildRequires:	gettext >= 0.10.35
%endif

%if %pam
BuildRequires:	pam-devel
%endif

%if %plperl
%if 0%{?rhel} && 0%{?rhel} >= 7
BuildRequires:	perl-ExtUtils-Embed
%endif
%if 0%{?fedora} >= 22
BuildRequires:	perl-ExtUtils-Embed
%endif
%endif

%if %plpython3
# PERCONA: build plpython3 against the parallel python3.12 stack on EL8 AND
# EL9 so the embedded interpreter matches the percona python3.12-* runtime
# packages (and the python 3.12 stdlib bundled in the binary tarball).
# EL10 is left on the default python3-devel, which already IS 3.12 there.
# The matching PYTHON= export lives next to the configure call in %%build.
# (Ported from the staging:17 spec — a system-python plpython3 fatals on
# any host without /usr/lib64/python3.9: "No module named 'encodings'",
# the failure the first PG 18 tarball hit on every Debian-family QA host.)
%if 0%{?rhel} >= 8 && 0%{?rhel} < 10
BuildRequires:  python3.12-devel
%else
BuildRequires:	python3-devel
%endif
%endif

%if %pltcl
BuildRequires:	tcl-devel
%endif

%if %sdt
BuildRequires:	systemtap-sdt-devel
%endif

%if %selinux
# All supported distros have libselinux-devel package:
BuildRequires:        libselinux-devel >= 2.0.93
# SLES: SLES 15 does not have selinux-policy package. Use
# it only on SLES 12:
%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
BuildRequires:        selinux-policy >= 3.9.13
%endif
# RHEL/Fedora has selinux-policy:
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:        selinux-policy >= 3.9.13
%endif
# EL-10 and Fedora >= 44 ship a local policy module to work around a
# search/read denial for sshd_session_t on postgresql_db_t (see %post server):
%if 0%{?rhel} >= 10 || 0%{?fedora} >= 44
BuildRequires:        selinux-policy-devel
%endif
%endif

%if %ssl
%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
BuildRequires:	libopenssl-devel
%endif
%if 0%{?suse_version} >= 1500
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?rhel} == 9
BuildRequires: openssl-devel >= 3.5
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
BuildRequires:	openssl-devel
%endif
%if 0%{?fedora} >= 41
BuildRequires:	openssl-devel-engine
%endif
%endif

%if %uuid
%if 0%{?suse_version}
%if 0%{?suse_version} >= 1315
%if 0%{?suse_version} == 1500 || 0%{?suse_version} == 1600
BuildRequires:  libuuid-devel
%else
BuildRequires:        uuid-devel
%endif
%endif
%else
BuildRequires:        libuuid-devel
%endif
%endif
%if %xml
BuildRequires:        libxml2-devel libxslt-devel
%endif

%if %{systemd_enabled}
BuildRequires:                systemd, systemd-devel
# We require this to be present for %%{_prefix}/lib/tmpfiles.d
Requires:                systemd
%if 0%{?suse_version}
%if 0%{?suse_version} <= 1315
Requires(post):                systemd-sysvinit
%endif
%else
Requires(post):                systemd
Requires(preun):        systemd
Requires(postun):        systemd
%endif
%endif

Requires:       %{name}-libs = %{epoch}:%{version}-%{release}

Requires(post): %{_sbindir}/update-alternatives
Requires(postun):       %{_sbindir}/update-alternatives

Provides:       %{sname} = %{epoch}:%{version}-%{release}
Provides:       %{vname} = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname} <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname} <= %{epoch}:%{version}-%{release}

%description
PostgreSQL is an advanced Object-Relational database management system (DBMS).
The base postgresql package contains the client programs that you'll need to
access a PostgreSQL DBMS server, as well as HTML documentation for the whole
system. These client programs can be located on the same machine as the
PostgreSQL server, or on a remote machine that accesses a PostgreSQL server
over a network connection. The PostgreSQL server can be found in the
postgresql%{pgmajorversion}-server sub-package.

If you want to manipulate a PostgreSQL database on a local or remote PostgreSQL
server, you need this package. You also need to install this package
if you're installing the postgresql%{pgmajorversion}-server package.

%package libs
Summary:        The shared libraries required for any PostgreSQL clients
Provides:       postgresql-libs = %{pgmajorversion} libpq5 >= 10.0
Provides:       postgresql-libs >= %{version}-%{release}
Provides:       %{sname}-libs = %{epoch}:%{version}-%{release}
Provides:       %{vname}-libs = %{epoch}:%{version}-%{release}
Provides:       %{vname}-libs%{?_isa} = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-libs <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-libs <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
Requires:        libopenssl1_0_0
%endif
%if 0%{?suse_version} >= 1500
Requires:        libopenssl3
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:        openssl-libs >= 1.1.1k
%endif
%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description libs
The postgresql%{pgmajorversion}-libs package provides the essential shared libraries for any
PostgreSQL client program or interface. You will need to install this package
to use any other PostgreSQL package or any clients that need to connect to a
PostgreSQL server.

%package server
Summary:        The programs needed to create and run a PostgreSQL server
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-libs = %{epoch}:%{version}-%{release}
%if ! %sysuserd
Requires(pre):  /usr/sbin/useradd /usr/sbin/groupadd
%endif
Requires:        util-linux
Recommends:     percona-pg-telemetry%{pgmajorversion}
# for /sbin/ldconfig
Requires(post):         glibc
Requires(postun):       glibc
%if %{systemd_enabled}
# pre/post stuff needs systemd too

%if 0%{?suse_version}
%if 0%{?suse_version} >= 1315
Requires(post):         systemd
%endif
%else
Requires(post):         systemd
Requires(preun):        systemd
Requires(postun):       systemd
%endif
%endif
Provides:       postgresql-server >= %{version}-%{release}
Provides:       group(postgres) user(postgres)
Provides:       %{vname}-server = %{epoch}:%{version}-%{release}
Provides:       %{sname}-server = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-server <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-server <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description server
PostgreSQL is an advanced Object-Relational database management system (DBMS).
The postgresql%{pgmajorversion}-server package contains the programs needed to create
and run a PostgreSQL server, which will in turn allow you to create
and maintain PostgreSQL databases.

%package docs
Summary:        Extra documentation for PostgreSQL
Provides:       postgresql-docs >= %{version}-%{release}
Provides:       %{vname}-docs = %{epoch}:%{version}-%{release}
Provides:       %{sname}-docs = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-docs <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-docs <= %{epoch}:%{version}-%{release}
Epoch:          1

BuildRequires:  docbook-dtds libxslt
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:  docbook-style-xsl libxslt
%endif
%if 0%{?suse_version} >= 1499
BuildRequires:  docbook-xsl-stylesheets
%endif

%description docs
The postgresql%{pgmajorversion}-docs package includes the SGML source for the documentation
as well as the documentation in PDF format and some extra documentation.
Install this package if you want to help with the PostgreSQL documentation
project, or if you want to generate printed documentation. This package also
includes HTML version of the documentation.

%package contrib
Summary:        Contributed source and binaries distributed with PostgreSQL
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-libs = %{epoch}:%{version}-%{release}
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Provides:       postgresql-contrib >= %{version}-%{release}
Provides:       %{vname}-contrib = %{epoch}:%{version}-%{release}
Provides:       %{sname}-contrib = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-contrib <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-contrib <= %{epoch}:%{version}-%{release}
Obsoletes:      percona-postgresql14-plpython3 <= %{epoch}:14.3-%{release}
Obsoletes:      percona-postgresql14-plpython3 <= 14.3-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description contrib
The postgresql%{pgmajorversion}-contrib package contains various extension modules that are
included in the PostgreSQL distribution.

%package devel
Summary:        PostgreSQL development header files and libraries
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-libs = %{epoch}:%{version}-%{release}
%if %llvm
%if 0%{?rhel} && 0%{?rhel} == 7
# Packages come from EPEL and SCL:
%ifarch aarch64
Requires:        llvm-toolset-7.0-llvm-devel >= 7.0.1 llvm-toolset-7.0-clang >= 7.0.1
%else
Requires:        llvm5.0-devel >= 5.0 llvm-toolset-7-clang >= 4.0.1
%endif
%endif
%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
Requires:        llvm6-devel clang6-devel
%endif
%if 0%{?suse_version} == 1500
Requires:        llvm19-devel clang19-devel
%endif
%if 0%{?suse_version} >= 1600
Requires:        llvm-devel clang-devel
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
Requires:        llvm-devel >= 19.0 clang-devel >= 19.0
%endif
%endif
%if %icu
Requires:       libicu-devel
%endif

%if %enabletaptests
%if 0%{?suse_version} && 0%{?suse_version} >= 1315
Requires:        perl-IPC-Run
BuildRequires:        perl-IPC-Run
%endif
%if 0%{?rhel}
Requires:        perl-Test-Simple
BuildRequires:        perl-Test-Simple perl-IPC-Run perl-Time-HiRes
%endif
%if 0%{?fedora}
Requires:        perl-IPC-Run
BuildRequires:        perl-Test-Simple perl-IPC-Run perl-Time-HiRes
%endif
%endif

Provides:       postgresql-devel >= %{version}-%{release}
Obsoletes:      libpq-devel <= 42.0
Provides:       %{vname}-devel = %{epoch}:%{version}-%{release}
Provides:       %{sname}-devel = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-devel <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-devel <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description devel
The postgresql%{pgmajorversion}-devel package contains the header files and libraries
needed to compile C or C++ applications which will directly interact
with a PostgreSQL database management server. It also contains the ecpg
Embedded C Postgres preprocessor. You need to install this package if you want
to develop applications which will interact with a PostgreSQL server.

%package static
Summary:        Statically linked PostgreSQL libraries
Requires:        %{name}-devel = %{epoch}:%{version}-%{release}
Provides:        %{name}-static = %{version}-%{release}
Provides:        %{name}-static >= %{version}-%{release}
Provides:        %{vname}-static = %{epoch}:%{version}-%{release}
Provides:        %{sname}-static = %{epoch}:%{version}-%{release}
Obsoletes:       %{sname}-static <= %{epoch}:%{version}-%{release}
Obsoletes:       %{vname}-static <= %{epoch}:%{version}-%{release}
Epoch:          1

%description static
Statically linked PostgreSQL libraries that do not have dynamically linked
counterparts.

%if %llvm
%package llvmjit
Summary:        Just-in-time compilation support for PostgreSQL
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch aarch64
Requires:        llvm-toolset-7.0-llvm >= 7.0.1
%else
Requires:        llvm5.0 >= 5.0
%endif
%endif
%if 0%{?suse_version} == 1315
Requires:        llvm
%endif
%if 0%{?suse_version} == 1500
Requires:        libLLVM19
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
Requires:        llvm >= 19.0
%endif

Provides:       postgresql-llvmjit >= %{version}-%{release}
Provides:       %{vname}-llvmjit = %{epoch}:%{version}-%{release}
Provides:       %{sname}-llvmjit = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-llvmjit <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-llvmjit <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description llvmjit
The postgresql%{pgmajorversion}-llvmjit package contains support for
just-in-time compiling parts of PostgreSQL queries. Using LLVM it
compiles e.g. expressions and tuple deforming into native code, with the
goal of accelerating analytics queries.
%endif

%if %plperl
%package plperl
Summary:        The Perl procedural language for PostgreSQL
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Requires:       perl(:MODULE_COMPAT_%(eval "`%{__perl} -V:version`"; echo $version))
%ifarch ppc ppc64
BuildRequires:        perl-devel
%endif
Obsoletes:      postgresql%{pgmajorversion}-pl <= %{epoch}:%{version}-%{release}
Provides:       postgresql-plperl >= %{version}-%{release}
Provides:       %{vname}-plperl = %{epoch}:%{version}-%{release}
Provides:       %{sname}-plperl = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-plperl <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-plperl <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description plperl
The postgresql%{pgmajorversion}-plperl package contains the PL/Perl procedural language,
which is an extension to the PostgreSQL database server.
Install this if you want to write database functions in Perl.
%endif

%if %plpython3
%package plpython3
Summary:        The Python3 procedural language for PostgreSQL
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Obsoletes:      %{name}-pl <= %{version}-%{release}
Provides:       postgresql-plpython3 >= %{version}-%{release}
%if 0%{?suse_version} >= 1315
Requires:        python3-base
%else
# We support Python3 natively on RHEL/CentOS 7 as of 7.7.
Requires:       python3-libs
%endif
Provides:       %{vname}-plpython3 = %{epoch}:%{version}-%{release}
Provides:       %{sname}-plpython3 = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-plpython3 <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-plpython3 <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description plpython3
The postgresql%{pgmajorversion}-plpython3 package contains the PL/Python3 procedural language,
which is an extension to the PostgreSQL database server.
Install this if you want to write database functions in Python 3.
%endif

%if %pltcl
%package pltcl
Summary:        The Tcl procedural language for PostgreSQL
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Requires:       tcl
Obsoletes:      %{name}-pl <= %{version}-%{release}
Provides:       postgresql-pltcl >= %{version}-%{release}
Provides:       %{vname}-pltcl = %{epoch}:%{version}-%{release}
Provides:       %{sname}-pltcl = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-pltcl <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-pltcl <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description pltcl
PostgreSQL is an advanced Object-Relational database management
system. The %{name}-pltcl package contains the PL/Tcl language
for the backend.
%endif

%if %test
%package test
Summary:        The test suite distributed with PostgreSQL
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Requires:       %{name}-devel = %{epoch}:%{version}-%{release}
Provides:       postgresql-test >= %{version}-%{release}
Provides:       %{vname}-test = %{epoch}:%{version}-%{release}
Provides:       %{sname}-test = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-test <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-test <= %{epoch}:%{version}-%{release}

Epoch:          1

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
AutoReq:        0
%endif
%endif

%description test
The postgresql%{pgmajorversion}-test package contains files needed for various tests for the
PostgreSQL database management system, including regression tests and
benchmarks.
%endif

%prep
%setup -q -n percona-postgresql-%{version}
%patch -P 1 -p0
%patch -P 3 -p0
%patch -P 5 -p0
%patch -P 6 -p0
%patch -P 7 -p1

%{__cp} -p %{SOURCE12} .

%build

# fail quickly and obviously if user tries to build as root
%if %runselftest
        if [ x"`id -u`" = x0 ]; then
                echo "postgresql's regression tests fail if run as root."
                echo "If you really need to build the RPM as root, use"
                echo "--define='runselftest 0' to skip the regression tests."
                exit 1
        fi
%endif

CFLAGS="${CFLAGS:-%optflags}"
# Strip out -ffast-math from CFLAGS....
CFLAGS=`echo $CFLAGS|xargs -n 1|grep -v ffast-math|xargs -n 100`
%if 0%{?rhel}
LDFLAGS="-Wl,--as-needed"; export LDFLAGS
%endif

export CFLAGS

%if %plpython3
# PERCONA: steer --with-python explicitly at the 3.12 interpreter on EL8/EL9
# (same bounds as the python3.12-devel BuildRequires above). Without this,
# configure probes plain "python3", which on EL9 is always 3.9 —
# plpython3.so would link libpython3.9 while the tarball bundles the 3.12
# stdlib, and the embedded interpreter then fatals at backend start
# ("No module named 'encodings'").
%if 0%{?rhel} >= 8 && 0%{?rhel} < 10
export PYTHON=%{_bindir}/python3.12
%else
export PYTHON=/usr/bin/python3
%endif
%endif

%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch aarch64
        export CLANG=/opt/rh/llvm-toolset-7.0/root/usr/bin/clang LLVM_CONFIG=/opt/rh/llvm-toolset-7.0/root/usr/bin/llvm-config
%else
        export CLANG=/opt/rh/llvm-toolset-7/root/usr/bin/clang LLVM_CONFIG=%{_libdir}/llvm5.0/bin/llvm-config
%endif
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
export CLANG=%{_bindir}/clang LLVM_CONFIG=%{_bindir}/llvm-config
%endif
%if 0%{?suse_version} >= 1500 && 0%{?suse_version} < 1600
export CLANG=%{_bindir}/clang-19
%endif
# On openSUSE, llvm-config is not at a stable path (llvmNN-devel provides
# /usr/lib/llvmNN/bin/llvm-config, not /usr/bin/llvm-config). Let PG's
# configure locate a working llvm-config via PATH by not exporting it here.
# Leap 16 and Tumbleweed (suse_version >= 1600) use unversioned llvm-devel/clang-devel.

%if 0%{?gts_version}
	source /opt/rh/gcc-toolset-14/enable
%endif

# These configure options must match main build
./configure --enable-rpath \
        --prefix=%{pgbaseinstdir} \
        --includedir=%{pgbaseinstdir}/include \
        --mandir=%{pgbaseinstdir}/share/man \
        --datadir=%{pgbaseinstdir}/share \
        --libdir=%{pgbaseinstdir}/lib \
        --with-lz4 \
        --with-extra-version=" - Percona Distribution" \
%if 0%{?rhel} >= 8 || 0%{?suse_version} >= 1499 || 0%{?fedora}
        --with-zstd \
%endif
%if %beta
        --enable-debug \
        --enable-cassert \
%endif
%if %enabletaptests
        --enable-tap-tests \
%endif
%if %icu
        --with-icu \
%endif
%if %llvm
        --with-llvm \
%endif
%if %plperl
        --with-perl \
%endif
%if %plpython3
        --with-python \
%endif
%if %pltcl
        --with-tcl \
        --with-tclconfig=%{_libdir} \
%endif
%if %ssl
        --with-openssl \
%endif
%if %pam
        --with-pam \
%endif
%if %kerberos
        --with-gssapi \
        --with-includes=%{kerbdir}/include \
        --with-libraries=%{kerbdir}/%{_lib} \
%endif
%if %nls
        --enable-nls \
%endif
%if %sdt
        --enable-dtrace \
%endif
%if %disablepgfts
        --disable-thread-safety \
%endif
%if %uuid
        --with-uuid=e2fs \
%endif
%if %xml
        --with-libxml \
        --with-libxslt \
%endif
%if %ldap
        --with-ldap \
%endif
%if %selinux
        --with-selinux \
%endif
%if %{systemd_enabled}
        --with-systemd \
%else
        --without-systemd \
%endif
%if 0%{?rhel} && 0%{?rhel} == 7
%ifarch ppc64 ppc64le
        --with-includes=%{atpath}/include \
        --with-libraries=%{atpath}/lib64 \
%endif
%endif
	--with-system-tzdata=%{_datadir}/zoneinfo \
	--sysconfdir=/etc/sysconfig/pgsql \
	--docdir=%{pgbaseinstdir}/doc \
	--htmldir=%{pgbaseinstdir}/doc/html

%if %llvm && 0%{?suse_version}
# PERCONA: we link LLVM statically (llvm-config --link-static), but SUSE
# ships no static LLVM archives, so llvm-config returns nothing and
# llvmjit.so is linked without LLVM ("undefined symbol" at runtime).
# Link the shared libLLVM.so on SUSE instead.
# config.log records the llvm-config configure used (Makefile.global does not).
llvm_config=$(sed -n "s/^LLVM_CONFIG='\(.*\)'$/\1/p" config.log | head -n 1)
[ -x "$llvm_config" ] || {
        echo "cannot find the llvm-config configure used in config.log" >&2
        exit 1
}
llvm_libs="$($llvm_config --link-shared --libs) $($llvm_config --link-shared --system-libs)"
sed -i "s|^LLVM_LIBS *=.*|LLVM_LIBS = $llvm_libs|" src/Makefile.global
grep -q '^LLVM_LIBS *=.*-lLLVM' src/Makefile.global || {
        echo "LLVM_LIBS has no -lLLVM after the SUSE fixup" >&2
        exit 1
}
%endif

cd src/backend
MAKELEVEL=0 %{__make} submake-generated-headers
cd ../..

# Have to hack makefile to put correct path into tutorial scripts
sed "s|C=\`pwd\`;|C=%{pgbaseinstdir}/lib/tutorial;|" < src/tutorial/Makefile > src/tutorial/GNUmakefile
%{__make} %{?_smp_mflags} -C src/tutorial NO_PGXS=1 all
%{__rm} -f src/tutorial/GNUmakefile

MAKELEVEL=0 %{__make} %{?_smp_mflags} all
%{__make} %{?_smp_mflags} -C contrib all
%if %uuid
%{__make} %{?_smp_mflags} -C contrib/uuid-ossp all
%endif


# run_testsuite WHERE
# -------------------
# Run 'make check' in WHERE path. When that command fails, return the logs
# given by PostgreSQL build system and set 'test_failure=1'.

run_testsuite()
{
        %{__make} -C "$1" MAX_CONNECTIONS=5 check && return 0

        test_failure=1

        (
                set +x
                echo "=== trying to find all regression.diffs files in build directory ==="
                find -name 'regression.diffs' | \
                while read line; do
                        echo "=== make failure: $line ==="
                        cat "$line"
                done
        )
}

%if %runselftest
        run_testsuite "src/test/regress"
        %{__make} clean -C "src/test/regress"
        run_testsuite "src/pl"
%if %plpython3
        run_testsuite "src/pl/plpython"
%endif
        run_testsuite "contrib"
%endif

%if %test
        pushd src/test/regress
        %{__make} all
        popd
%endif
pushd doc/src; make all; popd

%install
%{__rm} -rf %{buildroot}

%{__make} DESTDIR=%{buildroot} install

%if %llvm
# PERCONA: refuse to package an llvmjit.so that uses LLVM symbols without
# linking the library that defines them (EL links the static LLVM archives
# in, so it has no such symbols; SUSE must NEED libLLVM.so). Such a module
# builds fine but fails to load at runtime.
llvmjit_so=%{buildroot}%{pgbaseinstdir}/lib/llvmjit.so
if nm -D --undefined-only "$llvmjit_so" | grep -q -E ' U (_Z[A-Z]*N4llvm|LLVM)' && \
   ! readelf -d "$llvmjit_so" | grep -q 'NEEDED.*libLLVM'; then
        echo "llvmjit.so has undefined LLVM symbols but does not link libLLVM" >&2
        exit 1
fi
%endif

%if %plpython3
        # Install PL/Python3
        pushd src/pl/plpython
        %{__make} DESTDIR=%{buildroot} install
        popd

%endif

%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/extension/
%{__make} -C contrib DESTDIR=%{buildroot} install
%if %uuid
%{__make} -C contrib/uuid-ossp DESTDIR=%{buildroot} install
%endif

# multilib header hack; note pg_config.h is installed in two places!
# we only apply this to known Red Hat multilib arches, per bug #177564
case `uname -i` in
        i386 | x86_64 | ppc | ppc64 | s390 | s390x)
                %{__mv} %{buildroot}%{pgbaseinstdir}/include/pg_config.h %{buildroot}%{pgbaseinstdir}/include/pg_config_`uname -i`.h
                %{__install} -m 644 %{SOURCE5} %{buildroot}%{pgbaseinstdir}/include/pg_config.h
                %{__mv} %{buildroot}%{pgbaseinstdir}/include/server/pg_config.h %{buildroot}%{pgbaseinstdir}/include/server/pg_config_`uname -i`.h
                %{__install} -m 644 %{SOURCE5} %{buildroot}%{pgbaseinstdir}/include/server/pg_config.h
                %{__mv} %{buildroot}%{pgbaseinstdir}/include/ecpg_config.h %{buildroot}%{pgbaseinstdir}/include/ecpg_config_`uname -i`.h
                %{__install} -m 644 %{SOURCE7} %{buildroot}%{pgbaseinstdir}/include/ecpg_config.h
                ;;
        *)
        ;;
esac

# This is only for systemd supported distros:
%if %{systemd_enabled}
# prep the setup script, including insertion of some values it needs
sed -e 's|^PGVERSION=.*$|PGVERSION=%{pgmajorversion}|' \
        -e 's|^PGENGINE=.*$|PGENGINE=%{pgbaseinstdir}/bin|' \
        -e 's|^PREVMAJORVERSION=.*$|PREVMAJORVERSION=%{prevmajorversion}|' \
        <%{SOURCE17} >postgresql-%{pgmajorversion}-setup
%{__install} -m 755 postgresql-%{pgmajorversion}-setup %{buildroot}%{pgbaseinstdir}/bin/postgresql-%{pgmajorversion}-setup
# Create a symlink of the setup script under $PATH
%{__mkdir} -p %{buildroot}%{_bindir}
%{__ln_s} %{pgbaseinstdir}/bin/postgresql-%{pgmajorversion}-setup %{buildroot}%{_bindir}/%{sname}-%{pgmajorversion}-setup

# prep the startup check script, including insertion of some values it needs
sed -e 's|^PGVERSION=.*$|PGVERSION=%{pgmajorversion}|' \
        -e 's|^PREVMAJORVERSION=.*$|PREVMAJORVERSION=%{prevmajorversion}|' \
        -e 's|^PGDOCDIR=.*$|PGDOCDIR=%{_pkgdocdir}|' \
        <%{SOURCE10} >%{sname}-%{pgmajorversion}-check-db-dir
touch -r %{SOURCE10} %{sname}-%{pgmajorversion}-check-db-dir
%{__install} -m 755 %{sname}-%{pgmajorversion}-check-db-dir %{buildroot}%{pgbaseinstdir}/bin/%{sname}-%{pgmajorversion}-check-db-dir

%{__install} -d %{buildroot}%{_unitdir}
%{__install} -m 644 %{SOURCE18} %{buildroot}%{_unitdir}/%{sname}-%{pgmajorversion}.service
%else
%{__install} -d %{buildroot}%{_initrddir}
sed 's/^PGVERSION=.*$/PGVERSION=%{version}/' <%{SOURCE3} > %{sname}.init
%{__install} -m 755 %{sname}.init %{buildroot}%{_initrddir}/%{sname}-%{pgmajorversion}
%endif

%if %pam
%{__install} -d %{buildroot}/etc/pam.d
%{__install} -m 644 %{SOURCE14} %{buildroot}/etc/pam.d/%{sname}
%endif

# Create the directory for sockets.
%{__install} -d -m 755 %{buildroot}%{_rundir}/%{sname}
%if %{systemd_enabled}
# ... and make a tmpfiles script to recreate it at reboot.
%{__mkdir} -p %{buildroot}/%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE19} %{buildroot}/%{_tmpfilesdir}/%{sname}-%{pgmajorversion}.conf
%endif

# PGDATA needs removal of group and world permissions due to pg_pwd hole.
%{__install} -d -m 700 %{buildroot}/var/lib/pgsql/%{pgmajorversion}/data

# backups of data go here...
%{__install} -d -m 700 %{buildroot}/var/lib/pgsql/%{pgmajorversion}/backups

# Create the multiple postmaster startup directory
%{__install} -d -m 700 %{buildroot}/etc/sysconfig/pgsql/

# Install linker conf file under postgresql installation directory.
# We will install the latest version via alternatives.
%{__install} -d -m 755 %{buildroot}%{pgbaseinstdir}/share/
%{__install} -m 700 %{SOURCE9} %{buildroot}%{pgbaseinstdir}/share/

# Install the rpm macros file.
install -D -m 0644 %{SOURCE20} %{buildroot}%{_rpmmacrodir}/macros.percona-postgresql

%if %sysuserd
# Install sysusers.d config file to allow rpm to create users/groups automatically.
%{__install} -m 0644 -D %{SOURCE21} %{buildroot}%{_sysusersdir}/%{sname}%{pgpackageversion}.conf
%endif

%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
# Build and install the local SELinux policy module that lets sshd_session_t
# search/read the postgres user's home dir (postgresql_db_t), needed for
# ~/.ssh/authorized_keys pubkey auth to work under EL-10/Fedora 44+'s
# SELinux policy.
checkmodule -M -m -o postgresql%{pgmajorversion}_sshd_fix.mod %{SOURCE40}
semodule_package -o postgresql%{pgmajorversion}_sshd_fix.pp -m postgresql%{pgmajorversion}_sshd_fix.mod
%{__install} -d -m 755 %{buildroot}%{_datadir}/selinux/packages
%{__install} -m 644 postgresql%{pgmajorversion}_sshd_fix.pp %{buildroot}%{_datadir}/selinux/packages/
%endif

%if %test
	# tests. There are many files included here that are unnecessary,
	# but include them anyway for completeness.  We replace the original
	# Makefiles, however.
	%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/lib/test
	%{__cp} -a src/test/regress %{buildroot}%{pgbaseinstdir}/lib/test
	%{__install} -m 0755 contrib/spi/refint.so %{buildroot}%{pgbaseinstdir}/lib/test/regress
	%{__install} -m 0755 contrib/spi/autoinc.so %{buildroot}%{pgbaseinstdir}/lib/test/regress
	# pg_regress binary should be only in one subpackage,
	# there will be a symlink from -test to -devel
	%{__rm} -f %{buildroot}%{pgbaseinstdir}/lib/test/regress/pg_regress
	%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/lib/pgsql/test/regress/
	%{__ln_s} -f ../../pgxs/src/test/regress/pg_regress %{buildroot}%{pgbaseinstdir}/lib/test/regress/pg_regress
	pushd %{buildroot}%{pgbaseinstdir}/lib/test/regress
	strip *.so
	%{__rm} -f GNUmakefile Makefile *.o
	chmod 0755 pg_regress regress.so
	popd
	%{__cp} %{SOURCE4} %{buildroot}%{pgbaseinstdir}/lib/test/regress/Makefile
	chmod 0644 %{buildroot}%{pgbaseinstdir}/lib/test/regress/Makefile
%endif

# Quick hack:
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*plpython2u*
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*plpythonu-*
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*_plpythonu.control

# Fix some more documentation
# gzip doc/internals.ps
%{__cp} %{SOURCE6} README.rpm-dist
%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/doc/html
%{__mv} doc/src/sgml/html doc
%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/man/
%{__mv} doc/src/sgml/man1 doc/src/sgml/man3 doc/src/sgml/man7 %{buildroot}%{pgbaseinstdir}/share/man/
%{__rm} -rf %{buildroot}%{_docdir}/pgsql

# initialize file lists
%{__cp} /dev/null main.lst
%{__cp} /dev/null libs.lst
%{__cp} /dev/null server.lst
%{__cp} /dev/null devel.lst
%{__cp} /dev/null plperl.lst
%{__cp} /dev/null pltcl.lst
%{__cp} /dev/null plpython.lst
%{__cp} /dev/null pg_plpython3.lst
%{__cp} /dev/null pg_checksums.lst

%if %nls
%find_lang ecpg-%{pgmajorversion}
%find_lang ecpglib6-%{pgmajorversion}
%find_lang initdb-%{pgmajorversion}
%find_lang libpq5-%{pgmajorversion}
%find_lang pg_amcheck-%{pgmajorversion}
%find_lang pg_archivecleanup-%{pgmajorversion}
%find_lang pg_basebackup-%{pgmajorversion}
%find_lang pg_checksums-%{pgmajorversion}
%find_lang pg_config-%{pgmajorversion}
%find_lang pg_controldata-%{pgmajorversion}
%find_lang pg_ctl-%{pgmajorversion}
%find_lang pg_dump-%{pgmajorversion}
%find_lang pg_resetwal-%{pgmajorversion}
%find_lang pg_rewind-%{pgmajorversion}
%find_lang pg_test_fsync-%{pgmajorversion}
%find_lang pg_test_timing-%{pgmajorversion}
%find_lang pg_upgrade-%{pgmajorversion}
%find_lang pg_verifybackup-%{pgmajorversion}
%find_lang pg_waldump-%{pgmajorversion}
%find_lang pgscripts-%{pgmajorversion}
%if %plperl
%find_lang plperl-%{pgmajorversion}
cat plperl-%{pgmajorversion}.lang > pg_plperl.lst
%endif
%find_lang plpgsql-%{pgmajorversion}
%if %plpython3
# plpython3 shares message files with plpython
%find_lang plpython-%{pgmajorversion}
cat plpython-%{pgmajorversion}.lang >> pg_plpython3.lst
%endif

%if %pltcl
%find_lang pltcl-%{pgmajorversion}
cat pltcl-%{pgmajorversion}.lang > pg_pltcl.lst
%endif
%find_lang postgres-%{pgmajorversion}
%find_lang psql-%{pgmajorversion}

%if 0%{?suse_version}
# SUSE keeps libperl.so in perl's versioned CORE dir, outside the linker
# search path, so plperl.so (and the *_plperl transforms) must keep the
# rpath to it that the perl-rpath patch gives them. Match the rpath list
# only (chrpath -l prints the file name first, which matched every file
# under %{pgbaseinstdir}/lib), and drop only our own lib dir and the
# standard system dirs from it.
find %{buildroot}%{pgbaseinstdir} -type f \( -name "*.so*" -o -perm /111 \) -exec file {} \; | \
    grep -E "(shared object|executable)" | cut -d: -f1 | while read binary; do
    rpath=$(chrpath -l "$binary" 2>/dev/null | sed -n 's/.*R\(UN\)\{0,1\}PATH=//p')
    [ -n "$rpath" ] || continue
    keep=$(echo "$rpath" | tr ':' '\n' | \
        grep -vx -e "%{pgbaseinstdir}/lib" -e "%{_libdir}" -e /usr/lib -e /lib64 -e /lib | \
        paste -sd: -)
    [ "$keep" = "$rpath" ] && continue
    if [ -n "$keep" ]; then
        chrpath -r "$keep" "$binary" >/dev/null 2>&1 || true
    else
        chrpath -d "$binary" 2>/dev/null || true
    fi
done
%else
find %{buildroot}%{pgbaseinstdir} -type f \( -name "*.so*" -o -perm /111 \) -exec file {} \; | \
    grep -E "(shared object|executable)" | cut -d: -f1 | while read binary; do
    if chrpath -l "$binary" 2>/dev/null | grep -q "%{pgbaseinstdir}/lib"; then
        chrpath -d "$binary" 2>/dev/null || true
    fi
done
%endif

cat pg_amcheck-%{pgmajorversion}.lang > pg_contrib.lst
cat libpq5-%{pgmajorversion}.lang > pg_libpq5.lst
# find_lang lists only the .mo files; own the locale directory tree, too.
# -libs is the base of the dependency chain (ecpg's runtime libs live there
# too, but its own .mo files are shipped in -devel; -devel Requires -libs).
find %{buildroot}%{pgbaseinstdir}/share/locale -type d | sed "s|^%{buildroot}|%%dir |" > pg_localedirs.lst
cat pg_localedirs.lst >> pg_libpq5.lst
cat pg_config-%{pgmajorversion}.lang ecpg-%{pgmajorversion}.lang ecpglib6-%{pgmajorversion}.lang > pg_devel.lst
cat initdb-%{pgmajorversion}.lang pg_ctl-%{pgmajorversion}.lang psql-%{pgmajorversion}.lang pg_dump-%{pgmajorversion}.lang pg_basebackup-%{pgmajorversion}.lang pgscripts-%{pgmajorversion}.lang > pg_main.lst
cat postgres-%{pgmajorversion}.lang pg_resetwal-%{pgmajorversion}.lang pg_checksums-%{pgmajorversion}.lang pg_verifybackup-%{pgmajorversion}.lang pg_controldata-%{pgmajorversion}.lang plpgsql-%{pgmajorversion}.lang pg_test_timing-%{pgmajorversion}.lang pg_test_fsync-%{pgmajorversion}.lang pg_archivecleanup-%{pgmajorversion}.lang pg_waldump-%{pgmajorversion}.lang pg_rewind-%{pgmajorversion}.lang pg_upgrade-%{pgmajorversion}.lang > pg_server.lst
%endif

%pre server
%if %sysuserd
# We need this user to be created ASAP so that we can set up
# ownership of some directories:
%sysusers_create_package %{name} %SOURCE21
%else
# This is replaced by sysusers.d in recent OSes:
groupadd -g 26 -o -r postgres >/dev/null 2>&1 || :
useradd -M -g postgres -o -r -d /var/lib/pgsql -s /bin/bash \
        -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || :
%endif

%post server
/sbin/ldconfig
if [ $1 -eq 1 ] ; then
 %if %{systemd_enabled}
   /bin/systemctl daemon-reload >/dev/null 2>&1 || :
   %systemd_post %{sname}-%{pgpackageversion}.service
  %endif
fi

# postgres' .bash_profile.
# We now don't install .bash_profile as we used to in pre 9.0. Instead, use cat,
# so that package manager will be happy during upgrade to new major version.
echo "[ -f /etc/profile ] && source /etc/profile
PGDATA=/var/lib/pgsql/%{pgmajorversion}/data
export PGDATA
# If you want to customize your settings,
# Use the file below. This is not overridden
# by the RPMS.
[ -f /var/lib/pgsql/.pgsql_profile ] && source /var/lib/pgsql/.pgsql_profile" > /var/lib/pgsql/.bash_profile
chown postgres: /var/lib/pgsql/.bash_profile
chmod 700 /var/lib/pgsql/.bash_profile

%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
%{_sbindir}/selinuxenabled 2>/dev/null && \
        %{_sbindir}/semodule -i %{_datadir}/selinux/packages/postgresql%{pgmajorversion}_sshd_fix.pp >/dev/null 2>&1 || :
%endif


%preun server
if [ $1 -eq 0 ] ; then
%if %{systemd_enabled}
        # Package removal, not upgrade
        /bin/systemctl --no-reload disable %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
        /bin/systemctl stop %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
%else
        /sbin/service %{sname}-%{pgmajorversion} condstop >/dev/null 2>&1
        chkconfig --del %{sname}-%{pgmajorversion}

%endif
fi

%postun server
/sbin/ldconfig
%if %{systemd_enabled}
 /bin/systemctl daemon-reload >/dev/null 2>&1 || :
%else
 /sbin/service %{sname}-%{pgmajorversion} condrestart >/dev/null 2>&1
%endif
if [ $1 -ge 1 ] ; then
 %if %{systemd_enabled}
        # Package upgrade, not uninstall
        /bin/systemctl try-restart %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
 %else
   /sbin/service %{sname}-%{pgmajorversion} condrestart >/dev/null 2>&1
 %endif
fi

%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
if [ $1 -eq 0 ] ; then
        # Package removal, not upgrade
        %{_sbindir}/selinuxenabled 2>/dev/null && \
                %{_sbindir}/semodule -r postgresql%{pgmajorversion}_sshd_fix >/dev/null 2>&1 || :
fi
%endif

# Create alternatives entries for common binaries and man files
%post
%{_sbindir}/update-alternatives --install %{_bindir}/psql pgsql-psql %{pgbaseinstdir}/bin/psql %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/clusterdb pgsql-clusterdb %{pgbaseinstdir}/bin/clusterdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/createdb pgsql-createdb %{pgbaseinstdir}/bin/createdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/createuser pgsql-createuser %{pgbaseinstdir}/bin/createuser %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/dropdb pgsql-dropdb %{pgbaseinstdir}/bin/dropdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/dropuser pgsql-dropuser %{pgbaseinstdir}/bin/dropuser %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_basebackup pgsql-pg_basebackup %{pgbaseinstdir}/bin/pg_basebackup %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_dump pgsql-pg_dump %{pgbaseinstdir}/bin/pg_dump %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_dumpall pgsql-pg_dumpall %{pgbaseinstdir}/bin/pg_dumpall %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_restore pgsql-pg_restore %{pgbaseinstdir}/bin/pg_restore %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/reindexdb pgsql-reindexdb %{pgbaseinstdir}/bin/reindexdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/vacuumdb pgsql-vacuumdb %{pgbaseinstdir}/bin/vacuumdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/clusterdb.1 pgsql-clusterdbman %{pgbaseinstdir}/share/man/man1/clusterdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/createdb.1 pgsql-createdbman %{pgbaseinstdir}/share/man/man1/createdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/createuser.1 pgsql-createuserman %{pgbaseinstdir}/share/man/man1/createuser.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/dropdb.1 pgsql-dropdbman %{pgbaseinstdir}/share/man/man1/dropdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/dropuser.1 pgsql-dropuserman %{pgbaseinstdir}/share/man/man1/dropuser.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_basebackup.1 pgsql-pg_basebackupman %{pgbaseinstdir}/share/man/man1/pg_basebackup.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_dump.1 pgsql-pg_dumpman %{pgbaseinstdir}/share/man/man1/pg_dump.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_dumpall.1 pgsql-pg_dumpallman %{pgbaseinstdir}/share/man/man1/pg_dumpall.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_restore.1 pgsql-pg_restoreman %{pgbaseinstdir}/share/man/man1/pg_restore.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/psql.1 pgsql-psqlman %{pgbaseinstdir}/share/man/man1/psql.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/reindexdb.1 pgsql-reindexdbman %{pgbaseinstdir}/share/man/man1/reindexdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/vacuumdb.1 pgsql-vacuumdbman %{pgbaseinstdir}/share/man/man1/vacuumdb.1 %{packageversion}0

%post libs
%{_sbindir}/update-alternatives --install /etc/ld.so.conf.d/%{sname}-pgdg-libs.conf pgsql-ld-conf %{pgbaseinstdir}/share/%{sname}-%{pgmajorversion}-libs.conf %{packageversion}0
/sbin/ldconfig

# Drop alternatives entries for common binaries and man files
%postun
if [ "$1" -eq 0 ]
  then
        # Only remove these links if the package is completely removed from the system (vs.just being upgraded)
        %{_sbindir}/update-alternatives --remove pgsql-psql             %{pgbaseinstdir}/bin/psql
        %{_sbindir}/update-alternatives --remove pgsql-clusterdb        %{pgbaseinstdir}/bin/clusterdb
        %{_sbindir}/update-alternatives --remove pgsql-clusterdbman     %{pgbaseinstdir}/share/man/man1/clusterdb.1
        %{_sbindir}/update-alternatives --remove pgsql-createdb         %{pgbaseinstdir}/bin/createdb
        %{_sbindir}/update-alternatives --remove pgsql-createdbman      %{pgbaseinstdir}/share/man/man1/createdb.1
        %{_sbindir}/update-alternatives --remove pgsql-createuser       %{pgbaseinstdir}/bin/createuser
        %{_sbindir}/update-alternatives --remove pgsql-createuserman    %{pgbaseinstdir}/share/man/man1/createuser.1
        %{_sbindir}/update-alternatives --remove pgsql-dropdb           %{pgbaseinstdir}/bin/dropdb
        %{_sbindir}/update-alternatives --remove pgsql-dropdbman        %{pgbaseinstdir}/share/man/man1/dropdb.1
        %{_sbindir}/update-alternatives --remove pgsql-dropuser         %{pgbaseinstdir}/bin/dropuser
        %{_sbindir}/update-alternatives --remove pgsql-dropuserman      %{pgbaseinstdir}/share/man/man1/dropuser.1
        %{_sbindir}/update-alternatives --remove pgsql-pg_basebackup    %{pgbaseinstdir}/bin/pg_basebackup
        %{_sbindir}/update-alternatives --remove pgsql-pg_dump          %{pgbaseinstdir}/bin/pg_dump
        %{_sbindir}/update-alternatives --remove pgsql-pg_dumpall       %{pgbaseinstdir}/bin/pg_dumpall
        %{_sbindir}/update-alternatives --remove pgsql-pg_dumpallman    %{pgbaseinstdir}/share/man/man1/pg_dumpall.1
        %{_sbindir}/update-alternatives --remove pgsql-pg_basebackupman %{pgbaseinstdir}/share/man/man1/pg_basebackup.1
        %{_sbindir}/update-alternatives --remove pgsql-pg_dumpman       %{pgbaseinstdir}/share/man/man1/pg_dump.1
        %{_sbindir}/update-alternatives --remove pgsql-pg_restore       %{pgbaseinstdir}/bin/pg_restore
        %{_sbindir}/update-alternatives --remove pgsql-pg_restoreman    %{pgbaseinstdir}/share/man/man1/pg_restore.1
        %{_sbindir}/update-alternatives --remove pgsql-psqlman          %{pgbaseinstdir}/share/man/man1/psql.1
        %{_sbindir}/update-alternatives --remove pgsql-reindexdb        %{pgbaseinstdir}/bin/reindexdb
        %{_sbindir}/update-alternatives --remove pgsql-reindexdbman     %{pgbaseinstdir}/share/man/man1/reindexdb.1
        %{_sbindir}/update-alternatives --remove pgsql-vacuumdb         %{pgbaseinstdir}/bin/vacuumdb
        %{_sbindir}/update-alternatives --remove pgsql-vacuumdbman      %{pgbaseinstdir}/share/man/man1/vacuumdb.1
  fi

%postun libs
if [ "$1" -eq 0 ]
  then
        %{_sbindir}/update-alternatives --remove pgsql-ld-conf          %{pgbaseinstdir}/share/%{sname}-%{pgmajorversion}-libs.conf
        /sbin/ldconfig
fi

# FILES section.

%files -f pg_main.lst
%defattr(-,root,root)
%if %llvm
# Install bitcode directory along with the main package,
# so that extensions can use this dir.
%dir %{pgbaseinstdir}/lib/bitcode
%endif
%doc doc/KNOWN_BUGS doc/MISSING_FEATURES
%doc COPYRIGHT
%doc README.rpm-dist
%dir %{pgbaseinstdir}
%dir %{pgbaseinstdir}/bin
%dir %{pgbaseinstdir}/doc
%dir %{pgbaseinstdir}/doc/extension
%dir %{pgbaseinstdir}/share/locale
%dir %{pgbaseinstdir}/share/locale/*
%dir %{pgbaseinstdir}/share/locale/*/LC_MESSAGES
%dir %{pgbaseinstdir}/share/man
%dir %{pgbaseinstdir}/share/man/man1
%dir %{pgbaseinstdir}/share/man/man3
%dir %{pgbaseinstdir}/share/man/man7
%{pgbaseinstdir}/bin/clusterdb
%{pgbaseinstdir}/bin/createdb
%{pgbaseinstdir}/bin/createuser
%{pgbaseinstdir}/bin/dropdb
%{pgbaseinstdir}/bin/dropuser
%{pgbaseinstdir}/bin/pgbench
%{pgbaseinstdir}/bin/pg_basebackup
%{pgbaseinstdir}/bin/pg_config
%{pgbaseinstdir}/bin/pg_dump
%{pgbaseinstdir}/bin/pg_dumpall
%{pgbaseinstdir}/bin/pg_isready
%{pgbaseinstdir}/bin/pg_receivewal
%{pgbaseinstdir}/bin/pg_restore
%{pgbaseinstdir}/bin/pg_waldump
%{pgbaseinstdir}/bin/psql
%{pgbaseinstdir}/bin/reindexdb
%{pgbaseinstdir}/bin/vacuumdb
%{pgbaseinstdir}/share/errcodes.txt
%{pgbaseinstdir}/share/man/man1/clusterdb.*
%{pgbaseinstdir}/share/man/man1/createdb.*
%{pgbaseinstdir}/share/man/man1/createuser.*
%{pgbaseinstdir}/share/man/man1/dropdb.*
%{pgbaseinstdir}/share/man/man1/dropuser.*
%{pgbaseinstdir}/share/man/man1/pgbench.1
%{pgbaseinstdir}/share/man/man1/pg_basebackup.*
%{pgbaseinstdir}/share/man/man1/pg_config.*
%{pgbaseinstdir}/share/man/man1/pg_dump.*
%{pgbaseinstdir}/share/man/man1/pg_dumpall.*
%{pgbaseinstdir}/share/man/man1/pg_isready.*
%{pgbaseinstdir}/share/man/man1/pg_receivewal.*
%{pgbaseinstdir}/share/man/man1/pg_restore.*
%{pgbaseinstdir}/share/man/man1/pg_waldump.*
%{pgbaseinstdir}/share/man/man1/psql.*
%{pgbaseinstdir}/share/man/man1/reindexdb.*
%{pgbaseinstdir}/share/man/man1/vacuumdb.*
%{pgbaseinstdir}/share/man/man3
%{pgbaseinstdir}/share/man/man7

%files docs
%defattr(-,root,root)
%doc doc/src/*
%doc *-A4.pdf
%doc src/tutorial
%doc doc/html

%files contrib -f pg_contrib.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}
%dir %{pgbaseinstdir}/bin
%dir %{pgbaseinstdir}/doc
%dir %{pgbaseinstdir}/doc/extension
%dir %{pgbaseinstdir}/share/contrib
%dir %{pgbaseinstdir}/share/locale
%dir %{pgbaseinstdir}/share/man
%doc %{pgbaseinstdir}/doc/extension/*.example
%{pgbaseinstdir}/lib/_int.so
%{pgbaseinstdir}/lib/adminpack.so
%{pgbaseinstdir}/lib/amcheck.so
%{pgbaseinstdir}/lib/auth_delay.so
%{pgbaseinstdir}/lib/autoinc.so
%{pgbaseinstdir}/lib/auto_explain.so
%{pgbaseinstdir}/lib/basebackup_to_shell.so
%{pgbaseinstdir}/lib/basic_archive.so
%{pgbaseinstdir}/lib/bloom.so
%{pgbaseinstdir}/lib/btree_gin.so
%{pgbaseinstdir}/lib/btree_gist.so
%{pgbaseinstdir}/lib/citext.so
%{pgbaseinstdir}/lib/cube.so
%{pgbaseinstdir}/lib/dblink.so
%{pgbaseinstdir}/lib/earthdistance.so
%{pgbaseinstdir}/lib/file_fdw.so*
%{pgbaseinstdir}/lib/fuzzystrmatch.so
%{pgbaseinstdir}/lib/insert_username.so
%{pgbaseinstdir}/lib/isn.so
%{pgbaseinstdir}/lib/hstore.so
%if %plperl
%{pgbaseinstdir}/lib/hstore_plperl.so
%{pgbaseinstdir}/lib/jsonb_plperl.so
%{pgbaseinstdir}/share/extension/jsonb_plperl*.sql
%{pgbaseinstdir}/share/extension/jsonb_plperl*.control
%endif
%if %plpython3
%{pgbaseinstdir}/lib/hstore_plpython3.so
%{pgbaseinstdir}/lib/jsonb_plpython3.so
%{pgbaseinstdir}/lib/ltree_plpython3.so
%endif
%{pgbaseinstdir}/lib/lo.so
%{pgbaseinstdir}/lib/ltree.so
%{pgbaseinstdir}/lib/moddatetime.so
%{pgbaseinstdir}/lib/old_snapshot.so
%{pgbaseinstdir}/lib/pageinspect.so
%{pgbaseinstdir}/lib/passwordcheck.so
%if %ssl
%{pgbaseinstdir}/lib/pgcrypto.so
%endif
%{pgbaseinstdir}/lib/pgrowlocks.so
%{pgbaseinstdir}/lib/pgstattuple.so
%{pgbaseinstdir}/lib/pg_buffercache.so
%{pgbaseinstdir}/lib/pg_freespacemap.so
%{pgbaseinstdir}/lib/pg_prewarm.so
%{pgbaseinstdir}/lib/pg_stat_statements.so
%{pgbaseinstdir}/lib/pg_surgery.so
%{pgbaseinstdir}/lib/pg_trgm.so
%{pgbaseinstdir}/lib/pg_visibility.so
%{pgbaseinstdir}/lib/pg_walinspect.so
%{pgbaseinstdir}/lib/postgres_fdw.so
%{pgbaseinstdir}/lib/refint.so
%{pgbaseinstdir}/lib/seg.so
%if %ssl
%{pgbaseinstdir}/lib/sslinfo.so
%endif
%if %selinux
%{pgbaseinstdir}/lib/sepgsql.so
%{pgbaseinstdir}/share/contrib/sepgsql.sql
%endif
%{pgbaseinstdir}/lib/tablefunc.so
%{pgbaseinstdir}/lib/tcn.so
%{pgbaseinstdir}/lib/test_decoding.so
%{pgbaseinstdir}/lib/tsm_system_rows.so
%{pgbaseinstdir}/lib/tsm_system_time.so
%{pgbaseinstdir}/lib/unaccent.so
%if %xml
%{pgbaseinstdir}/lib/pgxml.so
%endif
%if %uuid
%{pgbaseinstdir}/lib/uuid-ossp.so
%endif
%{pgbaseinstdir}/share/extension/adminpack*
%{pgbaseinstdir}/share/extension/amcheck*
%{pgbaseinstdir}/share/extension/autoinc*
%{pgbaseinstdir}/share/extension/bloom*
%{pgbaseinstdir}/share/extension/btree_gin*
%{pgbaseinstdir}/share/extension/btree_gist*
%{pgbaseinstdir}/share/extension/citext*
%{pgbaseinstdir}/share/extension/cube*
%{pgbaseinstdir}/share/extension/dblink*
%{pgbaseinstdir}/share/extension/dict_int*
%{pgbaseinstdir}/share/extension/dict_xsyn*
%{pgbaseinstdir}/share/extension/earthdistance*
%{pgbaseinstdir}/share/extension/file_fdw*
%{pgbaseinstdir}/share/extension/fuzzystrmatch*
%{pgbaseinstdir}/share/extension/hstore.control
%{pgbaseinstdir}/share/extension/hstore--*.sql
%if %plperl
%{pgbaseinstdir}/share/extension/hstore_plperl*
%endif
%{pgbaseinstdir}/share/extension/insert_username*
%{pgbaseinstdir}/share/extension/intagg*
%{pgbaseinstdir}/share/extension/intarray*
%{pgbaseinstdir}/share/extension/isn*
%{pgbaseinstdir}/share/extension/lo*
%{pgbaseinstdir}/share/extension/ltree.control
%{pgbaseinstdir}/share/extension/ltree--*.sql
%{pgbaseinstdir}/share/extension/moddatetime*
%{pgbaseinstdir}/share/extension/old_snapshot*
%{pgbaseinstdir}/share/extension/pageinspect*
%{pgbaseinstdir}/share/extension/pg_buffercache*
%{pgbaseinstdir}/share/extension/pg_freespacemap*
%{pgbaseinstdir}/share/extension/pg_prewarm*
%{pgbaseinstdir}/share/extension/pg_stat_statements*
%{pgbaseinstdir}/share/extension/pg_surgery*
%{pgbaseinstdir}/share/extension/pg_trgm*
%{pgbaseinstdir}/share/extension/pg_visibility*
%{pgbaseinstdir}/share/extension/pg_walinspect*
%if %ssl
%{pgbaseinstdir}/share/extension/pgcrypto*
%endif
%{pgbaseinstdir}/share/extension/pgrowlocks*
%{pgbaseinstdir}/share/extension/pgstattuple*
%{pgbaseinstdir}/share/extension/postgres_fdw*
%{pgbaseinstdir}/share/extension/refint*
%{pgbaseinstdir}/share/extension/seg*
%if %ssl
%{pgbaseinstdir}/share/extension/sslinfo*
%endif
%{pgbaseinstdir}/share/extension/tablefunc*
%{pgbaseinstdir}/share/extension/tcn*
%{pgbaseinstdir}/share/extension/tsm_system_rows*
%{pgbaseinstdir}/share/extension/tsm_system_time*
%{pgbaseinstdir}/share/extension/unaccent*
%if %uuid
%{pgbaseinstdir}/share/extension/uuid-ossp*
%endif
%if %xml
%{pgbaseinstdir}/share/extension/xml2*
%endif
%{pgbaseinstdir}/bin/oid2name
%{pgbaseinstdir}/bin/pg_amcheck
%{pgbaseinstdir}/bin/pg_recvlogical
%{pgbaseinstdir}/bin/vacuumlo
%{pgbaseinstdir}/share/man/man1/pg_amcheck.1
%{pgbaseinstdir}/share/man/man1/oid2name.1
%{pgbaseinstdir}/share/man/man1/pg_recvlogical.1
%{pgbaseinstdir}/share/man/man1/vacuumlo.1

%files libs -f pg_libpq5.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/share/locale
%{pgbaseinstdir}/lib/libpq.so.*
%{pgbaseinstdir}/lib/libecpg.so*
%{pgbaseinstdir}/lib/libpgtypes.so.*
%{pgbaseinstdir}/lib/libecpg_compat.so.*
%{pgbaseinstdir}/lib/libpqwalreceiver.so
%config(noreplace) %attr (644,root,root) %{pgbaseinstdir}/share/%{sname}-%{pgmajorversion}-libs.conf

%files server -f pg_server.lst
%defattr(-,root,root)
%if %{systemd_enabled}
%{pgbaseinstdir}/bin/%{sname}-%{pgmajorversion}-setup
%{_bindir}/%{sname}-%{pgmajorversion}-setup
%{pgbaseinstdir}/bin/%{sname}-%{pgmajorversion}-check-db-dir
%if %sysuserd
%{_sysusersdir}/%{sname}%{pgpackageversion}.conf
%endif
%{_tmpfilesdir}/%{sname}-%{pgmajorversion}.conf
%{_unitdir}/%{sname}-%{pgmajorversion}.service
%else
%config(noreplace) %{_initrddir}/%{sname}-%{pgmajorversion}
%endif
%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
%{_datadir}/selinux/packages/postgresql%{pgmajorversion}_sshd_fix.pp
%endif
%if %pam
%config(noreplace) /etc/pam.d/%{sname}
%endif
%attr (755,root,root) %dir /etc/sysconfig/pgsql
%dir %{pgbaseinstdir}/share/timezonesets
%dir %{pgbaseinstdir}/share/tsearch_data
%{pgbaseinstdir}/bin/initdb
%{pgbaseinstdir}/bin/pg_archivecleanup
%{pgbaseinstdir}/bin/pg_checksums
%{pgbaseinstdir}/bin/pg_controldata
%{pgbaseinstdir}/bin/pg_ctl
%{pgbaseinstdir}/bin/pg_resetwal
%{pgbaseinstdir}/bin/pg_rewind
%{pgbaseinstdir}/bin/pg_test_fsync
%{pgbaseinstdir}/bin/pg_test_timing
%{pgbaseinstdir}/bin/pg_upgrade
%{pgbaseinstdir}/bin/pg_verifybackup
%{pgbaseinstdir}/bin/postgres
%{pgbaseinstdir}/bin/postmaster
%{pgbaseinstdir}/share/fix-CVE-*.sql
%{pgbaseinstdir}/share/man/man1/initdb.*
%{pgbaseinstdir}/share/man/man1/pg_archivecleanup.1
%{pgbaseinstdir}/share/man/man1/pg_checksums.*
%{pgbaseinstdir}/share/man/man1/pg_controldata.*
%{pgbaseinstdir}/share/man/man1/pg_ctl.*
%{pgbaseinstdir}/share/man/man1/pg_resetwal.*
%{pgbaseinstdir}/share/man/man1/pg_rewind.1
%{pgbaseinstdir}/share/man/man1/pg_test_fsync.1
%{pgbaseinstdir}/share/man/man1/pg_test_timing.1
%{pgbaseinstdir}/share/man/man1/pg_upgrade.1
%{pgbaseinstdir}/share/man/man1/pg_verifybackup.*
%{pgbaseinstdir}/share/man/man1/postgres.*
%{pgbaseinstdir}/share/man/man1/postmaster.*
%{pgbaseinstdir}/share/postgres.bki
%{pgbaseinstdir}/share/system_constraints.sql
%{pgbaseinstdir}/share/system_functions.sql
%{pgbaseinstdir}/share/system_views.sql
%{pgbaseinstdir}/share/*.sample
%{pgbaseinstdir}/share/timezonesets/*
%{pgbaseinstdir}/share/tsearch_data/*.affix
%{pgbaseinstdir}/share/tsearch_data/*.dict
%{pgbaseinstdir}/share/tsearch_data/*.ths
%{pgbaseinstdir}/share/tsearch_data/*.rules
%{pgbaseinstdir}/share/tsearch_data/*.stop
%{pgbaseinstdir}/share/tsearch_data/*.syn
%{pgbaseinstdir}/lib/dict_int.so
%{pgbaseinstdir}/lib/dict_snowball.so
%{pgbaseinstdir}/lib/dict_xsyn.so
%{pgbaseinstdir}/lib/euc2004_sjis2004.so
%{pgbaseinstdir}/lib/pgoutput.so
%{pgbaseinstdir}/lib/plpgsql.so
%dir %{pgbaseinstdir}/share/extension
%{pgbaseinstdir}/share/extension/plpgsql*

%dir %{pgbaseinstdir}/lib
%dir %{pgbaseinstdir}/share
%attr(700,postgres,postgres) %dir /var/lib/pgsql
%attr(700,postgres,postgres) %dir /var/lib/pgsql/%{pgmajorversion}
%attr(700,postgres,postgres) %dir /var/lib/pgsql/%{pgmajorversion}/data
%attr(700,postgres,postgres) %dir /var/lib/pgsql/%{pgmajorversion}/backups
%attr(755,postgres,postgres) %dir %{_rundir}/%{sname}
%{pgbaseinstdir}/lib/*_and_*.so
%{pgbaseinstdir}/share/information_schema.sql
%{pgbaseinstdir}/share/snowball_create.sql
%{pgbaseinstdir}/share/sql_features.txt

%files devel -f pg_devel.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/include
%dir %{pgbaseinstdir}/lib/pgxs
%dir %{pgbaseinstdir}/lib/pkgconfig
%{pgbaseinstdir}/include/*
%{pgbaseinstdir}/bin/ecpg
%{pgbaseinstdir}/lib/libpq.so
%{pgbaseinstdir}/lib/libecpg.so
%{pgbaseinstdir}/lib/libpq.a
%{pgbaseinstdir}/lib/libecpg.a
%{pgbaseinstdir}/lib/libecpg_compat.so
%{pgbaseinstdir}/lib/libecpg_compat.a
%{pgbaseinstdir}/lib/libpgcommon.a
%{pgbaseinstdir}/lib/libpgcommon_shlib.a
%{pgbaseinstdir}/lib/libpgport.a
%{pgbaseinstdir}/lib/libpgport_shlib.a
%{pgbaseinstdir}/lib/libpgtypes.so
%{pgbaseinstdir}/lib/libpgtypes.a
%{pgbaseinstdir}/lib/pgxs/*
%{pgbaseinstdir}/lib/pkgconfig/*
%{pgbaseinstdir}/share/man/man1/ecpg.*
%{_rpmmacrodir}/macros.percona-postgresql

%if %llvm
%files llvmjit
%defattr(-,root,root)
%{pgbaseinstdir}/lib/bitcode/*
%{pgbaseinstdir}/lib/llvmjit.so
%{pgbaseinstdir}/lib/llvmjit_types.bc
%endif

%if %plperl
%files plperl -f pg_plperl.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/share/locale
%{pgbaseinstdir}/lib/bool_plperl.so
%{pgbaseinstdir}/lib/plperl.so
%{pgbaseinstdir}/share/extension/plperl*
%{pgbaseinstdir}/share/extension/bool_plperl*
%endif

%if %pltcl
%files pltcl -f pg_pltcl.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/share/locale
%{pgbaseinstdir}/lib/pltcl.so
%{pgbaseinstdir}/share/extension/pltcl*
%endif

%if %plpython3
%files plpython3 -f pg_plpython3.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/share/locale
%{pgbaseinstdir}/share/extension/plpython3*
%{pgbaseinstdir}/lib/plpython3.so
%{pgbaseinstdir}/share/extension/*_plpython3u*
%endif

%files static
%{pgbaseinstdir}/lib/libpgfeutils.a

%if %test
%files test
%defattr(-,postgres,postgres)
%attr(-,postgres,postgres) %{pgbaseinstdir}/lib/test/*
%attr(-,postgres,postgres) %dir %{pgbaseinstdir}/lib/test
%endif

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{PG_VERSION}-1
- Update to upstream version %!{PG_VERSION}.

