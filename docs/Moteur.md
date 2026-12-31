# Wolf3D-NeoGeo P46 · Moteur

La [déclaration Soft DIP](../src/softdip.inc) MVS encode la difficulté dans l’octet 0x24. Le quartet haut sélectionne la position 2, en comptant depuis zéro. Le quartet bas indique quatre choix. Le BIOS transmet l’indice dans 0x10FD8B. Le [jeu](../src/game.rs) retient 2 pour une valeur hors plage. Les deux systèmes partagent le filtrage des renforts, le calcul des dégâts et la santé du boss. Le scénario de démonstration conserve son propre réglage temporaire. Voir [le tableau des correspondances](Reglages.md).

La P45 ajoute la [sélection sur AES](Salon.md) et agrandit la [file sonore du Z80](Audio-P45.md) sur les deux machines. Le moteur de rendu de la P44 reste commun. Voir les [contrôles des deux variantes](Validation.md).

## Historique de la R31 à la P44

La P44 conserve les dix cartes et les commandes de l’épisode WL1. Les anciennes [sources de la R31 IR68](https://github.com/mindofillusion/Wolf3D-NeoGeo/tree/dcf212c29ee6a12286385afce0a96c7952908837) restent disponibles, avec leur documentation.

| Partie | Où lire le code | Rôle |
|---|---|---|
| Géométrie | [fps68.s](../src/fps68.s) et [ray39.py](../kit/outils/ray39.py) | La cartouche contient des tables arithmétiques. La traversée de la grille calcule les impacts au moment du jeu. |
| Murs | [wall68.s](../src/wall68.s) et [atlas.py](../kit/outils/atlas.py) | Le moteur réutilise les attributs des bandes lorsque le matériau, la face et le format le permettent. |
| Objets et ennemis | [scan68.s](../src/scan68.s) et [episode.rs](../src/episode.rs) | Les listes de visibilité, de tir et de simulation sont distinctes. Les objets proches du bord gardent un test de profondeur. |
| Présentation | [game.rs](../src/game.rs), [démarrage](../src/startup.s.in) et [cadence IR68](../ir68/ir68_fps/CADENCE.md) | La boucle principale calcule les vues et l’interruption vidéo publie la page prête. |
| Construction | [compiler.sh](../compiler.sh) et [audit VRAM](../ir68/ir68_codegen/vram68.md) | Contrôle du programme après édition de liens et du démarrage après assemblage. |

## Changements propres à la P44

Un pas de simulation dure en principe deux ou trois balayages. Une vue intermédiaire ne rejoue jamais les tirs, les crédits ou la logique des acteurs. Au relâchement du stick, le moteur peut calculer les intersections de la prochaine rotation, sans effectuer de dessin. La clé de rappel vérifie le cap et la position. La carte et les portes conservent leurs invalidations. Le rayon central utilisé pour les actions est restauré.

Si la commande change pendant le calcul, le moteur peut reprendre la projection avant la prochaine échéance. Le mot 143 contient la fin de la liste des acteurs à simuler. Au plus 16 entrées autorisent une fin de dessin différée sous réserve de marge. Le mot 141 suit cette reprise. L'interruption mémorise P1 et seule une page complète et validée peut basculer. La page suivante attend la libération de la précédente avant ses écritures vidéo. Le décompte des pages mesure les bascules matérielles et les pixels sont mesurés séparément.

En combat dense, les angles entiers et les demi-angles sont répartis dans les deux banques d'intersections selon le bit 1 du cap. Le mot 142 distingue le remplissage du cache, avec interpolation des positions des acteurs, et la projection du demi-angle puis du cap acquis. Les tirs conservent le cap de la simulation. Les accumulations temporelles procèdent par addition et retenue sur le pas normal. Les reprises longues conservent le chemin de division général.

Après une collision, les rayons, les objets et la clé du cache utilisent la même position optique. Pour deux ou trois balayages, le moteur remplace une division du compteur à 70 Hz par une addition de 4 326 ou 6 489 suivie d’une éventuelle retenue au seuil de 11 837. Les 23 674 combinaisons ont été contrôlées. Les reprises plus longues utilisent la division.

Voir [les contrôles et les limites](Validation.md) et [la procédure de compilation](Compilation.md).
