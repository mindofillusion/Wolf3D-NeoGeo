# Wolf3D-NeoGeo P48 · Validation dans Geolith

## Campagnes MVS

Le pilote automatique a parcouru les dix cartes, y compris le passage par l’étage secret. Chaque parcours a ensuite été rejoué par les seules commandes de manette sur la ROM MVS de publication. Le parcours normal utilise le réglage de démarrage. Pour le maximum, le banc choisit DIFFICILE dans le menu réel du BIOS avant de lancer le jeu. Aucun état de partie n’est injecté dans ces campagnes.

| Rejeu | [Bring 'em on!](mesures/p48/mvs2-mesures.json) | [I am Death incarnate!](mesures/p48/mvs3-mesures.json) |
| --- | ---: | ---: |
| Balayages enregistrés après le titre | 98 294 | 139 376 |
| Score final | 42 400 | 65 300 |
| Continue utilisés | 11 | 19 |
| Présentations par seconde en jeu | 35,805 | 35,714 |
| Changements de pixels par seconde | 35,107 | 35,319 |
| Pas de simulation par seconde | 23,652 | 23,651 |
| Minimum de présentations sur 59 balayages | 33 | 33 |
| Minimum sur 59 balayages en combat | 35 | 33 |
| Fenêtres sous 30 présentations | 0 sur 88 520 | 0 sur 122 313 |
| Intervalles de trois balayages | 0 | 0 |
| Pic d’adversaires actifs | 14 | 18 |

Les itinéraires et les combats diffèrent entre les deux difficultés. Les chiffres mesurent les deux parties jouées et ne permettent pas d’isoler le coût d’un ennemi supplémentaire. Aucun des deux rejeux n’a signalé d’erreur du cœur ou de débordement de sprites.

### Comparaison avec la P46

Les séquences de manette sont identiques, empreintes SHA-256 vérifiées. Les [trois attentes en normal](mesures/p48/mvs2-regularite.json) et les [cinq en difficulté maximale](mesures/p48/mvs3-regularite.json) corrigées dans la P47 restent absentes. Le contrôle vérifie une image différente supplémentaire dans chaque passage. La durée maximale observée entre deux présentations en jeu reste de 33,79 ms.

Les étages, les vies, les reprises et les effectifs concordent à chaque balayage. Les transitions de mode, les pas de simulation, les scores et les éliminations suivent la même suite de valeurs à un balayage près. Le nombre d’actifs lu pendant la mise à jour diffère d’une unité sur cinq relevés isolés en normal et onze au maximum. Les CRC vidéo changent sur 346 et 473 relevés par rapport à la P46. Les relevés incluent les écritures en cours de balayage. Une présentation peut répéter les mêmes pixels, notamment à l’arrêt.

## Essais artificiels de surcharge

Le [banc](../tests/surcharge.py) installe 32 ennemis dans une salle de l’étage 5 et restaure la santé du joueur à chaque balayage. Le joueur tourne et tire à partir de la quarantième itération. Les 60 graines produisent chacune 240 balayages en difficulté maximale. Les 10 860 fenêtres glissantes sont intégralement prises en compte.

| Mesure | [P47](mesures/p47/charge-mesures.json) | [P48](mesures/p48/charge-mesures.json) |
| --- | ---: | ---: |
| Intervalles de 3 balayages | 111 | 0 |
| Intervalles de 2 balayages | 5 589 | 5 700 |
| Intervalles de 1 balayage | 2 769 | 2 880 |
| Présentations par seconde | 35,201 | 35,660 |
| Minimum sur 59 balayages | 32 | 35 |
| Fenêtres sous 30 présentations | 0 | 0 |

Ce banc mesure la régularité des bascules. Il ne garantit pas un minimum de 30 images différentes par seconde dans toutes les parties possibles.

### Ce que rapporte le masquage

La ROM évite 872 écritures de bandes sur les 60 essais, y compris les préparations de pages. Un [témoin sans omission de bandes](mesures/p48/temoin.json) conserve exactement les mêmes 14 400 états de page, donc lui aussi zéro intervalle long. Le gain de cadence provient des autres optimisations combinées du [moteur](Moteur.md). Il serait incorrect d’attribuer les 111 corrections au seul masquage.

Avec toutes les couches, 48 CRC vidéo diffèrent entre les deux parcours du témoin. Les différences sont confinées à la zone de l’arme sur le plan FIX. En rendant uniquement cette couche transparente dans les deux copies de test, les 14 400 CRC de la scène concordent. Les deux ROM de jeu conservent la couche FIX.

La [sonde Rust](../tests/masquage.rs) traite ensuite les bandes restantes. Elle reproduit le zoom, le retournement et la transparence des tuiles C, en parcourant les 64 bandes dans l’ordre inverse des priorités. Le [masque par ligne](../ir68/ir68_3d/sprite_mask.rs) conserve 320 bits. Un seul pixel encore visible suffit pour garder une bande. Sur 8 520 images publiées après amorçage, [27 673 bandes sur 336 402 peintes](mesures/p48/masquage.json) étaient encore entièrement masquées. La sonde a pu les retirer après écriture sans changer un seul des 14 400 CRC complets. Ces omissions supplémentaires sont expérimentales et ne sont pas comptées dans les économies du 68000.

## Méthode de mesure

Le [script de calcul](../tests/mesures.py) observe le mot de page à 0x100400 au rythme de 59,185 balayages/s. Il ne relie pas deux sections de jeu séparées par une chute, une pause ou un changement d’étage. Une fenêtre de 59 intervalles implique 60 observations. Un intervalle est compté comme une présentation lorsque la page change. Le CRC32 de l’image 320 × 224 et le compteur de simulation sont suivis séparément. La catégorie combat retient les fenêtres avec au moins un adversaire vivant en état 2 ou supérieur pendant au moins 30 intervalles. Un adversaire actif peut être hors champ.

Le [rejeu](../tests/parcours.py) enregistre 24 octets par balayage au format big-endian. Il écrit un mot de page, le CRC32, puis neuf mots pour l’étage, le mode, la simulation, le score en dizaines de points, les vies, les reprises, l’effectif, les adversaires actifs et les éliminations. Le premier relevé est numéroté zéro. Les index d’attente des bilans par étage sont relatifs à l’étage. Le bilan de campagne donne les index absolus.

## Réglages, crédits et console

Le [test des Soft DIP](../tests/softdip.py) vérifie le démarrage sans intervention, les quatre choix du BIOS, puis le cumul du maximum avec cinq vies et le son de démonstration coupé. Les effectifs du premier étage sont respectivement de 11, 11, 20 et 37. [Résultats](mesures/p48/softdip.txt)

Le [test des crédits](../tests/credits.py) vérifie les quatre difficultés sur chaque machine. Il force deux décès par écriture des vies ou de la santé. Trois vies au départ, six après un crédit, plafond de 99, retour à l’entrée après une mort ordinaire, puis Continue sur place, rotation et 296 balayages de protection une fois debout. [Huit essais](mesures/p48/credits.txt)

Sur le trajet très facile commun, les versions [AES](mesures/p48/aes-campagne.json) et [MVS](mesures/p48/mvs-campagne.json) finissent avec 30 300 points. Les vies, modes et scores correspondent après les dix premiers balayages, avec les mêmes transitions de partie. Les CRC vidéo diffèrent sur 88 relevés entre machines. Aucun intervalle supérieur à deux balayages sur ces deux parcours. Les campagnes normale et maximale concernent la MVS. Les mesures sont réalisées en émulation. La validation sur matériel physique reste ouverte.

## Refaire les calculs

Depuis la racine de Wolf3D-NeoGeo-P48-Mesures.zip extrait, avec Python 3.11 ou ultérieur, exécuter sans optimisation Python. Les calculs hors émulateur ne demandent aucun BIOS.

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
    python3 tests/parcours.py mvs > mvs2.log
    python3 tests/parcours.py mvs 3 > mvs3.log
    mkdir -p charge
    for i in $(seq 1 60); do python3 tests/surcharge.py mvs 3 "$i" > "charge/$i.json"; done
    python3 tests/mesures.py
    python3 tests/campagne.py aes
    python3 tests/campagne.py mvs 0
    python3 tests/comparer.py

Les trois dernières commandes emploient le parcours historique au premier choix de difficulté. Les [mesures P45](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/p45/docs/Validation.md) et les [mesures P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/p44/docs/Validation.md) restent disponibles.

### Rejouer la sonde de masquage

Utiliser la ROM P48 MVS par défaut et le cœur instrumenté indiqué plus haut sous Linux x86_64. Les points d’observation 0xC926 et 0xCBE4 suivent les deux boucles. Le point 0xCEBA compte les omissions. Ils dépendent du binaire. Les entrées de charge doivent être disponibles. Travailler dans une copie de l’archive de mesures.

    rustc --edition 2021 --crate-type cdylib -O tests/masquage.rs -o sonde.so
    mkdir -p masques controle
    for i in $(seq 1 60); do
        python3 tests/surcharge.py mvs 3 "$i" --masques
        python3 tests/surcharge.py mvs 3 "$i" --couper
    done
    python3 tests/bilan_masques.py

Chaque relevé contient l’indice, les bandes actives, les bandes peintes, les bandes visibles, les groupes peints et les groupes visibles. Les quatre premiers balayages sont exclus de ce décompte pour renouveler les listes après installation de la scène. Les CRC couvrent les 240 balayages de chaque essai.


### Contrôler la transparence et isoler la couche FIX

Depuis la même copie avec la ROM MVS, son BIOS, le cœur instrumenté et les 60 traces de charge, lancer les deux contrôles suivants.

    python3 tests/zoom_masques.py
    python3 tests/temoin.py

Le second contrôle travaille dans un répertoire temporaire distinct. Il vérifie l’empreinte de la P48 et l’instruction de branchement avant de produire un témoin où les bandes restent écrites. Il répète les deux parcours avec les tuiles FIX rendues transparentes. Les 240 essais comparent aussi chaque bascule au relevé original. Le témoin sert uniquement aux mesures.
