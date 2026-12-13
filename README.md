# DigiWake – Firmware complet

**Version : 1.3** (affichée au démarrage sur le moniteur série, définie par `DIGIWAKE_VERSION` dans `include/config.h`)

Réveil sur NeuroBoard-S3 (ESP32-S3) : RTC DS1302, 4 matrices MAX7219 en carré 2×2 (16×16), 2 boutons, OLED SSD1306, buzzer passif, HC-SR04.
Le câblage est expliqué dans **[CABLAGE.md](CABLAGE.md)**.

## Compiler et téléverser

Ouvrir ce dossier dans VS Code avec PlatformIO, puis **Upload** (flèche →) et **Monitor** (prise).
En ligne de commande : `pio run -t upload` puis `pio device monitor`.
Si la carte `NeuroBoardS3` n'est pas installée sur le PC : `pio run -e esp32s3 -t upload`.

## Organisation du code

| Fichier | Rôle | Exigences |
|---|---|---|
| `include/config.h` | toutes les broches et constantes | |
| `src/main.cpp` | machine à états (heure / menu / alarme), moniteur série | EF1 à EF6 |
| `src/horloge.*` | RTC DS1302 (liaison 3 fils) | FS1, ET1.1, ET1.3 |
| `src/matrice.*` | écran 16×16 : chiffres 5×7 qui défilent, barre de progression des secondes, cloche, PM | FS2, ET2.1–2.3, ET3.1 |
| `src/boutons.*` | anti-rebond 30 ms, appui court / long / répété | FS3 |
| `src/oled.*` | pilote SSD1306 écrit avec Wire (menu des réglages) | FS5, ET3.2, ET5.1, ET5.2 |
| `src/buzzer.*` | lecteur de mélodie non bloquant avec `ledcWriteTone()` | FS4, ET4.1–4.2, ET4.6 |
| `src/melodies.h` | 5 mélodies (< 10 s) en tableaux `const` → mémoire Flash : Frère Jacques, Au clair de la lune, Lever de soleil, Tetris (Korobeiniki), Machine à laver (La Truite de Schubert) | ET3.6, ET4.3–4.5 |
| `src/ultrason.*` | HC-SR04, détection de la main (distance plus courte que la référence) | FS6, ET6.1 |
| `src/reglages.*` | sauvegarde des réglages en Flash (Preferences) | |

## Utilisation

| Situation | BTN1 (GPIO 1) | BTN2 (GPIO 2) |
|---|---|---|
| Heure affichée | ouvre le menu | réveil ON / OFF |
| Menu | réglage suivant (court) · enregistrer et sortir (long) | +1 (maintenu : défile vite) |
| Alarme qui sonne | **arrêt définitif** | **arrêt définitif** |
| Snooze en attente | annule le réveil | annule le réveil |

Main devant le capteur pendant l'alarme → mélodie coupée immédiatement, nouvelle sonnerie après la durée de snooze.

Ordre du menu : Heure → Minutes (réglées sur la **matrice**, le chiffre réglé clignote) → Heure du réveil → Minutes du réveil (sur l'**OLED**) → Réveil ON/OFF → Format 24h / 12h AM-PM → Mélodie (on l'entend en la choisissant) → Durée du snooze (1 à 30 min). Sans appui pendant 30 s, le menu se ferme et enregistre.

Sur la matrice (16×16) : les heures en haut, les minutes en bas. Quand un chiffre change, l'ancien fait un petit saut puis tombe, et le nouveau tombe d'en haut, s'écrase un instant au sol, rebondit et se pose (courbe de ressort amorti).
Au milieu (les 2 lignes centrales, 32 LEDs) : les 4 LEDs du centre clignotent à chaque seconde, et les 28 autres forment une barre de gauche à droite : 14 LEDs sur la ligne du haut pour 0-29 s, 14 sur la ligne du bas pour 30-59 s (une LED de plus toutes les 2,1 s environ). Coin haut-gauche = réveil activé (clignote pendant un snooze), coin haut-droit = PM en mode 12h. Pendant l'alarme, les chiffres clignotent.

## Moniteur série (115200 bauds)

| Commande | Effet |
|---|---|
| `2026-12-07 14:30:00` | règle la date et l'heure |
| `sonner` | déclenche l'alarme tout de suite (pratique pour la démo) |
| `etat` | affiche les réglages |
| `test` | allume toutes les LEDs 3 s |

## Comment l'alarme fonctionne (pour l'algorigramme de la soutenance 2)

