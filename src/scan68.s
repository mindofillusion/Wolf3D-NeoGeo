| Listes de candidats pour les tableaux d'acteurs IR68, x et y Q8.
| Aucun objet n'est tronqué. Conserver l'ordre des indices et les égalités.
 .text
 .global ir68_candidates
ir68_candidates:
 | La vue intercalaire ne traite ni l'IA ni le tir.
 tst.w 0x100300
 bne.w .Lcamera_only
 movem.l %d2-%d7/%a2-%a4,-(%sp)
 movea.l #0x10c200,%a0
 movea.l #0x101000,%a1
 movea.l #0x101200,%a2
 movea.l #0x101400,%a3
 movea.l #0x100c00,%a4
 move.w 0x100308,%d4
 move.w 0x10030a,%d5
 sub.w #4150,%d4
 sub.w #4150,%d5
 move.w #8300,%d6
 move.w 0x100254,%d7
 beq.s 5f
 subq.w #1,%d7
1:
 move.w (%a0),%d0
 sub.w %d4,%d0
 cmp.w %d6,%d0
 bhi.s 4f
 move.w 2(%a0),%d1
 sub.w %d5,%d1
 cmp.w %d6,%d1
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
 move.w %a3,0x10032e
 movem.l (%sp)+,%d2-%d7/%a2-%a4
 rts

 .Lcamera_only:
 movem.l %d2-%d4,-(%sp)
 movea.l #0x10c200,%a0
 movea.l #0x101000,%a1
 move.w 0x100308,%d2
 move.w 0x10030a,%d3
 sub.w #4150,%d2
 sub.w #4150,%d3
 move.w #8300,%d1
 move.w 0x100254,%d4
 beq.s 3f
 subq.w #1,%d4
1:
 move.w (%a0),%d0
 sub.w %d2,%d0
 cmp.w %d1,%d0
 bhi.s 2f
 move.w 2(%a0),%d0
 sub.w %d3,%d0
 cmp.w %d1,%d0
 bhi.s 2f
 move.w %a0,(%a1)+
2:
 lea 32(%a0),%a0
 dbra %d4,1b
3:
 clr.w (%a1)
 movem.l (%sp)+,%d2-%d4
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
 moveq #16,%d0
 swap %d0
 move.w (%a2)+,%d0
 beq.s 5f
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
 cmpi.w #0x1420,0x10032e
 bhi.s 7f
 tst.w 18(%a0)
 beq.s .Lthink
7:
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
 cmpi.w #0x1420,0x10032e
 bls.s .Lsegment
 lea 0x100358,%a0
 move.b 6(%sp),%d0
 cmp.b (%a0),%d0
 blo.s .Lsegment
 cmp.b 1(%a0),%d0
 bhs.s .Lsegment
 move.b 10(%sp),%d0
 cmp.b 2(%a0),%d0
 blo.s .Lsegment
 cmp.b 3(%a0),%d0
 bhs.s .Lsegment
 move.b 14(%sp),%d0
 cmp.b (%a0),%d0
 blo.s .Lsegment
 cmp.b 1(%a0),%d0
 bhs.s .Lsegment
 move.b 18(%sp),%d0
 cmp.b 2(%a0),%d0
 blo.s .Lsegment
 cmp.b 3(%a0),%d0
 bhs.s .Lsegment
 moveq #1,%d0
 rts
.Lsegment:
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
 bne.s .LclearX
 | Au coin exact, les deux faces de départ doivent être libres.
 | Conserver le test de phase Rust en présence de porte.
 tst.b (%a0,%d5.w)
 bne.s 10f
.LclearX:
 move.b (%a0,%d4.w),%d7
 bne.s .Lobstacle
 adda.l %a2,%a0
 add.l %d3,%d0
 dbra %d6,7b
 bra.s 10f
8:
 move.b (%a0,%d5.w),%d7
 bne.s .Lobstacle
 adda.l %a3,%a0
 add.l %d2,%d1
 dbra %d6,7b
 bra.s 10f
9:
 moveq #1,%d0
 bra.s 11f
