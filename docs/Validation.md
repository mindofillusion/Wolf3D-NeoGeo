# Wolf3D-NeoGeo P47 · Validation dans Geolith

## Campagnes MVS

Le pilote automatique a parcouru les dix cartes, y compris le passage par l’étage secret. Chaque parcours a ensuite été rejoué par les seules commandes de manette sur la ROM MVS de publication. Le parcours normal utilise le réglage de démarrage. Pour le maximum, le banc choisit DIFFICILE dans le menu réel du BIOS avant de lancer le jeu. Aucun état de partie n’est injecté dans ces campagnes.

| Rejeu | [Bring 'em on!](mesures/p47/mvs2-mesures.json) | [I am Death incarnate!](mesures/p47/mvs3-mesures.json) |
| --- | ---: | ---: |
| Balayages enregistrés après le titre | 98 294 | 139 376 |
| Score final | 42 400 | 65 300 |
| Continue utilisés | 11 | 19 |
| Présentations par seconde en jeu | 35,804 | 35,710 |
| Changements de pixels par seconde | 35,106 | 35,314 |
| Pas de simulation par seconde | 23,654 | 23,652 |
| Minimum de présentations sur 59 balayages | 33 | 33 |
| Minimum sur 59 balayages en combat | 35 | 33 |
| Fenêtres sous 30 présentations | 0 sur 88 525 | 0 sur 122 316 |
| Intervalles de trois balayages | 0 | 0 |
| Pic d’adversaires actifs | 14 | 18 |

Les itinéraires et les combats diffèrent entre les deux difficultés. Les chiffres mesurent les deux parties jouées et ne permettent pas d’isoler le coût d’un ennemi supplémentaire. Aucun des deux rejeux n’a signalé d’erreur du cœur ou de débordement de sprites.

### Comparaison avec la P46

Les commandes sont identiques, SHA-256 vérifié. À difficulté maximale, le minimum sur 59 balayages passe de 32 à 33, la moyenne de 35,707 à 35,710. Le bénéfice se concentre sur les attentes les plus longues, ramenées de 50,69 à 33,79 ms au maximum entre deux présentations dans ces parcours.

- [Maximum](mesures/p47/mvs3-regularite.json) — Les cinq attentes de la P46 finissaient aux balayages 68 107 et 68 117 de l’étage 4, 120 488 et 120 626 de l’étage 7, puis 138 571 de l’étage 9. Dans chaque passage, le CRC vidéo change une fois de plus. Seuls neuf balayages sur 139 376 diffèrent en pixels. Quatre échantillons du compteur de pas changent de date, sa suite de valeurs est identique.
- [Normal](mesures/p47/mvs2-regularite.json) — Les trois attentes aux indices 61 298, 62 923 et 97 116 disparaissent également. Seuls huit balayages diffèrent en pixels.
- Sur les deux parcours, les étages, modes, scores, vies, reprises, effectifs, nombres d’actifs et éliminations correspondent à chaque balayage. Un changement de page peut présenter une image identique, notamment à l’arrêt. Cette mesure ne garantit donc pas 30 contenus différents par seconde dans toutes les situations.

## Essais artificiels de surcharge

Le [test de surcharge](../tests/surcharge.py) installe 32 adversaires dans une zone libre de l’étage 5 et restaure la santé du joueur à chaque balayage. Les 60 graines produisent 240 balayages chacune en difficulté maximale. Sur les 10 860 fenêtres, le minimum est de **32 présentations**. La moyenne atteint **35,201 présentations/s**. Le [relevé](mesures/p47/charge-mesures.json) compte 111 intervalles de trois balayages, comme lors du précédent test de surcharge.

### Quels sprites peut-on omettre ?

Une [sonde Rust](../tests/masquage.rs) applique la table de zoom, le retournement et la transparence des tuiles C. Elle parcourt les 64 bandes d’objets dans l’ordre inverse des priorités matérielles. Le [masque de ligne IR68](../ir68/ir68_3d/sprite_mask.rs) conserve 320 bits. Un seul pixel encore visible suffit à garder la bande. La sonde réunit les bandes par appel à ir68_emit. Un objet composite peut produire plusieurs groupes.

Sur les 8 457 changements de page analysés à partir du balayage 4 de chaque essai, 28 403 des 334 552 bandes avec au moins un pixel à l’écran sont entièrement derrière d’autres objets. Cela concerne 4 327 groupes entiers sur 77 933. Sur les 111 présentations qui terminent une attente de trois balayages, 83 contiennent au moins une bande cachée et 27 au moins un groupe entier caché. Ces valeurs concernent la page finalement présentée. Elles ne mesurent pas la vue intermédiaire abandonnée. [Relevé](mesures/p47/masquage.json)

La seconde passe désactive dans Geolith les bandes masquées en mettant leur SCB3 à zéro après la bascule. Les 14 400 CRC32 sont identiques. Une contre-épreuve sur la graine 1 qui coupe les bandes visibles déclenche une différence dès le balayage 5. Cette expérience externe intervient après les écritures VRAM. La ROM conserve le rendu validé. Pour en tirer un gain sur 68000, il faudrait obtenir la couverture avant réservation des bandes à un coût inférieur aux transferts économisés. Le test doit respecter les trous des sprites, la priorité et les réservations déjà confirmées. Un rectangle englobant seul ferait disparaître des objets.

## Méthode de mesure

Le [script de calcul](../tests/mesures.py) observe le mot de page à 0x100400 au rythme de 59,185 balayages/s. Il ne relie pas deux sections de jeu séparées par une chute, une pause ou un changement d’étage. Une fenêtre de 59 intervalles implique 60 observations. Un intervalle est compté comme une présentation lorsque la page change. Le CRC32 de l’image 320 × 224 et le compteur de simulation sont suivis séparément. La catégorie combat retient les fenêtres avec au moins un adversaire vivant en état 2 ou supérieur pendant au moins 30 intervalles. Un adversaire actif peut être hors champ.

Le [rejeu](../tests/parcours.py) enregistre 24 octets par balayage au format big-endian. Il écrit un mot de page, le CRC32, puis neuf mots pour l’étage, le mode, la simulation, le score en dizaines de points, les vies, les reprises, l’effectif, les adversaires actifs et les éliminations. Le premier relevé est numéroté zéro. Les index d’attente des bilans par étage sont relatifs à l’étage. Le bilan de campagne donne les index absolus.

## Réglages, crédits et console

Le [test des Soft DIP](../tests/softdip.py) vérifie le démarrage sans intervention, les quatre choix du BIOS, puis le cumul du maximum avec cinq vies et le son de démonstration coupé. Les effectifs du premier étage sont respectivement de 11, 11, 20 et 37. [Résultats](mesures/p47/softdip.txt)

Le [test des crédits](../tests/credits.py) vérifie les quatre difficultés sur chaque machine. Il force deux décès par écriture des vies ou de la santé. Trois vies au départ, six après un crédit, plafond de 99, retour à l’entrée après une mort ordinaire, puis Continue sur place, rotation et 296 balayages de protection une fois debout. [Huit essais](mesures/p47/credits.txt)

Sur le trajet très facile commun, les versions [AES](mesures/p47/aes-campagne.json) et [MVS](mesures/p47/mvs-campagne.json) finissent avec 30 300 points. Les vies, modes et scores correspondent après les dix premiers balayages, avec les mêmes transitions de partie. Les CRC vidéo diffèrent sur 87 relevés entre machines. Aucun intervalle supérieur à deux balayages sur ces deux parcours. Les campagnes normale et maximale concernent la MVS. Les mesures sont réalisées en émulation. La validation sur matériel physique reste ouverte.

## Refaire les calculs

Depuis la racine de Wolf3D-NeoGeo-P47-Mesures.zip extrait, avec Python 3.11 ou ultérieur, exécuter sans optimisation Python. Les calculs hors émulateur ne demandent aucun BIOS.

    python3 tests/mesures.py
    python3 tests/regularite.py
    python3 tests/comparer.py
    python3 tests/bilan_masques.py

Pour un nouveau rejeu, travailler dans une copie distincte. Prévoir les fichiers mvs.neo et aes.neo, ses propres BIOS neogeo.zip et aes.zip et le cœur instrumenté geo28.so du banc, dont le SHA-256 est df7ceb9bf65dfe38f1c2d63d83e4b0d55f0de870048e40ef093bc3792ace29a4. Les BIOS et ce cœur sont absents de la distribution. Le module Geolith grand public permet de jouer mais ne fournit pas cette interface. La navigation automatisée vise le BIOS MVS de référence du banc, avec un seul emplacement occupé et une mémoire initialement vierge. Exécuter sans optimisation Python.

    python3 tests/softdip.py mvs
    python3 tests/softdip.py mvs 3 --options
    for i in 0 1 2 3; do
        python3 tests/softdip.py mvs "$i"
        python3 tests/credits.py mvs "$i"
        python3 tests/credits.py aes "$i"
    done
    python3 tests/parcours.py mvs
    python3 tests/parcours.py mvs 3
    mkdir -p charge
    for i in $(seq 1 60); do python3 tests/surcharge.py mvs 3 "$i" > "charge/$i.json"; done
    python3 tests/mesures.py
    python3 tests/campagne.py aes
    python3 tests/campagne.py mvs 0
    python3 tests/comparer.py

Les trois dernières commandes emploient le parcours historique au premier choix de difficulté. Les [mesures P45](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/p45/docs/Validation.md) et les [mesures P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/p44/docs/Validation.md) restent disponibles.

### Rejouer la sonde de masquage

Utiliser la ROM P47 MVS par défaut et le cœur instrumenté indiqué plus haut sous Linux x86_64. Le point d’observation 0xC096 dépend du binaire. Les entrées de charge doivent être disponibles. Travailler dans une copie de l’archive de mesures.

    rustc --edition 2021 --crate-type cdylib -O tests/masquage.rs -o sonde.so
    mkdir -p masques controle
    for i in $(seq 1 60); do
        python3 tests/surcharge.py mvs 3 "$i" --masques
        python3 tests/surcharge.py mvs 3 "$i" --couper
    done
    python3 tests/bilan_masques.py

Chaque relevé contient l’indice, les bandes actives, les bandes peintes, les bandes visibles, les groupes peints et les groupes visibles. Les quatre premiers balayages sont exclus de ce décompte pour renouveler les listes après installation de la scène. Les CRC couvrent les 240 balayages de chaque essai.
