# P47 · Jouer sur Neo Geo AES

![Accueil AES](images/titre-aes.png) ![Choix de la difficulté](images/difficulte-aes.png)

Charger **Wolf3D-NeoGeo-P47-AES.neo** avec le BIOS AES et démarrer à froid. Dans Geolith, choisir le système domestique AES. Éviter les sauvegardes instantanées d’une autre version. Le BIOS reste à fournir par le joueur.

1. Appuyer sur **Start** ou **A** à l’accueil, pendant la démonstration ou depuis le classement. L’écran de difficulté s’ouvre. Relâcher le bouton.
2. Choisir avec **Haut / Bas**. Le pistolet, la ligne jaune et le portrait suivent la sélection. **B** revient à l’accueil.
3. Appuyer sur **A** ou à nouveau sur **Start**. Le premier étage démarre avec **trois vies**, même si Start reste enfoncé. La difficulté reste la même jusqu’à la fin de la partie.

| Difficulté | Adversaires à l’étage 1 | Dégâts reçus | Points de vie de Hans |
| --- | ---: | --- | ---: |
| Can I play, Daddy? | 11 | Quart, arrondi inférieur | 850 |
| Don't hurt me. | 11 | Normaux | 950 |
| Bring 'em on! | 20 | Normaux | 1 050 |
| I am Death incarnate! | 37 | Normaux | 1 200 |

Ces quatre réglages sont aussi disponibles dans les [Soft DIP MVS](Reglages.md). Le curseur se place sur **Bring 'em on!** au démarrage. Les deux premiers choix utilisent les mêmes emplacements d’adversaires. Le troisième ajoute les renforts intermédiaires et le quatrième active tous les groupes WL1. Références chez id Software pour [les groupes](https://github.com/id-Software/wolf3d/blob/master/WOLFSRC/WL_GAME.C), [les dégâts](https://github.com/id-Software/wolf3d/blob/master/WOLFSRC/WL_AGENT.C) et [la résistance des ennemis](https://github.com/id-Software/wolf3d/blob/master/WOLFSRC/WL_ACT2.C).

## Crédits et reprise

- En jeu, chaque **nouvel appui sur Start** donne trois vies de plus, dans la limite de 99. Maintenir le bouton ne répète pas l’action.
- S’il reste une vie après la chute, la reprise se fait à l’entrée de l’étage.
- Après la dernière vie, relâcher **Start** et appuyer pendant les dix secondes de **Continue ?**. Le joueur se relève **sur place avec trois vies**. La carte, les clés, le score et la difficulté sont conservés.
- Seule la rotation est disponible pendant la remontée. Les cinq secondes de protection commencent une fois debout. Le portrait du bandeau en indique la durée restante.

L’aide s’ouvre avec **B** à l’accueil. **C** affiche les scores, conservés en mémoire pendant la session AES. Pour une borne, charger la [version MVS](Reglages.md) et régler les Soft DIP avant la partie.

## Intégration dans le moteur

Le [mode 12](../src/salon.rs) est réservé à la nouvelle partie AES. Le premier Start est consommé à l’ouverture. Les changements d’étage et les reprises empruntent les routines communes du jeu. Le pilote de salon ignore le monnayeur et le jeu ne consulte pas la sauvegarde de la borne.

L’[importateur](../kit/outils/accueil.py) place le fond du menu à l’offset 0x1DC000 du programme et les quatre sélections à partir de 0x1DCA00. À chaque mouvement, le 68000 actualise six palettes et 48 cases FIX pour le portrait et le pointeur. Le texte reste en place. La [table des tuiles](../kit/outils/pack.py) déduplique aussi les portraits du bandeau sur AES. Cette version utilise 4 054 des 4 096 tuiles FIX disponibles. La banque C des sprites et des murs reste identique entre les éditions.