.Lobstacle:
 | Un mur plein termine immédiatement le test. La phase d'une porte
 | et les intersections exactes aux angles restent calculées par Rust.
 cmpi.b #10,%d7
 beq.s 10f
 cmpi.b #12,%d7
 beq.s 10f
 cmpi.b #56,%d7
 beq.s 10f
 moveq #-1,%d0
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
 cmpi.w #16,%d0
 blo.s .LcloseActor
 tst.w 18(%a0)
 bne.s .LcloseActor
 jmp ir68_think
.LcloseActor:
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
 tst.w 18(%a0)
 bne.s .LwalkNow
 jmp ir68_move_free
.LwalkNow:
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
| Au repos de la caméra, deux poses du même déplacement validé.
| 120 couples X/Y maximum après le journal de la grille.
 .global ir68_snapshot
ir68_snapshot:
 move.w 0x100254,%d0
 beq.s 2f
 subq.w #1,%d0
 lea 0x10c200,%a0
 lea 0x101a00,%a1
1:
 move.l (%a0),(%a1)+
 lea 32(%a0),%a0
 dbra %d0,1b
2:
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
 lea 0x102007,%a2
.Lseen:
 move.w -(%a1),%d1
 cmp.w 0x100324,%d1
 beq.s 2f
 | Une case proche enregistrée pour un éventuel dépôt reste invisible
 | tant qu'aucun objet réel ne s'y trouve.
 move.w %d1,%d2
 lsl.w #3,%d2
 tst.b (%a2,%d2.w)
 beq.s 2f
 ori.w #4096,%d1
 move.w %d1,-(%a0)
2:
 subq.w #2,%d0
 bne.s .Lseen
.Lnoseen:
 movea.l #0x100900,%a3
 move.w #4096,%d0
 .irp k,0,8,16,24,32,40,48,56,64
 move.w %d0,\k(%a3)
 .endr
 move.l %a3,-(%sp)
 movea.l #0x4b400,%a4
 movea.l #0x100600,%a5
 movea.l #0x11400,%a6
 move.w 0x10030c,%d0
 lsl.w #2,%d0
 move.w (%a6,%d0.w),%d4
 move.w 2(%a6,%d0.w),%d5
 move.w 0x10023c,%d6
 move.w 0x10023e,%d7
 move.w 0x100308,%d0
 sub.w %d6,%d0
 muls.w %d4,%d0
 move.w 0x10030a,%d1
 sub.w %d7,%d1
 muls.w %d5,%d1
 add.l %d1,%d0
 movea.l %d0,%a6
 | Dernière profondeur retenue, avant arrondi Q20 vers Q8.
 move.l #16775168,72(%a3)
 move.w #6240,76(%a3)
 move.w 0x100304,78(%a3)
.Lagain:
 moveq #16,%d0
 swap %d0
 move.w (%a0)+,%d0
 bmi.s .Lmobile
 beq.w .Lreturn
 movea.w %d0,%a1
 move.w %d0,%d1
 andi.w #63,%d0
 lsl.w #8,%d0
 addi.w #128,%d0
 andi.w #4032,%d1
 lsl.w #2,%d1
 addi.w #128,%d1
 bra.s .Lpoint
.Ldiscard:
 bra.s .Lagain
.Lmobile:
 movea.l %d0,%a1
 move.w (%a1),%d0
 move.w 2(%a1),%d1
 tst.w 78(%a3)
 bne.s .Laverage
 sub.w %d6,%d0
 sub.w %d7,%d1
 move.w 76(%a3),%d2
 cmp.w %d2,%d0
 bgt.s .Ldiscard
 cmp.w %d2,%d1
 bgt.s .Ldiscard
 neg.w %d2
 cmp.w %d2,%d0
 blt.s .Ldiscard
 cmp.w %d2,%d1
 blt.s .Ldiscard
 bra.s .Ldot
.Laverage:
 move.w %a1,%d2
 sub.w #0xc200,%d2
 lsr.w #3,%d2
 lea 0x101a00,%a2
 add.w (%a2,%d2.w),%d0
 add.w 2(%a2,%d2.w),%d1
 lsr.w #1,%d0
 lsr.w #1,%d1
