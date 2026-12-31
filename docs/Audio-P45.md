# Wolf3D-NeoGeo P45 · Contrôle et correction du son

## Ce qui change en jeu

En combat dense, le 68000 pouvait envoyer plus de bruitages que le Z80 ne pouvait en conserver entre deux lectures de sa file. Le Z80 lisait bien le registre de commande et le libérait, même lorsque la file rejetait l’effet. Le seul comptage des interruptions masquait donc les pertes.

Le [pilote Z80](../src/ym2610.asm) réserve maintenant 32 octets de RAM de 0xFA00 à 0xFA1F. Il utilise un même masque de 31 pour avancer les indices d’écriture et de lecture. Une case reste libre pour distinguer une file vide d’une file pleine. La capacité passe de 7 à 31 effets. Les deux opérandes immédiats aux décalages 139 et 501 dans M1 passent de 7 à 31. Le pilote reste à 702 octets. Les banques P, S, V et C sont identiques. La banque C occupe toujours 64 Mio.

| Geolith MVS, 60 combats de 240 balayages avec 32 ennemis | P44 | P45 |
|---|---:|---:|
| Commandes reçues par le Z80 | 20 360 | 20 360 |
| Bruitages demandés | 20 240 | 20 240 |
| Déclenchements ADPCM-A | 19 250 | 20 240 |
| Rejets pour file pleine | 990 | 0 |
| Pic d’effets demandés sur un balayage | 22 | 22 |
| Intervalle maximal entre deux services du timer B | 8,420 ms | 9,254 ms |
| Délai maximal de la lecture Z80 au déclenchement d’un effet accepté | 9,202 ms | 9,199 ms |

Le pic d’occupation juste avant une écriture est de 16 entrées sur la P45. Les écritures de données sur le port A du YM2610 gardent le même ordre et les mêmes valeurs. L’écart temporel maximal entre versions atteint 2,796 ms dans ces essais. Le travail supplémentaire du Z80 lors des rafales explique pourquoi il faut vérifier le rythme du timer. La priorité des deux voix réservées et les quatre autres voix sont conservées. Six voix peuvent jouer simultanément. Un effet déclenché peut donc encore être interrompu par un autre. Au-delà de 31 effets en attente, la file refuse le suivant.

## Campagne et rendu

Les 66 426 balayages après amorçage de la P45 donnent les mêmes 62 351 872 paires stéréo que la P44, octet pour octet. Les 1 115 commandes, les 1 095 effets et les 202 732 écritures de données YM concordent. Les empreintes CRC32 des images 320 × 224 et les 192 octets d’état suivis par balayage concordent également. La campagne se termine à 30 300 points.

Les 60 journaux de surcharge retrouvent exactement les pages, les empreintes des pixels et les compteurs du banc P44. Le [bilan vidéo de la P44](Validation.md) reste la référence pour les 36,33 présentations/s en campagne. Les 111 intervalles de trois balayages en surcharge subsistent. Les mesures proviennent du cœur Geolith instrumenté sur IR68-PC. Le banc Z80 indépendant sur SER5 vérifie le bouclage, l’ordre, la saturation, l’arrêt et la reprise avec des ports simulés. Aucune mesure sur carte MVS physique.

## Pourquoi les deux R31 diffèrent

Deux rejeux indépendants puis un passage instrumenté par cartouche ont utilisé le même enregistrement de 67 145 balayages. Les rejeux de chaque version concordent. Les sept indices d’images divergents correspondent au [bilan R31](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/r31-ir68/docs/Validation.md).

1. Les 536 blocs audio divergents incluent 166 blocs dont seule la frontière change. Le comparateur cumule les longueurs jusqu’à chaque frontière commune, sans interpolation.
2. Sur les 63 026 774 paires stéréo, 299 121 diffèrent réellement. Elles se répartissent sur 370 blocs en 19 séquences. Le pic absolu de différence vaut 3 951 unités PCM 16 bits et le niveau efficace de la différence sur le parcours entier vaut −65,09 dBFS.
3. Les 1 160 commandes reçues sont identiques dans le même ordre et les 1 140 effets demandés sont déclenchés. Les 207 803 écritures de données du YM2610 concordent en registre et en valeur. Seulement 183 changent de date, de 1 à 3 paires stéréo, soit 18 à 54 µs à la fréquence native de 8 MHz divisée par 144.
4. Le banc a isolé le YM2610 à partir de l’état du titre. Il reproduit d’abord chaque capture à ses propres dates, sans écart. Puis il applique aux données IR68 les dates R31 et inversement. Dans chaque sens, les 63 026 774 paires concordent avec la version qui fournit les dates. Le contrôle aux dates naturelles conserve les 299 121 différences. Aucune de ces substitutions de dates n’est utilisée en jeu.

Dans ce rejeu les dates suffisent à expliquer le résidu. Cette expérience ne mesure pas son audibilité. Elle ne justifie aucune modification du compilateur, du tempo, de la conversion musicale ou de la simulation. Les R31 historiques restent intactes.

## Relevés

[Empreintes et compteurs](mesures/p45/synthese.json) · [19 séquences](mesures/p45/ecarts.csv) · [Charge P44](mesures/p45/p44-charge.csv) · [Charge P45](mesures/p45/p45-charge.csv)

ROM P45 MVS de référence avec les réglages par défaut

    6bb3f7e01e77f65a7189a2a4441dd9421fd69a2e041aa7bc95e1779c8dae4ca7

Le même pilote équipe la [version de salon](Salon.md). Les mesures audio détaillées ci-dessus ont été effectuées sous BIOS MVS. La [modification IR68](https://github.com/mindofillusion/ir68/pull/9) porte sur le pilote Z80. Le compilateur reste inchangé pour cette mise à jour.
