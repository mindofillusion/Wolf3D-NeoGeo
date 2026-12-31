    org 0
    movem.l d2-d7/a2-a6,-(sp)
    movea.l 48(sp),a0
    movea.l 52(sp),a1
    movea.l 56(sp),a2
    movea.l 60(sp),a3
    ; 6 octets auxiliaires pour chaque direction de rayon
    move.l a1,d0
    sub.l #$20000,d0
    lsr.l #2,d0
    move.l d0,d1
    add.l d0,d0
    add.l d1,d0
    add.l #$282800,d0
    movea.l d0,a5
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
    ; Pile locale : origine, quatre lignes de produits et deux fractions Q12.
    lea -24(sp),sp
    lea (a0,d2.w),a4
    move.l a4,(sp)
    ; Journal borné de 128 cases, après la liste de tir (120 couples).
    ; Tant que les rayons de cet appel sont en cours, rencontrer de nouveau
    ; un même objet ne doit pas repasser par mark. Restauration avant RTS.
    lea $101800,a0
    ; Origine commune aux 32 rayons. Un seul passage dans la liste des objets.
    ; mark restaure D7 depuis A1. Les autres registres temporaires sont libres.
    tst.b 7(a4)
    beq.s origin_done
    bsr.w mark
origin_done:
    moveq #0,d0
    move.b 89(sp),d0
    move.w d0,d1
    lsl.w #4,d1
    move.w d1,20(sp)
    mulu.w #640,d0
    move.l #($2a7000-400+256*640),d1
    sub.l d0,d1
    move.l d1,4(sp)
    add.l #($2a7000-400),d0
    move.l d0,8(sp)
    moveq #0,d0
    move.b 91(sp),d0
    move.w d0,d1
    lsl.w #4,d1
    move.w d1,22(sp)
    mulu.w #640,d0
    move.l #($2a7000-400+256*640),d1
    sub.l d0,d1
    move.l d1,12(sp)
    add.l #($2a7000-400),d0
    move.l d0,16(sp)
ray:
    move.w 4(a1),d2
    move.w 6(a1),d7
    move.w (a5)+,d6
    jmp dispatch(pc,d6.w)
dispatch:
    bra.w start0_0
    bra.w start0_1
    bra.w start0_2
    bra.w start0_3
    bra.w start0_4
    bra.w start1_0
    bra.w start1_1
    bra.w start1_2
    bra.w start1_3
    bra.w start1_4
    bra.w start2_0
    bra.w start2_1
    bra.w start2_2
    bra.w start2_3
    bra.w start2_4
    bra.w start3_0
    bra.w start3_1
    bra.w start3_2
    bra.w start3_3
    bra.w start3_4
start0_0:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant0
start0_1:
    moveq #0,d0
    move.b 89(sp),d0
    neg.w d0
    addi.w #256,d0
    muls.w d2,d0
    lsr.l #8,d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant0
start0_2:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    moveq #0,d1
    move.b 91(sp),d1
    neg.w d1
    addi.w #256,d1
    muls.w d7,d1
    lsr.l #8,d1
    bra.w quadrant0
start0_3:
    move.w #32000,d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant0
start0_4:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    move.w #32000,d1
    bra.w quadrant0
quadrant0:
    movea.l (sp),a4
    moveq #127,d5
    move.l #$00080001,d3
    move.l #$02000000,d4
    bra.w choose0
start1_0:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant1
start1_1:
    moveq #0,d0
    move.b 89(sp),d0
    neg.w d0
    addi.w #256,d0
    muls.w d2,d0
    lsr.l #8,d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant1
start1_2:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    moveq #0,d1
    move.b 91(sp),d1
    muls.w d7,d1
    lsr.l #8,d1
    bra.w quadrant1
start1_3:
    move.w #32000,d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant1