.Lpoint:
 sub.w %d6,%d0
 sub.w %d7,%d1
.Ldot:
 move.w %d0,%d2
 muls.w %d4,%d2
 move.w %d1,%d3
 muls.w %d5,%d3
 add.l %d3,%d2
 cmp.l %a6,%d2
 ble.s .Ldiscard
 cmp.l 72(%a3),%d2
 bhs.s .Ldiscard
 move.l %d2,%d3
 addi.l #2048,%d3
 swap %d3
 rol.l #4,%d3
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
 | Ecarter avant division les mobiles dont même le bord reste hors champ.
 | Unités Q11. 3/4 > 160/219. Demi-largeur des SS vivants <= 16
 | texels sur 64, autres silhouettes <= 32. Marge pour les arrondis.
 | La géométrie des surfaces au sol conserve le test complet.
 move.l %d2,%d1
 lsr.l #2,%d1
 sub.l %d2,%d1
 add.l %d0,%d1
 cmpi.l #536,%d1
 ble.s .Lproject
 cmpa.l #0x100000,%a1
 blo.s .Lwide
 tst.w 8(%a1)
 beq.s .Lwide
 cmpi.w #2,14(%a1)
 beq.w .Lagain
 cmpi.l #1068,%d1
 bgt.w .Lagain
 bra.s .Lproject
.Lwide:
 move.w %d3,%d1
 addi.w #64,%d1
 lsl.w #3,%d1
 cmp.w %d1,%d0
 bhi.w .Lagain
.Lproject:
 mulu.w #219,%d0
 move.l %d2,%d1
 lsr.l #1,%d1
 add.l %d1,%d0
 divu.w %d2,%d0
 | Pour un SS mobile en bord de champ, la largeur maximale se
 | déduit du même facteur que dans upright. Arrondir vers le haut
 | la demi-largeur pour inclure le dernier pixel du bord gauche.
 cmpi.w #160,%d0
 bls.s .Lside
 cmpa.l #0x100000,%a1
 blo.s .Lside
 cmpi.w #2,14(%a1)
 bne.s .Lside
 tst.w 8(%a1)
 beq.s .Lside
 move.w %d3,%d1
 lsl.w #3,%d1
 move.l %a1,-(%sp)
 movea.l #0x71e04,%a1
 move.w (%a1,%d1.w),%d1
 movea.l (%sp)+,%a1
 addi.w #24,%d1
 lsr.w #5,%d1
 addi.w #160,%d1
 cmp.w %d1,%d0
 bhs.w .Lagain
.Lside:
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
 bsr.w .Ltest
 bls.s .Lkeep
 cmpa.l #0x100000,%a1
 blo.w .Lagain
 move.w %d0,%d1
 subi.w #26,%d1
 bsr.w .Ltest
 bls.s .Lkeep
 move.w %d0,%d1
 addi.w #26,%d1
 bsr.w .Ltest
 bhi.w .Lagain
.Lkeep:
 | Le sommet courant évite de décaler les sentinelles à chaque insertion.
 movea.l (%sp),%a2
 cmpa.l #0x100940,%a2
 bhs.s .Linsert
 addq.l #8,(%sp)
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
 bmi.s .Lindex
 subi.w #0x1000,%d0
 bra.s .Lstore
.Lindex:
 subi.w #0xb200,%d0
.Lstore:
 move.w %d0,4(%a2)
 | L'insertion peut modifier le neuvième rang, jamais l'ordre des ex æquo.
 | Le seuil de rejet reste inchangé tant que la liste n'est pas pleine.
 cmpi.w #4096,64(%a3)
 beq.w .Lagain
 moveq #0,%d0
 move.w 64(%a3),%d0
 move.w %d0,%d1
 lsr.w #1,%d1
 add.w %d0,%d1
 addi.w #96,%d1
 move.w %d1,76(%a3)
 swap %d0
 lsr.l #4,%d0
 subi.l #2048,%d0
 move.l %d0,72(%a3)
 bra.w .Lagain
