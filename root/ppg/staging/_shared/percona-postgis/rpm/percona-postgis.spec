%undefine _debugsource_packages
%global _build_id_links none
%global postgismajorversion 3.5
%global postgisminorversion 5
%global postgissomajorversion 3
%define pgmajorversion %!{PG_MAJOR_VERSION}
%define pgminorversion %!{PG_VERSION}
%define pgepoch %!{PG_EPOCH_RPM}

%if 0%{?rhel} >= 8 && 0%{?rhel} <= 9
%global gts_version 14
%endif
%global postgiscurrmajorversion %(echo %{postgismajorversion}|tr -d '.')
%global sname	postgis

%define pginstdir /usr/pgsql-%{pgmajorversion}/

# PERCONA: GIS library selection mirrors PGDG's postgis35/postgis37
# headers (pgdg-rpms e38918e8). Versions come from root/macros.yaml
# (GIS_*); the libraries are built in ppg:common:deps. EL8 follows PGDG's
# EL-8 choice (gdal38 + proj96); PGDG dropped EL8 from postgis37, we keep it.
%global geosmajorversion %!{GIS_GEOS_MAJOR}
%global geosfullversion %!{GIS_GEOS_VERSION}
%global geosinstdir /usr/geos%{geosmajorversion}
%if 0%{?rhel} == 8
%global projmajorversion %!{GIS_PROJ_EL8_MAJOR}
%global projfullversion %!{GIS_PROJ_EL8_VERSION}
%global gdalmajorversion %!{GIS_GDAL_EL8_MAJOR}
%global gdalfullversion %!{GIS_GDAL_EL8_VERSION}
%else
%global projmajorversion %!{GIS_PROJ_MAJOR}
%global projfullversion %!{GIS_PROJ_VERSION}
%global gdalmajorversion %!{GIS_GDAL_MAJOR}
%global gdalfullversion %!{GIS_GDAL_VERSION}
%endif
%global projinstdir /usr/proj%{projmajorversion}
%global gdalinstdir /usr/gdal%{gdalmajorversion}
%global libgeotiffmajorversion 17
%global libgeotiffinstdir /usr/libgeotiff%{libgeotiffmajorversion}
%global libspatialitemajorversion 50
%global libspatialiteinstdir /usr/libspatialite%{libspatialitemajorversion}
%global sfcgalfullversion %!{GIS_SFCGAL_VERSION}

%ifarch ppc64 ppc64le s390 s390x armv7hl
 %if 0%{?rhel} && 0%{?rhel} == 7
  %{!?llvm:%global llvm 0}
 %else
  %{!?llvm:%global llvm 1}
 %endif
%else
 %{!?llvm:%global llvm 1}
%endif

%{!?runselftest:%global runselftest 0}
%{!?utils:%global	utils 1}
%{!?shp2pgsqlgui:%global	shp2pgsqlgui 1}
%if 0%{?suse_version} >= 1315
%{!?raster:%global     raster 0}
%else
%{!?raster:%global     raster 1}
%endif

%if 0%{?fedora} >= 43 || 0%{?rhel} >= 9 || 0%{?suse_version} >= 1500
%{!?sfcgal:%global	sfcgal 1}
%endif
%if 0%{?rhel} == 8
%{!?sfcgal:%global	sfcgal 1}
%endif

Summary:	Geographic Information Systems Extensions to PostgreSQL
Name:		percona-postgis%{postgiscurrmajorversion}_%{pgmajorversion}
Version:	1.0.0
Release:        %!{PKG_REVISION}%{?dist}
%if 0%{?suse_version} == 1500
# SLE 15 rpmlint rejects non-SPDX license strings
License:	GPL-2.0-or-later
%else
License:	GPLv2+
%endif
Source0:	percona-postgis-%{version}.tar.gz
Source2:        postgis.pdf
Source4:	%{sname}%{postgissomajorversion}-filter-requires-perl-Pg.sh
# PERCONA: PGDG's GEOS 3.15 support for 3.5.7 (stable-3.5 !445 + !465; ST_Split
# of a line by points). Inert below GEOS 3.15. Drop with PostGIS 3.5.8.
Patch0:		postgis35-3.5.7-geos315-backport.patch

