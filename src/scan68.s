| Listes de candidats pour les tableaux d'acteurs IR68, x et y Q8.
| Aucun objet n'est tronqué. Conserver l'ordre des indices et les égalités.
 .text
 .global ir68_candidates
ir68_candidates:
 movem.l %d2-%d7/%a2-%a4,-(%sp)
 movea.l #0x10c200,%a0
 movea.l #0x101000,%a1
 movea.l #0x101200,%a2
 movea.l #0x101400,%a3
 movea.l #0x100c00,%a4
 move.w 0x100214,%d4
 move.w 0x100216,%d5
 sub.w #4150,%d4
 sub.w #4150,%d5
 move.w 0x100254,%d7
 beq.s 5f
 subq.w #1,%d7
1:
 move.w (%a0),%d0
 sub.w %d4,%d0
 cmpi.w #8300,%d0
 bhi.s 4f
 move.w 2(%a0),%d1
 sub.w %d5,%d1
 cmpi.w #8300,%d1
 bhi.s 4f
 move.w %a0,(%a1)+
 tst.w 8(%a0)
 beq.s 12f
 move.w %a0,(%a2)+
 bra.s 6f
4:
 tst.w 8(%a0)
 bne.s 6f
12:
 tst.w 10(%a0)
 beq.s 3f
6:
 cmpi.w #2,6(%a0)
 bhs.s 2f
 move.w 26(%a0),%d2
 tst.b (%a4,%d2.w)
 beq.s 3f
2:
 move.w %a0,(%a3)+
3:
 lea 32(%a0),%a0
 dbra %d7,1b
5:
 clr.w (%a1)
 clr.w (%a2)
 clr.w (%a3)
 movem.l (%sp)+,%d2-%d7/%a2-%a4
 rts

| Intersection du couloir de tir avec les ennemis vivants.
| Les obstacles et la portée exacte restent traités par le code Rust.
 .global ir68_aim
ir68_aim:
 movem.l %d2-%d7/%a2,-(%sp)
 movea.l #0x101200,%a0
 movea.l #0x101600,%a1
 movea.l #0x100000,%a2
 move.w 0x100214,%d4
 move.w 0x100216,%d5
 move.w 34(%sp),%d6
 move.w 38(%sp),%d7
1:
 move.w (%a0)+,%d0
 beq.s 2f
 andi.l #65535,%d0
 ori.l #0x100000,%d0
 movea.l %d0,%a2
 move.w (%a2),%d0
 sub.w %d4,%d0
 move.w 2(%a2),%d1
 sub.w %d5,%d1
 move.w %d0,%d2
 muls.w %d7,%d2
 move.w %d1,%d3
 muls.w %d6,%d3
 sub.l %d3,%d2
 addi.l #196607,%d2
 cmpi.l #393214,%d2
 bhi.s 1b
 muls.w %d6,%d0
 muls.w %d7,%d1
 add.l %d1,%d0
 ble.s 1b
 lsr.l #8,%d0
 lsr.l #4,%d0
 beq.s 1b
 move.w %a2,(%a1)+
 move.w %d0,(%a1)+
 bra.s 1b
2:
 clr.w (%a1)
 movem.l (%sp)+,%d2-%d7/%a2
 rts

 .global ir68_gun
ir68_gun:
 movea.l 4(%sp),%a0
 movea.l #0x3c0000,%a1
 move.w #0x7188,%d0
 moveq #15,%d1
1:
 move.w %d0,(%a1)
 .rept 16
 move.w (%a0)+,2(%a1)
 .endr
 addi.w #32,%d0
 dbra %d1,1b
 rts
| Les échéances sont conservées au tic près, notamment le tir à 20.
 .global ir68_tick_list
ir68_tick_list:
 movem.l %d2/%a2,-(%sp)
 movea.l #0x101400,%a2
 move.w 0x100252,%d2
1:
 moveq #0,%d0
 move.w (%a2)+,%d0
 beq.s 5f
 ori.l #0x100000,%d0
 movea.l %d0,%a0
 move.w 10(%a0),%d1
 cmp.w %d2,%d1
 bls.s 4f
 cmpi.w #2,6(%a0)
 blo.s 4f
 cmpi.w #4,6(%a0)
 bne.s 3f
 cmpi.w #20,%d1
 bls.s 3f
 sub.w %d2,%d1
 cmpi.w #20,%d1
 bls.s 4f
 move.w %d1,10(%a0)
 bra.s 1b
