%global pgmajorversion %!{PG_MAJOR_VERSION}

%undefine _package_note_file

# These are macros to be used with find_lang and other stuff
%global packageversion %{pgmajorversion}0
%global pgpackageversion %{pgmajorversion}
%global prevmajorversion %!{PG_PREV_MAJOR_VERSION}
%global sname postgresql
%global vname postgresql%{pgmajorversion}
%global pgbaseinstdir	/usr/pgsql-%{pgmajorversion}
%global beta 0
%{?beta:%global __os_install_post /usr/lib/rpm/brp-compress}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif

%if 0%{?suse_version} >= 1315
%{!?enabletaptests:%global enabletaptests 0}
%else
%{!?enabletaptests:%global enabletaptests 1}
%endif

%{!?icu:%global icu 1}
%{!?kerberos:%global kerberos 1}
%{!?ldap:%global ldap 1}
%{!?libnuma:%global libnuma 1}
# RHEL 8 does not have io_uring support:
%if 0%{?rhel} == 8
%{!?liburing:%global liburing 0}
%else
%{!?liburing:%global liburing 1}
%endif
%{!?llvm:%global llvm 1}
%{!?nls:%global nls 1}
%{!?pam:%global pam 1}

%{!?pltcl:%global pltcl 1}
%{!?plperl:%global plperl 1}
%{!?plpython3:%global plpython3 1}
%{!?ssl:%global ssl 1}
%{!?test:%global test 1}
%{!?runselftest:%global runselftest 0}
%{!?uuid:%global uuid 1}
%{!?xml:%global xml 1}
%{!?sdt:%global sdt 1}
%{!?selinux:%global selinux 1}


