# Wolf3D-NeoGeo P48 · Moteur

## P48 · Bandes opaques et scènes à forte densité

La sélection d’objets reste indépendante de la simulation et du tir. Un ennemi caché peut se déplacer, tirer et redevenir visible. Chaque page repart sans masque. Le nombre d’entrées de la liste de simulation pilote les chemins suivants, sans condition sur la carte, le numéro du balayage ou la difficulté.

- Jusqu’à 16 entrées, la boucle directe conserve les écritures conjointes des tuiles et des attributs. Les deux boucles proviennent de la macro emit_bands dans [scan68.s](../src/scan68.s). Entre 5 et 16 entrées, les rayons suivent directement les arêtes. Les groupes plus petits ou plus nombreux utilisent la marque de case libre. Sur les petites listes, le calcul des candidats peut aussi commencer en attendant la bascule lors d’une rotation sur place. Ce découpage garde les commandes synchronisées sur les quatre parcours.
- Au-delà de 16 entrées, l’émetteur évite de réécrire les attributs des 16 tuiles si la palette et le format du même emplacement sont inchangés. Il rétablit le pas VRAM à 1 après chaque transfert au pas de 2. Le test d’occultation s’applique uniquement à cette boucle.
- Au-delà de 18 entrées, la zone de surveillance des dépôts passe de neuf cases à treize cases orientées si la caméra est assez loin du bord. Un dépôt extérieur invalide les banques. Pendant une rotation, une marge suffisante autorise le calcul anticipé des 32 premières intersections. La réutilisation exige une correspondance des coordonnées et de l’angle. Le rayon d’action est restauré après cet essai. Les vues restent calculées en temps réel.

### Preuve de couverture avant écriture

À la construction, [occlusion.py](../kit/outils/occlusion.py) examine les quatre plans de couleur des tuiles. Pour chaque variante admissible, il retient une suite de bandes de 16 colonnes opaques sur une demi-hauteur de 48, 64 ou 80 lignes de part et d’autre du centre. Le programme P stocke les triplets demi-hauteur, première bande, fin exclue à partir de 0xF6000. La banque C ne change pas.

Dans [game.rs](../src/game.rs), un premier plan d’au moins 128 pixels, sans décalage vertical et entièrement dans le cadre, peut déposer un rectangle dans les six octets à partir de 0x100350. Ses huit bandes doivent avoir été acceptées. Deux lignes de garde sont soustraites de la demi-hauteur projetée. Les bornes X reproduisent l’arrondi de l’accumulateur Q8. Le moteur ne fusionne pas de rectangles disjoints.

Une bande du plan normal plus petite que 128 pixels et sans recadrage peut être ignorée si elle tient en hauteur et si **les deux bords** sont inclus après projection. La réservation de la première bande reste acquise. Le curseur, la source et le cache avancent même pour une bande ignorée. Si une preuve manque, le moteur conserve la bande. La [sonde de référence](../tests/masquage.rs) traite séparément chaque pixel et chaque trou transparent sur l’hôte. Son coût ne pèse pas sur le 68000.

Les fonctions Rust de [couverture](../ir68/ir68_3d/sprite_cover.rs) et de [masquage par ligne](../ir68/ir68_3d/sprite_mask.rs) sont reprises de [la bibliothèque IR68](https://github.com/mindofillusion/ir68/commit/289ac8e44ab4fad2ee6168a4216f54f117dbf8d2). Le zoom matériel et les tuiles effectivement livrées sont contrôlés par [zoom_masques.py](../tests/zoom_masques.py).

### Autres économies

La table de profondeur à 0x4B400 contient des décalages bornés. Le bit fort de l’octet 6 d’une case signale une face possible. Une modification de mur pose les marques requises et l’octet 7 reste réservé aux objets. Un rectangle libre par secteur est calculé dans les deux sens de circulation à partir de la carte. Si les deux extrémités d’une ligne de vue se trouvent dedans, le trajet est libre. Une poussée de mur désactive ce raccourci. Les portes et les autres trajets gardent le parcours détaillé. Les compteurs FIX utilisent le quotient et le reste d’une seule division par chiffre.

## P47 · Terminer les objets avant de présenter la vue

Le 68000 compose la vue intermédiaire sur une page cachée. Une interruption vérifie les commandes et autorise la bascule. [ir68_actor_late](../src/scan68.s) vérifie avant chaque objet si le temps restant permet de le dessiner. Quand le délai expire, le jeu peut abandonner toute la vue, même si les murs sont prêts.

- Sur un pas long, la P47 permet de terminer les objets pour une liste de 17 acteurs actifs au plus, au lieu de 16. La ligne de fin du rendu principal doit être inférieure à 225 (195 en P46) ou au moins égale à 241. La limite de reprise reste fixée à la ligne 66 du balayage suivant, avec lecture des commandes par interruption. Les murs conservent leurs propres limites.
- Sur un pas court, la distance projetée doit atteindre 512 en Q8, soit deux cases. Si les axes étaient au repos après une rotation et si la liste compte au plus un acteur actif, le dernier départ autorisé passe de la ligne 239 à la ligne 249. Le seuil des objets proches reste à 224. Le chemin courant conserve son branchement court.

Ces conditions s’appliquent aux deux machines, indépendamment de la carte, de la difficulté et du numéro d’image. Le nombre de rayons, les textures, le tri et les budgets de bandes restent inchangés. La simulation et le contrôle final de la manette sont ceux de la P46. Les seuils dépendent de ce moteur et du coût de ses sprites. Les [mesures comparatives](Validation.md) permettent de les réévaluer après une recompilation.

## Réglages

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