3:
 sub.w %d2,10(%a0)
 bra.s 1b
4:
 move.l %a0,-(%sp)
 tst.w %d1
 bne.s .Lthink
 cmpi.w #3,6(%a0)
 bne.s .Lthink
 tst.w 18(%a0)
 beq.s .Lthink
 cmpi.w #1,14(%a0)
 beq.s .Lthink
 tst.w 8(%a0)
 beq.s .Lthink
 bsr.w ir68_pursue
 bra.s .LnextActor
.Lthink:
 jsr ir68_think
.LnextActor:
 addq.l #4,%sp
 bra.w 1b
5:
 movem.l (%sp)+,%d2/%a2
 rts

| Ligne de vue entre acteurs. Pour les portes, le calcul Rust vérifie
| la phase du battant. Les tirs du joueur vérifient aussi le mobilier.
 .global ir68_open
ir68_open:
 movem.l %d2-%d7/%a2-%a3,-(%sp)
 move.w 38(%sp),%d0
 move.w 42(%sp),%d1
 move.w 46(%sp),%d2
 move.w 50(%sp),%d3
 move.w %d0,%d6
 lsr.w #8,%d6
 lsl.w #3,%d6
 move.w %d1,%d7
 clr.b %d7
 add.w %d7,%d7
 or.w %d7,%d6
 movea.l #0x102000,%a0
 movea.l %a0,%a1
 adda.w %d6,%a0
 move.w %d2,%d6
 lsr.w #8,%d6
 lsl.w #3,%d6
 move.w %d3,%d7
 clr.b %d7
 add.w %d7,%d7
 or.w %d7,%d6
 adda.w %d6,%a1
 moveq #1,%d4
 movea.w #8,%a2
 sub.w %d0,%d2
 bgt.s 1f
 moveq #3,%d4
 movea.w #-8,%a2
 neg.w %d2
 andi.w #255,%d0
 bra.s 2f
1:
 andi.w #255,%d0
 neg.w %d0
 addi.w #256,%d0
2:
 moveq #0,%d5
 movea.w #512,%a3
 sub.w %d1,%d3
 bgt.s 3f
 moveq #2,%d5
 movea.w #-512,%a3
 neg.w %d3
 andi.w #255,%d1
 bra.s 4f
3:
 andi.w #255,%d1
 neg.w %d1
 addi.w #256,%d1
4:
 mulu.w %d3,%d0
 mulu.w %d2,%d1
 andi.l #65535,%d2
 andi.l #65535,%d3
 lsl.l #8,%d2
 bne.s 5f
 moveq #-1,%d0
5:
 lsl.l #8,%d3
 bne.s 6f
 moveq #-1,%d1
6:
 moveq #63,%d6
7:
 cmpa.l %a0,%a1
 beq.s 9f
 cmp.l %d1,%d0
 bhi.s 8f
 beq.s 10f
 tst.b (%a0,%d4.w)
 bne.s 10f
 adda.l %a2,%a0
 add.l %d3,%d0
 dbra %d6,7b
 bra.s 10f
8:
 tst.b (%a0,%d5.w)
 bne.s 10f
 adda.l %a3,%a0
 add.l %d2,%d1
 dbra %d6,7b
 bra.s 10f
9:
 moveq #1,%d0
 bra.s 11f
10:
 moveq #0,%d0
11:
 movem.l (%sp)+,%d2-%d7/%a2-%a3
 rts

| Avance entre deux centres déjà réservés. Le choix de la prochaine
| case et les portes restent dans walk(). Directions 0 à 7.
| Acteur vivant en poursuite, entre deux centres, hors chiens.
| Le tirage n'a lieu qu'à distance. Même suite 16 bits que random().
 .global ir68_pursue
ir68_pursue:
 movea.l 4(%sp),%a0
 move.w 16(%a0),%d0
 move.w %d0,%d1
 andi.w #63,%d0
 sub.b 0x100214,%d0
 bpl.s 1f
 neg.b %d0