URL:		https://www.postgis.net/

%if 0%{?pgminorversion:1}
# pgminorversion is the PostgreSQL minor release that the build servers
# build against (global/Makefile.global): require at least that one, at
# build time and at runtime.
# The other postgresqlNN-* dependencies need no version here: the PostgreSQL
# subpackages require each other's exact version-release (all of them pin
# the client package, which pins -libs), so the server, contrib etc. follow
# -devel at build time and -libs at runtime.
BuildRequires:	percona-postgresql%{pgmajorversion}-devel >= %{pgepoch}:%{pgminorversion}
Requires:	percona-postgresql%{pgmajorversion}-libs >= %{pgepoch}:%{pgminorversion}
%endif

BuildRequires:	percona-postgresql%{pgmajorversion}-devel libxml2 libxslt autoconf automake libtool gmp-devel pcre2-devel gcc gcc-c++
%if 0%{?gts_version}
BuildRequires:  gcc-toolset-%{gts_version}-gcc gcc-toolset-%{gts_version}-gcc-c++ gcc-toolset-%{gts_version}-annobin-plugin-gcc
%endif
%if 0%{?suse_version} == 1500
BuildRequires:	gcc14 gcc14-c++
%endif
BuildRequires:	geos%{geosmajorversion}-devel >= %{geosfullversion}
BuildRequires:	libgeotiff%{libgeotiffmajorversion}-devel
%if %runselftest
BuildRequires:	percona-postgresql%{pgmajorversion}-server percona-postgresql%{pgmajorversion}-contrib
BuildRequires:	pgdg-srpm-macros >= 2.0.0
%if 0%{?suse_version} >= 1500
BuildRequires:	cunit-devel
%else
BuildRequires:	CUnit-devel
%endif
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:       pcre2
%else
Requires:       libpcre2-8-0
%endif
%if 0%{?suse_version} >= 1500
Requires:	libgmp10
%else
Requires:	gmp
%endif
BuildRequires:	proj%{projmajorversion}-devel >= %{projfullversion} flex
%if 0%{?suse_version}
BuildRequires:	libjson-c-devel
%else
BuildRequires:	json-c-devel
%endif
BuildRequires:	libxml2-devel
%if %{shp2pgsqlgui}
BuildRequires:	gtk2-devel > 2.8.0
%endif
%if %{sfcgal}
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
BuildRequires:	SFCGAL-devel >= %{sfcgalfullversion}, SFCGAL-devel < 2.4
%endif
%if 0%{?suse_version} >= 1500
# PERCONA: our common:deps sfcgal is named sfcgal on SUSE (SLE 15 included)
BuildRequires:        sfcgal-devel >= %{sfcgalfullversion}, sfcgal-devel < 2.4
%endif
%endif

%if %{raster}
BuildRequires:	gdal%{gdalmajorversion}-devel >= %{gdalfullversion}
Requires:	gdal%{gdalmajorversion}-libs >= %{gdalfullversion}
%endif

%if 0%{?suse_version} >= 1500
Requires:	libprotobuf-c1
BuildRequires:	libprotobuf-c-devel
%else
# Fedora/RHEL:
Requires:	protobuf-c >= 1.1.0
BuildRequires:	protobuf-c-devel >= 1.1.0
%endif

Requires:	percona-postgresql%{pgmajorversion}
Requires:	percona-postgresql%{pgmajorversion}-contrib
Requires:	geos%{geosmajorversion} >= %{geosfullversion}
Requires:	proj%{projmajorversion} >= %{projfullversion}
Requires:	libgeotiff%{libgeotiffmajorversion}

