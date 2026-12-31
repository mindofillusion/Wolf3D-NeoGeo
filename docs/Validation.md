# Wolf3D-NeoGeo P45 · Validation Geolith

## Campagne des deux éditions

Le même enregistrement de manette parcourt les dix cartes, dont l’étage secret. Sur AES, le banc sélectionne le premier choix avant le rejeu pour retrouver les groupes et dégâts de la difficulté normale MVS. Le parcours de 66 426 balayages utilise les entrées de manette seules. Les deux parties atteignent la victoire au balayage 66 263, en comptant depuis zéro, avec **30 300 points**. Les compteurs de score du fichier brut sont en dizaines de points.

| Mesure en jeu | [AES](mesures/p45/aes-campagne.json) | [MVS](mesures/p45/mvs-campagne.json) |
| --- | ---: | ---: |
| Présentations par seconde | 36,320 | 36,314 |
| Minimum sur 59 balayages consécutifs | 33 | 33 |
| Intervalles de 1 balayage | 14 789 | 14 777 |
| Intervalles de 2 balayages | 25 032 | 25 038 |
| Intervalles plus longs | 0 | 0 |
| Erreurs signalées par le cœur | 0 | 0 |

Le [script de campagne](../tests/campagne.py) observe le changement de page au mot 0x100400 entre balayages consécutifs d’un même étage en mode jeu. Il compte aussi les attentes du début d’étage dans le calcul de la moyenne et coupe les fenêtres aux changements de mode ou d’étage. Une présentation peut répéter des pixels. La cadence du jeu et celle de sa simulation sont distinctes.

Les transitions depuis le lancement concordent. Du balayage 10 à la fin, les empreintes des images complètes diffèrent sur 87 balayages et les mots d’état suivis sur 127. Score, vies et mode concordent à chaque relevé. La campagne ne garantit pas la cadence de chaque combat possible. Le [banc de surcharge MVS](Audio-P45.md) conserve les 111 intervalles de trois balayages déjà observés en P44 avec 32 adversaires. Le matériel physique et les campagnes complètes des trois autres difficultés AES restent à tester.

## Menu et crédits

Le [test des crédits](../tests/credits.py) vérifie séparément les quatre choix sur AES et les réglages par défaut sur MVS. Il force les deux décès en écrivant en RAM les vies ou la santé, puis observe la reprise réelle du moteur. [Résultats des cinq essais](mesures/p45/credits.txt)

- Sur AES, un appui maintenu à l’accueil reste au choix de la difficulté. Le curseur boucle dans les deux sens. Annulation, validation avec A ou Start et accès depuis l’aide, le classement et la démonstration sont contrôlés.
- Les compteurs passent de 3 à 6 puis plafonnent à 99. Une mort ordinaire ramène à l’entrée. Le Continue après la dernière vie rend trois vies aux mêmes coordonnées. La rotation est possible pendant la remontée. La protection démarre avec 296 balayages une fois debout.

## Reproduire les essais

Depuis un répertoire neuf sous Linux, copier les deux cartouches sous les noms aes.neo et mvs.neo et fournir ses propres BIOS aes.zip et neogeo.zip. Le banc utilise le cœur instrumenté geo28.so identifié dans Controles/entrees.sha256 de l’[archive des mesures](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p45/Wolf3D-NeoGeo-P45-Mesures.zip). Ce cœur de mesure et les BIOS ne sont pas distribués. Geolith standard permet de jouer mais n’expose pas cette interface. Copier Controles/pad44.bin à côté des ROM et exécuter sans optimisation Python. Dans le pack complet, les scripts figurent aussi sous tests/.

    python3 tests/campagne.py aes
    python3 tests/campagne.py mvs
    for i in 0 1 2 3; do python3 tests/credits.py aes "$i"; done
    python3 tests/credits.py mvs 0

Chaque trace binaire contient par balayage un CRC32 vidéo, un mot de page et les mots Rust 2 à 10, 38 et 39. Le format est big-endian sur 28 octets. L’archive contient les deux traces et le script de comparaison.

## Historique P44 · Régularité de l’affichage

Sur les 66 426 balayages du rejeu Geolith MVS, la campagne se termine avec 30 300 points. La P44 supprime les 25 intervalles de trois balayages entre présentations de la P43. Les 17 écarts visibles de plus de deux balayages avec direction maintenue disparaissent aussi.

## Campagne

| Mesure en jeu | P43 | P44 |
|---|---:|---:|
| Présentations par seconde, moyenne | 37,58 | 36,33 |
| Changements de pixels par seconde, moyenne | 36,95 | 35,69 |
| Pas de simulation par seconde | 23,675 | 23,675 |
| Plus long intervalle entre présentations | 50,69 ms | 33,79 ms |
| Intervalles de trois balayages entre présentations | 25 | 0 |
| Plus de deux balayages sans changement visible, direction maintenue | 17 | 0 |
| Minimum de présentations sur 59 balayages | 30 | 33 |
| Minimum de changements visibles sur 59 balayages de direction maintenue | 33 | 33 |

