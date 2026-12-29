    org 0
    movem.l d2-d7/a2-a6,-(sp)
    movea.l 48(sp),a0
    movea.l 52(sp),a1
    movea.l 56(sp),a2
    movea.l 60(sp),a3
    lea 256(a1),a5
    lea 258(a3),a6
    move.w 64(sp),d2
    cmpi.w #16384,d2
    bhs outside
    lsr.w #8,d2
    lsl.w #3,d2
    move.w 66(sp),d0
    cmpi.w #16384,d0
    bhs outside
    clr.b d0
    add.w d0,d0
    or.w d0,d2
    move.w d2,-(sp)
ray:
    clr.w $1009f2
    move.w (sp),d2
    move.l #$00080001,d3
    move.l #$02000000,d4
    moveq #0,d0
    move.b 67(sp),d0
    tst.w (a1)
    beq.s zerox
    bpl.s plusx
    move.l #$fff80003,d3
    bra.s mulx
plusx:
    neg.w d0
    addi.w #256,d0
mulx:
    muls.w 4(a1),d0
    lsr.l #8,d0
    bra.s readyx
zerox:
    move.w #32000,d0
readyx:
    moveq #0,d1
    move.b 69(sp),d1
    tst.w 2(a1)
    beq.s zeroy
    bpl.s plusy
    move.l #$fe000002,d4
    bra.s muly
plusy:
    neg.w d1
    addi.w #256,d1
muly:
    muls.w 6(a1),d1
    lsr.l #8,d1
    bra.s readyy
zeroy:
    move.w #32000,d1
readyy:
    moveq #127,d5   ; 64 x 64, deux axes, bordure fermée
step:
    lea (a0,d2.w),a4
    move.w 4(a1),d2
    move.w 6(a1),d7
    tst.l d3
    bmi.w left
    tst.l d4
    bmi.w cast1
    bra.w cast0
left:
    tst.l d4
    bmi.w cast3
    bra.w cast2
mark:
    move.l a4,d6
    subi.w #$2000,d6
    lsr.w #3,d6
    tst.b (a6,d6.w)
    bne.s marked
    move.w (a3),d7
    cmpi.w #128,d7
    bhs.s marked
    addq.w #1,(a3)
    add.w d7,d7
    move.w d6,2(a3,d7.w)
    move.b #1,(a6,d6.w)
marked:
    move.w 6(a1),d7
    rts
cast0:

    tst.b 7(a4)
    beq.s choose0
    bsr.w mark
choose0:
    cmp.w d1,d0
    bhi.s north0
    moveq #0,d6
    move.b 1(a4),d6
    bne.w xwall
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast0
    bra.w miss
north0:
    moveq #0,d6
    move.b 0(a4),d6
    bne.w ywall
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast0
    bra.w miss
cast1:

    tst.b 7(a4)
    beq.s choose1
    bsr.w mark
choose1:
    cmp.w d1,d0
    bhi.s north1
    moveq #0,d6
    move.b 1(a4),d6
    bne.w xwall
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast1
    bra.w miss
north1:
    moveq #0,d6
    move.b 2(a4),d6
    bne.w ywall
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast1
    bra.w miss
cast2:

    tst.b 7(a4)
    beq.s choose2
    bsr.w mark
choose2:
    cmp.w d1,d0
    bhi.s north2
    moveq #0,d6
    move.b 3(a4),d6
    bne.w xwall
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast2
    bra.w miss
north2:
    moveq #0,d6
    move.b 0(a4),d6
    bne.w ywall
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast2
    bra.w miss
cast3:

    tst.b 7(a4)
    beq.s choose3
    bsr.w mark
choose3:
    cmp.w d1,d0
    bhi.s north3
    moveq #0,d6
    move.b 3(a4),d6
    bne.w xwall
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast3
    bra.w miss
north3:
    moveq #0,d6
    move.b 2(a4),d6
    bne.w ywall
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast3
    bra.w miss
xwall:
    move.l a4,d2
    subi.w #$2000,d2
    bra.w hitx
ywall:
    move.l a4,d2
    subi.w #$2000,d2
    bra.w hity
xopen:
    add.w 4(a1),d0
    swap d3
    add.w d3,d2
    swap d3
    dbra d5,step
    bra.s miss
yopen:
    add.w 6(a1),d1
    swap d4
    add.w d4,d2
    swap d4
    dbra d5,step
miss:
    move.l #$7fff0000,(a2)+
    move.l #$ffff0000,(a2)+
    bra advance
hitx:
    move.w d5,$1009f0
    move.w 4(a1),d5
    cmpi.w #56,d6
    beq.s test56x
    cmpi.w #10,d6
    blo flatx
    cmpi.w #13,d6
    bhi flatx
