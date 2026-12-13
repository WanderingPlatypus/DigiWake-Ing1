# DigiWake – Comment tout brancher

Carte : **NeuroBoard-S3 (ESP32-S3)**. Les broches sont celles des schémas KiCad de la soutenance 1 et de `include/config.h`.

## Règles générales (à lire avant de brancher)

1. **Débrancher l'USB** pendant le câblage.
2. **Toutes les masses ensemble** : chaque module a son GND relié à un GND de la NeuroBoard. Le plus simple : relier un GND de la carte à la ligne bleue (−) de la breadboard, et brancher tous les GND dessus.
3. Deux rails d'alimentation sur la breadboard :
   - rail **5V** (broche 5V / VBUS de la carte) → matrice ;
   - rail **3V3** (broche 3V3 de la carte) → RTC + OLED + HC-SR04.
   Ne jamais mélanger les deux rails.
4. Les entrées de l'ESP32-S3 acceptent **3,3 V maximum** : c'est pour ça que le HC-SR04 est alimenté en **3,3 V** (son ECHO sort alors en 3,3 V, voir plus bas).

## Tableau récapitulatif

| Module | Broche du module | → NeuroBoard-S3 | Remarque |
|---|---|---|---|
| **Matrice 4×MAX7219** (FC-16) en carré 2×2 | VCC | **5V** | entrée « DIN » du module en bas à droite (voir plus bas) |
| | GND | GND | |
| | DIN | **GPIO 39** | données (SPI) |
| | CS | **GPIO 41** | chargement (LOAD) |
| | CLK | **GPIO 40** | horloge SPI |
| **RTC DS1302** | VCC | **3V3** | pile CR2032 en place sur le module (ET1.3) |
| | GND | GND | |
| | CLK | **GPIO 45** | |
| | DAT | **GPIO 48** | bidirectionnel |
| | RST | **GPIO 47** | (parfois noté CE) |
| **OLED SSD1306** 128×64 I2C | VCC | **3V3** | adresse 0x3C |
| | GND | GND | |
| | SCL | **GPIO 9** | pull-ups déjà sur le module |
| | SDA | **GPIO 8** | |
| **Bouton BTN1** (menu / suivant) | patte 1 | **GPIO 1** | pas de résistance : pull-up interne |
| | patte 2 (diagonale) | GND | |
| **Bouton BTN2** (+ / réveil ON-OFF) | patte 1 | **GPIO 2** | |
| | patte 2 (diagonale) | GND | |
| **Buzzer passif** | + (patte longue) | **GPIO 18** | bien le **passif** (l'actif ne joue pas de notes) |
| | − | GND | |
| **HC-SR04** | VCC | **3V3** | testé : fonctionne en 3,3 V |
| | GND | GND | |
| | TRIG | **GPIO 13** | direct (3,3 V suffit pour déclencher) |
| | ECHO | **GPIO 14** | direct, sans pont diviseur (voir ci-dessous) |

## Détail des montages délicats

### HC-SR04 alimenté en 3,3 V (ECHO en direct)

```
3V3 ──── VCC   HC-SR04
GND ──── GND
GPIO 13 ── TRIG
GPIO 14 ── ECHO   (fil direct, pas de résistance)
```
La sortie ECHO monte à la tension d'alimentation du capteur : alimenté en 3,3 V, il renvoie donc du **3,3 V**, que l'ESP32-S3 accepte sans risque. Pas besoin de pont diviseur.
⚠️ Si un jour le HC-SR04 est remis en **5 V** (certains modules ont une portée plus courte ou instable en 3,3 V), il faut **remettre un pont diviseur** sur ECHO (1 kΩ en série puis 2 kΩ vers GND, ce qui ramène 5 V à ≈ 3,3 V), sinon GPIO 14 risque d'être abîmé.

### Boutons poussoirs 4 pattes (12×12 ou 6×6)

Les pattes sont reliées deux par deux en interne. Pour être sûr de brancher le contact : **utiliser deux pattes en diagonale**. Le bouton se place à cheval sur la rainure centrale de la breadboard.
Au repos l'entrée lit 1 (pull-up interne), appuyé elle lit 0.

### Matrice en carré 2×2 (16×16 pixels)

Les 4 modules restent **une seule chaîne** (DOUT d'un module → DIN du suivant) : seule leur position change. Les 3 fils de l'ESP32 (DIN 39, CLK 40, CS 41) ne changent pas.

Si vous avez un bandeau FC-16 « 4 en 1 » (un seul circuit imprimé), il faut le **couper en deux** entre le 2e et le 3e module (il y a des pastilles prévues pour ça), ou utiliser 4 modules séparés. Numérotez les modules comme ils étaient dans le bandeau, vu de face : 0 tout à gauche … 3 tout à droite (celui qui reçoit DIN).

**Montage par défaut « Z »** (aucun réglage à changer) :
```
   ┌────┬────┐
   │ 0  │ 1  │ ◄── fil de liaison arrive ici (entrée côté droit du module 1)
   ├────┼────┤
   │ 2  │ 3  │ ◄── DIN 39 / CLK 40 / CS 41 / 5V / GND de la NeuroBoard
   └────┴────┘
     ▲
     └── sortie du module 2 (côté gauche) → fil de liaison vers le module 1
```
- Moitié droite du bandeau (modules 2-3) en bas, moitié gauche (0-1) en haut, **dans le même sens** (texte des puces lisible pour les deux).
- 5 fils de liaison de la sortie de la moitié du bas (bord gauche) vers l'entrée de la moitié du haut (bord droit) : **VCC→VCC, GND→GND, DOUT→DIN, CS→CS, CLK→CLK**. Ils traversent en diagonale par l'arrière (~10 cm).

**Montage « serpentin »** (fils plus courts) : la moitié du haut est posée **tête en bas** (tournée de 180°), sa sortie et son entrée se retrouvent du côté gauche, donc les fils de liaison font 2-3 cm à gauche. Dans `include/config.h`, mettre en commentaire les 3 lignes `TUILE_...` par défaut et activer les 3 lignes « serpentin ».

Si un module affiche ses chiffres à l'envers ou en miroir, c'est la position ou la rotation de ce module dans `TUILE_X / TUILE_Y / TUILE_ROT180` qui est à corriger. Si **tous** les modules sont en miroir, changer `MATRICE_FLIP_LR` / `MATRICE_FLIP_UD`.

Astuce de vérification : la barre des secondes doit partir du bord gauche, au milieu de l'écran (entre les heures et les minutes), et avancer vers la droite. Si elle apparaît en haut, en bas ou va de droite à gauche, l'ordre ou le sens des modules est faux.

## Alimentation

- Pendant le développement : câble USB vers le PC.
- En autonome (ET1.2) : le même câble USB sur un **chargeur de téléphone 5 V** (1 A ou plus) ou une batterie externe. Le code démarre seul.
- La luminosité de la matrice est volontairement modérée (5/15 le jour, 0 la nuit, 10 pendant l'alarme) : à fond, 256 LEDs peuvent dépasser ce que fournit un port USB.

## Vérification après câblage (dans l'ordre)

1. Brancher l'USB, ouvrir le moniteur série à **115200 bauds**.
2. Message `=== DigiWake ===` puis `Pret.` → la carte démarre.
3. Pas de message `[OLED] absent` → l'OLED répond en 0x3C (sinon : SDA/SCL inversés ou VCC sur 5V/3V3).

### OLED branchable à chaud
L'OLED peut être débranché et rebranché sans redémarrer la carte : le firmware vérifie chaque seconde s'il répond, le réinitialise dès qu'il revient (`[OLED] ecran rebranche` sur le moniteur série) et le reste du réveil continue pendant qu'il est absent. Pour ménager l'écran : au rebranchement, brancher **GND en premier**, puis VCC, puis SDA/SCL ; au débranchement, faire l'inverse (GND en dernier). Le plus sûr reste de le faire carte hors tension.
4. Les heures s'affichent en haut de la matrice, les minutes en bas, et le petit carré du centre clignote à la seconde.
5. Taper `test` → toutes les LEDs de la matrice s'allument 3 s.
6. Taper `sonner` → `[HC-SR04] reference = ...` puis la mélodie joue ; approcher la main du capteur → `[HC-SR04] main detectee` et snooze. Pendant la sonnerie, la distance mesurée s'affiche 2 fois par seconde.
7. Taper `sonner` à nouveau, appuyer sur un bouton → `[Alarme] arret definitif`.

## Problèmes fréquents

| Symptôme | Cause probable |
|---|---|
| Matrice noire | 5V non branché, ou branchée sur le connecteur de sortie |
| Seule la moitié du bas s'allume | fils de liaison entre les deux moitiés absents ou DOUT/DIN inversés |
| Chiffres mélangés entre les 4 carrés | ordre des modules différent du montage choisi : corriger `TUILE_X / TUILE_Y` |
| Matrice avec LEDs au hasard | DIN et CLK inversés, ou GND manquant |
| L'heure repart de l'heure de compilation à chaque démarrage | pile CR2032 vide ou absente, ou fil DAT/RST débranché |
| HC-SR04 toujours « -1 » | ECHO pas sur GPIO 14, TRIG/ECHO inversés, ou VCC/GND débranché. Tester avec le programme `debug_ultrason` (voir README) |
| Buzzer muet | buzzer actif au lieu du passif, ou mauvais sens |
| Un bouton ne fait rien | pattes du même côté (toujours reliées) : prendre la diagonale |