%if 0%{?suse_version} >= 1500 && 0%{?suse_version} < 1600
Requires:	libjson-c5
Requires:	libxerces-c-3_2
BuildRequires:        libxerces-c-devel
%endif
%if 0%{?suse_version} >= 1600
Requires:        libjson-c5
BuildRequires:        libxerces-c-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8
Requires:	json-c xerces-c
BuildRequires:  xerces-c-devel
%endif
Requires(post):	%{_sbindir}/update-alternatives

Provides:	%{sname} = %{version}-%{release}
Obsoletes:	%{sname}3_%{pgmajorversion} <= %{postgismajorversion}.0-1
Provides:	%{sname}3_%{pgmajorversion} => %{postgismajorversion}.0

%description
PostGIS adds support for geographic objects to the PostgreSQL object-relational
database. In effect, PostGIS "spatially enables" the PostgreSQL server,
allowing it to be used as a backend spatial database for geographic information
systems (GIS), much like ESRI's SDE or Oracle's Spatial extension. PostGIS
follows the OpenGIS "Simple Features Specification for SQL" and has been
certified as compliant with the "Types and Functions" profile.

%package client
Summary:	Client tools and their libraries of PostGIS
Requires:	%{name}%{?_isa} = %{version}-%{release}
Provides:	%{sname}-client = %{version}-%{release}
Obsoletes:	%{sname}2_%{pgmajorversion}-client <= %{postgismajorversion}.2-1
Provides:	%{sname}2_%{pgmajorversion}-client => %{postgismajorversion}.0

%description client
The %{name}-client package contains the client tools and their libraries
of PostGIS.

%if %{sfcgal}
%package devel
Summary:	Development headers and libraries for PostGIS
Requires:	%{name}%{?_isa} = %{version}-%{release}
Provides:	%{sname}-devel = %{version}-%{release}
Obsoletes:	%{sname}2_%{pgmajorversion}-devel <= %{postgismajorversion}.2-1
Provides:	%{sname}2_%{pgmajorversion}-devel => %{postgismajorversion}.0

%description devel
The %{name}-devel package contains the header files and libraries
needed to compile C or C++ applications which will directly interact
with PostGIS.
%endif

%package docs
Summary:	Extra documentation for PostGIS
Obsoletes:	%{sname}2_%{pgmajorversion}-docs <= %{postgismajorversion}.2-1
Provides:	%{sname}2_%{pgmajorversion}-docs => %{postgismajorversion}.0

%description docs
The %{name}-docs package includes PDF documentation of PostGIS.

%if %{shp2pgsqlgui}
%package	gui
Summary:	GUI for PostGIS
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	gui
The %{name}-gui package provides a gui for PostGIS.
%endif

%if %utils
%package utils
Summary:	The utils for PostGIS
Requires:	%{name} = %{version}-%{release} perl-DBD-Pg
Provides:	%{sname}-utils = %{version}-%{release}
Obsoletes:	%{sname}2_%{pgmajorversion}-utils <= %{postgismajorversion}.2-1
Provides:	%{sname}2_%{pgmajorversion}-utils => %{postgismajorversion}.0

%description utils
The %{name}-utils package provides the utilities for PostGIS.
%endif

%global __perl_requires %{SOURCE4}

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for postgis35
Requires:	%{name}%{?_isa} = %{version}-%{release}
%if 0%{?suse_version} == 1500
BuildRequires:	llvm19-devel clang19-devel
Requires:	llvm19
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:	llvm-devel clang-devel
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
Requires:	llvm >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
Requires:	llvm >= 19.0
%endif

%description llvmjit
This packages provides JIT support for postgis35
%endif


%prep
%setup -q -n percona-postgis-%{version}
%patch -P 0 -p1
%{__cp} -p %{SOURCE2} .
%{__mv} postgis.pdf %{sname}-%{version}.pdf