.Ltest:
 add.w %d1,%d1
 move.w (%a4,%d1.w),%d2
 cmp.w (%a5,%d2.w),%d3
 rts
.Lreturn:
 addq.l #4,%sp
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
 | 100a00..100a7f est réservé à la hauteur précédente des objets.
 move.l %d0,0x1009f2
 move.w %d0,0x100a80
 move.w %d0,0x100350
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
 | P42. Les deux pages réservent au plus 64 bandes d'objets.
 | Si les 32 murs centraux font au plus trois rangées, ils sont
 | terminés à la ligne 122, y compris pendant la chute. En dessous,
 | même 64 bandes d'objets + les 32 murs restants tiennent sur 96.
 | Tester une fois par page, uniquement lorsqu'une surface en profite.
 cmpi.w #122,%d0
 blo.s .Lnormal
 tst.w 0x1009f4
 bmi.w .Lfree
 bne.s .Lnormal
 lea 0x10044c,%a0
 moveq #0,%d6
 .rept 32
 or.w (%a0)+,%d6
 .endr
 move.w #1,0x1009f4
 andi.w #60,%d6
 bne.s .Lnormal
 neg.w 0x1009f4
 bra.w .Lfree
.Lnormal:
 lea 0x100a80,%a1
 lea 2(%a1),%a0
 move.w %d2,%d3
 move.w %d2,%d4
 | Tant que le total des bandes est inférieur ou égal à 32, le
 | chevauchement le plus défavorable est déjà couvert.
 move.w 0x1009f2,%d5
 add.w %d2,%d5
 cmpi.w #32,%d5
 bhi.s .Lfull
 move.w (%a1),%d5
 add.w %d5,%d5
 adda.w %d5,%a0
 add.w %d5,%d5
 adda.w %d5,%a0
 bra.s .Laccept
.Lfull:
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
 add.w %d2,0x1009f2
 move.w %d0,(%a0)+
 move.w %d1,(%a0)+
 move.w %d2,(%a0)
 addq.w #1,(%a1)
.Lfree:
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
| Le même émetteur produit deux boucles sans branche de sélection par bande.
| La boucle directe maintient la cadence des scènes peu chargées.
.macro emit_bands dense
 movem.l %d2-%d7/%a2-%a6,-(%sp)
 lea 0x3c0000,%a0
 lea 2(%a0),%a1
 movea.l 52(%sp),%a2
 movea.l 84(%sp),%a3
 lea 0x100600,%a4
.if \dense
 lea 0x4b400,%a5
.else
 lea 0x4b000,%a5
.endif
 move.w #128,%d0
 move.w 58(%sp),%d1
 move.w 90(%sp),%d2
 move.w 70(%sp),%d3
.if \dense
 | Le mot haut du pas X vaut 1 si la hauteur est entièrement couverte.
 moveq #0,%d4
 tst.w 60(%sp)
 beq.s 4f
 moveq #-1,%d4
4:
.endif
 move.w 50(%sp),%d4
 move.w 66(%sp),%d5
 subq.w #1,%d5
 | Avancer le cache en même temps que le numéro de bande,
 | y compris pour les bandes cachées. Aucun groupe ne change de page.
 move.w %d4,%d7
 andi.w #63,%d7
 add.w %d7,%d7
 lea 0x10b030,%a6
 cmpi.w #256,%d4
 blo.s 7f
 lea 0x101e30,%a6
7:
 adda.w %d7,%a6
 add.w %d7,%d7
 adda.w %d7,%a6
.if \dense
 ori.w #0x8000,%d4
.endif
.L\@_strand:
 cmpi.w #320,%d1
 bge.w .L\@_end
 add.w 62(%sp),%d0
 move.w %d0,%d6
 andi.w #255,%d0
 lsr.w #8,%d6
 beq.w .L\@_hidden
 tst.w %d1
 bpl.s 8f
 move.w %d6,%d7
 add.w %d1,%d7
 ble.w .L\@_hidden