1:
 lsr.w #6,%d1
 sub.b 0x100216,%d1
 bpl.s 2f
 neg.b %d1
2:
 cmp.b %d1,%d0
 bhs.s 3f
 move.w %d1,%d0
3:
 tst.w %d0
 beq.s .LfireNow
 cmpi.w #1,%d0
 bne.s 4f
 cmpi.w #64,18(%a0)
 blo.s .LfireNow
4:
 move.w 0x100256,%d1
 mulu.w #25173,%d1
 addi.w #13849,%d1
 move.w %d1,0x100256
 lsr.w #8,%d1
 addq.w #1,%d1
 mulu.w %d1,%d0
 move.w 0x100252,%d1
 lsl.w #4,%d1
 cmp.w %d1,%d0
 bhi.s .Lmotion
.LfireNow:
 jmp ir68_check_fire
.Lmotion:
 movem.l %d2-%d4,-(%sp)
 move.w 0x100252,%d0
 add.w %d0,%d0
 move.w %d0,%d1
 add.w %d0,%d0
 add.w %d1,%d0
 bra.s .LwalkStep
 .global ir68_walk
ir68_walk:
 movem.l %d2-%d4,-(%sp)
 movea.l 16(%sp),%a0
 move.w 0x100252,%d0
 mulu.w 22(%sp),%d0
.LwalkStep:
 cmp.w 18(%a0),%d0
 bls.s 1f
 move.w 18(%a0),%d0
1:
 move.w 4(%a0),%d1
 move.w (%a0),%d2
 move.w 2(%a0),%d3
 move.w %d1,%d4
 andi.w #3,%d4
 beq.s 3f
 cmpi.w #4,%d1
 bhs.s 2f
 add.w %d0,%d3
 bra.s 3f
2:
 sub.w %d0,%d3
3:
 cmpi.w #2,%d4
 beq.s 5f
 subq.w #3,%d1
 cmpi.w #2,%d1
 bhi.s 4f
 sub.w %d0,%d2
 bra.s 5f
4:
 add.w %d0,%d2
5:
 move.w %d2,%d4
 sub.w 0x100214,%d4
 addi.w #99,%d4
 cmpi.w #198,%d4
 bhi.s 6f
 move.w %d3,%d4
 sub.w 0x100216,%d4
 addi.w #99,%d4
 cmpi.w #198,%d4
 bls.s 9f
6:
 move.w %d2,(%a0)
 move.w %d3,2(%a0)
 lsr.w #8,%d2
 lsr.w #8,%d3
 lsl.w #6,%d3
 add.w %d2,%d3
 movea.l #0x10d200,%a1
 moveq #0,%d4
 move.b (%a1,%d3.w),%d4
 beq.s 7f
 move.w %d4,26(%a0)
7:
 sub.w %d0,18(%a0)
 move.w 12(%a0),%d2
 add.w 0x100252,%d2
 cmpi.w #42,%d2
 blo.s 8f
 subi.w #42,%d2
8:
 move.w %d2,12(%a0)
9:
 movem.l (%sp)+,%d2-%d4
 rts
| Projection mobile identique à WorldView avec focale 219 et origine 160.
| d4,d5 = cos,sin, d6,d7 = caméra. Les produits restent en Q20.
 .global ir68_mobile
ir68_mobile:
 movem.l %d2-%d7/%a2-%a6,-(%sp)
 movea.l #0x101000,%a0
 move.w 0x10a000,%d0
 beq.s .Lnoseen
 add.w %d0,%d0
 movea.l #0x10a002,%a1
 adda.w %d0,%a1
.Lseen:
 move.w -(%a1),%d1
 ori.w #4096,%d1
 move.w %d1,-(%a0)
 subq.w #2,%d0
 bne.s .Lseen
.Lnoseen:
 movea.l #0x100900,%a3
 movea.l #0x4b000,%a4
 movea.l #0x100600,%a5
 movea.l #0x11400,%a6
 move.w 0x100218,%d0
 lsl.w #2,%d0
 move.w (%a6,%d0.w),%d4
 move.w 2(%a6,%d0.w),%d5
 move.w 0x10023c,%d6
 move.w 0x10023e,%d7
 move.w 0x100214,%d0
 sub.w %d6,%d0
 muls.w %d4,%d0
 move.w 0x100216,%d1
 sub.w %d7,%d1
 muls.w %d5,%d1
 add.l %d1,%d0
 movea.l %d0,%a6
