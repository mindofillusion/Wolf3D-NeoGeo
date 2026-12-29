    include "zoom5.inc"
    org 0
    movem.l d2-d7/a2-a6,-(sp)
    movea.l 48(sp),a0
    movea.l 52(sp),a1
    movea.l 56(sp),a2
    move.w 62(sp),d5
    move.w d5,d6
    ; 2 x 64 attributs après Pages (fin $1004c2), remis à zéro au démarrage.
    ; Les attributs valides ont toujours un numéro de palette non nul.
    lea $1004c4,a4
    cmpi.w #21,d5
    beq.s firstpage
    lea 128(a4),a4
firstpage:
    ori.w #$8000,d5
    lsl.w #6,d6

    movea.l 64(sp),a5
    lea $3c0002,a6
    moveq #63,d7
column:
    move.w (a0),d0
    cmpi.w #4096,d0
    blo.s visible
    cmpi.w #32767,d0
    blo.w distant
    addq.l #2,a4
    clr.w (a1)+
    bra next
visible:
    cmpi.w #256,d0
    blo.w close
    moveq #0,d1
    move.w 6(a0),d1
    andi.w #$f000,d1
    add.w d0,d0
    or.w (a2,d0.w),d1
    movea.l #$2f0000,a3
    move.l (a3,d1.l),d1
publish:
    move.w d1,d3
    swap d1
    move.w d5,-2(a6)
    move.w d1,d2
    addi.w #(zoom5_base-1),d2
    move.w d2,(a6)
    add.w d1,d1
    move.w (a5,d1.w),(a1)+
    move.w d6,-2(a6)
    move.w 6(a0),d1
    andi.w #62,d1
    add.w d1,d1
    btst #0,5(a0)
    beq.s palette
    ori.w #128,d1
palette:
    move.w d1,d4
    movea.l #$15800,a3
    move.l (a3,d1.w),d1
    move.l d1,d2
    swap d2
    move.w 2(a0),d0
    bpl.s direct
    ori.w #zoom5_second,d2
direct:
    add.w d1,d0
    move.w d0,d1
    lsr.w #8,d1
    andi.w #$70,d1
    or.w d1,d2
    lsl.w #4,d0
    ; Un changement de format ou de retournement impose une écriture complète.
    cmp.w (a4),d2
    beq.w same14
    move.w d2,(a4)+
    movea.l #$15900,a3
    move.w d3,(a6)
    move.w (a3,d4.w),d4
    move.w d4,(a6)
    rept 14
    addq.w #1,d0
    move.w d0,(a6)
    nop
    move.w d2,(a6)
    endr
    ori.w #zoom5_second,d4
    move.w d3,(a6)
    nop
    move.w d4,(a6)
    bra.s next
same14:
    ; La palette du bord dépend seulement du matériau et de sa face,
    ; qui sont tous deux inclus dans l'attribut du corps de bande.

    addq.l #2,a4
    move.w #2,2(a6)
    move.w d3,(a6)
    rept 14
    addq.w #1,d0
    move.w d0,(a6)
    endr
    nop
    move.w d3,(a6)
    move.w #1,2(a6)
next:
    addq.l #8,a0
    addq.w #1,d5
    addi.w #64,d6
    dbra d7,column
    movem.l (sp)+,d2-d7/a2-a6
    rts
close:
    ; SCB3 est placé sur l'horizon. La ROM L0 lit les 16 tuiles
    ; suivantes en sens inverse au-dessus du point de départ.
    move.w $100270,d1
    lsl.w #8,d1
    lsl.w #2,d1
    lsl.w #2,d0
    add.w d0,d1
    movea.l #$40000,a3
    move.l (a3,d1.w),d1
    movea.l #$15800,a3
    move.w d1,(a1)+
    move.w d5,-2(a6)
    swap d1
    move.w d1,(a6)
    move.w 6(a0),d1
    andi.w #62,d1
    add.w d1,d1
    btst #0,5(a0)
    beq.s near_palette
    ori.w #128,d1
near_palette:
    move.l (a3,d1.w),d1
    move.l d1,d2
    swap d2
    move.w 2(a0),d0
    bpl.s near_direct
    ori.w #zoom5_second,d2
near_direct:
    add.w d1,d0
    add.w d0,d0
    move.w d0,d1
    lsr.w #8,d1
    andi.w #$70,d1
    or.w d1,d2
    move.w d6,-2(a6)
    lsl.w #4,d0
    ; Cache privé : bit 2 comme marque de format 32, jamais envoyé au LSPC.
    move.w d2,d1
    ori.w #4,d1
    cmp.w (a4),d1
    beq.w same32
    move.w d1,(a4)+
    rept 32
    move.w d0,(a6)
    nop
    move.w d2,(a6)
    addq.w #1,d0
    endr
    bra.w next

same32:
    addq.l #2,a4
    move.w #2,2(a6)
    rept 32
    move.w d0,(a6)
    addq.w #1,d0
    endr
    move.w #1,2(a6)
    bra.w next
distant:
    ; Au-delà de 16 cases, pas de 1/8 de case. Même texture, même U.
    ; Deux tuiles de bord vides et 14 tuiles de matière.
    lsr.w #5,d0
    lsl.w #2,d0
    movea.l #$47800,a3
    move.l (a3,d0.w),d1
    bra.w publish