8:
 move.w %d6,%d7
 lsr.w #1,%d7
 add.w %d1,%d7
.if \dense
 add.w %d7,%d7
 move.w (%a5,%d7.w),%d7
.else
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
.endif
 cmp.w (%a4,%d7.w),%d3
 bhi.w .L\@_hidden
.if \dense
 tst.l %d4
 bmi.w .L\@_covered
.L\@_paint:
 move.w %d4,(%a0)
.else
 move.w %d4,%d7
 ori.w #0x8000,%d7
 move.w %d7,(%a0)
.endif
 move.w %d6,%d7
 subq.w #1,%d7
 lsl.w #8,%d7
 or.w 78(%sp),%d7
 move.w %d7,(%a1)
 move.w %d4,%d7
.if \dense
 ori.w #0x400,%d7
.else
 ori.w #0x8400,%d7
.endif
 move.w %d7,(%a0)
 move.w %d1,%d7
 lsl.w #7,%d7
 move.w %d7,(%a1)
 move.w %d4,%d7
 lsl.w #6,%d7
 move.w %d7,(%a0)
 move.w 74(%sp),(%a2)
 | Le contrôleur relit la même colonne tant que la source,
 | le format et la palette restent tous trois identiques.
 move.w 82(%sp),%d7
.if \dense
 bne.w .L\@_checkSurface
.else
 bne.s .L\@_checkSurface
.endif
 cmpa.l (%a6),%a3
.if \dense
 bne.s .L\@_diffTile
.else
 bne.s .L\@_updateTile
.endif
 cmp.w 4(%a6),%d2
 bne.s .L\@_updateTile
 lea 32(%a3),%a3
.if \dense
 bra.w .L\@_next
.L\@_diffTile:
 tst.w (%a6)
 ble.s .L\@_updateTile
 cmp.w 4(%a6),%d2
 bne.s .L\@_updateTile
 move.l %a3,(%a6)
 move.w #2,4(%a0)
 .rept 16
 move.w (%a3)+,(%a1)
 .endr
 move.w #1,4(%a0)
.endif
 bra.w .L\@_next
.L\@_updateTile:
 move.l %a3,(%a6)
 move.w %d2,4(%a6)
 .rept 16
 move.w (%a3)+,(%a1)
 | Même port. Le déplacement impose 12 cycles au lieu de 8.
 move.w %d2,2(%a0)
 .endr
 bra.w .L\@_next
.L\@_checkSurface:
 | Adresse de ROM >= 0x80000 pour un objet debout. Une surface
 | utilise le mot de poids fort inversé pour coder la hauteur.
 not.w %d7
 cmp.w (%a6),%d7
 bne.s .L\@_updateSurface
 cmpa.w 2(%a6),%a3
 bne.s .L\@_updateSurface
 cmp.w 4(%a6),%d2
 beq.w .L\@_advance
.L\@_updateSurface:
 move.w %d7,(%a6)
 move.w %a3,2(%a6)
 move.w %d2,4(%a6)
 not.w %d7
.if \dense
 lea 0x108940,%a5
.else
 lea 0x100940,%a5
.endif
.L\@_surface:
 cmpi.w #16,%d7
 beq.s .L\@_long
 cmpi.w #8,%d7
 beq.s .L\@_medium
 cmpi.b #8,(%a5,%d4.w)
 bne.s .L\@_short
 move.b #4,(%a5,%d4.w)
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
 bra.w .L\@_restore
.L\@_short:
 move.w %a3,%d7
 bra.w .L\@_rows4
.L\@_medium:
 move.b #8,(%a5,%d4.w)
 move.w %a3,%d7
 bra.s .L\@_rows8
.L\@_long:
 move.w %a3,%d7
 .rept 8
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
.L\@_rows8:
 .rept 4
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
.L\@_rows4:
 .rept 4
 move.w %d7,(%a1)
 addq.w #1,%d7
 move.w %d2,(%a1)
 nop
 .endr
 | Toutes les surfaces doivent restaurer la table des rayons.