.Lagain:
 moveq #0,%d0
 move.w (%a0)+,%d0
 beq.w .Lreturn
 tst.w %d0
 bmi.s .Lmobile
 movea.l %d0,%a1
 move.w %d0,%d1
 andi.w #63,%d0
 lsl.w #8,%d0
 addi.w #128,%d0
 andi.w #4032,%d1
 lsl.w #2,%d1
 addi.w #128,%d1
 bra.s .Lpoint
.Lmobile:
 ori.l #0x100000,%d0
 movea.l %d0,%a1
 move.w (%a1),%d0
 move.w 2(%a1),%d1
.Lpoint:
 sub.w %d6,%d0
 sub.w %d7,%d1
 move.w %d0,%d2
 muls.w %d4,%d2
 move.w %d1,%d3
 muls.w %d5,%d3
 add.l %d3,%d2
 cmp.l %a6,%d2
 ble.w .Lagain
 move.l %d2,%d3
 addi.l #2048,%d3
 lsr.l #8,%d3
 lsr.l #4,%d3
 cmpi.w #4095,%d3
 bhi.w .Lagain
 cmp.w 56(%a3),%d3
 bhs.w .Lagain
 cmpi.w #48,%d3
 blo.w .Lagain
 cmpa.l #0x100000,%a1
 blo.s .Ldead
 tst.w 8(%a1)
 beq.s .Ldead
 cmpi.w #80,%d3
 blo.w .Lagain
 subi.l #131072,%d2
.Ldead:
 subi.l #130816,%d2
 lsr.l #8,%d2
 lsr.l #1,%d2
 muls.w %d5,%d0
 muls.w %d4,%d1
 sub.l %d1,%d0
 movea.l %d0,%a2
 bpl.s .Lpositive
 neg.l %d0
.Lpositive:
 addi.l #256,%d0
 lsr.l #8,%d0
 lsr.l #1,%d0
 move.w %d3,%d1
 addi.w #64,%d1
 lsl.w #3,%d1
 cmp.w %d1,%d0
 bhi.w .Lagain
 mulu.w #219,%d0
 move.l %d2,%d1
 lsr.l #1,%d1
 add.l %d1,%d0
 divu.w %d2,%d0
 cmpa.l #0,%a2
 bge.s .Lright
 neg.w %d0
.Lright:
 addi.w #160,%d0
 cmpi.w #-160,%d0
 blt.w .Lagain
 cmpi.w #480,%d0
 bge.w .Lagain
 move.w %d0,%d1
 bsr.s .Ltest
 bls.s .Lkeep
 cmpa.l #0x100000,%a1
 blo.w .Lagain
 move.w %d0,%d1
 subi.w #26,%d1
 bsr.s .Ltest
 bls.s .Lkeep
 move.w %d0,%d1
 addi.w #26,%d1
 bsr.s .Ltest
 bhi.w .Lagain
.Lkeep:
 lea 56(%a3),%a2
.Linsert:
 cmpa.l %a3,%a2
 beq.s .Lplace
 cmp.w -8(%a2),%d3
 bhs.s .Lplace
 move.l -8(%a2),(%a2)
 move.w -4(%a2),4(%a2)
 subq.l #8,%a2
 bra.s .Linsert
.Lplace:
 move.w %d3,(%a2)
 move.w %d0,2(%a2)
 move.w %a1,%d0
 tst.w %d0
 bmi.s .Lindex
 subi.w #0x1000,%d0
 bra.s .Lstore
.Lindex:
 subi.w #0xb200,%d0
.Lstore:
 move.w %d0,4(%a2)
 bra.w .Lagain
.Ltest:
 tst.w %d1
 bpl.s .Lclip
 moveq #0,%d1
.Lclip:
 cmpi.w #319,%d1
 ble.s .Ldepth
 move.w #319,%d1
.Ldepth:
 moveq #0,%d2
 move.b (%a4,%d1.w),%d2
 lsl.w #3,%d2
 cmp.w (%a5,%d2.w),%d3
 rts
.Lreturn:
 movem.l (%sp)+,%d2-%d7/%a2-%a6
 rts

