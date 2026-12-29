# Validation de Wolf3D-NeoGeo R31

## Variante R31 IR68

Le 29 décembre 2026, le moteur a été reconstruit sur le SSD de SER5 avec [IR68 b175c3a](https://github.com/mindofillusion/ir68/tree/b175c3a4b538554fc703640a3fe6c1cba1906dc3/neogeo). Le programme 68000 passe de 38 792 à 38 760 octets. Le démarrage reste à 1 246 octets et ses adresses changent. Les deux tables et le pilote Z80 sont identiques. La cartouche de référence a fourni les ressources WL1 déjà converties. Les 29 708 octets différents se trouvent tous dans les 64 premiers Kio de P1. La banque C et les réglages MVS sont inchangés.

Le [cœur Geolith](https://github.com/libretro/geolith-libretro/tree/b165a0dfbfcb3b048f6da3f61cbeab2cc57f9a43) instrumenté en mode MVS reçoit le même enregistrement de manette sur les deux cartouches. Les 67 145 pas après amorçage reproduisent les [45 transitions de référence](mesures/state.json). Les 26 179 relevés de jeu concordent octet par octet. Les dix cartes sont terminées, étage secret compris, avec 29 900 points. Le score reste inscrit après retour au titre et réinitialisation de la borne émulée.

### Comparaison des flux

Les 43 captures de contrôle sont identiques. La comparaison de chaque balayage révèle néanmoins **43 pixels différents au total** sur sept images de 320 × 224 pixels. Chaque écart touche quatre à huit pixels sur une seule ligne. Les indices, comptés depuis zéro après l’amorçage, sont 12 443, 35 271, 35 288, 42 521, 48 903, 56 834 et 58 718. Les 67 138 autres images concordent. La sonde initialise explicitement la palette à réseau de résistances de Geolith. Les captures d’une première passe avec palette non initialisée ont été écartées.

Sur 67 145 blocs audio stéréo bruts, 536 diffèrent. Pour 166 blocs, réunir les deux balayages consécutifs de chaque paire redonne les mêmes échantillons. Les 370 autres se répartissent en 19 séquences de même longueur cumulée pour les deux versions, dont les échantillons diffèrent. Les écarts ont été reproduits sur un second passage. Ce contrôle numérique ne détermine pas leur audibilité.

### Cadence et portée des essais

Les [mesures par carte](mesures/mesures.json) sont identiques, y compris les moyennes de 23,676 images/s en jeu et 23,668 en combat. Le minimum sur 24 intervalles reste à 23,286. Les [contrôles des objets et des deux couloirs](mesures/angles.json) reproduisent les valeurs R31. Aucun trou sur les 130 angles fixes ni sur les 760 balayages en rotation. La séparation du ciel et du sol se stabilise à la ligne 92.

Du titre à la vérification du classement, la sonde ne relève aucune erreur ni aucun dépassement de la limite de 96 sprites par ligne. Le compteur brut, lu séparément hors jeu, indique 36 193 dépassements pendant l’amorçage et 36 139 supplémentaires à la réinitialisation sur chaque cartouche. La mesure ne couvre ni une fermeture complète de Geolith, ni une borne physique. Les essais synthétiques à 32 adversaires du tableau historique n’ont pas été répétés pour cette variante.

- ROM IR68 · `c865d95419ea3a733f4454008f3af48c577ddb9ba8dcd91453e2fdb13da3c675`
- Entrées de manette · `b18b3474cd28419e590da275648a9233e938dd818a918b36c3b8b1c2ed21878f`
- Relevés de jeu · `0c893b5e0989144f4a13fb3ecdcc7e01904f458e1064f91e6e3b546c995e6ba1`

## R31 d’origine

[Mesures par carte](mesures/mesures.json) · [États de la campagne](mesures/state.json) · [Contrôles des angles](mesures/angles.json)

## Reconstruction et jeu

L’importateur a produit la même ROM dans l’atelier de compilation et sur la machine de test. Une seconde compilation a régénéré les métadonnées Rust à partir des sources, puis les bibliothèques et le moteur. L’empreinte obtenue est identique. Le nouveau nom figure dans l’en-tête du fichier .neo et dans la fiche MVS. Ces deux libellés sont les seules différences binaires avec la cartouche R31 précédemment validée.

La cartouche distribuée a été essayée dans Geolith instrumenté, en mode MVS. Une partie automatisée enregistrée a été rejouée avec les entrées de manette, sans injection de position pendant la campagne. Les cartes ont été terminées dans l’ordre 1, 10, 2, 3, 4, 5, 6, 7, 8 et 9, pour un score de 29 900 points. Le replay ne renseigne pas les champs de parcours du pilote automatique. La séquence des écrans de bilan et de victoire figure dans le tableau `events` du fichier d’états.

| Mesure | Résultat |
| --- | ---: |
| Images par seconde en jeu, sur 26 162 intervalles | 23,676 |
| Images par seconde en combat, sur 6 708 intervalles | 23,668 |
| Minimum de campagne sur 24 intervalles consécutifs | 23,286 |
| Erreurs et débordements signalés par la sonde | 0 |
| Taille de la banque graphique C | 67 108 864 octets |

La cadence se déduit des changements du compteur de présentation du jeu à 59,185 balayages par seconde, hors pauses et transitions. Le test de charge distinct de la R31, avant changement de libellé, plaçait 32 adversaires sur la carte 5 en difficile. Sur les 20 essais, 16 ont duré assez longtemps pour mesurer 24 intervalles consécutifs. Le minimum était de 20,292 images/s. Le joueur est mort plus tôt dans les quatre autres essais. Ces résultats portent sur l’émulation et ne garantissent pas la cadence sur une borne physique.

## Couloirs et objets

Les contrôles suivants utilisent des poses imposées au premier étage, avec les mêmes coordonnées sur les deux révisions. Les angles sont en 256ᵉˢ de tour, les positions en 256ᵉˢ de case. Pour chaque mur, la sonde lit les intersections et recherche les bandes vides de cinq pixels au niveau de l’horizon.

| Scène | R30 | R31 |
| --- | ---: | ---: |
| Angles troués devant la porte de sortie, sur 65 | 13 | 0 |
| Angles troués dans le long couloir, sur 65 | 48 | 0 |
| Balayages troués pendant deux rotations dans les deux couloirs, sur 760 | 116 | 0 |
| Disparitions de la table de droite, sur 46 positions | 24 | 0 |
| Disparitions des deux plantes, sur 21 angles chacune | 11 et 15 | 0 et 0 |
| Disparitions de la table au cours de cette rotation, sur 21 angles | 5 | 0 |

Les deux poses de couloir sont (4270, 4224) au cap 128 et (614, 5632) au cap 64. Chaque balayage angulaire couvre 32 unités de part et d’autre du cap. Le contrôle par manette utilise 190 balayages par sens et par position. Pour la végétation, la position est (1633, 12047) et le cap passe de 24 à 4. La sonde compare la scène complète à une référence où chaque objet est rendu séparément. Les deux valeurs associées à chaque objet dans `angles.json` indiquent le nombre de pixels de référence puis le nombre retrouvé aux mêmes coordonnées. Une sortie du champ ne compte pas comme une disparition.

La R31 suit les rayons jusqu’aux murs et emploie une table de hauteur dédiée au-delà de 16 cases. L’interruption vidéo change la couleur du fond à l’horizon. Le sol débute à la ligne 92. L’affichage conserve les limites de huit objets candidats et de 96 bandes par ligne. Des scènes plus denses peuvent encore saturer ces limites.

## Empreintes SHA-256

- ROM R31 · `53792c870b06dec4527756bd17c9526e2f22568e4e8f49ff7dc69334615bff49`
- Banque C · `ac77699b17228d4f873c95285a92aa635431c1d4b28b74bcbc2fdd2a2f047f70`
