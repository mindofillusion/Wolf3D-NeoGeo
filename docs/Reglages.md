# Wolf3D-NeoGeo P48 · Réglages de la borne

Pour la version de salon, consulter le [guide AES](Salon.md).

**Pour la ROM MVS**, choisir le mode **MVS (Arcade)**. Les réglages se trouvent dans le BIOS de la borne. Le bouton B de l’accueil affiche les commandes du jeu.

## 1. Ouvrir le menu de réglage

### Geolith autonome avec interface Jolly Good

1. Charger la cartouche. Appuyer sur **Tab** et choisir **Emulator Settings**. Utiliser les flèches et **Entrée**. **Tab** ou la flèche gauche remonte d’un niveau.
2. Choisir **Cartridge System → 1 = MVS (Arcade)** et **Setting Mode (DIP) → 1 = On**.
3. Revenir au menu principal de Geolith, choisir **Save/Restore Settings → Save Settings**, puis fermer et relancer Geolith avec la ROM.

Si le menu diffère, les paramètres équivalents de la version autonome Jolly Good sont `system = 1` et `settingmode = 1` dans la section `[geolith]` de `geolith.ini`. Fermer l’émulateur avant de modifier les lignes existantes. Après réglage, garder `system = 1` et remettre `settingmode = 0`.

### Geolith dans RetroArch

1. Ouvrir **Menu rapide → Options du cœur**. Choisir **System Type → Neo Geo MVS (Arcade)** et activer **Setting Mode (Restart, DIP Switch)**.
2. Fermer le contenu puis rouvrir la cartouche. Pour insérer une pièce en partie, utiliser **Select/Coin**. Dans la configuration standard du cœur, **L3** du joueur 1 correspond à **Test** et **R3** à **Service**. Les affectations physiques dépendent de la manette.

### Borne MVS avec BIOS standard

Appuyer sur **TEST** pour accéder aux réglages de la borne. Si le jeu est déjà lancé et ne réagit pas, utiliser le mode de réglage au démarrage avec le commutateur matériel **DIP 1**. Remettre celui-ci sur **OFF** avant de revenir au jeu. Les intitulés peuvent varier avec la langue ou un BIOS alternatif.

## 2. Régler la cartouche

Dans le BIOS, sélectionner **SETTING UP THE SOFT DIP** avec **A**, puis la ligne **SLOT1 WOLF3D-NEOGEO**. Sur un système à plusieurs emplacements, choisir celui qui affiche le nom du jeu. Utiliser **haut/bas** pour changer de ligne et les boutons Neo Geo **A/B** pour parcourir les valeurs.

| Ligne | Réglage initial | Effet |
| --- | --- | --- |
| `VIES/CREDIT` | 3 VIES | Choisir 2, 3, 4 ou 5 vies à chaque crédit, y compris au Continue. |
| `DIFFICULTE` | BRING 'EM ON | Quatre niveaux décrits ci-dessous. |
| `SON DEMO` | AVEC | SANS coupe le son de la boucle de présentation. Le son revient quand la partie commence. |

![Soft DIP au premier démarrage (capture P46)](images/softdip-mvs.png)

### Choisir la difficulté

Sur la ligne **DIFFICULTE**, appuyer sur **A** pour avancer ou sur **B** pour reculer. Les quatre positions correspondent au [menu AES](Salon.md). Le BIOS affiche douze caractères par valeur.

| Soft DIP MVS | Choix AES | Adversaires à l’étage 1 | Dégâts | PV de Hans | Option du kit |
| --- | --- | ---: | --- | ---: | --- |
| TRES FACILE | Can I play, Daddy? | 11 | Quart | 850 | `tres-facile` |
| FACILE | Don't hurt me. | 11 | Normaux | 950 | `facile` |
| **BRING 'EM ON** | **Bring 'em on!** | **20** | Normaux | **1 050** | `normale` |
| DIFFICILE | I am Death incarnate! | 37 | Normaux | 1 200 | `difficile` |

Le troisième choix est inscrit par défaut dans la cartouche. Un appui sur A à partir de ce choix suffit pour jouer au maximum. La démo automatique reste au premier niveau de difficulté. Elle restitue le réglage de la borne au lancement de la partie.

**Mise à jour depuis la P45** — Le numéro de cartouche reste 0x0729. Si le BIOS réutilise un réglage enregistré, les anciens indices 0 et 1 correspondent désormais aux deux premières lignes. Pour retrouver les anciennes conditions NORMALE ou DIFFICILE, sélectionner respectivement TRES FACILE ou DIFFICILE. Pour utiliser le nouveau réglage par défaut, sélectionner BRING 'EM ON. Conserver la mémoire des scores.

