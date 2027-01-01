# Wolf3D-NeoGeo

**Wolf3D-NeoGeo P49 pour AES et MVS** · Les dix cartes de l’épisode shareware sont jouables, étage secret compris. Le moteur calcule la vue pendant la partie. Il tourne sur le 68000 avec du code Rust `no_std` compilé par [IR68](https://github.com/mindofillusion/ir68), de l’assembleur et un pilote Z80 pour le YM2610.

## P49 · Jouer ou reconstruire

Dans le pack extrait, choisir **Wolf3D-NeoGeo-P49-AES.neo** pour le salon ou **Wolf3D-NeoGeo-P49-MVS.neo** pour la borne. Pour reconstruire depuis les données WL1 avec le kit, suivre le [guide de compilation](docs/Compilation.md).

En patrouille, les gardes et les SS utilisent les quatre phases de marche dans huit directions, sauf en très gros plan. Le son de mort du chien utilise le bruitage AdLib de la démo. Les graphismes et les sons changent, ce qui impose de réimporter les données pour migrer depuis une ancienne ROM.

Sur 60 scènes de surcharge à 32 ennemis, la P49 conserve **zéro intervalle de trois balayages**. Le minimum est de 35 présentations sur 59 balayages. Les contrôles portent aussi sur quatre parcours complets dans Geolith. Voir les [résultats et les limites](docs/Validation.md) et le [fonctionnement du masquage](docs/Moteur.md).

### Téléchargements P49

[**ROM AES · Salon**](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Wolf3D-NeoGeo-P49-AES.neo) · [**ROM MVS · Arcade**](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Wolf3D-NeoGeo-P49-MVS.neo) · [**Pack complet**](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Wolf3D-NeoGeo-P49.zip)

[Kit de construction](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Wolf3D-NeoGeo-P49-Kit.zip) · [Essais et relevés](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Wolf3D-NeoGeo-P49-Mesures.zip) · [Empreintes SHA-256](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/SHA256SUMS.txt)

[Vidéo comparative des patrouilles et du son des chiens](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p49/Comparaison-P48-P49.mp4) · [Guide AES](docs/Salon.md) · [Réglages MVS](docs/Reglages.md)

La vidéo utilise une scène contrôlée dans Geolith. Le premier tir, à 5,88 s, provient de la P48. Le second, à 7,84 s, provient de la P49.

Le pack réunit les deux ROM, les sources, les deux moteurs compilés, le kit, les guides et les mesures. Les archives de sources automatiques de GitHub demandent de [compiler les moteurs](docs/Compilation.md).

![Accueil de la version de salon](docs/images/titre-aes.png) ![Choix de la difficulté](docs/images/difficulte-aes.png)

## Lancer une partie

Choisir le système correspondant dans Geolith avec son propre BIOS. Démarrer à froid. Chaque ROM contient déjà les ressources converties de la démo WL1.

- **[AES · Salon](docs/Salon.md)** — Appuyer sur Start ou A. Choisir l’une des quatre difficultés avec Haut et Bas, puis valider avec A ou un nouvel appui sur Start. B revient à l’accueil. La partie démarre avec trois vies.
- **[MVS · Arcade](docs/Reglages.md)** — Start, une pièce ou A lance directement la partie. Le BIOS de la borne règle la difficulté, les vies par crédit et le son de la démo.

À l’accueil, **B** affiche les commandes et **C** les records. En fin d’étage, **A** permet de continuer. Pour saisir ses initiales, utiliser Haut, Bas et A. Gauche corrige la lettre précédente.

| Commande | En partie |
| --- | --- |
| Haut et bas | Avancer et reculer |
| Gauche et droite | Tourner |
| A | Attaquer |
| B | Ouvrir une porte, pousser un mur secret ou utiliser l’ascenseur |
| C + gauche ou droite | Faire un pas de côté |
| D | Changer d’arme hors tir |
| Start ou pièce sur MVS, Start sur AES | Ajouter un crédit, trois vies par défaut, jusqu’à 99 vies |

Une vie ordinaire ramène à l’entrée de l’étage. Au dernier décès, un crédit dans les dix secondes du **Continue** permet de se relever sur place. On peut tourner pendant la remontée. La protection de cinq secondes commence une fois debout.

## Quatre difficultés sur la borne

Le BIOS MVS propose les quatre choix de la version de salon. Le réglage initial est **Bring 'em on!** sur les deux machines. Si la borne a déjà mémorisé une configuration, vérifier la ligne **DIFFICULTE** après la mise à jour.

![Réglages MVS dans le BIOS](docs/images/softdip-mvs.png)

Sur la campagne MVS en difficulté maximale dans Geolith, la P49 atteint 35,714 présentations/s et 35,320 changements de pixels/s en moyenne. Le minimum est de 33 présentations sur 59 balayages. Les deux éditions conservent 64 Mio de graphismes.

[Résultats de campagne en difficulté normale et maximale](docs/Validation.md) · [Mesures audio de la P45](docs/Audio-P45.md)

## MVS · Régler la difficulté, les vies et le son

Ces réglages se changent **sans recompilation**. Avec le BIOS MVS standard, ouvrir le menu de la borne avant de lancer une partie.

1. **Geolith autonome avec interface Jolly Good** · Appuyer sur **Tab**, ouvrir **Emulator Settings**, choisir **Cartridge System → MVS (Arcade)** et **Setting Mode (DIP) → On**. Enregistrer avec **Save/Restore Settings → Save Settings**, puis relancer la ROM. Dans **RetroArch**, passer par **Menu rapide → Options du cœur**, choisir **System Type → Neo Geo MVS (Arcade)** et activer **Setting Mode**, puis fermer et rouvrir le contenu.
2. **Menu du BIOS** · Choisir **SETTING UP THE SOFT DIP → SLOT1 WOLF3D-NEOGEO**. Utiliser haut et bas pour sélectionner une ligne, **A** pour valider un menu et **A** ou **B** pour changer une valeur.
3. **Retour au jeu** · Appuyer deux fois sur **C** pour revenir au menu principal, remettre **Setting Mode** sur **Off** dans l’émulateur et enregistrer. Revenir au BIOS, choisir **EXIT** avec **A** et relancer à froid si nécessaire. Éviter la restauration automatique d’un ancien état.

| Réglage de la cartouche | Choix | Par défaut |
| --- | --- | --- |
| `VIES/CREDIT` | 2, 3, 4 ou 5 vies par crédit | 3 vies |
| `DIFFICULTE` | TRES FACILE, FACILE, BRING 'EM ON ou DIFFICILE | BRING 'EM ON |
| `SON DEMO` | AVEC ou SANS | AVEC |

Avec **5 VIES**, la partie commence avec 5 vies. Un nouvel appui sur **Start** ou une pièce ajoute 5 vies, jusqu’à 99. La P49 MVS lit ces entrées directement. Le tarif de **CABINET SETTING** ne change donc pas le nombre de vies accordées.

[Guide détaillé des réglages, du Continue et de l’importateur](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/docs/Reglages.md)

## Ce que fait la Neo Geo

![Plantes et table du premier étage](docs/images/salle.png) ![Couloir du premier étage](docs/images/couloir.png)

Chaque image utilise 64 rayons pour 320 colonnes d’écran. Le zoom horizontal et le retournement des tuiles permettent de ranger deux bandes de cinq pixels dans un même dessin. La couleur de fond change à l’horizon par interruption vidéo. Les objets disposent ainsi de 32 bandes par ligne en plus des 64 bandes des murs.

### Historique de la P44

La P44 répartit le dessin des murs et des objets sur deux pages. Dans Geolith MVS, la campagne complète atteint **36,33 présentations/s** en moyenne. La simulation reste à **23,675 pas/s** et la banque graphique occupe **64 Mio**. Les 25 attentes de trois balayages de la P43 ont disparu du parcours. Les 60 essais artificiels à 32 ennemis comptaient encore 111 attentes de trois balayages en P44. Les P48 et P49 les ont éliminées sur ce banc. La [validation](docs/Validation.md) distingue les présentations, les changements de pixels et les pas de simulation.

[![Deux vues du même balayage sous Geolith, avec la cadence de chaque version](docs/images/cadence-p44.png)](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Les-25-intervalles.mp4)

[Comparaison des 25 passages](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Les-25-intervalles.mp4) · [Combat à 32 ennemis](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Comparaison-P43-P44.mp4) · [Rotation](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Rotation-P43-P44.mp4)

## Construire et étudier le projet

- [Fonctionnement du moteur et changements depuis la R31](docs/Moteur.md) · [Relevés de cadence](docs/Validation.md).
- Le kit P49 inclus dans le pack utilise les neuf fichiers de l’édition WL1 prise en charge. La [notice](kit/LISEZ-MOI.md) détaille les réglages de difficulté, de vies et de son.
- Le [guide de compilation](docs/Compilation.md) explique comment reconstruire le moteur depuis les sources, puis fabriquer une cartouche.
- [Simulation et rendu](src/game.rs) · [Traversée de la grille](src/fps68.s) · [Projection des murs](src/wall68.s) · [Sprites](src/scan68.s) · [Audio Z80](src/ym2610.asm) · [Importateur](kit/importer.py).
- Le dossier [ir68](ir68/) contient les composants utilisés pour cette révision. Les modules de [masquage des sprites](https://github.com/mindofillusion/ir68/blob/51491c8e9a9baec5c993462e23113e5a8ba17cdd/neogeo/port/ir68_3d/sprite_mask.md) sont partagés avec IR68. Le [dépôt IR68](https://github.com/mindofillusion/ir68) suit l’évolution du compilateur et des bibliothèques.

## Crédits

Projet indépendant dirigé par [mindofillusion](https://github.com/mindofillusion), développé avec Codex d’OpenAI. Wolfenstein 3D est un jeu d’id Software. Les graphismes, cartes et sons proviennent de l’épisode shareware. Musique originale de Bobby Prince. Les droits sur les éléments d’origine restent à leurs titulaires respectifs. Aucun BIOS ni épisode commercial n’est inclus.

## Licence

La [licence MIT](LICENSE) couvre le code et la documentation créés pour ce portage Neo Geo. Les éléments de Wolfenstein 3D, notamment les cartes, les graphismes, les sons et les musiques de l’épisode shareware, restent soumis aux droits de leurs auteurs, y compris dans les ROM. Les composants tiers conservent leurs propres licences.