test56x:
    move.w 4(a1),d7
    lsr.w #1,d7
    add.w d0,d7
    cmp.w d1,d7
    bhi gatexjamb
    moveq #0,d5
    cmpi.w #1,d3
    bne.s gatexminus
    move.b 12(a4),d5
    bra.s gatextest
gatexminus:
    move.b -4(a4),d5
gatextest:
    tst.w d5
    beq gatexsolid
    muls.w 2(a1),d7
    asr.l #8,d7
    asr.l #4,d7
    add.w 68(sp),d7
    andi.w #255,d7
    add.w d5,d7
    cmpi.w #256,d7
    bhs gatexpass
    lsl.w #4,d5
    move.w d5,$1009f2
gatexsolid:
    move.w 4(a1),d5
    move.w d5,d7
    lsr.w #1,d7
    add.w d7,d0
    bra flatx
gatexpass:
    move.w $1009f0,d5
    bra xopen
gatexjamb:
    moveq #14,d6
    bra hity
flatx:
    move.w d0,(a2)+
    mulu.w d0,d5
    muls.w 2(a1),d0
    lsr.l #8,d0
    move.w 68(sp),d7
    lsl.w #4,d7
    add.w d7,d0
    add.w $1009f2,d0
    or.w d3,d2
    cmpi.w #1,d3
    beq invert
    bra orient
hity:
    move.w d5,$1009f0
    move.w 6(a1),d5
    cmpi.w #56,d6
    beq.s test56y
    cmpi.w #10,d6
    blo flaty
    cmpi.w #13,d6
    bhi flaty
test56y:
    move.w 6(a1),d7
    lsr.w #1,d7
    add.w d1,d7
    cmp.w d0,d7
    bhi gateyjamb
    moveq #0,d5
    cmpi.w #0,d4
    bne.s gateyminus
    move.b 516(a4),d5
    bra.s gateytest
gateyminus:
    move.b -508(a4),d5
gateytest:
    tst.w d5
    beq gateysolid
    muls.w (a1),d7
    asr.l #8,d7
    asr.l #4,d7
    add.w 66(sp),d7
    andi.w #255,d7
    sub.w d5,d7
    bmi gateypass
    lsl.w #4,d5
    neg.w d5
    move.w d5,$1009f2
gateysolid:
    move.w 6(a1),d5
    move.w d5,d7
    lsr.w #1,d7
    add.w d7,d1
    bra flaty
gateypass:
    move.w $1009f0,d5
    bra yopen
gateyjamb:
    moveq #14,d6
    bra hitx
flaty:
    move.w d1,(a2)+
    mulu.w d1,d5
    move.w d1,d0
    muls.w (a1),d0
    lsr.l #8,d0
    move.w 66(sp),d7
    lsl.w #4,d7
    add.w d7,d0
    add.w $1009f2,d0
    or.w d4,d2
    tst.w d4
    beq orient
invert:
    not.w d0
orient:
    btst #0,d6
    beq.s finish
    not.w d0
finish:
    ; 7 bits pour le pas horizontal, 3 pour la phase.
    lsr.l #8,d5
    lsr.l #2,d5
    cmpi.l #2032,d5
    blo.s in_table
    move.w #2032,d5
in_table:
    andi.w #$07f0,d5
    move.w d0,d7
    lsr.w #2,d7
    andi.w #14,d7
    or.w d7,d5
    ; a1 = $20000 + 8*rayon. Une pente par axe dans la table.
    move.l a1,d7
    lsr.l #3,d7
    movea.l #$18000,a4
    move.b (a4,d7.w),d7
    btst #0,d2
    bne.s tilt_x
    lsr.b #4,d7
tilt_x:
    andi.w #15,d7
    ror.w #5,d7
    or.w d7,d5
    add.w d7,d7
    or.w d7,d6
    movea.l #$69000,a4
    cmpi.w #256,-2(a2)
    bhs.s ordinary
    andi.w #$07ff,d5
    movea.l #$47000,a4
ordinary:
    lsr.w #6,d0
    andi.w #63,d0
    add.w (a4,d5.w),d0
    move.w d0,(a2)+
    move.w d2,(a2)+
    move.w d6,(a2)+
advance:
    addq.l #8,a1
    cmpa.l a5,a1
    bne ray
    addq.l #2,sp
done:
    movem.l (sp)+,d2-d7/a2-a6
    rts
outside:
    moveq #31,d0
blank:
    move.l #$7fff0000,(a2)+
    move.l #$ffff0000,(a2)+
    dbra d0,blank
    bra.s done
