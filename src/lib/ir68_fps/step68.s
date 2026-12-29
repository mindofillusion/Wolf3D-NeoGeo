| Rejet rapide commun aux choix de pas. ABI C, paramètres sur 32 bits.
| Aucun appel Rust si la destination est déjà réservée.
 .text
 .global ir68_try_step
ir68_try_step:
 movea.l 4(%sp),%a0
 move.w 10(%sp),%d1
 cmpi.w #7,%d1
 bhi.s 2f
 add.w %d1,%d1
 move.w 16(%a0),%d0
 add.w 1f(%pc,%d1.w),%d0
 cmpi.w #65,%d0
 blo.s 2f
 cmpi.w #4031,%d0
 bhs.s 2f
 lea 0x10b200,%a0
 tst.b (%a0,%d0.w)
 bne.s 2f
 jmp ir68_choose_free
1:
 .word 1,65,64,63,-1,-65,-64,-63
2:
 moveq #0,%d0
 rts
