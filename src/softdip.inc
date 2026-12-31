    dc.b 'WOLF3D-NEOGEO   '
    dc.w $ffff,$ffff,$ffff
    ifd AES_HOME
    dc.b $14,$02
    else
    ; 3 vies, difficulté 2 sur 0..3 (Bring 'em on!), son de démo actif.
    dc.b $14,$24
    endc
    dc.b $02
    dcb.b 7,0
    dc.b 'VIES/CREDIT '
    dc.b '2 VIES      '
    dc.b '3 VIES      '
    dc.b '4 VIES      '
    dc.b '5 VIES      '
    dc.b 'DIFFICULTE  '
    ifd AES_HOME
    dc.b 'NORMALE     '
    else
    dc.b 'TRES FACILE '
    dc.b 'FACILE      '
    dc.b "BRING 'EM ON"
    endc
    dc.b 'DIFFICILE   '
    dc.b 'SON DEMO    '
    dc.b 'AVEC        '
    dc.b 'SANS        '