%build
LDFLAGS="-Wl,-rpath,%{geosinstdir}/lib64 ${LDFLAGS}" ; export LDFLAGS
LDFLAGS="-Wl,-rpath,%{projinstdir}/lib64 ${LDFLAGS}" ; export LDFLAGS
LDFLAGS="-Wl,-rpath,%{libspatialiteinstdir}/lib ${LDFLAGS}" ; export LDFLAGS
# PERCONA: no /etc/ld.so.conf.d for the GIS libs; postgis_raster must find
# libgdal (and the tools libgeotiff) through RUNPATH.
LDFLAGS="-Wl,-rpath,%{gdalinstdir}/lib -Wl,-rpath,%{libgeotiffinstdir}/lib ${LDFLAGS}" ; export LDFLAGS
SHLIB_LINK="$SHLIB_LINK -Wl,-rpath,%{geosinstdir}/lib64" ; export SHLIB_LINK
SFCGAL_LDFLAGS="$SFCGAL_LDFLAGS -L/usr/lib64"; export SFCGAL_LDFLAGS
LDFLAGS="$LDFLAGS -L%{geosinstdir}/lib64 -lgeos_c -L%{projinstdir}/lib64 -L%{gdalinstdir}/lib -L%{libgeotiffinstdir}/lib -ltiff -L/usr/lib64"; export LDFLAGS
CFLAGS="$CFLAGS -I%{gdalinstdir}/include"; export CFLAGS
export PKG_CONFIG_PATH=$PKG_CONFIG_PATH:%{projinstdir}/lib64/pkgconfig
export PATH=/usr/bin:$PATH
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
%if 0%{?suse_version} == 1500
# sfcgal's C header uses [[deprecated]] attributes, which SLE 15's default
# GCC 7 rejects in C. EL8 gets GCC 14 as plain "gcc" from gcc-toolset-14
# above; do the same here with a PATH directory whose gcc/cc/g++/c++ are the
# GCC 14 ones. PGXS (Makefile.global from the GCC 7 built server) compiles
# and links postgis-3.so with a bare "gcc", and -flto objects from two
# compilers cannot be linked together, so exporting CC is not enough.
mkdir -p %{_builddir}/gcc14-bin
ln -sf /usr/bin/gcc-14 %{_builddir}/gcc14-bin/gcc
ln -sf /usr/bin/gcc-14 %{_builddir}/gcc14-bin/cc
ln -sf /usr/bin/g++-14 %{_builddir}/gcc14-bin/g++
ln -sf /usr/bin/g++-14 %{_builddir}/gcc14-bin/c++
for t in ar nm ranlib; do
  ln -sf /usr/bin/gcc-$t-14 %{_builddir}/gcc14-bin/gcc-$t
done
export PATH=%{_builddir}/gcc14-bin:$PATH
%endif
export ACLOCAL=aclocal
export AUTOMAKE=automake
export AUTOCONF=autoconf
sh -x autogen.sh
autoconf

%configure --with-pgconfig=%{pginstdir}/bin/pg_config \
        --bindir=%{pginstdir}/bin/ \
	      --datadir=%{pginstdir}/share/ \
	      --mandir=%{_mandir}/%{name} \
        --enable-lto \
        --with-projdir=%{projinstdir} \
%if !%raster
        --without-raster \
%endif
%if %{sfcgal}
	--with-sfcgal=%{_bindir}/sfcgal-config \
%else
  --without-sfcgal \
%endif
%if %{shp2pgsqlgui}
	--with-gui \
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8  || 0%{?suse_version} >= 1500
	--with-protobuf \
%else
	--without-protobuf \
%endif
	--enable-rpath --libdir=%{pginstdir}/lib \
	--with-geosconfig=%{geosinstdir}/bin/geos-config \
	--with-gdalconfig=%{gdalinstdir}/bin/gdal-config

SHLIB_LINK="$SHLIB_LINK" %{__make} LPATH=`%{pginstdir}/bin/pg_config --pkglibdir` shlib="%{sname}-%{postgissomajorversion}.so"

%{__make} %{?_smp_mflags} -C extensions

%if %utils
 SHLIB_LINK="$SHLIB_LINK" %{__make} %{?_smp_mflags} -C utils
%endif

