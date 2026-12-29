#!/usr/bin/env bash
# Métadonnées de la cible 68000, à partir des sources locales de Rust.
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
export IR68_KIT="${IR68_KIT:-$root/build/toolchain}"
meta="$IR68_KIT/lab/IR68"
mkdir -p "$meta"
export TMPDIR="$meta" TMP="$meta" TEMP="$meta"
core="${CORE_RS:-$(rustc --print sysroot)/lib/rustlib/src/rust/library/core/src/lib.rs}"
: "${BUILTINS_RS:?Indiquer compiler_builtins-0.1.139/src/lib.rs}"
args=(--target m68k-unknown-linux-gnu -Ctarget-cpu=M68000 --edition=2021 --crate-type=rlib -Cpanic=abort -Copt-level=2 -Zalways-encode-mir --emit=metadata)
RUSTC_BOOTSTRAP=1 rustc "${args[@]}" --crate-name core -o "$meta/libcore-m68k.rmeta" "$core"
RUSTC_BOOTSTRAP=1 rustc "${args[@]}" --crate-name compiler_builtins --extern core="$meta/libcore-m68k.rmeta" -o "$meta/libcompiler_builtins-m68k.rmeta" --cfg 'feature="compiler-builtins"' "$BUILTINS_RS"