.L\@_restore:
.if \dense
 lea 0x4b400,%a5
.else
 lea 0x4b000,%a5
.endif
 bra.s .L\@_advance
.if \dense
.L\@_covered:
 | Jamais d'occultation partielle. Les deux limites sont exclusives à droite.
 cmp.w 0x100352,%d1
 blt.w .L\@_paint
 move.w %d1,%d7
 add.w %d6,%d7
 cmp.w 0x100354,%d7
 bgt.w .L\@_paint
 | Conserver la réservation de tête comme si elle avait été peinte.
 cmpa.l 52(%sp),%a2
 bne.s .L\@_hidden
 move.w #1,48(%sp)
.endif
.L\@_hidden:
 tst.w 82(%sp)
 bne.s .L\@_advance
 lea 32(%a3),%a3
 bra.s .L\@_next
.L\@_advance:
 adda.w 82(%sp),%a3
.L\@_next:
 addq.l #6,%a6
 addq.w #1,%d4
 addq.l #2,%a2
 add.w %d6,%d1
 dbra %d5,.L\@_strand
.L\@_end:
 movem.l (%sp)+,%d2-%d7/%a2-%a6
 | Seule la tête du groupe touche le groupe suivant. Une bande
 | coupée à gauche laisse un mot nul dans le tampon de cette page.
 | Renvoyer exactement 0 ou 1 sur 32 bits, jamais le masque SEQ.
 movea.l 8(%sp),%a0
 moveq #0,%d0
.if \dense
 tst.w 4(%sp)
 bne.s .L\@_occupied
.endif
 tst.w (%a0)
 bne.s .L\@_occupied
 moveq #1,%d0
.L\@_occupied:
 rts

| Deux banques de sept et six entrées de 560 octets. Les 64 intersections et jusqu'à 20 cellules
| visibles, sans aucune image. Dépassement = ignorer la mise en cache.
| Principales après AREA, les positions et REACH (128 octets). Intermédiaires dans
| 10a310..10b02f, après les 512 octets des marques compactes.
.endm
ir68_emit_small:
 emit_bands 0
ir68_emit:
 cmpi.w #0x1420,0x10032e
 bls.w ir68_emit_small
 emit_bands 1

 .global ir68_store,ir68_recall
ir68_recall:
 | P44. Les angles multiples de 4 vont toujours dans les sept entrées
 | principales et les demi-angles dans les six autres, quel que soit
 | l'ordre de présentation en combat.
 lea 0x10e200,%a0
 move.w 0x100314,%d0
 btst #1,0x10030d
 beq.s 9f
 lea 0x10a310,%a0
 move.w 0x10031a,%d0
9:
 tst.w %d0
 beq.s .Lempty
 subq.w #1,%d0
 move.l 4(%sp),%d1
.Lfind:
 cmp.l (%a0),%d1
 bne.s .Lother
 move.w 10(%sp),%d1
 cmp.w 4(%a0),%d1
 beq.s .Lfound
 move.l 4(%sp),%d1
.Lother:
 lea 560(%a0),%a0
 cmpa.l #0x10ecf0,%a0
 bne.s .Lmore
 lea 0x101c00,%a0
 bra.s .LcountPose
.Lmore:
 cmpa.l #0x101e30,%a0
 bne.s .LcountPose
 lea 0x100c80,%a0
.LcountPose:
 dbra %d0,.Lfind
.Lempty:
 moveq #0,%d0
 rts
.Lfound:
 addq.l #6,%a0
 lea 0x10a000,%a1
 move.w (%a0)+,%d0
 move.w %d0,(%a1)+
 beq.s 2f
 subq.w #1,%d0
1:
 move.w (%a0)+,%d1
 move.w %d1,(%a1)+
 | Le rappel restitue une liste complète. Pas de nouveau rayon
 | avant la prochaine remise à zéro, donc aucune marque à remettre.
 dbra %d0,1b
2:
 lea 0x100600,%a1
 bra.w .Ltransfer