%install
%if 0%{?suse_version} == 1500
# The extension carries the deliberate RUNPATH to the private GIS prefixes (PGDG layout, no ld.so.conf.d); SLE 15's brp-35-rpath rejects it unless told otherwise.
export NO_BRP_CHECK_RPATH=true
%endif
%if 0%{?gts_version}
source /opt/rh/gcc-toolset-%{gts_version}/enable
%endif
%if 0%{?suse_version} == 1500
# sfcgal's C header uses [[deprecated]] attributes, which SLE 15's default
# GCC 7 rejects in C. EL8 gets GCC 14 as plain "gcc" from gcc-toolset-14
# above; do the same here with a PATH directory whose gcc/cc/g++/c++ are the
# GCC 14 ones. PGXS (Makefile.global from the GCC 7 built server) compiles
# and links postgis-3.so with a bare "gcc", and -flto objects from two
# compilers cannot be linked together, so exporting CC is not enough.
mkdir -p %{_builddir}/gcc14-bin
ln -sf /usr/bin/gcc-14 %{_builddir}/gcc14-bin/gcc
ln -sf /usr/bin/gcc-14 %{_builddir}/gcc14-bin/cc
ln -sf /usr/bin/g++-14 %{_builddir}/gcc14-bin/g++
ln -sf /usr/bin/g++-14 %{_builddir}/gcc14-bin/c++
for t in ar nm ranlib; do
  ln -sf /usr/bin/gcc-$t-14 %{_builddir}/gcc14-bin/gcc-$t
done
export PATH=%{_builddir}/gcc14-bin:$PATH
%endif
%{__rm} -rf %{buildroot}
SHLIB_LINK="$SHLIB_LINK" %{__make} %{?_smp_mflags} install DESTDIR=%{buildroot}