| Rayon Q8 de 100. Le joueur déjà au contact doit pouvoir s'éloigner.
.global ir68_blocked
ir68_blocked:
 movem.l %d2-%d7,-(%sp)
 move.w 30(%sp),%d4
 move.w 34(%sp),%d5
 movea.l #0x10c200,%a0
 move.w 0x100254,%d7
 beq.s 4f
 subq.w #1,%d7
1:
 move.w (%a0),%d0
 sub.w %d4,%d0
 move.w %d0,%d2
 addi.w #99,%d2
 cmpi.w #198,%d2
 bhi.s 3f
 move.w 2(%a0),%d1
 sub.w %d5,%d1
 move.w %d1,%d2
 addi.w #99,%d2
 cmpi.w #198,%d2
 bhi.s 3f
 tst.w 8(%a0)
 beq.s 3f
 muls.w %d0,%d0
 muls.w %d1,%d1
 add.l %d1,%d0
 cmpi.l #10000,%d0
 bhs.s 3f
 move.w (%a0),%d2
 sub.w 0x100214,%d2
 move.w 2(%a0),%d3
 sub.w 0x100216,%d3
 muls.w %d2,%d2
 muls.w %d3,%d3
 add.l %d3,%d2
 cmp.l %d2,%d0
 blo.s 5f
3:
 lea 32(%a0),%a0
 dbra %d7,1b
4:
 moveq #0,%d0
 bra.s 6f
5:
 moveq #1,%d0
6:
 movem.l (%sp)+,%d2-%d7
 rts


| Budget SCB3. Arguments contrôle, nombre, x, pas Q8, largeur.
| Les bandes hors écran ne consomment aucune ligne.
 .global ir68_begin_spans, ir68_book
ir68_begin_spans:
 moveq #0,%d0
 lea 0x100800,%a0
 .rept 32
 move.l %d0,(%a0)+
 .endr
 move.w %d0,0x100a80
 rts
ir68_book:
 movem.l %d2-%d7,-(%sp)
 move.w 34(%sp),%d2
 move.w 38(%sp),%d3
 bmi.s .Lcount
 add.w 46(%sp),%d3
 cmpi.w #320,%d3
 bls.s .Lvertical
 move.w 38(%sp),%d3
.Lcount:
 move.w 42(%sp),%d4
 move.w %d2,%d5
 subq.w #1,%d5
 move.w #128,%d6
.Lcountnext:
 cmpi.w #320,%d3
 bge.s .Ldiscount
 add.w %d4,%d6
 move.w %d6,%d7
 lsr.w #8,%d7
 andi.w #255,%d6
 add.w %d7,%d3
 bgt.s .Lcountok
.Ldiscount:
 subq.w #1,%d2
.Lcountok:
 dbra %d5,.Lcountnext
 tst.w %d2
 beq.w .Lreject
.Lvertical:
 move.w 30(%sp),%d1
 move.w %d1,%d0
 lsr.w #7,%d0
 neg.w %d0
 addi.w #248,%d0
 andi.w #511,%d0
 subi.w #256,%d0
 cmpi.w #184,%d0
 bge.w .Lreject
 andi.w #63,%d1
 lsl.w #4,%d1
 add.w %d0,%d1
 ble.w .Lreject
 lea 0x100a80,%a1
 lea 2(%a1),%a0
 move.w %d2,%d3
 move.w %d2,%d4
 move.w (%a1),%d5
 beq.s .Lcheck
.Loverlap:
 cmp.w (%a0),%d1
 ble.s .Lskip
 cmp.w 2(%a0),%d0
 bge.s .Lskip
 cmpi.w #92,(%a0)
 bge.s .Llow
 add.w 4(%a0),%d3
.Llow:
 cmpi.w #92,2(%a0)
 ble.s .Lskip
 add.w 4(%a0),%d4
.Lskip:
 addq.l #6,%a0
 subq.w #1,%d5
 bne.s .Loverlap
.Lcheck:
 cmpi.w #92,%d0
 bge.s .Llower
 cmpi.w #32,%d3
 bhi.s .Lreject
.Llower:
 cmpi.w #92,%d1
 ble.s .Laccept
 cmpi.w #32,%d4
 bhi.s .Lreject
