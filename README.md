# Wolf3D-NeoGeo

**Peut-on jouer au premier épisode de Wolfenstein 3D sur une Neo Geo MVS ?** Les dix cartes de l’épisode shareware sont jouables, étage secret compris. Le moteur calcule la vue pendant la partie. Il tourne sur le 68000 avec du code Rust `no_std` compilé par [IR68](https://github.com/mindofillusion/ir68), de l’assembleur et un pilote Z80 pour le YM2610.

## P45 · Son en combat dense

La P45 corrige les pertes de bruitages lors des attaques simultanées. Sur les 60 combats de surcharge, le Z80 déclenche les 20 240 effets reçus. Le son reste identique à la P44 sur le parcours de campagne. [Analyse audio et limites](docs/Audio-P45.md) · [Réglages MVS](docs/Reglages.md)

Pour obtenir la P45, utiliser le kit compilé de cette révision et la [ROM de référence P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo.neo). Depuis une copie Git, [compiler le kit](docs/Compilation.md) au préalable.

    python3 kit/reconstruire.py Wolf3D-NeoGeo.neo Wolf3D-NeoGeo-P45.neo
    python3 verifier.py Wolf3D-NeoGeo-P45.neo


![Accueil du jeu](docs/images/titre.png) ![Gardes à l’étage 5](docs/images/etage5.png)

## Lancer une partie

1. Ouvrir la cartouche P45 dans Geolith en mode MVS avec son propre BIOS Neo Geo. La cartouche contient les données converties de l’édition WL1. Aucun fichier DOS supplémentaire n’est nécessaire pour jouer.
2. Démarrer à froid, sans restaurer un état instantané d’une ancienne version. Appuyer sur **Start** pour créditer et commencer, ou sur **B** pour afficher les commandes.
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

Avec **5 VIES**, la partie commence avec 5 vies. Un nouvel appui sur **Start** ou une pièce ajoute 5 vies, jusqu’à 99. La P44 lit ces entrées directement. Le tarif de **CABINET SETTING** ne change donc pas le nombre de vies accordées.

[Guide détaillé des réglages, du Continue et de l’importateur](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/docs/Reglages.md)

## Ce que fait la Neo Geo

![Plantes et table du premier étage](docs/images/salle.png) ![Couloir du premier étage](docs/images/couloir.png)

Chaque image utilise 64 rayons pour 320 colonnes d’écran. Le zoom horizontal et le retournement des tuiles permettent de ranger deux bandes de cinq pixels dans un même dessin. La couleur de fond change à l’horizon par interruption vidéo. Les objets disposent ainsi de 32 bandes par ligne en plus des 64 bandes des murs.

La P44 répartit le dessin des murs et des objets sur deux pages. Dans Geolith MVS, la campagne complète atteint **36,33 présentations/s** en moyenne. La simulation reste à **23,675 pas/s** et la banque graphique occupe **64 Mio**. Les 25 attentes de trois balayages de la P43 ont disparu du parcours. Les 60 essais artificiels à 32 ennemis gardent 111 attentes isolées de trois balayages. La [validation](docs/Validation.md) distingue les présentations, les changements de pixels et les pas de simulation.

[![Deux vues du même balayage sous Geolith, avec la cadence de chaque version](docs/images/cadence-p44.png)](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Les-25-intervalles.mp4)

[Comparaison des 25 passages](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Les-25-intervalles.mp4) · [Combat à 32 ennemis](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Comparaison-P43-P44.mp4) · [Rotation](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Rotation-P43-P44.mp4)

## Construire et étudier le projet

- [Fonctionnement du moteur et changements depuis la R31](docs/Moteur.md) · [Relevés de cadence](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Mesures.zip).
- L’ancien [kit P44](https://github.com/mindofillusion/Wolf3D-NeoGeo/releases/download/p44/Wolf3D-NeoGeo-P44-Kit.zip) utilise les neuf fichiers de l’édition WL1 prise en charge. La [notice](kit/LISEZ-MOI.md) détaille les réglages de difficulté, de vies et de son.
- Le [guide de compilation](docs/Compilation.md) explique comment reconstruire le moteur depuis les sources, puis fabriquer une cartouche.
- [Simulation et rendu](src/game.rs) · [Traversée de la grille](src/fps68.s) · [Projection des murs](src/wall68.s) · [Sprites](src/scan68.s) · [Audio Z80](src/ym2610.asm) · [Importateur](kit/importer.py).
- Le dossier [ir68](ir68/) contient les composants utilisés pour cette révision. Le [dépôt IR68](https://github.com/mindofillusion/ir68) suit l’évolution du compilateur et des bibliothèques.

## Crédits

Projet indépendant dirigé par [mindofillusion](https://github.com/mindofillusion), développé avec Codex d’OpenAI. Wolfenstein 3D est un jeu d’id Software. Les graphismes, cartes et sons proviennent de l’épisode shareware. Musique originale de Bobby Prince. Les droits sur les éléments d’origine restent à leurs titulaires respectifs. Aucun BIOS ni épisode commercial n’est inclus.
