#!/usr/bin/env bash
# Recompiler les cinq composants du kit avec IR68.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd)
options=()
asm_options=()
case "${1:-mvs}" in
    mvs) moteur=moteur ;;
    aes) moteur=moteur-aes; options=(--cfg aes); asm_options=(-DAES_HOME=1) ;;
    *) echo "Usage: bash compiler.sh [mvs|aes]" >&2; exit 2 ;;
esac
P=$ROOT/ir68
mkdir -p "$ROOT/build"
W=$(mktemp -d "$ROOT/build/p45.XXXXXXXX")
echo "Dossier de compilation : $W"
m=$W/m68k
mkdir -p "$m"
cp -R "$ROOT/src/." "$W/"
cp "$ROOT/ir68/ir68_fps/cadence.rs" "$W/cadence.rs"
cp "$ROOT/ir68/ir68_3d/sprite_cover.rs" "$W/coverage.rs"
export IR68_AS="$W/adapter.py" IR68_VASM="${IR68_VASM:-vasmm68k_mot}"
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$W" TEMP="$W" TMP="$W"
chmod +x "$W/adapter.py"
export IR68_KIT="${IR68_KIT:-$ROOT/build/toolchain}"
meta=$IR68_KIT/lab/IR68
common=(--cfg ir68_frontier --target m68k-unknown-linux-gnu -Ctarget-cpu=M68000 -Crelocation-model=static -Copt-level=s -Ccode-model=large -Cpanic=abort -Coverflow-checks=off -Ccodegen-units=1 --crate-type=rlib --edition=2021 --extern core="$meta/libcore-m68k.rmeta" --extern compiler_builtins="$meta/libcompiler_builtins-m68k.rmeta" -L "dependency=$meta")
proof=()
libs=()
if [[ -n ${IR68_ROOT:-} ]]; then
    ir=$(cd "$IR68_ROOT" && pwd)
    P="$ir/port"
    export PYTHONPATH="$ir/console:$P/ir68_codegen${PYTHONPATH:+:$PYTHONPATH}"
    IR68_KIT=$(cd "$IR68_KIT" && pwd)
    unset IR68_SRET_LIBS IR68_COMPACT PYTHONOPTIMIZE
    source "$P/build.sh"
    raw="$W/raw"
    mkdir "$raw"
    # Les chemins et l’ordre de tools/compile_scene.sh font partie du profil.
    (
        cd "$ir"
        args=("${common[@]:2}" -L "dependency=$raw")
        for name in ir68_3d ir68_portal pad68 audio68 ir68_fps ir68_2d; do
            src="port/$name/lib.rs"
            if [[ ! -f "$src" ]]; then src="port/$name/src/lib.rs"; fi
            rustc "${args[@]}" --crate-name "$name" "$src" -o "$raw/lib$name.rlib"
            args+=(--extern "$name=$raw/lib$name.rlib")
        done
    )
    m="$W/guarded"
    python3 -B "$P/ir68_codegen/guard_rlib68.py" --out "$m" "$raw"/libir68_{2,3}d.rlib
    cp "$raw"/lib{ir68_fps,ir68_portal,pad68,audio68}.rlib "$m/"
    rustc "${common[@]:2}" --emit=link --crate-name ir68_arcade "$P/ir68_arcade/lib.rs" -o "$m/libir68_arcade.rlib"
    proof=(--branches relax --require-sret)
    for name in ir68_arcade ir68_2d ir68_fps ir68_3d pad68 ir68_portal audio68; do
        proof+=(--sret-rlib "$m/lib$name.rlib")
        libs+=(--extern "$name=$m/lib$name.rlib")
    done
    cp "$P/ir68_3d/fixed/saturation.rs" "$W/"
