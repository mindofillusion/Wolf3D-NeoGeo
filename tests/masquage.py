"""Audit des groupes émis par la P49 MVS, uniquement sur le banc de surcharge."""
from geolith import c, d, w, cart, bios
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import hashlib, struct, json, zlib

def start(disable):
    assert hashlib.sha256(Path('mvs.neo').read_bytes()).hexdigest() == 'a52cff43db5d92aad97e8efae9585ae66425b4060f1ef98e90e221413ab7c6e7'
    d.vram.restype = c.c_void_p
    vram = d.vram()
    bank = (c.c_uint8 * (1<<26)).from_buffer(cart, len(cart)-(1<<26))
    lo = ZipFile(BytesIO(bios)).read("000-lo.lo")
    assert len(lo) >= 65536
    probe = c.CDLL('./sonde.so').inspect
    probe.argtypes = [c.c_void_p]*3+[c.c_size_t, c.c_void_p]
    out = (c.c_uint64*3)()
    # Un appel à ir68_emit construit un groupe de bandes. Une image peut
    # en utiliser plusieurs, par exemple pour une lampe et son halo.
    table = (c.c_void_p*65536).in_dll(d,'m68ki_instruction_jump_table')
    op = c.CFUNCTYPE(None)
    old = op(table[0x48e7])
    masked = 0
    compare = op(table[0xb5ef])
    @op
    def omitted():
        nonlocal masked
        if d.m68k_get_reg(None,29)==0xceea:
            masked += 1
        compare()
    ids = [0]*320
    serial = 0
    failed = []
    @op
    def track():
        nonlocal serial
        if d.m68k_get_reg(None,29) in (0xc956,0xcc14):
            sp = d.m68k_get_reg(None,15) & 0xffff
            if sp>65512:
                failed.append(sp)
            else:
                slot,n = struct.unpack('>I12xI',c.string_at(w-528+sp+4,20))
                if not (192<=slot<320 and 1<=n<=32 and slot+n<=320):
                    failed.append((slot,n))
                else:
                    serial+=1
                    ids[slot:slot+n]=[serial]*n
        old()
    prev=None
    frames=[]
    crc=[]
    def record(index,page,addr):
        crc.append(zlib.crc32(c.string_at(addr+16*320*4,320*224*4)))
        nonlocal prev
        if page==prev:
            return
        prev=page
        assert not failed, failed[:3]
        # Après la bascule, vérifier que les objets de la page opposée sont inactifs.
        base=256 if page else 192
        if index<4:return
        assert not any(c.string_at(vram+2*(0x8200+448-base),128))
        result=probe(vram,bank,lo,base,out)
        assert not result, result
        active,painted,visible=out
        def groups(bits):
            return {ids[base+j] for j in range(64) if bits>>j&1}
        assert 0 not in groups(active)
        assert not visible & ~painted and not painted & ~active
        frames.append([index,active.bit_count(),painted.bit_count(),visible.bit_count(),
                       len(groups(painted)),len(groups(visible))])
        if disable:
            # Essai B exclusivement, hors ROM. Les contrôles SCB3 sont réécrits
            # par le jeu à la bascule suivante. Ne toucher ni à la RAM ni aux tuiles.
            for j in range(64):
                if (painted & ~visible) >> j & 1:
                    c.c_uint16.from_address(vram+2*(0x8200+base+j)).value=0
    def finish(seed,pages):
        table[0x48e7]=c.cast(old,c.c_void_p).value
        table[0xb5ef]=c.cast(compare,c.c_void_p).value
        assert track and not failed and serial
        assert json.loads(Path('charge',str(seed)+'.json').read_text())==[seed,pages]
        report=dict(omises=masked,frames=frames,crc=crc)
        path=Path('masques',str(seed)+'.json')
        if disable:
            ref=json.loads(path.read_text())
            assert masked == ref["omises"]
            assert frames == ref['frames']
            assert crc == ref['crc'], [i for i in range(len(crc)) if crc[i]!=ref['crc'][i]][:10]
            Path('controle',path.name).write_text(json.dumps(crc)+'\n')
        else:
            path.write_text(json.dumps(report)+'\n')
    table[0x48e7]=c.cast(track,c.c_void_p).value
    table[0xb5ef]=c.cast(omitted,c.c_void_p).value
    return record,finish