La distribution est plus régulière. En contrepartie, le débit moyen des pages baisse de 1,25 image/s. La P44 compte 14 777 intervalles d’un balayage et 25 038 de deux en jeu. Les transitions entre niveaux, menus et séquences hors jeu interrompent la mesure. Le relevé par zone est fourni dans [le relevé des 25 intervalles](mesures/p44/25-intervalles.csv).

Le signal du banc est de 15 625 / 264 Hz. Deux balayages par image correspondent à 29,59 images/s. Le moteur alterne des durées d’un et deux balayages pour dépasser 30 présentations sur toutes les fenêtres de campagne mesurées. Il ne garantit pas une nouvelle image toutes les 33,33 ms.

Le compteur de pages mesure la présentation. Le contrôle visuel calcule séparément une empreinte sur 119 lignes du champ de jeu à partir de la ligne 12. Il détecte un changement, quelle qu’en soit l’amplitude. Sur 64 045 fenêtres de jeu, aucune ne descend sous 30 présentations. Sur les 32 532 fenêtres complètes avec direction maintenue, aucune ne descend sous 30 changements visibles. Toutes commandes confondues, 646 fenêtres ont moins de 30 changements visibles, y compris les poses immobiles. Les combats denses de campagne atteignent 35,82 présentations/s et 35,35 changements visibles/s en moyenne.

## Limite en surcharge artificielle

Le banc place 32 adversaires au cinquième étage, maintient la santé du joueur et alterne les rotations avec tir. Les 60 essais durent chacun 240 balayages. Les mouvements des adversaires peuvent varier selon le moment où le banc injecte les acteurs et où les commandes sont lues. La comparaison d’état à pas identique est celle de la campagne.

| Mesure sur les 60 essais | P43 | P44 |
|---|---:|---:|
| Présentations/s | 33,79 | 35,20 |
| Minimum sur 59 balayages | 30 | 32 |
| Fenêtres sous 30 sur 10 860 | 0 | 0 |
| Intervalles de trois balayages | 454 | 111 |
| Essais comportant au moins un tel intervalle | 60 | 55 |

La fréquence moyenne sur fenêtre respecte le seuil. Dans ce test extrême, une attente isolée peut encore atteindre 50,69 ms. Les résultats proviennent de Geolith sur l’atelier IR68-PC. Il n’y a pas eu de mesure sur une carte MVS physique.

## Contrôles de non-régression

- 25 951 états de simulation et empreintes des murs identiques au témoin. Les listes et les bandes des objets concordent avec la P43 sur les 25 951 pas, indépendamment de leur numéro de balayage.
- Les 256 orientations fixes donnent les mêmes intersections et images. La rotation de 720 balayages reste dans l’atlas sur toutes les vues. Les 2 558 464 bandes murales vérifiées ne présentent aucune anomalie d’attribut.
- Dans l’essai 05, les deux soldats suivis disposent de bandes actives sur 41 présentations sur 41 entre les balayages 73 et 143. Les cinq essais filmés atteignent au maximum 96 bandes par ligne sur 709 contrôles, sans réservation refusée. Une occultation par un autre sprite reste possible.
- Les contrôles automatisés couvrent notamment les commandes, les réglages, les crédits, la mort, la reprise et le classement. Les 95 tests Rust de la bibliothèque et les 8 tests du compteur de cadence passent. Le calcul du temps à 70 Hz rend les mêmes quotients et restes sur 23 674 couples.
- La reconstruction propre à partir du correctif reproduit l’ELF. Le réassemblage avec la R32 et le réimport depuis les données locales donnent la même ROM. Les 67 108 864 octets de graphismes et les données hors programme restent identiques. Le fichier .neo complet occupe 70 651 904 octets.

## Vidéos et preuves

Les-25-intervalles.mp4 présente onze extraits synchronisés couvrant les 25 écarts. Les 1 710 balayages de chaque colonne ont été rapprochés du rejeu indépendant par leur numéro de page et leur empreinte de pixels. Comparaison-P43-P44.mp4 couvre cinq essais de surcharge. Rotation-P43-P44.mp4 montre la rotation continue. Les vidéos sont muettes et décodées intégralement pour vérification. Les vues proviennent du moteur exécuté dans Geolith. Le [dossier de mesures](mesures/p44/) contient les synthèses. Les traces et scripts de contrôle sont dans [l’archive des mesures](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Mesures.zip). Voir aussi [le moteur](Moteur.md), [la compilation](Compilation.md) et [la validation historique de la R31](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/dcf212c29ee6a12286385afce0a96c7952908837/docs/Validation.md).

SHA-256 de la ROM

    772f776cbb0d59d0a03d11586e7d92447ad3c5ec3e69e1e4fd8255229f22b9f2

SHA-256 des graphismes

    7cabb95a390ae67b9f656c51f81041ecadd29a4fe449c822c01d6b4b3e083fda