else
    export PYTHONPATH="$P/ir68_codegen${PYTHONPATH:+:$PYTHONPATH}"
    args=("${common[@]:2}" -L "dependency=$m")
    for name in ir68_arcade ir68_3d ir68_portal pad68 audio68 ir68_fps ir68_2d; do
        src="$P/$name/lib.rs"
        if [[ ! -f "$src" ]]; then src="$P/$name/src/lib.rs"; fi
        rustc "${args[@]}" --emit=link --crate-name "$name" "$src" -o "$m/lib$name.rlib"
        args+=(--extern "$name=$m/lib$name.rlib")
    done
    for name in ir68_2d ir68_3d ir68_fps ir68_arcade; do
        libs+=(--extern "$name=$m/lib$name.rlib")
    done
fi
rustc --edition 2021 --crate-name ir68_portal --crate-type rlib -O "$P/ir68_portal/lib.rs" -o "$W/libir68_portal.rlib"
sed '/^pub extern "C" fn ir68_\(wide\|det2\|dot2\)(/i#[inline(never)]' "$P"/ir68_3d/fixed.rs >"$W/kernels.rs"
python3 -B "$P/ir68_codegen/compiler.py" --word-guards "${proof[@]}" --out "$W/game.o" -- rustc "${common[@]:2}" -L "dependency=$m" "${libs[@]}" --crate-name game "${options[@]}" "$W/game.rs"
rustc --edition 2021 --crate-name ir68_3d --crate-type rlib -O "$P"/ir68_3d/lib.rs -o "$W/libir68_3d.rlib"
(
cd "$W"
rustc --edition=2021 -O --extern ir68_3d="$W/libir68_3d.rlib" --extern ir68_portal="$W/libir68_portal.rlib" art.rs -o art
./art asm >zoom5.inc
./art angles
)
"$IR68_VASM" -quiet -m68000 -DDIRECT=1 -I"$W" -Fbin -o "$W/fpsslow.bin" "$W/fps68.s"
for name in fps68 wall68;do "$IR68_VASM" -quiet -m68000 -I"$W" -Fbin -o "$W/$name.bin" "$W/$name.s";done
cd "$W"
m68k-linux-gnu-as -m68000 -o bridge.o bridge.s
m68k-linux-gnu-ld -T map.ld -Map=game.map --gc-sections game.o bridge.o "$m/libir68_arcade.rlib" "$m/libir68_2d.rlib" "$m/libir68_fps.rlib" "$m/libir68_3d.rlib" "$m/libpad68.rlib" -o game.elf
m68k-linux-gnu-objcopy -O binary game.elf rust.bin
m68k-linux-gnu-nm game.elf | awk '$3=="ir68_scb3_100400_96_100800_64"{print "FLIP_PAGE equ $"$1} $3=="ir68_init"{print "INIT_RUST equ $"$1} $3=="ir68_frame"{print "FRAME_RUST equ $"$1} END{print "RAM_BYTES equ 0"}' > symbols.inc
sed -e '/IR68 AUDIO LAB/r softdip.inc' -e '/IR68 AUDIO LAB/d' -e '/dcb.b 48,0/d' -e '/ifd IR68_ARITH/,$d' -e '/addq.w #1,[$]100200/r protection.inc' "$W/startup.s.in" > startup.s
sed -i -e '/^irq2:/a\    move.w $100206.l,$401ffe.l' -e '/^    jsr INIT_RUST.l/a\    move.w #0,$3c0008\n    move.w  #47568,$3c000a\n    move.w #$50,$3c0006' -e '/^\.loop:/a\    move.w $100200.l,d0\n.await_vbl:' -e '/^    stop /a\    cmp.w $100200.l,d0\n    beq.s .await_vbl' startup.s
sed 's/^    dc.w 2$/    dc.w 44/;s/\$100000,\$100100/\$200000,\$100100/' "$W/header.inc.in" >header.inc
"$IR68_VASM" -m68000 -quiet "${asm_options[@]}" -Fbin -o start.bin startup.s
pasmo --bin ym2610.asm mute.bin
python3 "$ROOT/ir68/ir68_codegen/vram68.py" game.elf --startup start.bin >vram32.json || { cat vram32.json >&2; exit 1; }

mkdir -p "$ROOT/kit/$moteur"
cp rust.bin start.bin center.bin angles.bin mute.bin "$ROOT/kit/$moteur/"
echo "Moteur disponible dans kit/$moteur"
