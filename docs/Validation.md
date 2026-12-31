# Wolf3D-NeoGeo P49 · Validation dans Geolith

## Patrouilles et son

Les [16 essais de patrouille et le tir sur un chien](mesures/p49/patrouille.txt) utilisent une scène contrôlée de la carte 5, en difficulté maximale. Pour chaque famille et orientation, le test relève les motifs effectivement publiés en VRAM pendant 88 balayages. Il exige les quatre phases et un déplacement en état de patrouille. La dernière ligne contrôle les poses de mort du chien. Le [contrôle audio](../tests/son_chien.py) vérifie séparément le pointeur nul dans WL1 et les 3 584 octets ADPCM-A des deux éditions. Voir les [détails et la limite en très gros plan](Moteur.md).

    for kind in 0 2; do
        for direction in $(seq 0 7); do
            KIND=$kind DIR=$direction python3 tests/patrouille.py mvs 3
        done
    done
    DOG=1 python3 tests/patrouille.py mvs 3
    python3 tests/son_chien.py /chemin/wolf3dsw.zip mvs.neo
    python3 tests/son_chien.py /chemin/wolf3dsw.zip aes.neo

Les deux dernières commandes demandent le kit et ses dépendances. Les précédentes demandent le banc détaillé ci-dessous.

## Parcours à la manette

| Édition et difficulté | Balayages | Score | Présentations/s en jeu | Changements de pixels/s |
| --- | ---: | ---: | ---: | ---: |
| [MVS normale](mesures/p49/mvs2-mesures.json) | 98 294 | 42 400 | 35,804 | 35,108 |
| [MVS maximale](mesures/p49/mvs3-mesures.json) | 139 376 | 65 300 | 35,714 | 35,320 |
| [MVS très facile](mesures/p49/mvs-campagne.json) | 66 426 | 30 300 | — | — |
| [AES très facile](mesures/p49/aes-campagne.json) | 66 426 | 30 300 | — | — |

Les quatre parcours terminent les dix cartes sans intervalle supérieur à deux balayages en jeu. Le minimum des deux premières campagnes est de 33 présentations sur 59 balayages. Une présentation est une nouvelle page affichée. La simulation tourne à environ 23,65 pas/s. Ces mesures en émulation ne garantissent pas la cadence de toutes les parties possibles. Les tests de [crédit](mesures/p49/credits.txt) et de [réglage MVS](mesures/p49/softdip.txt) restent disponibles.

## Charge et masquage

Les [60 scénarios à 32 ennemis](mesures/p49/charge-mesures.json) donnent 35,66 présentations/s, au moins 35 sur 59 balayages et zéro intervalle de trois balayages. Le [relevé de la ROM](mesures/p49/masquage.json) compte 872 bandes omises.

Sur 14 400 balayages, le [témoin sans masquage](mesures/p49/temoin.json) donne les mêmes pages et les mêmes CRC de la scène 3D lorsque le plan FIX est transparent. L’image complète diffère sur 56 balayages. Une seule différence dépasse la zone de l’arme, avec quatre pixels au compteur de santé forcé à 999 dans la scène de charge. Le relevé conserve cet écart et le contrôle séparé des deux zones. Voir aussi les [résultats P48](Validation-P48.md).

## Refaire les calculs

Depuis la racine de Wolf3D-NeoGeo-P49-Mesures.zip extrait, avec Python 3.11 ou ultérieur, exécuter sans optimisation Python. Les calculs hors émulateur ne demandent aucun BIOS.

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

Utiliser la ROM P49 MVS par défaut et le cœur instrumenté indiqué plus haut sous Linux x86_64. Les points d’observation 0xC956 et 0xCC14 suivent les deux boucles. Le point 0xCEEA compte les omissions. Ils dépendent du binaire. Les entrées de charge doivent être disponibles. Travailler dans une copie de l’archive de mesures.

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

Le second contrôle travaille dans un répertoire temporaire distinct. Il vérifie l’empreinte de la P49 et l’instruction de branchement avant de produire un témoin où les bandes restent écrites. Il répète les deux parcours avec les tuiles FIX rendues transparentes. Les 240 essais comparent aussi chaque bascule au relevé original. Le témoin sert uniquement aux mesures.
