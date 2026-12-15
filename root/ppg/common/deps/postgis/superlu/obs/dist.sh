#!/bin/sh
# Turn the SuperLU git checkout into the source tarball tree without the
# Harwell Subroutine Library routine (mc64ad.c) and the files that need it.
# Same list as openSUSE's get-tarball.sh.
set -eu

dist_root="$OUT_DIR/superlu-$VERSION"
mkdir -p "$dist_root"
tar -C "$SRC_DIR" --exclude=.git -cf - . | tar -C "$dist_root" -xf -

for file in mc64ad.c sgsisx.c sldperm.c dgsisx.c dldperm.c cgsisx.c cldperm.c zgsisx.c zldperm.c; do
    rm "$dist_root/SRC/$file"
done