ir68_store:
 move.w 0x10a000,%d1
 cmpi.w #20,%d1
 bhi.w .Lskipcache
 lea 0x100314,%a0
 lea 0x10e200,%a1
 btst #1,0x10030d
 beq.s 8f
 lea 0x10031a,%a0
 lea 0x10a310,%a1
8:
 move.w (%a0),%d0
 cmpi.w #6,%d0
 blo.s 6f
 btst #1,0x10030d
 bne.s 1f
 cmpi.w #7,%d0
 bhs.s 1f
6:
 addq.w #1,(%a0)
 clr.w 2(%a0)
 bra.s 3f
1:
 move.w 2(%a0),%d0
 addq.w #1,2(%a0)
 cmpi.w #6,%d0
 beq.s 5f
 cmpi.w #5,%d0
 bne.s 3f
 btst #1,0x10030d
 beq.s 3f
 clr.w 2(%a0)
3:
 cmpi.w #6,%d0
 bne.s 6f
5:
 clr.w 2(%a0)
 lea 0x100c80,%a1
 bra.s 4f
6:
 cmpi.w #5,%d0
 bne.s 7f
 btst #1,0x10030d
 bne.s 7f
 lea 0x101c00,%a1
 bra.s 4f
7:
 mulu.w #560,%d0
 adda.w %d0,%a1
4:
 move.l 4(%sp),(%a1)+
 move.w 10(%sp),(%a1)+
 lea 0x10a000,%a0
5:
 move.w (%a0)+,(%a1)+
 dbra %d1,5b
 lea 0x100600,%a0
.Ltransfer:
 moveq #7,%d0
6:
 .rept 16
 move.l (%a0)+,(%a1)+
 .endr
 dbra %d0,6b
 moveq #1,%d0
.Lskipcache:
 rts

| Réservation temporaire des neuf indicateurs de présence. Conserver
| la valeur exacte, même pour une case déjà occupée. Aucun appel de
| simulation entre la pose et la restauration des indicateurs.
 .global ir68_tag,ir68_untag,ir68_tracked
| Trois cases centrales, deux ailes de trois et deux extrémités de deux.
| Une seule liste tournée avec la caméra pour marquer, restaurer et valider.
.macro fan dx,dy
 .word (\dx),2*(\dx),3*(\dx)
 .irp side,1,-1
 .word 2*(\dx)+\side*(\dy),3*(\dx)+\side*(\dy),4*(\dx)+\side*(\dy)
 .word 5*(\dx)+2*\side*(\dy),6*(\dx)+2*\side*(\dy)
 .endr
 .space 6
.endm
.Lfan:
 fan 8,512
 fan 512,-8
 fan -8,-512
 fan -512,8
.macro stencil
 move.w 0x10031e,%d0
 lsr.w #7,%d0
 andi.w #96,%d0
 lea .Lfan(%pc),%a1
 adda.w %d0,%a1
.endm
ir68_tracked:
 stencil
 move.w 6(%sp),%d1
 .rept 13
 cmp.w (%a1)+,%d1
 beq.s 1f
 .endr
 moveq #0,%d0
 rts
1:
 moveq #1,%d0
 rts
ir68_tag:
 cmpi.w #16384,0x10031e
 bhs.w 1f
 movea.l 4(%sp),%a0
 lea 0x100330,%a1
 .irp k,0,8,16,512,520,528,1024,1032,1040
 move.b \k(%a0),(%a1)+
 move.b #1,\k(%a0)
 .endr
 rts
1:
 stencil
 movea.l 4(%sp),%a0
 .set tag_slot,0x100330
 .rept 13
 move.w (%a1)+,%d0
 move.b (%a0,%d0.w),tag_slot
 move.b #1,(%a0,%d0.w)
 .set tag_slot,tag_slot+1
 .endr
 rts
ir68_untag:
 cmpi.w #16384,0x10031e
 bhs.w 1f
 movea.l 4(%sp),%a0
 lea 0x100330,%a1
 .irp k,0,8,16,512,520,528,1024,1032,1040
 move.b (%a1)+,\k(%a0)
 .endr
 rts