%if %utils
%{__install} -d %{buildroot}%{_datadir}/%{name}
%{__install} -m 644 utils/*.pl %{buildroot}%{_datadir}/%{name}
%endif

%if %{raster}
# PERCONA: assert the raster module resolves GDAL without ld.so.conf.d.
readelf -d %{buildroot}%{pginstdir}/lib/postgis_raster-%{postgissomajorversion}.so \
  | grep -qE '\((RUNPATH|RPATH)\).*%{gdalinstdir}/lib' \
  || { echo "PERCONA: postgis_raster lacks RUNPATH to %{gdalinstdir}/lib"; exit 1; }
%endif

%check
%if %runselftest
%pgdg_check_init
pgdg_check_start main
# The unit tests of liblwgeom, the loader and the raster core. They need CUnit.
%{__make} check-unit %{with_llvm_arg}
# PostGIS runs its regression tests with a harness of its own, run_test.pl.
# installcheck-base makes it load PostGIS with CREATE EXTENSION, from this
# package's files, and then run the tests once more after upgrading the
# extensions. Keep the harness' files in the build directory instead of the
# shared /tmp/pgis_reg, and print the diffs of the failed tests.
export PGIS_REG_TMPDIR=$PGDG_CHECK_DIR/pgis_reg
%{__make} installcheck-base %{with_llvm_arg} || {
	find $PGIS_REG_TMPDIR -name '*_diff' -printf '===== %p\n' -exec cat {} \;
	exit 1
}
%endif

# Create alternatives entries for common binaries
%post client
%{_sbindir}/update-alternatives --install %{_bindir}/pgsql2shp postgis-pgsql2shp %{pginstdir}/bin/pgsql2shp %{pgmajorversion}0
%{_sbindir}/update-alternatives --install %{_bindir}/shp2pgsql postgis-shp2pgsql %{pginstdir}/bin/shp2pgsql %{pgmajorversion}0

# Drop alternatives entries for common binaries and man files
%postun client
if [ "$1" -eq 0 ]
  then
	# Only remove these links if the package is completely removed from the system (vs.just being upgraded)
	%{_sbindir}/update-alternatives --remove postgis-pgsql2shp	%{_bindir}/bin/pgsql2shp
	%{_sbindir}/update-alternatives --remove postgis-shp2pgsql	%{_bindir}/bin/shp2pgsql
fi

%clean
%{__rm} -rf %{buildroot}

%files
%defattr(-,root,root)
%doc COPYING CREDITS NEWS TODO README.%{sname} doc/html loader/README.* doc/%{sname}.xml doc/ZMSgeoms.txt
%license LICENSE.TXT
%dir %{pginstdir}lib
%dir %{pginstdir}share
%dir %{pginstdir}share/contrib
%dir %{pginstdir}share/contrib/%{sname}-%{postgismajorversion}
%dir %{pginstdir}share/extension
%dir %{_mandir}/%{name}/man1
%{pginstdir}/bin/postgis
%{pginstdir}/bin/postgis_restore
%{pginstdir}/doc/extension/README.address_standardizer
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/postgis.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/postgis_comments.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/postgis_upgrade*.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/uninstall_postgis.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/legacy*.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/*topology*.sql
%{pginstdir}/lib/%{sname}-%{postgissomajorversion}.so
%{pginstdir}/share/extension/%{sname}-*.sql
%if %{sfcgal}
%{pginstdir}/lib/%{sname}_sfcgal-%{postgissomajorversion}.so
%{pginstdir}/share/extension/%{sname}_sfcgal*.sql
%{pginstdir}/share/extension/%{sname}_sfcgal.control
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/sfcgal.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/sfcgal_upgrade.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/uninstall_sfcgal.sql
%endif
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/lib/%{sname}_topology-%{postgissomajorversion}.so
%{pginstdir}/lib/address_standardizer-3.so
%{pginstdir}/share/extension/address_standardizer*.sql
%{pginstdir}/share/extension/address_standardizer*.control
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/sfcgal_comments.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/raster_comments.sql
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/spatial*.sql
%{pginstdir}/share/extension/%{sname}_tiger_geocoder*.sql
%{pginstdir}/share/extension/%{sname}_tiger_geocoder.control
%{pginstdir}/share/extension/%{sname}_topology-*.sql
%{pginstdir}/share/extension/%{sname}_topology.control
%{pginstdir}/share/contrib/%{sname}-%{postgismajorversion}/uninstall_legacy.sql
%if %{raster}
%{pginstdir}/share/contrib/postgis-%{postgismajorversion}/rtpostgis.sql
%{pginstdir}/share/contrib/postgis-%{postgismajorversion}/rtpostgis_legacy.sql
%{pginstdir}/share/contrib/postgis-%{postgismajorversion}/rtpostgis_upgrade.sql
%{pginstdir}/share/contrib/postgis-%{postgismajorversion}/uninstall_rtpostgis.sql
%{pginstdir}/share/extension/postgis_raster*.sql
%{pginstdir}/lib/postgis_raster-%{postgissomajorversion}.so
%{pginstdir}/share/extension/%{sname}_raster.control
%endif
%{_mandir}/%{name}/man1/postgis.1*
%{_mandir}/%{name}/man1/postgis_restore.1*

%files client
%defattr(644,root,root)
%dir %{_mandir}/%{name}
%attr(755,root,root) %{pginstdir}/bin/pgsql2shp
%if %{raster}
%attr(755,root,root) %{pginstdir}/bin/raster2pgsql
%endif
%attr(755,root,root) %{pginstdir}/bin/shp2pgsql
%attr(755,root,root) %{pginstdir}/bin/pgtopo_export
%attr(755,root,root) %{pginstdir}/bin/pgtopo_import
%{_mandir}/%{name}/man1/pgsql2shp*
%{_mandir}/%{name}/man1/pgtopo_*
%{_mandir}/%{name}/man1/shp2pgsql*

%if %{sfcgal}
%files devel
%defattr(644,root,root)
%dir %{pginstdir}lib
%dir %{pginstdir}lib/bitcode
%dir %{pginstdir}lib/bitcode/postgis_sfcgal-3
%{pginstdir}/lib/bitcode/postgis_sfcgal-3/postgis_sfcgal_legacy.bc
%endif

%files docs
%defattr(-,root,root)
%doc %{sname}-%{version}.pdf


%if %shp2pgsqlgui
%files gui
%defattr(-,root,root)
%dir %{pginstdir}share
%dir %{pginstdir}share/applications
%dir %{pginstdir}share/icons
%dir %{pginstdir}share/icons/hicolor
%dir %{pginstdir}share/icons/hicolor/8x8
%dir %{pginstdir}share/icons/hicolor/8x8/apps
%dir %{pginstdir}share/icons/hicolor/16x16
%dir %{pginstdir}share/icons/hicolor/16x16/apps
%dir %{pginstdir}share/icons/hicolor/22x22
%dir %{pginstdir}share/icons/hicolor/22x22/apps
%dir %{pginstdir}share/icons/hicolor/24x24
%dir %{pginstdir}share/icons/hicolor/24x24/apps
%dir %{pginstdir}share/icons/hicolor/32x32
%dir %{pginstdir}share/icons/hicolor/32x32/apps
%dir %{pginstdir}share/icons/hicolor/36x36
%dir %{pginstdir}share/icons/hicolor/36x36/apps
%dir %{pginstdir}share/icons/hicolor/40x40
%dir %{pginstdir}share/icons/hicolor/40x40/apps
%dir %{pginstdir}share/icons/hicolor/42x42
%dir %{pginstdir}share/icons/hicolor/42x42/apps
%dir %{pginstdir}share/icons/hicolor/48x48
%dir %{pginstdir}share/icons/hicolor/48x48/apps
%dir %{pginstdir}share/icons/hicolor/64x64
%dir %{pginstdir}share/icons/hicolor/64x64/apps
%{pginstdir}/bin/shp2pgsql-gui
%{pginstdir}/share/applications/shp2pgsql-gui.desktop
%{pginstdir}/share/icons/hicolor/*/apps/shp2pgsql-gui.png
%endif