1. Toutes les 20 ms : lecture de la RTC.
2. À chaque nouvelle minute : si réveil activé et heure = heure du réveil (ou fin du snooze) → on mesure la distance de référence devant le HC-SR04 (médiane de 5 mesures), puis mode ALARME.
3. En mode ALARME, à chaque tour de boucle :
   - le buzzer avance d'une note quand la durée de la note est écoulée ; toutes les 10 s la mélodie recommence (ET4.6) ;
   - toutes les 60 ms une mesure HC-SR04 ; 2 mesures de suite nettement plus courtes que la référence (au moins 8 cm ou 20 % de moins, ou < 10 cm) → snooze (heure actuelle + durée de snooze) ;
   - si un bouton est enfoncé → arrêt définitif, sans attendre le relâchement.
4. Rien n'est bloquant (pas de `delay()` dans la mélodie) : c'est ce qui permet d'arrêter l'alarme « à tout moment » (ET6.4).

## Programme de debug du HC-SR04

`src/debug/debug_ultrason.cpp` est un petit programme séparé (il n'est pas compilé dans le firmware) qui teste le capteur tout seul. Il affiche toutes les 100 ms, sur le moniteur série et sur l'OLED s'il est branché : la durée brute de l'écho, la distance, la référence, et « PROCHE » quand la main serait détectée par le réveil. Il signale aussi un ECHO bloqué à 1 (problème de câblage). Taper `r` dans le moniteur pour refaire la référence.

Dans VS Code : choisir l'environnement **env:debug_ultrason** (barre du bas), puis Upload et Monitor. En ligne de commande : `pio run -e debug_ultrason -t upload` puis `pio device monitor`. Revenir ensuite à **env:NeuroBoardS3** pour remettre le réveil.

## Tests unitaires des modules logiciels (soutenance 2)

Chaque module a son programme de test dans `src/tests/` et son environnement PlatformIO. Le programme appelle les vraies fonctions du module et écrit `OK` / `ECHEC` sur le moniteur série, puis un bilan `MODULE VALIDE` ou `MODULE NON VALIDE`.

| Environnement | Module testé | Tests |
|---|---|---|
| `test_horloge` | `horloge.cpp` (RTC) | init, comptage pendant une coupure, précision sur 10 s, écriture/relecture, passage de minuit |
| `test_matrice` | `matrice.cpp` | 256 LEDs, 10 chiffres, barre des secondes, indicateurs, durée d'envoi, démo accélérée |
| `test_boutons` | `boutons.cpp` | 5 appuis = 5 COURT, LONG à 800 ms, REPETE toutes les 150 ms |
| `test_oled` | `oled.cpp` | présence 0x3C, durée d'envoi, mires, branchement à chaud |
| `test_buzzer` | `buzzer.cpp` + `melodies.h` | fréquences (oscilloscope), durées < 10 s, mélodies en Flash, non bloquant, relance à 10 s, arrêt |
| `test_ultrason` | `ultrason.cpp` | câblage, précision à 10/20/50/100 cm, timeout, détection de la main |
| `test_reglages` | `reglages.cpp` | écriture/relecture, valeurs incohérentes corrigées, conservation après coupure |

Exemple : `pio run -e test_horloge -t upload` puis `pio device monitor` (dans VS Code : choisir `env:test_horloge` en bas). Revenir ensuite à `env:NeuroBoardS3`.

Le dossier complet (algorigrammes, protocoles, tableaux de preuves) est dans [`docs/modules_logiciels.md`](docs/modules_logiciels.md) (aussi en PDF : [`docs/DigiWake_modules_logiciels.pdf`](docs/DigiWake_modules_logiciels.pdf)), les algorigrammes en images dans [`docs/algorigrammes/`](docs/algorigrammes) (un par module ; version détaillée, un par fonction, dans `detailles/`).

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| racine (`src/`, `include/`, `platformio.ini`) | firmware PlatformIO du réveil |
| [`CABLAGE.md`](CABLAGE.md) | câblage de tous les modules |
| [`docs/DigiWake_mode_emploi.pdf`](docs/DigiWake_mode_emploi.pdf) | mode d'emploi illustré (sources de génération dans `docs/mode_emploi_sources/`) |
| [`docs/DigiWake_modules_logiciels.pdf`](docs/DigiWake_modules_logiciels.pdf) | modules logiciels (soutenance 2) : algorigrammes, protocoles de test, tableaux de preuves ; images dans `docs/algorigrammes/`, sources dans `docs/modules_logiciels_sources/` |
| [`src/tests/`](src/tests) | programmes de test unitaire des modules logiciels (un environnement PlatformIO par module) |
| [`docs/tests_unitaires.md`](docs/tests_unitaires.md) | protocoles et codes des 6 tests unitaires (soutenance 1) |
| [`kicad/`](kicad) | un projet KiCad 7 par bloc (RTC, matrice, réglages, OLED, buzzer, HC-SR04), aperçus PDF dans `kicad/pdf/` |
| [`boitier_3d/`](boitier_3d) | boîtier imprimable : modèle OpenSCAD paramétrique, STL et aperçus |
