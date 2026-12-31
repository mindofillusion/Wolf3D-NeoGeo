    ; R31. Fond de scène en deux couleurs. L'IRQ2 change uniquement
    ; la couleur de fond et ne modifie aucun registre du port vidéo.
    cmpi.w #6,$10025e.l
    bhs.s .plain
    move.w $100204.l,$401ffe.l
    bra.s .sky_done
.plain:
    move.w $100206.l,$401ffe.l
.sky_done:
    ; Compteur de reprise du joueur, mot 44 de la zone Rust ($100210).
    ; RTE restaure les indicateurs. Aucun registre de travail utilisé.
    tst.w $100268.l
    beq.s .protection_done
    subq.w #1,$100268.l
.protection_done:
    ; Lire COIN1, COIN2 et START1 même si le calcul de l'image
    ; occupe plusieurs balayages. Une action simultanée vaut un lot.
    movem.l d0-d1,-(sp)
    ifd AES_HOME
    moveq #3,d0   ; contacts du monnayeur inactifs sur AES
    else
    moveq #0,d0
    move.b $320001.l,d0
    andi.w #3,d0
    endc
    btst #0,$380000.l
    beq.s .pressed
    ori.w #4,d0
.pressed:
    eori.w #7,d0
    move.w $100284.l,d1
    move.w d0,$100284.l
    not.w d1
    and.w d1,d0
    beq.s .coin_done
    ; Un START tenu depuis la chute ne paie pas le Continue.
    ; Une pièce reste comptée même pendant la chute.
    tst.w $10021c.l
    bne.s .credit
    tst.w $10025e.l
    beq.s .fall
    cmpi.w #4,$10025e.l
    bne.s .credit
.fall:
    andi.w #3,d0
    beq.s .coin_done
.credit:
    addq.w #1,$100282.l
.coin_done:
    movem.l (sp)+,d0-d1
    ; R32, sélection MVS réservée à l'accueil, à la démo et aux pages publiques.
    ; $10025e = mode, $1002d4 = démonstration automatique (mot 98).
    tst.b $10fd82.l
    bpl.s .io_done
    tst.w $1002d4.l
    bne.s .public
    cmpi.w #6,$10025e.l
    beq.s .public
    cmpi.w #7,$10025e.l
    beq.s .public
    cmpi.w #11,$10025e.l
    beq.s .public
    move.b #2,$10fdaf.l
    bra.s .io_done
.public:
    move.b #1,$10fdaf.l
    movem.l d0-d7/a0-a6,-(sp)
    jsr $c0044a.l
    movem.l (sp)+,d0-d7/a0-a6
.io_done:

    bra.w publish40