#Filter out some Perl "dependencies"
%global __requires_exclude ^perl\\((PostgresVersion|PostgresNode|RecursiveCopy|SimpleTee|TestLib|PostgreSQL::Test::BackgroundPsql)
%global __provides_exclude ^perl\\((PostgresVersion|PostgresNode|RecursiveCopy|SimpleTee|TestLib|PostgreSQL::Test::BackgroundPsql)


Summary:        PostgreSQL client programs and libraries
Name:           percona-postgresql%{pgmajorversion}
Version:        1.0
Epoch:          1
Release:        %!{PKG_REVISION}%{?dist}
License:        PostgreSQL
Url:            https://www.postgresql.org/
Packager:       Percona Development Team <https://jira.percona.com>
Vendor:         Percona, LLC

Source0:        percona-postgresql-%{version}.tar.gz
Source4:        %{sname}-%{pgmajorversion}-Makefile.regress
Source5:        %{sname}-%{pgmajorversion}-pg_config.h
Source6:        %{sname}-%{pgmajorversion}-README.rpm-dist
Source7:        %{sname}-%{pgmajorversion}-ecpg_config.h
Source9:        %{sname}-%{pgmajorversion}-libs.conf
Source12:       https://www.postgresql.org/files/documentation/pdf/%{pgpackageversion}/%{sname}-%{pgpackageversion}-A4.pdf
%if 0%{?suse_version}
Source14:	%{sname}-%{pgmajorversion}.pam.suse
%else
Source14:	%{sname}-%{pgmajorversion}.pam
%endif
Source17:	%{sname}-%{pgmajorversion}-setup
Source10:       %{sname}-%{pgmajorversion}-check-db-dir
Source18:       %{sname}-%{pgmajorversion}.service
Source19:       %{sname}-%{pgmajorversion}-tmpfiles.d
Source20:	%{sname}-%{pgmajorversion}-sysusers.conf
Source21:	%{sname}-%{pgmajorversion}-sshd-selinux.te

Patch1:         %{sname}-%{pgmajorversion}-rpm-pgsql.patch
Patch3:         %{sname}-%{pgmajorversion}-conf.patch
Patch5:         %{sname}-%{pgmajorversion}-var-run-socket.patch
Patch6:         %{sname}-%{pgmajorversion}-perl-rpath.patch

%if 0%{?suse_version}
BuildRequires:  update-alternatives
%endif

BuildRequires:  perl glibc-devel bison >= 3.0.4 flex >= 2.6.1
BuildRequires:  gcc-c++
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  readline-devel zlib-devel >= 1.0.4
BuildRequires:  chrpath
BuildRequires:  libcurl-devel >= 7.61.0
BuildRequires:  pkgconfig

# lz4 dependency
%if 0%{?suse_version} >= 1500
BuildRequires:	liblz4-devel
Requires:	liblz4-1
%endif
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:  lz4-devel
Requires:       lz4-libs
%endif

# zstd dependency
%if 0%{?suse_version} >= 1500
BuildRequires:	libzstd-devel >= 1.4.0
Requires:	libzstd1 >= 1.4.0
%endif
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:	libzstd-devel >= 1.4.0
Requires:	libzstd >= 1.4.0
%endif

# This dependency is needed for Source 16:
%if 0%{?fedora} || 0%{?rhel}
BuildRequires:  perl-generators
%endif

Requires:       /sbin/ldconfig

%if %icu
BuildRequires:  libicu-devel
Requires:       libicu
%endif

%if %kerberos
BuildRequires:	krb5-devel
BuildRequires:	e2fsprogs-devel
%endif

%if %ldap
%if 0%{?suse_version} >= 1500
BuildRequires:	openldap2-devel
%else
BuildRequires:	openldap-devel
%endif
%endif

%if %nls
BuildRequires:	gettext >= 0.19.8
%endif

%if %liburing
BuildRequires:	liburing-devel
%endif

%if %llvm
%if 0%{?suse_version} == 1500
BuildRequires:  llvm19-devel clang19-devel clang19
%else
BuildRequires:	llvm-devel >= 19 clang-devel >= 19
%endif
%endif

%if %nls
BuildRequires:	gettext >= 0.19.8
%endif

%if %pam
BuildRequires:	pam-devel
%endif

%if %plperl
%if 0%{?fedora} || 0%{?rhel}
BuildRequires:	perl-devel
BuildRequires:	perl-ExtUtils-Embed
%else
BuildRequires:	perl
%endif
%endif

%if %plpython3
# PERCONA: build plpython3 against the parallel python3.12 stack on EL8 AND
# EL9 so the embedded interpreter matches the percona python3.12-* runtime
# packages (and the python 3.12 stdlib bundled in the binary tarball).
# EL10 is left on the default python3-devel, which already IS 3.12 there.
# The matching PYTHON= export lives next to the configure call in %%build.
# (Ported from the staging:17 spec — first PG 18 ssl3 tarball shipped a
# plpython3 embedding the EL9 system python 3.9, which fatals on every
# Debian-family host: "No module named 'encodings'".)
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
BuildRequires:	libselinux-devel >= 2.9
# SLES: SLES 15 does not have selinux-policy package.
# RHEL/Fedora has selinux-policy:
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:	selinux-policy >= 3.4.3
%endif
# EL-10 and Fedora >= 44 ship a local policy module to work around a
# search/read denial for sshd_session_t on postgresql_db_t (see %post server):
%if 0%{?rhel} >= 10 || 0%{?fedora} >= 44
BuildRequires:	selinux-policy-devel
%endif
%endif

%if %libnuma
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:	numactl-devel
Requires:	numactl-libs
%else
BuildRequires:	libnuma-devel
Requires:	libnuma1
%endif
%endif

%if %ssl
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%endif

%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:	openssl-libs >= 1.1.1k
%endif

%if 0%{?rhel} == 9
BuildRequires: openssl-devel >= 3.5
%else
BuildRequires: openssl-devel
%endif

%if %uuid
%if 0%{?suse_version} >= 1500
%if 0%{?suse_version} == 1500 || 0%{?suse_version} == 1600
BuildRequires:  libuuid-devel
%else
BuildRequires:	uuid-devel
%endif
%else
BuildRequires:	libuuid-devel
%endif
%endif


BuildRequires:  libxml2-devel libxslt-devel

BuildRequires:		systemd, systemd-devel
# We require this to be present for %%{_prefix}/lib/tmpfiles.d
Requires:               systemd
Requires(post):         systemd
Requires(preun):        systemd
Requires(postun):       systemd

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

%package ecpg-libs
Summary:	Run-time libraries for ECPG programs
Provides:       %{sname}-ecpg-libs = %{epoch}:%{version}-%{release}
Provides:       %{vname}-ecpg-libs = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-ecpg-libs <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-ecpg-libs <= %{epoch}:%{version}-%{release}

%if 0%{?suse_version} == 1500
Requires:	libopenssl3
%endif
%if 0%{?suse_version} == 1600
Requires:	libopenssl3
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
%endif

%description ecpg-libs
The postgresql%{pgmajorversion}-ecpg-libs is used by programs built with ECPG
(Embedded PostgreSQL for C).

%package ecpg-devel
Summary:	Development files for ECPG (Embedded PostgreSQL for C)
Provides:       %{sname}-ecpg-devel = %{epoch}:%{version}-%{release}
Provides:       %{vname}-ecpg-devel = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-ecpg-devel <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-ecpg-devel <= %{epoch}:%{version}-%{release}
Requires:	%{name}-ecpg-libs%{?_isa} = %{epoch}:%{version}-%{release}

%if 0%{?suse_version} == 1500
Requires:	libopenssl3
%endif
%if 0%{?suse_version} == 1600
Requires:	libopenssl3
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
%endif

%description ecpg-devel
The postgresql%{pgmajorversion}-ecpg-devel package contains the necessary
files to build ECPG (Embedded PostgreSQL for C) programs. It includes the
development libraries and the preprocessor program ecpg.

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
# Percona released PG 18 with the ECPG run-time libraries in -libs; they
# moved to -ecpg-libs later. Keep them installed across dnf/zypper upgrades.
Requires:       %{name}-ecpg-libs%{?_isa} = %{epoch}:%{version}-%{release}

%if 0%{?suse_version} == 1500
Requires:	libopenssl3
%endif
%if 0%{?suse_version} == 1600
Requires:	libopenssl3
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:	openssl-libs >= 1.1.1k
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
Requires:	util-linux
Requires(pre):  /usr/sbin/useradd /usr/sbin/groupadd
%if %liburing
%if 0%{?fedora} || 0%{?rhel}
Requires:	liburing
%else
Requires:	liburing2
%endif
%endif
# for /sbin/ldconfig
Requires(post):         glibc
Requires(postun):       glibc
# pre/post stuff needs systemd too

%if 0%{?suse_version} >= 1500
Requires(post):		systemd
%else
Requires(post):		systemd
Requires(preun):	systemd
Requires(postun):	systemd
%endif
Provides:       postgresql-server >= %{version}-%{release}
Provides:       group(postgres) user(postgres)
Provides:       %{vname}-server = %{epoch}:%{version}-%{release}
Provides:       %{sname}-server = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-server <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-server <= %{epoch}:%{version}-%{release}
Epoch:          1

%description server
PostgreSQL is an advanced Object-Relational database management system (DBMS).
The postgresql%{pgmajorversion}-server package contains the programs needed to create
and run a PostgreSQL server, which will in turn allow you to create
and maintain PostgreSQL databases.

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

%package docs
Summary:        Extra documentation for PostgreSQL
Provides:       postgresql-docs >= %{version}-%{release}
Provides:       %{vname}-docs = %{epoch}:%{version}-%{release}
Provides:       %{sname}-docs = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-docs <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-docs <= %{epoch}:%{version}-%{release}
Epoch:          1

BuildRequires:	docbook-dtds
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:	docbook-style-xsl libxslt
%endif
%if 0%{?suse_version} >= 1499
BuildRequires:	docbook-xsl-stylesheets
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

%description contrib
The postgresql%{pgmajorversion}-contrib package contains various extension modules that are
included in the PostgreSQL distribution.

%package devel
Summary:        PostgreSQL development header files and libraries
Requires:       %{name} = %{epoch}:%{version}-%{release}
Requires:       %{name}-libs = %{epoch}:%{version}-%{release}

%if %icu
Requires:	libicu-devel
%endif

%if %llvm
%if 0%{?suse_version} == 1500
Requires:	llvm19-devel clang19-devel
%else
Requires:	llvm-devel >= 19 clang-devel >= 19
%endif
%endif

%if %enabletaptests
%if 0%{?rhel}
Requires:       perl-Test-Simple perl-IPC-Run
BuildRequires:  perl-Test-Simple perl-IPC-Run perl-Time-HiRes
%endif
%endif

Provides:       postgresql-devel >= %{version}-%{release}
Obsoletes:      libpq-devel <= 42.0
Provides:       %{vname}-devel = %{epoch}:%{version}-%{release}
Provides:       %{sname}-devel = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-devel <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-devel <= %{epoch}:%{version}-%{release}
Epoch:          1
# Same upgrade bridge for the ecpg preprocessor, headers and link-time files
# that Percona's PG 18 -devel used to ship (now in -ecpg-devel).
Requires:       %{name}-ecpg-devel%{?_isa} = %{epoch}:%{version}-%{release}

%description devel
The postgresql%{pgmajorversion}-devel package contains the header files and libraries
needed to compile C or C++ applications which will directly interact
with a PostgreSQL database management server. You need to install this package if you want
to develop applications which will interact with a PostgreSQL server.

%if %llvm
%package llvmjit
Summary:        Just-in-time compilation support for PostgreSQL
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
%if 0%{?suse_version} == 1500
Requires:	libLLVM19
%endif
%if 0%{?fedora} || 0%{?rhel}
Requires:	llvm >= 19
%endif
Provides:       postgresql-llvmjit >= %{version}-%{release}
Provides:       %{vname}-llvmjit = %{epoch}:%{version}-%{release}
Provides:       %{sname}-llvmjit = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-llvmjit <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-llvmjit <= %{epoch}:%{version}-%{release}
Epoch:          1

%description llvmjit
The postgresql%{pgmajorversion}-llvmjit package contains support for
just-in-time compiling parts of PostgreSQL queries. Using LLVM it
compiles e.g. expressions and tuple deforming into native code, with the
goal of accelerating analytics queries.
%endif

%package libs-oauth
Summary:	The shared libraries required for any PostgreSQL clients - OAuth flow
Provides:	postgresql-libs-oauth = %{pgmajorversion}
Requires:	%{name}-libs%{?_isa} = %{epoch}:%{version}-%{release}

%if 0%{?suse_version} >= 1500
Requires:	libcurl4
%else
Requires:	curl
%endif

%description libs-oauth
The postgresql%{pgmajorversion}-libs-oauth is an optional module for
postgresql%{pgmajorversion}-libs implementing the Device Authorization flow for
OAuth clients (RFC 8628). It is maintained as its own shared library in order
to isolate its dependency on libcurl. If a connection string allows the use of
OAuth, and the server asks for it, and a libpq client has not installed its own
custom OAuth flow, libpq will attempt to delay-load this module using dlopen()
and the following ABI. Failure to load results in a failed connection.


%if %plperl
%package plperl
Summary:        The Perl procedural language for PostgreSQL
Requires:       %{name}-server = %{epoch}:%{version}-%{release}
Requires:       perl(:MODULE_COMPAT_%(eval "`%{__perl} -V:version`"; echo $version))
Obsoletes:      postgresql%{pgmajorversion}-pl <= %{epoch}:%{version}-%{release}
Provides:       postgresql-plperl >= %{version}-%{release}
Provides:       %{vname}-plperl = %{epoch}:%{version}-%{release}
Provides:       %{sname}-plperl = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-plperl <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-plperl <= %{epoch}:%{version}-%{release}
Epoch:          1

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
%if 0%{?suse_version} >= 1500
Requires:	python3-base
%else
Requires:	python3-libs
%endif
Provides:       %{vname}-plpython3 = %{epoch}:%{version}-%{release}
Provides:       %{sname}-plpython3 = %{epoch}:%{version}-%{release}
Obsoletes:      %{sname}-plpython3 <= %{epoch}:%{version}-%{release}
Obsoletes:      %{vname}-plpython3 <= %{epoch}:%{version}-%{release}
Epoch:          1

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

%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif

# We need to export these even though they are under the standard
# path. Buildfarm utilises ccache which may not be available on
# users' instances, and that breaks extension builds as shown here:
# https://www.postgresql.org/message-id/CACMiCkV%2BfQ4yAZqygyWx7ZQ8eWsj1AjoC6CGEUoyxY9jUm7paA%40mail.gmail.com
# Previously reported by Muralikrishna Bandaru.
%if 0%{?fedora} || 0%{?rhel}
export CLANG=%{_bindir}/clang LLVM_CONFIG=%{_bindir}/llvm-config
%endif
# On openSUSE, llvm-config is not at a stable path (llvmNN-devel provides
# /usr/lib/llvmNN/bin/llvm-config, not /usr/bin/llvm-config-NN). Let PG's
# configure locate a working llvm-config via PATH by not exporting it here.

# PERCONA: steer --with-python explicitly at the 3.12 interpreter on EL8/EL9
# (same bounds as the python3.12-devel BuildRequires above). Without this,
# configure probes plain "python3": on EL8 that happened to resolve to 3.12
# (the python3.12 package registers /usr/bin/python3 via alternatives when it
# is the only python3 in the chroot), but on EL9 /usr/bin/python3 is always
# 3.9 — plpython3.so would link libpython3.9 while the tarball bundles the
# 3.12 stdlib, and the embedded interpreter then fatals at backend start
# ("No module named 'encodings'").
%if 0%{?rhel} >= 8 && 0%{?rhel} < 10
export PYTHON=%{_bindir}/python3.12
%endif

# These configure options must match main build
./configure --enable-rpath \
        --prefix=%{pgbaseinstdir} \
        --includedir=%{pgbaseinstdir}/include \
        --mandir=%{pgbaseinstdir}/share/man \
        --datadir=%{pgbaseinstdir}/share \
        --libdir=%{pgbaseinstdir}/lib \
        --with-lz4 \
        --with-zstd \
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
%if %kerberos
        --with-gssapi \
        --with-includes=%{_includedir} \
        --with-libraries=%{_libdir} \
%endif
%if %libnuma
        --with-libnuma \
%endif
%if %liburing
        --with-liburing \
%endif
%if %ldap
        --with-ldap \
%endif
%if %llvm
        --with-llvm \
%endif
%if %nls
        --enable-nls \
%endif
%if %pam
        --with-pam \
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
%if %sdt
        --enable-dtrace \
%endif
%if %selinux
        --with-selinux \
%endif
%if %ssl
        --with-openssl \
%endif
%if %uuid
        --with-uuid=e2fs \
%endif
%if %xml
        --with-libxml \
        --with-libxslt \
%endif
        --with-libcurl \
	--with-systemd \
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
%{__make} %{?_smp_mflags} -C doc all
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

        # Install PL/Python3
%if %plpython3
        pushd src/pl/plpython
        %{__make} DESTDIR=%{buildroot} install
        popd
%endif

%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/extensions/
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

%if %pam
%{__install} -d %{buildroot}/etc/pam.d
%{__install} -m 644 %{SOURCE14} %{buildroot}/etc/pam.d/%{sname}
%endif

# Create the directory for sockets.
%{__install} -d -m 755 %{buildroot}%{_rundir}/%{sname}
# ... and make a tmpfiles script to recreate it at reboot.
%{__mkdir} -p %{buildroot}/%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE19} %{buildroot}/%{_tmpfilesdir}/%{sname}-%{pgmajorversion}.conf

# PGDATA needs removal of group and world permissions due to pg_pwd hole.
%{__install} -d -m 700 %{buildroot}/var/lib/pgsql/%{pgmajorversion}/data

# backups of data go here...
%{__install} -d -m 700 %{buildroot}/var/lib/pgsql/%{pgmajorversion}/backups

# Create the multiple PostgreSQL version startup directory
%{__install} -d -m 700 %{buildroot}/etc/sysconfig/pgsql/

# Install linker conf file under postgresql installation directory.
# We will install the latest version via alternatives.
%{__install} -d -m 755 %{buildroot}%{pgbaseinstdir}/share/
%{__install} -m 700 %{SOURCE9} %{buildroot}%{pgbaseinstdir}/share/

# Install sysusers.d config file to allow rpm to create users/groups automatically.
%{__install} -m 0644 -D %{SOURCE20} %{buildroot}%{_sysusersdir}/%{sname}%{pgpackageversion}.conf

%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
# Build and install the local SELinux policy module that lets sshd_session_t
# search/read the postgres user's home dir (postgresql_db_t), needed for
# ~/.ssh/authorized_keys pubkey auth to work under EL-10/Fedora 44+'s
# SELinux policy.
checkmodule -M -m -o postgresql%{pgmajorversion}_sshd_fix.mod %{SOURCE21}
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
	%{__rm} -f %{buildroot}%{pgbaseinstdir}/lib/test/regress/refint.so
	%{__rm} -f %{buildroot}%{pgbaseinstdir}/lib/test/regress/autoinc.so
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

%if %plpython3
# Quick hack:
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*plpython2u*
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*plpythonu-*
%{__rm} -f %{buildroot}/%{pgbaseinstdir}/share/extension/*_plpythonu.control
%endif

# Fix some more documentation
# gzip doc/internals.ps
%{__cp} %{SOURCE6} README.rpm-dist
%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/doc/html
%{__mv} doc/src/sgml/html doc
%{__mkdir} -p %{buildroot}%{pgbaseinstdir}/share/man/
%{__mv} doc/src/sgml/man1 doc/src/sgml/man3 doc/src/sgml/man7 %{buildroot}%{pgbaseinstdir}/share/man/
%{__rm} -rf %{buildroot}%{_docdir}/pgsql

# Initialize file lists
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
%find_lang pg_combinebackup-%{pgmajorversion}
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
%find_lang pg_walsummary-%{pgmajorversion}
%find_lang pgscripts-%{pgmajorversion}
%if %plperl
%find_lang plperl-%{pgmajorversion}
cat plperl-%{pgmajorversion}.lang > pg_plperl.lst
%endif
%find_lang plpgsql-%{pgmajorversion}
%if %plpython3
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
cat pg_config-%{pgmajorversion}.lang > pg_devel.lst
cat ecpg-%{pgmajorversion}.lang ecpglib6-%{pgmajorversion}.lang > ecpg.lst

# find_lang lists only the .mo files; own the locale directory tree, too.
# -libs is the base of the dependency chain. -ecpg-libs does not require it.
find %{buildroot}%{pgbaseinstdir}/share/locale -type d | sed "s|^%{buildroot}|%%dir |" > pg_localedirs.lst
cat pg_localedirs.lst >> pg_libpq5.lst
cat pg_localedirs.lst >> ecpg.lst
cat initdb-%{pgmajorversion}.lang pg_ctl-%{pgmajorversion}.lang psql-%{pgmajorversion}.lang pg_dump-%{pgmajorversion}.lang pg_basebackup-%{pgmajorversion}.lang pgscripts-%{pgmajorversion}.lang pg_combinebackup-%{pgmajorversion}.lang pg_walsummary-%{pgmajorversion}.lang > pg_main.lst
cat postgres-%{pgmajorversion}.lang pg_resetwal-%{pgmajorversion}.lang pg_checksums-%{pgmajorversion}.lang pg_verifybackup-%{pgmajorversion}.lang pg_controldata-%{pgmajorversion}.lang plpgsql-%{pgmajorversion}.lang pg_test_timing-%{pgmajorversion}.lang pg_test_fsync-%{pgmajorversion}.lang pg_archivecleanup-%{pgmajorversion}.lang pg_waldump-%{pgmajorversion}.lang pg_rewind-%{pgmajorversion}.lang pg_upgrade-%{pgmajorversion}.lang > pg_server.lst
%endif

%pre server
%sysusers_create_package %{name} %SOURCE20

%post server
/sbin/ldconfig
if [ $1 -eq 1 ] ; then
   /bin/systemctl daemon-reload >/dev/null 2>&1 || :
   %systemd_post %{sname}-%{pgpackageversion}.service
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
	# Package removal, not upgrade
	/bin/systemctl --no-reload disable %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
	/bin/systemctl stop %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
fi

%postun server
/sbin/ldconfig
 /bin/systemctl daemon-reload >/dev/null 2>&1 || :
if [ $1 -ge 1 ] ; then
	# Package upgrade, not uninstall
	/bin/systemctl try-restart %{sname}-%{pgmajorversion}.service >/dev/null 2>&1 || :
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
%{_sbindir}/update-alternatives --install %{_bindir}/pg_combinebackup pgsql-pg_combinebackup %{pgbaseinstdir}/bin/pg_combinebackup %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_createsubscriber pgsql-pg_createsubscriber %{pgbaseinstdir}/bin/pg_createsubscriber %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_dump pgsql-pg_dump %{pgbaseinstdir}/bin/pg_dump %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_dumpall pgsql-pg_dumpall %{pgbaseinstdir}/bin/pg_dumpall %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_restore pgsql-pg_restore %{pgbaseinstdir}/bin/pg_restore %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/pg_walsummary pgsql-pg_walsummary %{pgbaseinstdir}/bin/pg_walsummary %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/reindexdb pgsql-reindexdb %{pgbaseinstdir}/bin/reindexdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/vacuumdb pgsql-vacuumdb %{pgbaseinstdir}/bin/vacuumdb %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/clusterdb.1 pgsql-clusterdbman %{pgbaseinstdir}/share/man/man1/clusterdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/createdb.1 pgsql-createdbman %{pgbaseinstdir}/share/man/man1/createdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/createuser.1 pgsql-createuserman %{pgbaseinstdir}/share/man/man1/createuser.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/dropdb.1 pgsql-dropdbman %{pgbaseinstdir}/share/man/man1/dropdb.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/dropuser.1 pgsql-dropuserman %{pgbaseinstdir}/share/man/man1/dropuser.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_basebackup.1 pgsql-pg_basebackupman %{pgbaseinstdir}/share/man/man1/pg_basebackup.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_combinebackup.1 pgsql-pg_combinebackupman %{pgbaseinstdir}/share/man/man1/pg_combinebackup.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_createsubscriber.1 pgsql-pg_createsubscriberman %{pgbaseinstdir}/share/man/man1/pg_createsubscriber.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_dump.1 pgsql-pg_dumpman %{pgbaseinstdir}/share/man/man1/pg_dump.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_dumpall.1 pgsql-pg_dumpallman %{pgbaseinstdir}/share/man/man1/pg_dumpall.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_restore.1 pgsql-pg_restoreman %{pgbaseinstdir}/share/man/man1/pg_restore.1 %{packageversion}0
%{_sbindir}/update-alternatives --install %{_mandir}/man1/pg_walsummary.1 pgsql-pg_walsummaryman %{pgbaseinstdir}/share/man/man1/pg_walsummary.1 %{packageversion}0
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
	%{_sbindir}/update-alternatives --remove pgsql-psql		%{pgbaseinstdir}/bin/psql
	%{_sbindir}/update-alternatives --remove pgsql-clusterdb	%{pgbaseinstdir}/bin/clusterdb
	%{_sbindir}/update-alternatives --remove pgsql-clusterdbman	%{pgbaseinstdir}/share/man/man1/clusterdb.1
	%{_sbindir}/update-alternatives --remove pgsql-createdb		%{pgbaseinstdir}/bin/createdb
	%{_sbindir}/update-alternatives --remove pgsql-createdbman	%{pgbaseinstdir}/share/man/man1/createdb.1
	%{_sbindir}/update-alternatives --remove pgsql-createuser	%{pgbaseinstdir}/bin/createuser
	%{_sbindir}/update-alternatives --remove pgsql-createuserman	%{pgbaseinstdir}/share/man/man1/createuser.1
	%{_sbindir}/update-alternatives --remove pgsql-dropdb		%{pgbaseinstdir}/bin/dropdb
	%{_sbindir}/update-alternatives --remove pgsql-dropdbman	%{pgbaseinstdir}/share/man/man1/dropdb.1
	%{_sbindir}/update-alternatives --remove pgsql-dropuser		%{pgbaseinstdir}/bin/dropuser
	%{_sbindir}/update-alternatives --remove pgsql-dropuserman	%{pgbaseinstdir}/share/man/man1/dropuser.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_basebackup	%{pgbaseinstdir}/bin/pg_basebackup
	%{_sbindir}/update-alternatives --remove pgsql-pg_combinebackup	%{pgbaseinstdir}/bin/pg_combinebackup
	%{_sbindir}/update-alternatives --remove pgsql-pg_createsubscriber	%{pgbaseinstdir}/bin/pg_createsubscriber
	%{_sbindir}/update-alternatives --remove pgsql-pg_dump		%{pgbaseinstdir}/bin/pg_dump
	%{_sbindir}/update-alternatives --remove pgsql-pg_dumpall	%{pgbaseinstdir}/bin/pg_dumpall
	%{_sbindir}/update-alternatives --remove pgsql-pg_dumpallman	%{pgbaseinstdir}/share/man/man1/pg_dumpall.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_basebackupman	%{pgbaseinstdir}/share/man/man1/pg_basebackup.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_combinebackupman	%{pgbaseinstdir}/share/man/man1/pg_combinebackup.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_createsubscriberman	%{pgbaseinstdir}/share/man/man1/pg_createsubscriber.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_dumpman	%{pgbaseinstdir}/share/man/man1/pg_dump.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_restore	%{pgbaseinstdir}/bin/pg_restore
	%{_sbindir}/update-alternatives --remove pgsql-pg_restoreman	%{pgbaseinstdir}/share/man/man1/pg_restore.1
	%{_sbindir}/update-alternatives --remove pgsql-pg_walsummary	%{pgbaseinstdir}/bin/pg_walsummary
        %{_sbindir}/update-alternatives --remove pgsql-pg_walsummaryman %{pgbaseinstdir}/share/man/man1/pg_walsummary.1
	%{_sbindir}/update-alternatives --remove pgsql-psqlman		%{pgbaseinstdir}/share/man/man1/psql.1
	%{_sbindir}/update-alternatives --remove pgsql-reindexdb	%{pgbaseinstdir}/bin/reindexdb
	%{_sbindir}/update-alternatives --remove pgsql-reindexdbman	%{pgbaseinstdir}/share/man/man1/reindexdb.1
	%{_sbindir}/update-alternatives --remove pgsql-vacuumdb		%{pgbaseinstdir}/bin/vacuumdb
	%{_sbindir}/update-alternatives --remove pgsql-vacuumdbman	%{pgbaseinstdir}/share/man/man1/vacuumdb.1
  fi

%postun libs
if [ "$1" -eq 0 ]
  then
        %{_sbindir}/update-alternatives --remove pgsql-ld-conf          %{pgbaseinstdir}/share/%{sname}-%{pgmajorversion}-libs.conf
        /sbin/ldconfig
fi

%if 0%{?suse_version} == 1500
# SLE 15 rpmlint treats a shared library without ldconfig scriptlets as an
# error (badness 300 each); -ecpg-libs and -libs-oauth had none.
%post ecpg-libs -p /sbin/ldconfig
%postun ecpg-libs -p /sbin/ldconfig
%post libs-oauth -p /sbin/ldconfig
%postun libs-oauth -p /sbin/ldconfig
%endif

%clean
%{__rm} -rf %{buildroot}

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
%{pgbaseinstdir}/bin/pg_combinebackup
%{pgbaseinstdir}/bin/pg_config
%{pgbaseinstdir}/bin/pg_createsubscriber
%{pgbaseinstdir}/bin/pg_dump
%{pgbaseinstdir}/bin/pg_dumpall
%{pgbaseinstdir}/bin/pg_isready
%{pgbaseinstdir}/bin/pg_receivewal
%{pgbaseinstdir}/bin/pg_restore
%{pgbaseinstdir}/bin/pg_waldump
%{pgbaseinstdir}/bin/pg_walsummary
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
%{pgbaseinstdir}/share/man/man1/pg_combinebackup.*
%{pgbaseinstdir}/share/man/man1/pg_config.*
%{pgbaseinstdir}/share/man/man1/pg_createsubscriber.*
%{pgbaseinstdir}/share/man/man1/pg_dump.*
%{pgbaseinstdir}/share/man/man1/pg_dumpall.*
%{pgbaseinstdir}/share/man/man1/pg_isready.*
%{pgbaseinstdir}/share/man/man1/pg_receivewal.*
%{pgbaseinstdir}/share/man/man1/pg_restore.*
%{pgbaseinstdir}/share/man/man1/pg_waldump.*
%{pgbaseinstdir}/share/man/man1/pg_walsummary.*
%{pgbaseinstdir}/share/man/man1/psql.*
%{pgbaseinstdir}/share/man/man1/reindexdb.*
%{pgbaseinstdir}/share/man/man1/vacuumdb.*
%{pgbaseinstdir}/share/man/man3/*
%{pgbaseinstdir}/share/man/man7/*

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
%{pgbaseinstdir}/lib/pg_logicalinspect.so
%{pgbaseinstdir}/lib/pg_overexplain.so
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
%{pgbaseinstdir}/share/extension/pageinspect*
%{pgbaseinstdir}/share/extension/pg_buffercache*
%{pgbaseinstdir}/share/extension/pg_freespacemap*
%{pgbaseinstdir}/share/extension/pg_logicalinspect*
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

%files ecpg-libs -f ecpg.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}
%dir %{pgbaseinstdir}/lib
%dir %{pgbaseinstdir}/share
%dir %{pgbaseinstdir}/share/man
%dir %{pgbaseinstdir}/share/man/man1
%{pgbaseinstdir}/lib/libecpg.so*
%{pgbaseinstdir}/lib/libecpg_compat.so*
%{pgbaseinstdir}/lib/libecpg.a
%{pgbaseinstdir}/lib/libecpg_compat.a
%{pgbaseinstdir}/lib/libpgtypes.a
%{pgbaseinstdir}/lib/libpgtypes.so*
%{pgbaseinstdir}/share/man/man1/ecpg.*

%files ecpg-devel
%defattr(-,root,root)
%dir %{pgbaseinstdir}/bin
%{pgbaseinstdir}/bin/ecpg
%dir %{pgbaseinstdir}/include
%{pgbaseinstdir}/include/informix
%{pgbaseinstdir}/include/pgtypes*h
%{pgbaseinstdir}/include/ecpg*.h
%{pgbaseinstdir}/include/sql3types.h
%{pgbaseinstdir}/include/sqlca.h
%{pgbaseinstdir}/include/sqlda*.h
%dir %{pgbaseinstdir}/lib/pkgconfig
%{pgbaseinstdir}/lib/pkgconfig/libecpg*.pc
%{pgbaseinstdir}/lib/pkgconfig/libpgtypes.pc

%files libs -f pg_libpq5.lst
%defattr(-,root,root)
%dir %{pgbaseinstdir}/lib
%{pgbaseinstdir}/lib/libpq.so.*
%{pgbaseinstdir}/lib/libpqwalreceiver.so
%config(noreplace) %attr (644,root,root) %{pgbaseinstdir}/share/%{sname}-%{pgmajorversion}-libs.conf

%files libs-oauth
%defattr(-,root,root)
%{pgbaseinstdir}/lib/libpq-oauth-%{pgmajorversion}.so

%files server -f pg_server.lst
%defattr(-,root,root)
%{pgbaseinstdir}/bin/%{sname}-%{pgmajorversion}-setup
%{_bindir}/%{sname}-%{pgmajorversion}-setup
%{pgbaseinstdir}/bin/%{sname}-%{pgmajorversion}-check-db-dir
%{_sysusersdir}/%{sname}%{pgpackageversion}.conf
%{_tmpfilesdir}/%{sname}-%{pgmajorversion}.conf
%{_unitdir}/%{sname}-%{pgmajorversion}.service
%if %selinux && (0%{?rhel} >= 10 || 0%{?fedora} >= 44)
%{_datadir}/selinux/packages/postgresql%{pgmajorversion}_sshd_fix.pp
%endif
%if %pam
%config(noreplace) /etc/pam.d/%{sname}
%endif
%attr (755,root,root) %dir /etc/sysconfig/pgsql
%dir %{pgbaseinstdir}
%dir %{pgbaseinstdir}/bin
%dir %{pgbaseinstdir}/share/locale
%dir %{pgbaseinstdir}/share/man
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
%{pgbaseinstdir}/include/libpq*.h
%{pgbaseinstdir}/include/pg_config*.h
%{pgbaseinstdir}/include/postgres_ext.h
%{pgbaseinstdir}/include/internal
%{pgbaseinstdir}/include/libpq
%{pgbaseinstdir}/include/server
%{pgbaseinstdir}/lib/libpq.so
%{pgbaseinstdir}/lib/libpq.a
%{pgbaseinstdir}/lib/libpq-oauth.a
%{pgbaseinstdir}/lib/libpgcommon.a
%{pgbaseinstdir}/lib/libpgcommon_shlib.a
%{pgbaseinstdir}/lib/libpgport.a
%{pgbaseinstdir}/lib/libpgport_shlib.a
%{pgbaseinstdir}/lib/pgxs
%dir %{pgbaseinstdir}/lib/pkgconfig
%{pgbaseinstdir}/lib/pkgconfig/libpq.pc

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