start1_4:
    movea.l 4(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    move.w #32000,d1
    bra.w quadrant1
quadrant1:
    movea.l (sp),a4
    moveq #127,d5
    move.l #$00080001,d3
    move.l #$fe000002,d4
    bra.w choose1
start2_0:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant2
start2_1:
    moveq #0,d0
    move.b 89(sp),d0
    muls.w d2,d0
    lsr.l #8,d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant2
start2_2:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    moveq #0,d1
    move.b 91(sp),d1
    neg.w d1
    addi.w #256,d1
    muls.w d7,d1
    lsr.l #8,d1
    bra.w quadrant2
start2_3:
    move.w #32000,d0
    movea.l 12(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant2
start2_4:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    move.w #32000,d1
    bra.w quadrant2
quadrant2:
    movea.l (sp),a4
    moveq #127,d5
    move.l #$fff80003,d3
    move.l #$02000000,d4
    bra.w choose2
start3_0:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant3
start3_1:
    moveq #0,d0
    move.b 89(sp),d0
    muls.w d2,d0
    lsr.l #8,d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant3
start3_2:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    moveq #0,d1
    move.b 91(sp),d1
    muls.w d7,d1
    lsr.l #8,d1
    bra.w quadrant3
start3_3:
    move.w #32000,d0
    movea.l 16(sp),a4
    move.w d7,d1
    add.w d1,d1
    move.w (a4,d1.w),d1
    bra.w quadrant3
start3_4:
    movea.l 8(sp),a4
    move.w d2,d0
    add.w d0,d0
    move.w (a4,d0.w),d0
    move.w #32000,d1
    bra.w quadrant3
quadrant3:
    movea.l (sp),a4
    moveq #127,d5
    move.l #$fff80003,d3
    move.l #$fe000002,d4
    bra.w choose3
step:
    lea $102000,a4
    lea (a4,d2.w),a4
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
    cmpi.w #128,(a3)
    bhs.s marked
    move.w d6,d7
    lsr.w #3,d7
    bset d6,(a6,d7.w)
    bne.s visited
    move.w (a3),d7
    addq.w #1,(a3)
    add.w d7,d7
    move.w d6,2(a3,d7.w)
visited:
    cmpa.l #$101a00,a0
    bhs.s marked
    move.w a4,(a0)+
    move.w 6(a4),(a0)+
    clr.b 7(a4)
marked:
    moveq #0,d6
    move.w 6(a1),d7
    rts
cast0:
    ifnd DIRECT
    tst.w 6(a4)
    bne.s slow0
    cmp.w d1,d0
    bhi.s freeY0
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast0
    bra.w miss
freeY0:
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast0
    bra.w miss
slow0:
    endc
    tst.b 7(a4)
    bne.s seen0
choose0:
    cmp.w d1,d0
    bhi.s north0
    move.b 1(a4),d6
    bne.s xhit0
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast0
    bra.w miss
north0:
    move.b (a4),d6
    bne.s yhit0
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast0
    bra.w miss
seen0:
    bsr.w mark
    bra.s choose0
xhit0:
    bra.w xwall
yhit0:
    bra.w ywall
cast1:
    ifnd DIRECT
    tst.w 6(a4)
    bne.s slow1
    cmp.w d1,d0
    bhi.s freeY1
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast1
    bra.w miss
freeY1:
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast1
    bra.w miss
slow1:
    endc
    tst.b 7(a4)
    bne.s seen1
choose1:
    cmp.w d1,d0
    bhi.s north1
    move.b 1(a4),d6
    bne.s xhit1
    add.w d2,d0
    addq.l #8,a4
    dbra d5,cast1
    bra.w miss
north1:
    move.b 2(a4),d6
    bne.s yhit1
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast1
    bra.w miss
seen1:
    bsr.w mark
    bra.s choose1
xhit1:
    bra.w xwall
yhit1:
    bra.w ywall
cast2:
    ifnd DIRECT
    tst.w 6(a4)
    bne.s slow2
    cmp.w d1,d0
    bhi.s freeY2
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast2
    bra.w miss
freeY2:
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast2
    bra.w miss
slow2:
    endc
    tst.b 7(a4)
    bne.s seen2
choose2:
    cmp.w d1,d0
    bhi.s north2
    move.b 3(a4),d6
    bne.s xhit2
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast2
    bra.w miss
north2:
    move.b (a4),d6
    bne.s yhit2
    add.w d7,d1
    lea 512(a4),a4
    dbra d5,cast2
    bra.w miss
seen2:
    bsr.w mark
    bra.s choose2
xhit2:
    bra.w xwall
yhit2:
    bra.w ywall
cast3:
    ifnd DIRECT
    tst.w 6(a4)
    bne.s slow3
    cmp.w d1,d0
    bhi.s freeY3
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast3
    bra.w miss
freeY3:
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast3
    bra.w miss
slow3:
    endc
    tst.b 7(a4)
    bne.s seen3
choose3:
    cmp.w d1,d0
    bhi.s north3
    move.b 3(a4),d6
    bne.s xhit3
    add.w d2,d0
    subq.l #8,a4
    dbra d5,cast3
    bra.w miss
north3:
    move.b 2(a4),d6
    bne.s yhit3
    add.w d7,d1
    lea -512(a4),a4
    dbra d5,cast3
    bra.w miss
seen3:
    bsr.w mark
    bra.s choose3
xhit3:
    bra.w xwall
yhit3:
    bra.w ywall
xwall:
    move.l a4,d2
    subi.w #$2000,d2
    bra.s hitx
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
    cmpi.w #10,d6
    blo.s flatx
    cmpi.w #13,d6
    bls.s test56x
    cmpi.w #56,d6
    bne.s flatx
test56x:
    move.w #1,$100322
    move.w d5,$1009f0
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
    add.w 90(sp),d7
    andi.w #255,d7
    add.w d5,d7
    cmpi.w #256,d7
    bhs gatexpass
    lsl.w #4,d5
gatexsolid:
    ; Appliquer le décalage de porte seulement si le rayon touche le battant.
    add.w 22(sp),d5
    move.w d5,d7
    move.w 4(a1),d5
    lsr.w #1,d5
    add.w d5,d0
    bra projectx
gatexpass:
    move.w $1009f0,d5
    bra xopen
gatexjamb:
    moveq #14,d6
    bra hity
flatx:
    move.w 22(sp),d7
projectx:
    move.w 4(a1),d5
    move.w d0,(a2)+
    mulu.w d0,d5
    muls.w 2(a1),d0
    lsr.l #8,d0
    add.w d7,d0
    or.w d3,d2
    cmpi.w #1,d3
    beq invert
    bra orient
hity:
    cmpi.w #10,d6
    blo.s flaty
    cmpi.w #13,d6
    bls.s test56y
    cmpi.w #56,d6
    bne.s flaty
test56y:
    move.w #1,$100322
    move.w d5,$1009f0
    move.w 6(a1),d7
    lsr.w #1,d7
    add.w d1,d7
    cmp.w d0,d7
    bhi gateyjamb
    moveq #0,d5
    tst.w d4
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
    add.w 88(sp),d7
    andi.w #255,d7
    sub.w d5,d7
    bmi gateypass
    lsl.w #4,d5
    neg.w d5
gateysolid:
    ; Appliquer le décalage de porte seulement si le rayon touche le battant.
    add.w 20(sp),d5
    move.w d5,d7
    move.w 6(a1),d5
    lsr.w #1,d5
    add.w d5,d1
    bra projecty
gateypass:
    move.w $1009f0,d5
    bra yopen
gateyjamb:
    moveq #14,d6
    bra hitx
flaty:
    move.w 20(sp),d7
projecty:
    move.w 6(a1),d5
    move.w d1,(a2)+
    mulu.w d1,d5
    move.w d1,d0
    muls.w (a1),d0
    lsr.l #8,d0
    add.w d7,d0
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
    ; Saturer AVANT la rotation. Les bits réinjectés ne servent pas à l'index.
    cmpi.l #(2032*1024),d5
    bhs.s saturated
    swap d5
    rol.l #6,d5
    bra.s in_table
saturated:
    move.w #2032,d5
in_table:
    andi.w #$07f0,d5
    ; Phase puis texel, en partageant les deux premiers décalages.
    lsr.w #2,d0
    move.w d0,d7
    andi.w #14,d7
    or.w d7,d5
    ; Le profil de pente est déjà décalé à sa position finale.
    move.w (a5),d7
    btst #0,d2
    bne.s tilt_x
    move.w 2(a5),d7
tilt_x:
    or.w d7,d5
    add.w d7,d7
    or.w d7,d6
    movea.l #$69000,a4
    cmpi.w #256,-2(a2)
    bhs.s ordinary
    andi.w #$07ff,d5
    movea.l #$47000,a4
ordinary:
    lsr.w #4,d0
    andi.w #63,d0
    add.w (a4,d5.w),d0
    move.w d0,(a2)+
    move.w d2,(a2)+
    move.w d6,(a2)+
advance:
    addq.l #8,a1
    addq.l #4,a5
    move.w a1,d7
    tst.b d7
    bne ray
    lea 24(sp),sp
restore:
    cmpa.l #$101800,a0
    beq.s done
    move.w -(a0),d7
    moveq #0,d6
    move.w -(a0),d6
    ori.l #$100000,d6
    movea.l d6,a1
    move.w d7,6(a1)
    bra.s restore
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
