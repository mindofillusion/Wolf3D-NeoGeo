# Wolf3D-NeoGeo

**Peut-on jouer au premier épisode de Wolfenstein 3D sur une Neo Geo MVS ?** Les dix cartes de l’épisode shareware sont jouables, étage secret compris. Le moteur calcule la vue pendant la partie. Il tourne sur le 68000 avec du code Rust `no_std` compilé par [IR68](https://github.com/mindofillusion/ir68), de l’assembleur et un pilote Z80 pour le YM2610.

[**Télécharger la ROM .neo**](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31/Wolf3D-NeoGeo.neo) · [**Package complet R31**](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31/Wolf3D-NeoGeo-R31.zip) · [Réglages MVS](docs/Reglages.md) · [Toutes les archives](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/tag/r31)

![Accueil du jeu](docs/images/titre.png) ![Gardes à l’étage 5](docs/images/etage5.png)

## Lancer une partie

1. Ouvrir `Wolf3D-NeoGeo.neo` dans Geolith en mode MVS avec son propre BIOS Neo Geo. La cartouche contient les données converties de l’édition WL1. Aucun fichier DOS supplémentaire n’est nécessaire pour jouer.
2. Démarrer à froid. Appuyer sur **Start** pour créditer et commencer, ou sur **B** pour afficher les commandes.
3. En fin d’étage, appuyer sur **A** pour continuer. La saisie du nom utilise haut, bas et A. Gauche corrige la lettre précédente.

| Commande | En partie |
| --- | --- |
| Haut et bas | Avancer et reculer |
| Gauche et droite | Tourner |
| A | Attaquer |
| B | Ouvrir une porte, pousser un mur secret ou utiliser l’ascenseur |
| C + gauche ou droite | Faire un pas de côté |
| D | Changer d’arme hors tir |
| Start ou pièce | Ajouter un crédit, trois vies par défaut, jusqu’à 99 vies |

Une vie ordinaire ramène à l’entrée de l’étage. Au dernier décès, un crédit dans les dix secondes du **Continue** permet de se relever sur place. On peut tourner pendant la remontée. La protection de cinq secondes commence une fois debout.

## Régler la difficulté, les vies et le son

Ces réglages se changent **sans recompilation**. Avec le BIOS MVS standard, ouvrir le menu de la borne avant de lancer une partie.

1. **Geolith autonome avec interface Jolly Good** · Appuyer sur **Tab**, ouvrir **Emulator Settings**, choisir **Cartridge System → MVS (Arcade)** et **Setting Mode (DIP) → On**. Enregistrer avec **Save/Restore Settings → Save Settings**, puis relancer la ROM. Dans **RetroArch**, passer par **Menu rapide → Options du cœur**, choisir **System Type → Neo Geo MVS (Arcade)** et activer **Setting Mode**, puis fermer et rouvrir le contenu.
2. **Menu du BIOS** · Choisir **SETTING UP THE SOFT DIP → SLOT1 WOLF3D-NEOGEO**. Utiliser haut et bas pour sélectionner une ligne, **A** pour valider un menu et **A** ou **B** pour changer une valeur.
3. **Retour au jeu** · Appuyer deux fois sur **C** pour revenir au menu principal, remettre **Setting Mode** sur **Off** dans l’émulateur et enregistrer. Revenir au BIOS, choisir **EXIT** avec **A** et relancer à froid si nécessaire. Éviter la restauration automatique d’un ancien état.

| Réglage de la cartouche | Choix | Par défaut |
| --- | --- | --- |
| `VIES/CREDIT` | 2, 3, 4 ou 5 vies par crédit | 3 vies |
| `DIFFICULTE` | NORMALE ou DIFFICILE | NORMALE |
| `SON DEMO` | AVEC ou SANS | AVEC |

Avec **5 VIES**, la partie commence avec 5 vies. Un nouvel appui sur **Start** ou une pièce ajoute 5 vies, jusqu’à 99. La R31 lit ces entrées directement. Le tarif de **CABINET SETTING** ne change donc pas le nombre de vies accordées.

[Guide détaillé des réglages, du Continue et de l’importateur](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/docs/Reglages.md)

## Ce que fait la Neo Geo

![Plantes et table du premier étage](docs/images/salle.png) ![Couloir du premier étage](docs/images/couloir.png)

Chaque image utilise 64 rayons pour 320 colonnes d’écran. Le zoom horizontal et le retournement des tuiles permettent de ranger deux bandes de cinq pixels dans un même dessin. La couleur de fond change à l’horizon par interruption vidéo. Les objets disposent ainsi de 32 bandes par ligne en plus des 64 bandes des murs.

La R31 corrige les ouvertures au fond des longs couloirs et les disparitions de mobilier pendant les rotations. Sur Geolith, la campagne atteint **23,68 images/s en moyenne** avec une banque graphique de **64 Mio**. Les [mesures détaillées](docs/Validation.md) distinguent la partie complète, les scènes imposées et les combats de charge.

## Construire et étudier le projet

- La [variante R31 IR68](docs/Compilation.md#variante-r31-ir68) reconstruit le moteur avec les bibliothèques consolidées. Le [kit IR68](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31-ir68/Wolf3D-NeoGeo-R31-IR68-Kit.zip) accepte la cartouche d’origine. Les [résultats sous Geolith](docs/Validation.md#variante-r31-ir68) permettent de comparer les deux versions.
- Le [kit prêt à importer](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/r31/Wolf3D-NeoGeo-R31-Kit.zip) utilise les neuf fichiers de l’édition WL1 prise en charge. La [notice](kit/LISEZ-MOI.md) détaille les réglages de difficulté, de vies et de son.
- Le [guide de compilation](docs/Compilation.md) explique comment reconstruire le moteur depuis les sources, puis fabriquer une cartouche.
- [Simulation et rendu](src/game.rs) · [Traversée de la grille](src/fps68.s) · [Projection des murs](src/wall68.s) · [Sprites](src/scan68.s) · [Audio Z80](src/ym2610.asm) · [Importateur](kit/importer.py).
- Le dossier [ir68](ir68/) contient les composants utilisés pour cette révision. Le [dépôt IR68](https://github.com/mindofillusion/ir68) suit l’évolution du compilateur et des bibliothèques.

## Crédits

Projet indépendant dirigé par [mindofillusion](https://github.com/mindofillusion), développé avec Codex d’OpenAI. Wolfenstein 3D est un jeu d’id Software. Les graphismes, cartes et sons proviennent de l’épisode shareware. Musique originale de Bobby Prince. Les droits sur les éléments d’origine restent à leurs titulaires respectifs. Aucun BIOS ni épisode commercial n’est inclus.