.Laccept:
 move.w %d0,(%a0)+
 move.w %d1,(%a0)+
 move.w %d2,(%a0)
 addq.w #1,(%a1)
 moveq #1,%d0
 bra.s .Ldone
.Lreject:
 moveq #0,%d0
.Ldone:
 movem.l (%sp)+,%d2-%d7
 rts

| Publier une surface ou un objet debout. Le pas est en Q8.
| Même rayon d'occultation que pour la projection de chute en Rust.
| 50 slot,54 dest,58 x,62 pas,66 n,70 z,74 contrôle,78 zoom,
| 82 lignes (0 = liste de 16 tuiles),84 source,90 palette.
 .global ir68_emit
ir68_emit:
 movem.l %d2-%d7/%a2-%a6,-(%sp)
 lea 0x3c0000,%a0
 lea 2(%a0),%a1
 movea.l 52(%sp),%a2
 movea.l 84(%sp),%a3
 lea 0x100600,%a4
 lea 0x4b000,%a5
 lea 0x100940,%a6
 move.w #128,%d0
 move.w 58(%sp),%d1
 move.w 90(%sp),%d2
 move.w 70(%sp),%d3
 move.w 50(%sp),%d4
 move.w 66(%sp),%d5
 subq.w #1,%d5
.Lstrand:
 cmpi.w #320,%d1
 bge.w .Lend
 add.w 62(%sp),%d0
 move.w %d0,%d6
 andi.w #255,%d0
 lsr.w #8,%d6
 beq.w .Lhidden
 move.w %d6,%d7
 add.w %d1,%d7
 ble.w .Lhidden
 move.w %d6,%d7
 lsr.w #1,%d7
 add.w %d1,%d7
 bpl.s 1f
 moveq #0,%d7
1:
 cmpi.w #319,%d7
 bls.s 2f
 move.w #319,%d7
2:
 move.b (%a5,%d7.w),%d7
 andi.w #255,%d7
 lsl.w #3,%d7
 cmp.w (%a4,%d7.w),%d3
 bhi.w .Lhidden
 move.w %d4,%d7
 ori.w #0x8000,%d7
 move.w %d7,(%a0)
 move.w %d6,%d7
 subq.w #1,%d7
 lsl.w #8,%d7
 or.w 78(%sp),%d7
 move.w %d7,(%a1)
 move.w %d4,%d7
 ori.w #0x8400,%d7
 move.w %d7,(%a0)
 move.w %d1,%d7
 lsl.w #7,%d7
 move.w %d7,(%a1)
 move.w %d4,%d7
 lsl.w #6,%d7
 move.w %d7,(%a0)
 move.w 74(%sp),(%a2)
 move.w 82(%sp),%d7
 bne.s .Lsurface
 .rept 16
 move.w (%a3)+,(%a1)
 move.w %d2,(%a1)
 .endr
 bra.w .Lnext
.Lsurface:
 cmpi.w #16,%d7
 beq.s .Llong
 cmpi.w #8,%d7
 beq.s .Lmedium
 cmpi.b #8,(%a6,%d4.w)
 bne.s .Lshort
 move.b #4,(%a6,%d4.w)
 move.w %a3,%d7
 .rept 4
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
 .rept 4
 move.w #16999,(%a1)
 nop
 move.w #0,(%a1)
 nop
 .endr
 bra.w .Ladvance
.Lshort:
 move.w %a3,%d7
 bra.w .Lrows4
.Lmedium:
 move.b #8,(%a6,%d4.w)
 move.w %a3,%d7
 bra.s .Lrows8
.Llong:
 move.w %a3,%d7
 .rept 8
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
.Lrows8:
 .rept 4
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
.Lrows4:
 .rept 4
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
 bra.s .Ladvance
.Lhidden:
 tst.w 82(%sp)
 bne.s .Ladvance
 lea 32(%a3),%a3
 bra.s .Lnext
.Ladvance:
 adda.w 82(%sp),%a3
.Lnext:
 addq.w #1,%d4
 addq.l #2,%a2
 add.w %d6,%d1
 dbra %d5,.Lstrand
.Lend:
 movem.l (%sp)+,%d2-%d7/%a2-%a6
 rts
