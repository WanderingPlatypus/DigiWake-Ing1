# DigiWake – Modules logiciels (soutenance 2)

Réveil sur NeuroBoard-S3 (ESP32-S3) · firmware v1.3 · ECE ING1, électronique numérique

Pour chaque module logiciel : **algorigramme** (symboles ISO 5807, fidèle au code), **protocole de test unitaire** (objectif, matériel, procédure, critères) et **preuves de test** (résultat obtenu, validé ou non). Chaque module a son programme de test PlatformIO (`src/tests/`) qui appelle les vraies fonctions du module et écrit `OK` / `ECHEC` sur le moniteur série, puis `MODULE VALIDE` ou `MODULE NON VALIDE`.

## Sommaire

| # | Module | Fichiers | Tests | Programme de test |
|---|---|---|---|---|
| 1 | [Module horloge (RTC DS1302)](#module-horloge) | `horloge.h, horloge.cpp` | 5 | `test_horloge` |
| 2 | [Module matrice (4 × MAX7219 en carré 16 × 16)](#module-matrice) | `matrice.h, matrice.cpp` | 6 | `test_matrice` |
| 3 | [Module boutons (BTN1, BTN2)](#module-boutons) | `boutons.h, boutons.cpp` | 5 | `test_boutons` |
| 4 | [Module écran OLED (SSD1306 128 × 64, I2C)](#module-oled) | `oled.h, oled.cpp` | 4 | `test_oled` |
| 5 | [Module buzzer et mélodies](#module-buzzer) | `buzzer.h, buzzer.cpp, melodies.h` | 6 | `test_buzzer` |
| 6 | [Module capteur à ultrasons (HC-SR04)](#module-ultrason) | `ultrason.h, ultrason.cpp` | 4 | `test_ultrason` |
| 7 | [Module réglages (sauvegarde en Flash)](#module-reglages) | `reglages.h, reglages.cpp` | 4 | `test_reglages` |
| 8 | [Logique générale du réveil (machine à états)](#module-main) | `main.cpp` | 9 | `NeuroBoardS3 (firmware complet)` |

Le module `melodies.h` ne contient que des données (5 tableaux constants de notes) : il est testé avec le buzzer (T2 et T3).

## Symboles des algorigrammes (ISO 5807)

| Symbole | Signification |
|---|---|
| Rectangle arrondi (bleu) | Début, fin ou retour d'une fonction |
| Rectangle | Traitement : calcul, affectation |
| Rectangle à doubles côtés (violet) | Sous-programme : appel d'une autre fonction |
| Parallélogramme (vert) | Entrée / sortie : broche, bus I2C / SPI, moniteur série |
| Losange (jaune) | Décision : une sortie Oui, une sortie Non |

La version détaillée (18 algorigrammes, un par fonction) est dans [`algorigrammes/detailles/`](algorigrammes/detailles/).

## Lancer un test unitaire

1. Ouvrir le dossier du firmware dans VS Code (PlatformIO).
2. Dans la barre du bas, choisir l'environnement, par exemple `env:test_horloge`.
3. Upload (→), puis Monitor (prise). En ligne de commande : `pio run -e test_horloge -t upload` puis `pio device monitor`.
4. Suivre les consignes du moniteur série, faire une capture du bilan.
5. Remettre `env:NeuroBoardS3` pour reprogrammer le réveil.

Exemple de sortie :

```text
==================================================
 DigiWake - TEST UNITAIRE : MATRICE (4 x MAX7219, 16x16)
 Module teste : matrice.cpp   (firmware v1.3)
==================================================
[T1] A VERIFIER A L'OEIL : les 256 LEDs sont allumees pendant 3 s (aucune eteinte)
[T2] Chiffres 0 a 9 dans les 4 cases .............. OK   (0 pixel(s) faux sur 10 x 4 x 35)
[T3] Barre des secondes (7 valeurs) ............... OK
[T4] Indicateurs reveil (0,0) et PM (15,0) ........ OK
[T5] matriceRafraichir() < 5 ms ................... OK   (pire cas ... us)
--------------------------------------------------
 BILAN MATRICE : 4 OK / 0 ECHEC -> MODULE VALIDE
--------------------------------------------------
```

Les tests « À VÉRIFIER À L'ŒIL » (LEDs, sons, écran) se valident par une photo, une vidéo ou une capture d'oscilloscope. Les autres sont vérifiés par le programme lui-même. Un test « Non » n'est pas une faute : dire pourquoi et ce qui a été corrigé.

---

<a id="module-horloge"></a>

## 1. Module horloge (RTC DS1302)

**Fichiers :** `src/horloge.h, src/horloge.cpp` · **Exigences :** FS1, ET1.1, ET1.3 · **Programme de test :** `env:test_horloge`

### Rôle

Compter le temps. Le DS1302 compte l'heure avec son quartz 32,768 kHz et continue sur sa pile CR2032 quand la carte est éteinte. Le module cache la bibliothèque RTC (liaison 3 fils) derrière 5 fonctions simples. Dans loop(), l'heure est relue toutes les 20 ms.

| Fonction | Rôle |
|---|---|
| `horlogeInit()` | démarre la liaison 3 fils, enlève la protection, lance l'oscillateur ; heure de compilation si l'heure est invalide |
| `horlogeLire()` | renvoie l'heure actuelle (RtcDateTime) |
| `horlogeRegler(t)` | écrit une date et une heure complètes |
| `horlogeReglerHeureMinute(h, m)` | change l'heure en gardant la date (menu) |
| `horlogeValide()` | vrai si la RTC contient une heure valide |

### Algorigramme

![Algorigramme Module horloge (RTC DS1302)](algorigrammes/horloge.png)

### Protocole de test unitaire

**Objectif.** Vérifier que le module lit et écrit correctement l'heure dans le DS1302, que l'heure avance à la bonne vitesse et qu'elle continue à être comptée quand la carte n'est plus alimentée.

**Matériel.** NeuroBoard-S3, module DS1302 avec pile CR2032 (CLK 45, DAT 48, RST 47), câble USB, chronomètre (téléphone).

**Procédure.**

1. Choisir l'environnement env:test_horloge, Upload, puis ouvrir le moniteur série (115200 bauds).
2. Lire les résultats T1, T3, T4 et T5 (le programme remet ensuite l'heure d'origine).
3. Laisser tourner 10 s (l'heure s'affiche chaque seconde), puis débrancher l'USB et lancer le chronomètre.
4. Après environ 60 s, rebrancher et rouvrir le moniteur : lire T2 et comparer avec le chronomètre.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | horlogeInit() puis horlogeValide() | « OK », heure lue cohérente |  | ☐ Oui ☐ Non |
| **T2** | Comptage pendant une coupure de l'alimentation | durée comptée par la RTC = durée chronométrée à ± 2 s |  | ☐ Oui ☐ Non |
| **T3** | Précision sur 10 s (comparée à millis()) | 10 000 ms ± 200 ms |  | ☐ Oui ☐ Non |
| **T4** | Écriture 2026-12-31 23:59:58 puis relecture | valeur relue identique (± 1 s) |  | ☐ Oui ☐ Non |
| **T5** | Passage de minuit et du nouvel an | 3 s plus tard : 2027-01-01 00:00:00 à 00:00:02 |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série de la 1re exécution (T1, T3, T4, T5 et le BILAN).
- Capture du moniteur série après la coupure (ligne T2) + photo ou capture du chronomètre.
- Photo du montage RTC branché.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-matrice"></a>

## 2. Module matrice (4 × MAX7219 en carré 16 × 16)

**Fichiers :** `src/matrice.h, src/matrice.cpp` · **Exigences :** FS2, ET2.1 à ET2.3, ET3.1 · **Programme de test :** `env:test_matrice`

### Rôle

Afficher l'heure : heures en haut, minutes en bas (chiffres 5 × 7), barre des secondes sur les 2 lignes du milieu, battement des 4 LEDs centrales, indicateurs réveil et PM. Le module dessine d'abord dans une image 16 × 16 en mémoire, puis la convertit pour les 4 modules chaînés et ne l'envoie que si elle a changé (pas de scintillement). Quand un chiffre change, l'ancien tombe et le nouveau rebondit (ressort amorti).

| Fonction | Rôle |
|---|---|
| `matriceInit()` | initialise les 4 MAX7219 (SPI logiciel DIN 39, CLK 40, CS 41) |
| `matriceAfficher(a)` | mémorise ce qu'il faut afficher et lance les animations des chiffres qui changent |
| `matriceRafraichir()` | dessine l'image et l'envoie (appelée toutes les 15 ms) |
| `matriceLuminosite(n)` | intensité 0 à 15 (faible la nuit) |
| `matriceReinit()` | renvoie la configuration des MAX7219 toutes les 2 s (auto-réparation) |
| `matriceTest(on)` | allume toutes les LEDs (mode test du MAX7219) |
| `matriceImage()` | donne l'image 16 × 16 actuelle (utilisée par le test) |

### Algorigramme

![Algorigramme Module matrice (4 × MAX7219 en carré 16 × 16)](algorigrammes/matrice.png)

### Protocole de test unitaire

**Objectif.** Vérifier que le module allume les bonnes LEDs : chiffres, barre des secondes et indicateurs, que l'image est envoyée rapidement, et que l'animation est fluide.

**Matériel.** NeuroBoard-S3, 4 matrices MAX7219 en carré (alimentation 5 V), câble USB, téléphone pour filmer.

**Procédure.**

1. Choisir env:test_matrice, Upload, ouvrir le moniteur série.
2. Pendant 3 s toutes les LEDs s'allument (T1) : vérifier qu'aucune n'est éteinte.
3. Le programme compare automatiquement l'image dessinée avec la police de référence (T2), compte les LEDs de la barre pour 7 valeurs de secondes (T3), vérifie les indicateurs (T4) et chronomètre l'envoi (T5).
4. Il affiche ensuite l'image 16 × 16 en texte (#) sur le moniteur, puis une démonstration accélérée 12:58:50 → 13:00 en boucle (T6) : filmer la matrice.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | Les 256 LEDs s'allument | aucune LED éteinte (à l'œil) |  | ☐ Oui ☐ Non |
| **T2** | Chiffres 0 à 9 dans les 4 cases | 0 pixel faux sur 1 400 |  | ☐ Oui ☐ Non |
| **T3** | Barre des secondes pour 0, 1, 14, 29, 30, 45, 59 s | nombre de LEDs = attendu pour les 7 valeurs |  | ☐ Oui ☐ Non |
| **T4** | Indicateur réveil (coin haut-gauche) et PM (coin haut-droit) | éteints puis allumés |  | ☐ Oui ☐ Non |
| **T5** | Durée de matriceRafraichir() avec envoi complet | < 5 ms |  | ☐ Oui ☐ Non |
| **T6** | Démonstration 12:58:50 → 13:00 | barre qui avance, 4 LEDs qui battent, chiffres qui rebondissent |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série avec T2 à T5, l'image en # et le BILAN.
- Photo de la matrice toute allumée (T1).
- Courte vidéo (10 s) de la démonstration T6.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-boutons"></a>

## 3. Module boutons (BTN1, BTN2)

**Fichiers :** `src/boutons.h, src/boutons.cpp` · **Exigences :** FS3 · **Programme de test :** `env:test_boutons`

### Rôle

Lire les 2 boutons de réglage (câblés vers GND, pull-up interne) sans être gêné par les rebonds, et reconnaître le type d'appui : court (relâché avant 800 ms), long (800 ms, une seule fois) et répété (toutes les 150 ms tant que le bouton reste enfoncé, pour faire défiler vite une valeur).

| Fonction | Rôle |
|---|---|
| `boutonsInit()` | met GPIO 1 et GPIO 2 en entrée avec pull-up |
| `boutonLire(b)` | à appeler à chaque tour : renvoie AUCUN, COURT, LONG ou REPETE |
| `boutonAppuye(b)` | état stable du bouton (après anti-rebond) |

### Algorigramme

![Algorigramme Module boutons (BTN1, BTN2)](algorigrammes/boutons.png)

### Protocole de test unitaire

**Objectif.** Vérifier que chaque appui donne exactement un événement malgré les rebonds, et que les durées 30 ms / 800 ms / 150 ms sont respectées.

**Matériel.** NeuroBoard-S3, BTN1 sur GPIO 1, BTN2 sur GPIO 2 (vers GND), câble USB.

**Procédure.**

1. Choisir env:test_boutons, Upload, ouvrir le moniteur série.
2. Suivre les consignes affichées : 5 appuis brefs sur BTN1, puis BTN1 maintenu 2 s, puis la même chose avec BTN2.
3. Chaque événement s'affiche avec son heure en ms ; le programme vérifie tout seul les nombres et les durées.
4. Le nombre de « fronts bruts » affiché montre les rebonds réellement présents sur la broche.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T0** | Entrées au repos | GPIO 1 et GPIO 2 à 1 (pull-up) |  | ☐ Oui ☐ Non |
| **T1** | BTN1 : 5 appuis brefs | exactement 5 COURT, aucun LONG |  | ☐ Oui ☐ Non |
| **T2** | BTN1 maintenu 2 s | 1 LONG entre 800 et 840 ms, puis REPETE toutes les 150 ms (145 à 160 ms) |  | ☐ Oui ☐ Non |
| **T3** | BTN2 : 5 appuis brefs | exactement 5 COURT, aucun LONG |  | ☐ Oui ☐ Non |
| **T4** | BTN2 maintenu 2 s | 1 LONG entre 800 et 840 ms, puis REPETE toutes les 150 ms |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série complet (événements horodatés + lignes T0 à T4 + BILAN).
- Relever dans la capture le nombre de fronts bruts : s'il est supérieur à 10 pour 5 appuis, il y avait des rebonds et ils ont été filtrés.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-oled"></a>

## 4. Module écran OLED (SSD1306 128 × 64, I2C)

**Fichiers :** `src/oled.h, src/oled.cpp` · **Exigences :** FS5, ET3.2, ET5.1, ET5.2 · **Programme de test :** `env:test_oled`

### Rôle

Afficher le menu des réglages et l'état du réveil. Pilote écrit à la main avec Wire : le texte est dessiné dans un buffer de 1024 octets (128 colonnes × 8 pages), puis envoyé d'un coup par paquets de 16 octets. L'écran peut être débranché et rebranché à chaud : le réveil continue et l'écran est réinitialisé.

| Fonction | Rôle |
|---|---|
| `oledInit()` | démarre l'I2C (SDA 8, SCL 9, 400 kHz) et configure l'écran ; faux s'il ne répond pas |
| `oledSurveiller(t)` | 1 fois par seconde : détecte un débranchement / rebranchement |
| `oledEffacer(), oledTexte(), oledTexteGrand(), oledInverserPage()` | dessinent dans le buffer |
| `oledEnvoyer()` | envoie le buffer à l'écran |

### Algorigramme

![Algorigramme Module écran OLED (SSD1306 128 × 64, I2C)](algorigrammes/oled.png)

### Protocole de test unitaire

**Objectif.** Vérifier que l'écran répond, que l'image complète est transmise sans erreur et assez vite, que les textes sont lisibles et que le branchement à chaud fonctionne.

**Matériel.** NeuroBoard-S3, OLED SSD1306 (VCC 3,3 V, SDA 8, SCL 9), câble USB, téléphone pour les photos.

**Procédure.**

1. Choisir env:test_oled, Upload, ouvrir le moniteur série.
2. Lire T1 (avec la liste des adresses I2C trouvées) et T2 (durée d'envoi).
3. Regarder les 4 mires de 3 s (T3) et les photographier.
4. T4 : débrancher le fil VCC de l'OLED, attendre le message « débranché », le rebrancher : le compteur doit réapparaître et T4 s'affiche OK.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | oledInit() et scan du bus I2C | écran trouvé en 0x3C |  | ☐ Oui ☐ Non |
| **T2** | Envoi d'une image complète (1024 octets) | < 50 ms et aucune erreur I2C |  | ☐ Oui ☐ Non |
| **T3** | Mires : texte, menu avec ligne inversée, tout blanc, effacé | textes nets, aucun pixel mort (à l'œil) |  | ☐ Oui ☐ Non |
| **T4** | Débranchement puis rebranchement du VCC | « débranché » puis « rebranché », l'affichage revient |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série (T1, T2, T4 et BILAN).
- Photos de la mire texte, de la mire menu et de l'écran tout blanc.
- Photo ou vidéo de l'écran qui revient après le rebranchement (T4).

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-buzzer"></a>

## 5. Module buzzer et mélodies

**Fichiers :** `src/buzzer.h, src/buzzer.cpp, src/melodies.h` · **Exigences :** FS4, ET3.6, ET4.1 à ET4.6 · **Programme de test :** `env:test_buzzer`

### Rôle

Jouer la mélodie du réveil sur le buzzer passif avec ledcWriteTone() (PWM du périphérique LEDC, GPIO 18). Le lecteur n'est pas bloquant : buzzerMettreAJour() est appelée à chaque tour de loop() et change de note au bon moment, ce qui permet d'arrêter l'alarme à tout moment. La mélodie recommence toutes les 10 s. Les 5 mélodies sont des tableaux const {fréquence, durée} rangés en mémoire Flash (melodies.h).

| Fonction | Rôle |
|---|---|
| `buzzerInit()` | associe GPIO 18 au canal LEDC 0 |
| `buzzerDemarrer(n)` | lance la mélodie n en boucle (cycle de 10 s) |
| `buzzerMettreAJour()` | fait avancer la mélodie (à appeler très souvent) |
| `buzzerArreter()` | silence immédiat |
| `buzzerBip(f, ms)` | bip court de confirmation (réveil ON / OFF) |

### Algorigramme

![Algorigramme Module buzzer et mélodies](algorigrammes/buzzer.png)

### Protocole de test unitaire

**Objectif.** Vérifier la fréquence produite, la durée des mélodies (< 10 s), leur rangement en Flash, la lecture non bloquante, la relance toutes les 10 s et l'arrêt immédiat.

**Matériel.** NeuroBoard-S3, buzzer passif sur GPIO 18, oscilloscope (sonde sur GPIO 18, masse sur GND), câble USB.

**Procédure.**

1. Brancher l'oscilloscope sur GPIO 18. Choisir env:test_buzzer, Upload, ouvrir le moniteur série.
2. T1 : 4 notes de 2 s (262, 440, 880, 1760 Hz) : mesurer la fréquence à l'oscilloscope et faire une capture pour 440 Hz.
3. T2 et T3 sont automatiques (durées et adresses mémoire des mélodies).
4. T4 : les 5 mélodies sont jouées 10,3 s chacune ; le programme mesure le pire temps d'appel de buzzerMettreAJour() et vérifie la relance de la 1re note à 10 s.
5. Pour la preuve de la relance, faire une capture oscilloscope en base de temps lente (1 s/div) sur 12 s.
6. T5 : arrêt.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | Fréquence mesurée pour 262, 440, 880, 1760 Hz | écart < 2 % (à l'oscilloscope) |  | ☐ Oui ☐ Non |
| **T2** | Durée de chaque mélodie | < 10 s pour les 5 (6,4 s à 9,6 s attendus) |  | ☐ Oui ☐ Non |
| **T3** | Adresse mémoire des mélodies | entre 0x3C000000 et 0x3DFFFFFF (Flash) |  | ☐ Oui ☐ Non |
| **T4a** | Temps d'exécution de buzzerMettreAJour() | < 1 ms (non bloquant) |  | ☐ Oui ☐ Non |
| **T4b** | Relance de la mélodie au bout de 10 s | silence juste avant 10 s, 1re note juste après |  | ☐ Oui ☐ Non |
| **T5** | buzzerArreter() | son coupé (rapport cyclique 0) |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture oscilloscope du signal à 440 Hz (fréquence affichée par l'oscilloscope).
- Capture oscilloscope sur 12 s montrant la mélodie puis sa relance à 10 s.
- Capture du moniteur série (tableau des durées, adresses, T4, BILAN).
- Optionnel : vidéo avec le son d'une mélodie.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-ultrason"></a>

## 6. Module capteur à ultrasons (HC-SR04)

**Fichiers :** `src/ultrason.h, src/ultrason.cpp` · **Exigences :** FS6, ET6.1, ET6.2 · **Programme de test :** `env:test_ultrason`

### Rôle

Détecter la main devant le réveil pendant l'alarme (snooze). Une mesure = impulsion de 10 µs sur TRIG, puis durée de l'écho sur ECHO : d (cm) = durée (µs) × 0,034 / 2. Juste avant de sonner, on mesure une distance de référence (médiane de 5 mesures). Pendant l'alarme, 2 mesures de suite nettement plus courtes que la référence (8 cm ou 20 % de moins), ou à moins de 10 cm, signifient qu'une main est passée.

| Fonction | Rôle |
|---|---|
| `ultrasonInit()` | TRIG 13 en sortie, ECHO 14 en entrée |
| `ultrasonMesurerCm()` | une mesure en cm, −1 si pas d'écho (timeout 25 ms) |
| `ultrasonCalibrer()` | mesure la distance de référence (médiane de 5) |
| `ultrasonMainDetectee()` | vrai si une main est détectée (1 mesure toutes les 60 ms) |

### Algorigramme

![Algorigramme Module capteur à ultrasons (HC-SR04)](algorigrammes/ultrason.png)

### Protocole de test unitaire

**Objectif.** Vérifier le câblage, la précision des distances mesurées, que la mesure ne bloque jamais longtemps le programme, et que la main est détectée sans fausse détection.

**Matériel.** NeuroBoard-S3, HC-SR04 alimenté en 3,3 V (TRIG 13, ECHO 14), règle ou mètre, un carton plat comme obstacle, câble USB.

**Procédure.**

1. Choisir env:test_ultrason, Upload, ouvrir le moniteur série : T1 s'affiche.
2. Poser le carton à 10 cm mesurés à la règle et taper « m 10 ». Recommencer à 20, 50 et 100 cm (T2).
3. Tourner le capteur vers le plafond ou le vide et taper « v » (T3).
4. Taper « d », ne rien bouger pendant 3 s, puis passer la main devant le capteur quand le message le demande (T4).
5. Taper « b » pour le bilan. (Le programme debug_ultrason reste disponible pour voir la distance en continu.)

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | ECHO au repos | ECHO = 0 |  | ☐ Oui ☐ Non |
| **T2** | Distances réelles 10, 20, 50 et 100 cm (20 mesures chacune) | moyenne à ± 1,5 cm, au moins 90 % de mesures valides |  | ☐ Oui ☐ Non |
| **T3** | Durée d'une mesure sans écho | < 30 ms |  | ☐ Oui ☐ Non |
| **T4** | Détection de la main | détectée après la consigne, aucune fausse détection pendant les 3 s d'attente |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série avec les 4 lignes T2 (moyenne, min, max), T3, T4 et le BILAN.
- Photo du montage avec le carton et la règle (une des distances).
- Optionnel : capture oscilloscope TRIG (10 µs) + ECHO.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-reglages"></a>

## 7. Module réglages (sauvegarde en Flash)

**Fichiers :** `src/reglages.h, src/reglages.cpp` · **Exigences :** conservation des réglages (ET3.x) · **Programme de test :** `env:test_reglages`

### Rôle

Garder les réglages de l'utilisateur (heure et minute du réveil, réveil ON/OFF, format 24 h / 12 h, mélodie, durée du snooze) après une coupure de courant. On utilise la bibliothèque Preferences (NVS de l'ESP32-S3, en Flash). À la lecture, une valeur incohérente est remplacée par la valeur par défaut.

| Fonction | Rôle |
|---|---|
| `reglagesCharger()` | lit la Flash (valeurs par défaut si vide) et corrige les valeurs hors limites |
| `reglagesSauvegarder()` | écrit les 6 réglages en Flash |

### Algorigramme

![Algorigramme Module réglages (sauvegarde en Flash)](algorigrammes/reglages.png)

### Protocole de test unitaire

**Objectif.** Vérifier que les réglages écrits sont relus à l'identique, que des valeurs incohérentes sont corrigées, et que les réglages survivent à une coupure d'alimentation.

**Matériel.** NeuroBoard-S3 seule, câble USB.

**Procédure.**

1. Choisir env:test_reglages, Upload, ouvrir le moniteur série : T1, T2 et T3 s'affichent.
2. Débrancher l'USB 10 s, rebrancher, rouvrir le moniteur : T4 s'affiche.
3. Le programme remet ensuite les réglages d'origine de l'utilisateur.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | Lecture des réglages actuels | valeurs dans les plages autorisées |  | ☐ Oui ☐ Non |
| **T2** | Écriture de 21:45 / ON / 12 h / mélodie 3 / snooze 17 puis relecture | valeurs relues identiques |  | ☐ Oui ☐ Non |
| **T3** | Valeurs incohérentes en Flash (99 h, 77 min, snooze 0) | corrigées en 7 h, 0 min, 5 min |  | ☐ Oui ☐ Non |
| **T4** | Relecture après une coupure d'alimentation | valeurs d'essai toujours présentes |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série de la 1re partie (T1 à T3).
- Capture du moniteur série après la coupure (T4 et réglages d'origine remis).

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

<a id="module-main"></a>

## 8. Logique générale du réveil (machine à états)

**Fichiers :** `src/main.cpp` · **Exigences :** EF1 à EF6, ET3.x, ET6.2 à ET6.4 · **Programme de test :** `env:NeuroBoardS3 (firmware complet)`

### Rôle

Relier les modules. Le réveil est toujours dans un de ces 3 modes : HORLOGE (affichage de l'heure), MENU (réglages) ou ALARME (sonnerie). loop() ne contient aucune attente : à chaque tour elle lit les commandes série, les boutons, la RTC (toutes les 20 ms), surveille la main pendant l'alarme, fait avancer la mélodie et rafraîchit les écrans. verifierAlarme() décide de sonner à chaque nouvelle minute.

| Fonction | Rôle |
|---|---|
| `setup()` | initialise les modules dans l'ordre (étapes 1/7 à 7/7 affichées) |
| `loop()` | boucle principale non bloquante |
| `verifierAlarme()` | heure du réveil ou fin du snooze → demarrerAlarme() |
| `gererBoutons()` | action des boutons selon le mode |
| `snoozer(), arreterAlarme()` | main = snooze, bouton = arrêt définitif |
| `gererSerie()` | commandes AAAA-MM-JJ HH:MM:SS, sonner, etat, test |

### Algorigramme

![Algorigramme Logique générale du réveil (machine à états)](algorigrammes/main.png)

### Protocole de test unitaire

**Objectif.** Vérifier, avec tous les modules branchés et le vrai firmware, l'enchaînement des modes : démarrage, réglages, déclenchement de l'alarme, snooze par la main, arrêt par un bouton.

**Matériel.** Montage complet, câble USB, moniteur série, téléphone pour filmer.

**Procédure.**

1. Choisir env:NeuroBoardS3, Upload, ouvrir le moniteur série.
2. Taper « etat », puis régler l'heure 1 minute avant le réveil, par ex. « 2026-12-14 06:59:50 » (réveil réglé à 07:00 et ON dans le menu).
3. Attendre la sonnerie, passer la main devant le capteur, attendre la fin du snooze, puis appuyer sur un bouton.
4. Ouvrir le menu (BTN1), parcourir les 8 réglages, attendre 30 s sans appui.

**Critère global.** Le module est validé si tous les tests sont « Oui » (et, pour les tests automatiques, si le moniteur série affiche `MODULE VALIDE`).

### Preuves de test et validation

| Test | Vérification | Résultat attendu (critère) | Résultat obtenu | Validé |
|---|---|---|---|---|
| **T1** | Démarrage | « [1/7] » à « [7/7] » puis « Pret », l'heure s'affiche chaque seconde |  | ☐ Oui ☐ Non |
| **T2** | Commande « 2026-12-14 06:59:50 » | « Heure reglee », la matrice affiche 06:59 |  | ☐ Oui ☐ Non |
| **T3** | Réveil 07:00 ON, heure 06:59:50 | à 07:00:00 « [Alarme] DRING ! », mélodie, chiffres qui clignotent |  | ☐ Oui ☐ Non |
| **T4** | Main devant le capteur pendant l'alarme | « main detectee » puis « snooze 5 min -> 07:05 », silence |  | ☐ Oui ☐ Non |
| **T5** | Fin du snooze | nouvelle sonnerie à 07:05 |  | ☐ Oui ☐ Non |
| **T6** | Appui sur un bouton pendant l'alarme | « arret definitif », silence immédiat |  | ☐ Oui ☐ Non |
| **T7** | BTN1 dans l'affichage de l'heure, puis BTN1 × 8 | les 8 réglages défilent sur l'OLED, retour à l'heure |  | ☐ Oui ☐ Non |
| **T8** | Menu ouvert, 30 s sans appui | retour à l'heure et « sauvegardes en Flash » |  | ☐ Oui ☐ Non |
| **T9** | Commande « sonner », puis BTN2 | alarme immédiate puis arrêt |  | ☐ Oui ☐ Non |

**Preuves à joindre :**

- Capture du moniteur série de toute la séquence T1 à T6 (horodatée par les lignes HH:MM:SS).
- Vidéo de 30 s : sonnerie, main devant le capteur, silence (T3 et T4).
- Photos de l'OLED dans le menu et pendant l'alarme.

**Conclusion :** module ☐ validé ☐ non validé. Remarque : …

---

## Synthèse de validation

| Module | Nombre de tests | Tests OK / total | Module validé |
|---|---|---|---|
| Module horloge (RTC DS1302) | 5 |  | ☐ Oui ☐ Non |
| Module matrice (4 × MAX7219 en carré 16 × 16) | 6 |  | ☐ Oui ☐ Non |
| Module boutons (BTN1, BTN2) | 5 |  | ☐ Oui ☐ Non |
| Module écran OLED (SSD1306 128 × 64, I2C) | 4 |  | ☐ Oui ☐ Non |
| Module buzzer et mélodies | 6 |  | ☐ Oui ☐ Non |
| Module capteur à ultrasons (HC-SR04) | 4 |  | ☐ Oui ☐ Non |
| Module réglages (sauvegarde en Flash) | 4 |  | ☐ Oui ☐ Non |
| Logique générale du réveil (machine à états) | 9 |  | ☐ Oui ☐ Non |
