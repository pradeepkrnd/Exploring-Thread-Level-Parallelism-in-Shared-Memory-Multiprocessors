#!/usr/bin/env bash
set -euo pipefail
BINARY=${1:-./daxpy_pthreads}
SIZE=${2:-1000000}
GEM5=${GEM5:-build/X86/gem5.opt}
CONFIG=${CONFIG:-gem5_tlp_minor_config.py}

gcc -O2 -pthread daxpy_pthreads.c -o daxpy_pthreads
for pair in "1 6" "2 5" "3 4" "4 3" "5 2" "6 1"; do
  set -- $pair
  op=$1; issue=$2
  python3 apply_minor_fu_variant.py --opLat "$op" --issueLat "$issue"
  scons build/X86/gem5.opt -j"$(nproc)"
  for threads in 1 2 4 8; do
    out="m5out/op${op}_issue${issue}_t${threads}"
    mkdir -p "$out"
    "$GEM5" --outdir="$out" "$CONFIG" --binary "$BINARY" --threads "$threads" --size "$SIZE"
  done
done