%if %llvm
%files llvmjit
%dir %{pginstdir}lib
%dir %{pginstdir}lib/bitcode
%dir %{pginstdir}lib/bitcode/address_standardizer-3
%dir %{pginstdir}lib/bitcode/postgis-%{postgissomajorversion}
%dir %{pginstdir}lib/bitcode/postgis_topology-%{postgissomajorversion}
   %{pginstdir}/lib/bitcode/address_standardizer*.bc
   %{pginstdir}/lib/bitcode/address_standardizer-3/*.bc
   %{pginstdir}/lib/bitcode/postgis-%{postgissomajorversion}*.bc
   %{pginstdir}/lib/bitcode/postgis_topology-%{postgissomajorversion}/*.bc
   %{pginstdir}/lib/bitcode/postgis_topology-%{postgissomajorversion}*.bc
   %{pginstdir}/lib/bitcode/postgis-%{postgissomajorversion}/*.bc
   %if %raster
    %{pginstdir}/lib/bitcode/postgis_raster-%{postgissomajorversion}*.bc
    %{pginstdir}/lib/bitcode/postgis_raster-%{postgissomajorversion}/*.bc
   %endif
   %if %{sfcgal}
   %dir %{pginstdir}lib/bitcode/postgis_sfcgal-%{postgissomajorversion}
   %{pginstdir}/lib/bitcode/postgis_sfcgal-%{postgissomajorversion}.index.bc
   %{pginstdir}/lib/bitcode/postgis_sfcgal-%{postgissomajorversion}/lwgeom_sfcgal.bc
   %endif
%endif

%if %utils
%files utils
%defattr(-,root,root)
%doc utils/README
%dir %{_datadir}/%{name}
%attr(755,root,root) %{_datadir}/%{name}/*.pl
%endif

%changelog
* %!{FILE_MODIFY_DATE} Percona Development Team <info@percona.com> - %!{POSTGIS_VERSION}-1
- Update to upstream version %!{POSTGIS_VERSION}