1:
 stencil
 movea.l 4(%sp),%a0
 .set tag_slot,0x100330
 .rept 13
 move.w (%a1)+,%d0
 move.b tag_slot,(%a0,%d0.w)
 .set tag_slot,tag_slot+1
 .endr
 rts

| Même échéance que late() pendant la construction de la page intercalaire.
| Soustraction 16 bits, y compris au retour à zéro du compteur de balayages.
.global ir68_actor_late
ir68_actor_late:
 move.w 0x100200,%d0
 sub.w 0x100230,%d0
 cmpi.w #2,%d0
 bhi.w .Lexpired
 beq.s .Lsecond
 cmpi.w #3,0x100236
 blo.w .Lintime
 bra.s .Lraster
.Lsecond:
 cmpi.w #3,0x100236
 bhs.s .Lexpired
.Lraster:
 move.w 0x3c0006,%d1
 cmpi.w #0xf800,%d1
 bhs.w .Lintime
 cmpi.w #512,6(%sp)
 blo.s .LnearTime
 cmpi.w #60416,%d1
 blo.w .Lintime
 bra.s .Lexpired
.LnearTime:
 cmpi.w #58496,%d1
 blo.w .Lintime
.Lexpired:
 | Pas long, 17 actifs au plus. Les délais des murs restent inchangés.
 | La page demeure invisible avant validation et bascule par l'IRQ.
 cmpi.w #2,%d0
 bne.s .Lafter
 cmpi.w #2,0x100236
 bne.s .Lcancel
 cmpi.w #0x1422,0x10032e
 bhi.s .Lcancel
 cmpi.w #225,0x100328
 blo.s .Lallow
 cmpi.w #241,0x100328
 blo.s .Lcancel
.Lallow:
 move.w #1,0x10032a
 bra.s .Lintime
.Lafter:
 tst.w 0x10032a
 beq.s .LshortCheck
 move.w 0x3c0006,%d1
 cmpi.w #0xf800,%d1
 bhs.w .Lintime
 cmpi.w #38144,%d1
 blo.w .Lintime
.Lcancel:
 move.w #255,0x100300
 moveq #1,%d0
 rts
.Lintime:
 moveq #0,%d0
 rts

| Après une rotation, une reprise de marche peut arriver pendant la vue
| au repos. Sur un pas court seulement, accepter dix lignes de plus
| pour les objets distants avec au plus un acteur actif. Ne rien ajouter
| au chemin de reprise d'un pas long qui traverse le VBlank.
.LshortCheck:
 cmpi.w #1,%d0
 bne.s .Lcancel
 cmpi.w #512,6(%sp)
 blo.s .Lcancel
 cmpi.w #61696,%d1
 bhs.s .Lcancel
 cmpi.w #0x1402,0x10032e
 bhi.s .Lcancel
 move.w 0x100228,%d1
 andi.w #15,%d1
 bne.s .Lcancel
 move.w 0x10032c,%d1
 andi.w #12,%d1
 bne.s .Lintime
 bra.s .Lcancel

| Compteurs FIX. 0 à 655350, quotient garanti sur 16 bits.
| Une seule division donne le quotient et le chiffre courant.
 .global ir68_digits
ir68_digits:
 move.w 6(%sp),%d1
 move.l 8(%sp),%d0
 movea.w 14(%sp),%a1
 lea 0x3c0000,%a0
 move.l %d2,-(%sp)
1:
 divu.w #10,%d0
 move.l %d0,%d2
 swap %d2
 andi.l #65535,%d0
 add.w %d2,%d2
 addi.w #0x40de,%d2
2:
 move.w %d1,(%a0)
 move.w %d2,2(%a0)
 addq.w #1,%d1
 addq.w #1,%d2
 move.w %d1,(%a0)
 move.w %d2,2(%a0)
 subi.w #33,%d1
 subq.l #1,%a1
 cmpa.w #0,%a1
 beq.s 3f
 tst.l %d0
 bne.s 1b
 move.w #0x40dc,%d2
 bra.s 2b
3:
 move.l (%sp)+,%d2
 rts
