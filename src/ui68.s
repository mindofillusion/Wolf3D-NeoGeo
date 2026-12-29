| Ecriture d'un rectangle FIX, source déjà organisée par colonne.
 .global ir68_panel
ir68_panel:
 movem.l %d2-%d3,-(%sp)
 movea.l 12(%sp),%a0
 movea.l #0x3c0000,%a1
 move.w 18(%sp),%d0
 move.w 22(%sp),%d1
 move.w 26(%sp),%d2
 subq.w #1,%d1
 subq.w #1,%d2
1:
 move.w %d0,(%a1)
 move.w %d2,%d3
2:
 move.w (%a0)+,2(%a1)
 dbra %d3,2b
 addi.w #32,%d0
 dbra %d1,1b
 movem.l (%sp)+,%d2-%d3
 rts
 .global ir68_ink
ir68_ink:
 movea.l 4(%sp),%a0
 movea.l #0x400000,%a1
 move.w 10(%sp),%d0
 subq.w #1,%d0
1:
 .rept 8
 move.l (%a0)+,(%a1)+
 .endr
 dbra %d0,1b
 rts

 .global ir68_game_ink
ir68_game_ink:
 movea.l #0x10020,%a0
 movea.l #0x400020,%a1
 moveq #119,%d0
1:
 move.l (%a0)+,(%a1)+
 dbra %d0,1b
 rts
