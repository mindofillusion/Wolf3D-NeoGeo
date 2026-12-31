 .text
 .global grid32,wall64
grid32:
 cmpi.w #0x1420,0x10032e
 bhi.s 1f
 cmpi.w #0x1408,0x10032e
 bls.s 1f
 jmp fpsslow
1:
 .incbin "fps68.bin"
wall64:
 .incbin "wall68.bin"
 .global divpos
divpos:
 move.l 4(%sp),%d0
 divu.w 10(%sp),%d0
 and.l #65535,%d0
 rts
 .global __mulsi3
__mulsi3:
 move.l 4(%sp),%d0
 mulu.w 8(%sp),%d0
 move.w 4(%sp),%d1
 mulu.w 10(%sp),%d1
 add.w %d1,%d0
 swap %d0
 clr.w %d0
 move.w 6(%sp),%d1
 mulu.w 10(%sp),%d1
 add.l %d1,%d0
 rts
 .global copy_grid
copy_grid:
 movea.l 4(%sp),%a0
 movea.l #0x102000,%a1
 move.w #255,%d0
1:
 .rept 32
 move.l (%a0)+,(%a1)+
 .endr
 dbra %d0,1b
 movea.l #0x10a102,%a1
 moveq #0,%d0
 moveq #7,%d1
2:
 .rept 16
 move.l %d0,(%a1)+
 .endr
 dbra %d1,2b
 rts

 .global fog
fog:
 movea.l 4(%sp),%a0
 movea.l #0x400000,%a1
 move.l 34(%a0),34(%a1)
 move.l 38(%a0),38(%a1)
 lea 224(%a0),%a0
 lea 224(%a1),%a1
 .rept 16
 move.l (%a0)+,(%a1)+
 .endr
 lea 128(%a0),%a0
 lea 128(%a1),%a1
 .rept 24
 move.l (%a0)+,(%a1)+
 .endr
 .rept 256
 move.l (%a0)+,(%a1)+
 .endr

 moveq #19,%d0
1:
 .rept 32
 move.l (%a0)+,(%a1)+
 .endr
 dbra %d0,1b
 rts

.include "scan68.s"

.include "ui68.s"

 .include "game.scb3.s"

 .include "lib/ir68_fps/step68.s"

fpsslow:
 .incbin "fpsslow.bin"
