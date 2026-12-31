# Wolf3D-NeoGeo P46 · Validation dans Geolith

## Campagnes MVS

Le pilote automatique a parcouru les dix cartes, y compris le passage par l’étage secret. Chaque parcours a ensuite été rejoué par les seules commandes de manette sur la ROM MVS de publication. Le parcours normal utilise le réglage de démarrage. Pour le maximum, le banc choisit DIFFICILE dans le menu réel du BIOS avant de lancer le jeu. Aucun état de partie n’est injecté dans ces campagnes.

| Rejeu | [Bring 'em on!](mesures/p46/mvs2-mesures.json) | [I am Death incarnate!](mesures/p46/mvs3-mesures.json) |
| --- | ---: | ---: |
| Balayages enregistrés après le titre | 98 294 | 139 376 |
| Score final | 42 400 | 65 300 |
| Continue utilisés | 11 | 19 |
| Présentations par seconde en jeu | 35,802 | 35,707 |
| Changements de pixels par seconde | 35,104 | 35,311 |
| Pas de simulation par seconde | 23,654 | 23,652 |
| Minimum de présentations sur 59 balayages | 33 | 32 |
| Minimum sur 59 balayages en combat | 35 | 32 |
| Fenêtres sous 30 présentations | 0 sur 88 525 | 0 sur 122 316 |
| Intervalles de trois balayages | 3 | 5 |
| Pic d’adversaires actifs | 14 | 18 |

Les itinéraires et les combats diffèrent entre les deux difficultés. Les chiffres mesurent les deux parties jouées et ne permettent pas d’isoler le coût d’un ennemi supplémentaire. Aucun des deux rejeux n’a signalé d’erreur du cœur ou de débordement de sprites.

**En difficulté maximale**, les cinq attentes de trois balayages se terminent aux indices 68 107 et 68 117 de l’étage 4, 120 488 et 120 626 de l’étage 7, puis 138 571 de l’étage 9. Ces indices sont comptés depuis zéro sur la trace complète. Chaque attente dure environ 50,69 ms. Le débit mesuré dépasse 30 présentations sur les fenêtres testées, mais l’intervalle entre deux images peut donc dépasser 33,33 ms.

## Essais artificiels de surcharge

Le [test de surcharge](../tests/surcharge.py) installe 32 adversaires dans une zone libre de l’étage 5 et restaure la santé du joueur à chaque balayage. Les 60 graines produisent 240 balayages chacune en difficulté maximale. Sur les 10 860 fenêtres, le minimum est de **32 présentations**. La moyenne atteint **35,201 présentations/s**. Le [relevé](mesures/p46/charge-mesures.json) compte 111 intervalles de trois balayages, comme lors du précédent test de surcharge.

## Méthode de mesure

Le [script de calcul](../tests/mesures.py) observe le mot de page à 0x100400 au rythme de 59,185 balayages/s. Il ne relie pas deux sections de jeu séparées par une chute, une pause ou un changement d’étage. Une fenêtre de 59 intervalles implique 60 observations. Un intervalle est compté comme une présentation lorsque la page change. Le CRC32 de l’image 320 × 224 et le compteur de simulation sont suivis séparément. La catégorie combat retient les fenêtres avec au moins un adversaire vivant en état 2 ou supérieur pendant au moins 30 intervalles. Un adversaire actif peut être hors champ.

Le [rejeu](../tests/parcours.py) enregistre 24 octets par balayage au format big-endian. Il écrit un mot de page, le CRC32, puis neuf mots pour l’étage, le mode, la simulation, le score en dizaines de points, les vies, les reprises, l’effectif, les adversaires actifs et les éliminations. Le premier relevé est numéroté zéro. Les index d’attente des bilans par étage sont relatifs à l’étage. Le bilan de campagne donne les index absolus.

## Réglages, crédits et console

Le [test des Soft DIP](../tests/softdip.py) vérifie le démarrage sans intervention, les quatre choix du BIOS, puis le cumul du maximum avec cinq vies et le son de démonstration coupé. Les effectifs du premier étage sont respectivement de 11, 11, 20 et 37. [Résultats](mesures/p46/softdip.txt)

Le [test des crédits](../tests/credits.py) vérifie les quatre difficultés sur chaque machine. Il force deux décès par écriture des vies ou de la santé. Trois vies au départ, six après un crédit, plafond de 99, retour à l’entrée après une mort ordinaire, puis Continue sur place, rotation et 296 balayages de protection une fois debout. [Huit essais](mesures/p46/credits.txt)

La recompilation AES partage le code des adversaires avec la borne. La [campagne AES au premier choix](mesures/p46/aes-campagne.json) retrouve 30 300 points et les mêmes transitions que la P45. Les mots d’état et de page suivis concordent à chaque balayage. Deux CRC vidéo diffèrent pendant les chargements des étages 10 et 8. La banque C, le pilote audio et les commandes restent identiques. Les tests sont réalisés sur émulateur. La validation sur matériel physique reste ouverte.

Sur le [parcours MVS très facile](mesures/p46/mvs-campagne.json), le score final est aussi de 30 300 points. Les deux éditions sur ce trajet commun retrouvent les mêmes vies, modes et scores depuis le départ. Ce contrôle ne compare pas la difficulté maximale à la version de salon.

## Refaire les calculs

Depuis la racine de l’[archive des mesures P46](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p46/Wolf3D-NeoGeo-P46-Mesures.zip), avec Python 3.11 ou ultérieur, cette commande recalcule les résultats à partir des traces fournies, sans BIOS.

    python3 tests/mesures.py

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