## 3. Sauvegarder et vérifier

1. Appuyer sur **C** pour revenir au choix de la cartouche, puis de nouveau sur **C** pour revenir au menu principal du BIOS.
2. Dans Geolith, remettre **Setting Mode** sur **Off**. En version autonome, enregistrer de nouveau avec **Save/Restore Settings → Save Settings**. Revenir au BIOS et valider **EXIT** avec **A**. Si le BIOS demande de désactiver le DIP 1, vérifier que ce mode est bien coupé.
3. Relancer la ROM à froid si nécessaire. Le jeu lit les réglages au démarrage. Ne pas restaurer une sauvegarde instantanée créée avant le changement.
4. Pour vérifier le résultat, choisir **5 VIES**, lancer une nouvelle partie avec **Start** et regarder **LIVES**. Le compteur commence à 5. Relâcher puis presser **Start** une deuxième fois pour passer à 10. Si le réglage disparaît au prochain lancement, vérifier que l’émulateur conserve la mémoire de sauvegarde MVS.

Pour retrouver les réglages de la publication, choisir **3 VIES**, **BRING 'EM ON** et **AVEC** dans ce même menu. Il est inutile d’effacer les classements ou de réinitialiser toute la mémoire de la borne.

## Comment fonctionnent les crédits

- À l’accueil, **Start**, une pièce ou **A** lance une partie avec le nombre de vies choisi.
- Pendant la partie, chaque nouvel appui sur **Start** ou chaque impulsion du monnayeur ajoute le nombre de vies choisi, dans la limite de **99**. Garder Start enfoncé ne répète pas l’opération. Si Start et la pièce sont détectés sur la même image, un seul crédit est ajouté.
- La P48 convertit directement les crédits en vies. Elle ne propose ni réserve de crédits séparée ni tarif configurable en pièces. Les paramètres de prix de **CABINET SETTING** ne modifient pas cette règle.
- S’il reste au moins une vie après la mort, le joueur repart à l’entrée de l’étage. Une fois les vies épuisées, attendre **Continue ?**, relâcher **Start** puis appuyer de nouveau, ou insérer une pièce dans les **10 secondes**. Le joueur se relève sur place avec le nombre de vies choisi. La rotation est possible pendant la remontée. La protection de cinq secondes commence une fois debout.

## 4. Personnalisation facultative avec le kit

### Fixer les valeurs par défaut dans la ROM

Depuis le dossier qui contient `importer.py`, après installation des dépendances, choisir un dossier de sortie neuf. Cet exemple donne **5 vies par crédit**, la difficulté **difficile** et une **présentation silencieuse**.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe importer.py "C:\Jeux\wolf3dsw.zip" --sortie P48-Difficile --vies 5 --difficulte difficile --son-demo sans
```

**Linux ou macOS avec l’environnement Python activé**

```bash
python3 importer.py "/chemin/wolf3dsw.zip" --sortie P48-Difficile --vies 5 --difficulte difficile --son-demo sans
```

| Option | Valeurs acceptées | Valeur si omise |
| --- | --- | --- |
| `--vies` | `2`, `3`, `4`, `5` | `3` |
| `--difficulte` | `tres-facile`, `facile`, `normale`, `difficile` | `normale` |
| `--son-demo` | `avec`, `sans` | `avec` |

Ouvrir `P48-Difficile/Wolf3D-NeoGeo.neo`. La section `defauts_mvs` de `rapport.json` indique les valeurs inscrites dans le fichier. Si le BIOS a déjà enregistré des réglages pour cette cartouche, les modifier dans **SLOT1**. Une ROM personnalisée a une empreinte différente de la P48 distribuée.

## Références

[Manuel MVS de SNK, réglages de la borne](https://markfixesstuff.com/wp-content/uploads/2026/11/SNK-Neo-Geo-MVS-MV-1A-Service-Manual.pdf#page=7) · [Interface Jolly Good](https://gitlab.com/jgemu/jgrf/-/blob/master/README) · [Paramètres de Geolith](https://gitlab.com/jgemu/geolith/-/blob/master/jg.c) · [Geolith dans RetroArch](https://docs.libretro.com/library/geolith/) · [Réglages MVS de la P48](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/src/softdip.inc) · [Lecture des crédits](https://github.com/mindofillusion/Wolf3D-NeoGeo/blob/main/src/protection.inc)
