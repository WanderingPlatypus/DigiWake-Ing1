# DigiWake – Tests unitaires (soutenance 1)

Broches : matrice et RTC = celles de ton code. Les autres sont une proposition sans conflit, à remplacer par votre câblage réel.

| Module | Broches | Protocole |
|---|---|---|
| RTC DS1302 | CLK 45, DAT 48, RST 47 | 3 fils (série synchrone, DAT bidirectionnel) |
| Matrice MAX7219 | DIN 39, CLK 40, CS 41 | SPI (sortie seule) |
| Boutons | BTN1 1, BTN2 2 | GPIO entrée, pull-up interne |
| OLED SSD1306 | SDA 8, SCL 9 | I²C, adresse 0x3C |
| Buzzer passif | GPIO 18 | PWM LEDC (ledcWriteTone) |
| HC-SR04 | TRIG 13, ECHO 14 | impulsions GPIO |

---

## 1. RTC DS1302

**Schéma électrique** : VCC → 3V3, GND → GND, CLK → GPIO 45, DAT → GPIO 48, RST (CE) → GPIO 47. Pile CR2032 sur le module (Vcc1) + quartz 32,768 kHz.

**À savoir expliquer** : le DS1302 compte secondes/minutes/heures/date en BCD à partir d'un quartz 32,768 kHz (2^15, divisé pour obtenir 1 Hz). Liaison 3 fils : RST passe à 1 pour démarrer une transaction, l'ESP envoie un octet de commande (adresse + bit lecture/écriture) bit par bit, LSB en premier, sur les fronts de CLK, puis lit ou écrit la donnée sur DAT. La pile garde le comptage quand l'alimentation principale est coupée (ET1.3).

**Protocole de test**
1. Régler une heure connue via le moniteur série.
2. Lire et afficher l'heure toutes les secondes, vérifier qu'elle avance de 1 s.
3. Couper l'alimentation USB pendant 1 minute.
4. Rebrancher et comparer avec l'heure d'un téléphone.
Critère : l'heure a continué pendant la coupure, écart < 2 s.

**Algorigramme**
1. Début → Initialiser la liaison 3 fils
2. Décision « RTC en marche et heure valide ? » → non : écrire l'heure de compilation
3. Lire l'heure
4. Décision « seconde différente de la précédente ? » → oui : afficher HH:MM:SS sur le série
5. Retour à 3

**Code**
```cpp
#include <Arduino.h>
#include <ThreeWire.h>
#include <RtcDS1302.h>

ThreeWire wire(48, 45, 47);        // DAT, CLK, RST
RtcDS1302<ThreeWire> rtc(wire);

void setup() {
  Serial.begin(115200);
  rtc.Begin();
  if (rtc.GetIsWriteProtected()) rtc.SetIsWriteProtected(false);
  if (!rtc.GetIsRunning()) rtc.SetIsRunning(true);
  if (!rtc.IsDateTimeValid()) rtc.SetDateTime(RtcDateTime(__DATE__, __TIME__));
}

void loop() {
  static int last = -1;
  RtcDateTime t = rtc.GetDateTime();
  if (t.Second() != last) {
    last = t.Second();
    Serial.printf("%02d:%02d:%02d\n", t.Hour(), t.Minute(), t.Second());
  }
}
```

**Preuves** : capture du moniteur série avant la coupure et juste après le redémarrage (l'heure a avancé), photo du montage.

---

## 2. Matrice de LEDs MAX7219

**Schéma électrique** : VCC → 5V, GND → GND, DIN → GPIO 39, CLK → GPIO 40, CS → GPIO 41. Les 4 MAX7219 sont chaînés (DOUT du 1er → DIN du 2e…).

**À savoir expliquer** : chaque matrice 1088AS = 64 LEDs en lignes/colonnes. Le MAX7219 fait le multiplexage lui-même (~800 Hz, donc pas de scintillement, ET2.3). SPI : 16 bits par puce (registre + donnée), 64 bits pour 4 puces, puis front montant de CS pour valider.

**Protocole de test** : afficher un damier sur les 4 matrices et l'inverser toutes les secondes.
1. Initialiser les 4 MAX7219.
2. Afficher le damier A (une LED sur deux allumée, en quinconce).
3. Toutes les secondes, afficher le damier inverse B.
4. Observer pendant 10 s.
Critère : en deux phases, chaque LED des 256 s'est allumée une fois (aucune LED morte), les 4 matrices basculent en même temps (chaînage OK), rythme régulier de 1 s.

**Algorigramme**
1. Début → Initialiser le MAX7219 (SPI, 4 modules, intensité 3)
2. phase = 0
3. Pour chaque colonne x de 0 à 31 : motif = 0xAA si (x + phase) est pair, sinon 0x55 → écrire la colonne
4. Envoyer l'image aux 4 matrices
5. Attendre 1 s, phase = 1 − phase
6. Retour à 3

**Code**
```cpp
#include <Arduino.h>
#include <MD_MAX72xx.h>

MD_MAX72XX mx(MD_MAX72XX::FC16_HW, 39, 40, 41, 4); // DIN, CLK, CS, 4 modules
uint8_t phase = 0;

void setup() {
  Serial.begin(115200);
  mx.begin();
  mx.control(MD_MAX72XX::INTENSITY, 3);
  mx.control(MD_MAX72XX::UPDATE, MD_MAX72XX::OFF);   // on envoie l'image nous-mêmes
}

void loop() {
  for (uint8_t x = 0; x < 32; x++)
    mx.setColumn(x, ((x + phase) % 2 == 0) ? 0xAA : 0x55);  // 10101010 / 01010101
  mx.update();
  Serial.printf("Damier %c\n", phase ? 'B' : 'A');
  phase = 1 - phase;
  delay(1000);
}
```

**Preuves** : une photo du damier A, une photo du damier B (les deux ensemble montrent que les 256 LEDs fonctionnent), et une courte vidéo de l'alternance.

---

## 3. Composants de réglage (2 boutons)

**Schéma électrique** : BTN1 entre GPIO 1 et GND, BTN2 entre GPIO 2 et GND, avec la résistance de pull-up interne de l'ESP32 (au repos = 1, appuyé = 0).

**À savoir expliquer** : la pull-up évite une entrée flottante qui lirait n'importe quoi. Un bouton rebondit mécaniquement pendant quelques ms, d'où un anti-rebond logiciel de 30 ms.

**Protocole de test**
1. Au repos, vérifier que les 2 boutons lisent 1 (aucun message).
2. Appuyer 10 fois sur BTN1, puis 10 fois sur BTN2.
3. Appuyer sur les deux en même temps.
Critère : exactement 10 appuis comptés par bouton, un seul message par appui et par relâchement, les deux boutons indépendants.

**Algorigramme**
1. Début → Configurer GPIO 1 et GPIO 2 en entrée pull-up, ouvrir le port série
2. Pour chaque bouton : lire l'état
3. Décision « état différent de l'état mémorisé ET plus de 30 ms depuis le dernier changement ? »
   → non : bouton suivant
   → oui : mémoriser l'état et l'heure
4. Décision « état = 0 ? » → oui : compteur +1, afficher « APPUI n° » ; non : afficher « RELACHE »
5. Retour à 2

**Code**
```cpp
#include <Arduino.h>

const int BTN[2] = {1, 2};           // GPIO1, GPIO2
int etat[2] = {HIGH, HIGH};
int compteur[2] = {0, 0};
uint32_t tChange[2] = {0, 0};

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 2; i++) pinMode(BTN[i], INPUT_PULLUP);
  Serial.println("Test boutons pret (GPIO1, GPIO2)");
}

void loop() {
  for (int i = 0; i < 2; i++) {
    int lu = digitalRead(BTN[i]);
    if (lu != etat[i] && millis() - tChange[i] > 30) {   // anti-rebond 30 ms
      etat[i] = lu;
      tChange[i] = millis();
      if (lu == LOW)
        Serial.printf("BTN%d (GPIO%d) : APPUI n°%d\n", i + 1, BTN[i], ++compteur[i]);
      else
        Serial.printf("BTN%d (GPIO%d) : RELACHE\n", i + 1, BTN[i]);
    }
  }
}
```

**Preuves** : capture du moniteur série montrant les compteurs à 10 pour chaque bouton, plus une photo du montage.

---

## 4. Écran OLED SSD1306 (sans librairie externe)

**Schéma électrique** : VCC → 3V3, GND → GND, SDA → GPIO 8, SCL → GPIO 9 (pull-ups sur le module).

**À savoir expliquer** : I²C = SCL (horloge, imposée par l'ESP32 maître) + SDA (données, bidirectionnelle). Chaque échange : START, adresse 0x3C + bit R/W, ACK, puis un **octet de contrôle** (0x00 = commande, 0x40 = données) suivi des octets. L'écran 128×64 est découpé en 8 **pages** de 8 pixels de haut : chaque octet envoyé allume une colonne de 8 pixels. On dessine dans un buffer de 1024 octets en RAM puis on l'envoie d'un coup.

**Protocole de test**
1. Scanner le bus I²C, vérifier qu'un périphérique répond en 0x3C.
2. Envoyer la séquence d'initialisation du SSD1306.
3. Afficher un menu de test.
4. Basculer « ALARME ON/OFF » toutes les 2 s.
Critère : adresse trouvée, texte net, changement sans scintillement.

**Algorigramme**
1. Début → Initialiser l'I²C (SDA 8, SCL 9, 400 kHz)
2. Pour adresse = 1 à 126 : envoyer l'adresse → décision « ACK ? » → oui : afficher l'adresse
3. Décision « 0x3C trouvé ? » → non : afficher ERREUR et arrêter
4. Envoyer les commandes d'initialisation (pompe de charge, 64 lignes, adressage horizontal, écran ON)
5. Effacer le buffer, écrire le menu caractère par caractère (police 5×7)
6. Envoyer les 1024 octets du buffer à l'écran
7. Inverser alarme, attendre 2 s, retour à 5

**Code** (seulement `Wire.h`, le bus I²C intégré au core ESP32)
```cpp
#include <Arduino.h>
#include <Wire.h>                    // I2C intégré au core ESP32 (pas une librairie externe)

#define SDA_PIN   8
#define SCL_PIN   9
#define OLED_ADDR 0x3C               // adresse I2C du SSD1306

uint8_t buffer[128 * 8];             // image de l'écran : 128 colonnes x 8 pages de 8 pixels

// ---------- Police 5x7 (une colonne par octet, bit 0 = pixel du haut) ----------
const char CHARS[] = " 0123456789:=-ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const uint8_t FONT[][5] = {
  {0x00,0x00,0x00,0x00,0x00}, // espace
  {0x3E,0x51,0x49,0x45,0x3E}, {0x00,0x42,0x7F,0x40,0x00}, {0x42,0x61,0x51,0x49,0x46}, // 0 1 2
  {0x21,0x41,0x45,0x4B,0x31}, {0x18,0x14,0x12,0x7F,0x10}, {0x27,0x45,0x45,0x45,0x39}, // 3 4 5
  {0x3C,0x4A,0x49,0x49,0x30}, {0x01,0x71,0x09,0x05,0x03}, {0x36,0x49,0x49,0x49,0x36}, // 6 7 8
  {0x06,0x49,0x49,0x29,0x1E},                                                         // 9
  {0x00,0x36,0x36,0x00,0x00}, {0x14,0x14,0x14,0x14,0x14}, {0x08,0x08,0x08,0x08,0x08}, // : = -
  {0x7E,0x11,0x11,0x11,0x7E}, {0x7F,0x49,0x49,0x49,0x36}, {0x3E,0x41,0x41,0x41,0x22}, // A B C
  {0x7F,0x41,0x41,0x22,0x1C}, {0x7F,0x49,0x49,0x49,0x41}, {0x7F,0x09,0x09,0x09,0x01}, // D E F
  {0x3E,0x41,0x49,0x49,0x7A}, {0x7F,0x08,0x08,0x08,0x7F}, {0x00,0x41,0x7F,0x41,0x00}, // G H I
  {0x20,0x40,0x41,0x3F,0x01}, {0x7F,0x08,0x14,0x22,0x41}, {0x7F,0x40,0x40,0x40,0x40}, // J K L
  {0x7F,0x02,0x0C,0x02,0x7F}, {0x7F,0x04,0x08,0x10,0x7F}, {0x3E,0x41,0x41,0x41,0x3E}, // M N O
  {0x7F,0x09,0x09,0x09,0x06}, {0x3E,0x41,0x51,0x21,0x5E}, {0x7F,0x09,0x19,0x29,0x46}, // P Q R
  {0x46,0x49,0x49,0x49,0x31}, {0x01,0x01,0x7F,0x01,0x01}, {0x3F,0x40,0x40,0x40,0x3F}, // S T U
  {0x1F,0x20,0x40,0x20,0x1F}, {0x3F,0x40,0x38,0x40,0x3F}, {0x63,0x14,0x08,0x14,0x63}, // V W X
  {0x07,0x08,0x70,0x08,0x07}, {0x61,0x51,0x49,0x45,0x43},                             // Y Z
};

// ---------- Bas niveau I2C ----------
void oledCommand(uint8_t cmd) {
  Wire.beginTransmission(OLED_ADDR);
  Wire.write(0x00);                  // octet de contrôle : ce qui suit est une commande
  Wire.write(cmd);
  Wire.endTransmission();
}

void oledInit() {
  const uint8_t init[] = {
    0xAE,         // écran éteint pendant la configuration
    0xD5, 0x80,   // fréquence de l'horloge interne
    0xA8, 0x3F,   // multiplexage : 64 lignes
    0xD3, 0x00,   // pas de décalage vertical
    0x40,         // ligne de départ = 0
    0x8D, 0x14,   // pompe de charge activée (génère la haute tension des pixels)
    0x20, 0x00,   // adressage horizontal (on remplit page après page)
    0xA1,         // colonnes de gauche à droite
    0xC8,         // lignes de haut en bas
    0xDA, 0x12,   // configuration des broches COM pour 128x64
    0x81, 0xCF,   // contraste
    0xD9, 0xF1,   // pré-charge
    0xDB, 0x40,   // niveau VCOMH
    0xA4,         // afficher le contenu de la RAM
    0xA6,         // affichage normal (pas inversé)
    0xAF          // écran allumé
  };
  for (uint8_t c : init) oledCommand(c);
}

// Envoie tout le buffer (1024 octets) à l'écran
void oledDisplay() {
  oledCommand(0x21); oledCommand(0); oledCommand(127);   // colonnes 0 à 127
  oledCommand(0x22); oledCommand(0); oledCommand(7);     // pages 0 à 7
  for (int i = 0; i < 1024; i += 16) {                   // paquets de 16 octets
    Wire.beginTransmission(OLED_ADDR);
    Wire.write(0x40);                                    // octet de contrôle : données
    Wire.write(&buffer[i], 16);
    Wire.endTransmission();
  }
}

// ---------- Dessin dans le buffer ----------
void clearBuffer() { memset(buffer, 0, sizeof(buffer)); }

// Écrit un texte en majuscules à la colonne x (0-127) et la page p (0-7, 8 pixels de haut)
void drawText(uint8_t x, uint8_t page, const char *txt) {
  for (; *txt && x <= 122; txt++) {
    const char *f = strchr(CHARS, *txt);
    int idx = f ? (f - CHARS) : 0;                        // caractère inconnu -> espace
    for (int c = 0; c < 5; c++) buffer[page * 128 + x + c] = FONT[idx][c];
    x += 6;                                               // 5 colonnes + 1 d'espace
  }
}

// ---------- Test ----------
bool scanI2C() {
  bool trouve = false;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {                    // ACK reçu
      Serial.printf("Peripherique trouve : 0x%02X\n", a);
      if (a == OLED_ADDR) trouve = true;
    }
  }
  return trouve;
}

bool alarme = true;

void setup() {
  Serial.begin(115200);
  delay(200);
  Wire.begin(SDA_PIN, SCL_PIN, 400000);                   // I2C à 400 kHz
  if (!scanI2C()) {
    Serial.println("ERREUR : OLED absent en 0x3C");
    while (true) delay(1000);
  }
  oledInit();
  Serial.println("OLED initialise");
}

void loop() {
  clearBuffer();
  drawText(10, 0, "== DIGIWAKE ==");
  drawText(0, 2, "HEURE   : 07:30");
  drawText(0, 4, "FORMAT  : 24H");
  drawText(0, 6, alarme ? "ALARME  : ON" : "ALARME  : OFF");
  oledDisplay();
  Serial.printf("Menu affiche, alarme %s\n", alarme ? "ON" : "OFF");
  alarme = !alarme;
  delay(2000);
}
```

**Preuves** : capture du moniteur série (« Peripherique trouve : 0x3C », « OLED initialise ») et photo de l'écran avec le menu.

---

## 5. Buzzer

**Schéma électrique** : buzzer **passif** du kit, + sur GPIO 18, − sur GND. (Un buzzer actif ne peut pas jouer de notes : vérifier que c'est bien le passif.)

**À savoir expliquer** : ledcWriteTone(f) génère un signal carré de fréquence f avec un rapport cyclique de 50 % via le périphérique LEDC. La fréquence fixe la hauteur de la note. Attention à ne pas réutiliser le même canal LEDC pour autre chose.

**Protocole de test**
1. Câbler le buzzer.
2. Jouer la gamme Do4 → Do5 (262, 294, 330, 349, 392, 440, 494, 523 Hz), 500 ms par note = 4 s.
3. 1 s de silence → cycle de 5 s.
4. Sonde d'oscilloscope sur GPIO 18, masse sur GND, base de temps 500 ms/div (5 s à l'écran), puis zoomer sur une note pour mesurer sa fréquence.
Critère : 8 paliers de 500 ms suivis d'1 s à 0 V, fréquence mesurée à ±2 % de la note.

**Algorigramme**
1. Début → Configurer LEDC (canal 0, GPIO 18)
2. Pour i = 0 à 7 : ledcWriteTone(note[i]), attendre 500 ms
3. ledcWriteTone(0) (silence), attendre 1 s
4. Retour à 2

**Code** (core Arduino 2.x, utilisé par défaut par PlatformIO)
```cpp
#include <Arduino.h>

const int BUZZER = 18, CANAL = 0;
const int notes[8] = {262, 294, 330, 349, 392, 440, 494, 523};

void setup() {
  ledcSetup(CANAL, 1000, 8);
  ledcAttachPin(BUZZER, CANAL);
  // Core 3.x : ledcAttach(BUZZER, 1000, 8); puis ledcWriteTone(BUZZER, f);
}

void loop() {
  for (int i = 0; i < 8; i++) {
    ledcWriteTone(CANAL, notes[i]);
    delay(500);
  }
  ledcWriteTone(CANAL, 0);
  delay(1000);
}
```

**Preuves (1 pt)** : capture oscilloscope sur 5 s (on voit 8 blocs puis le silence) + une capture zoomée sur une note avec la mesure de fréquence affichée (ex. 440 Hz pour le La). Préparer le commentaire : « chaque bloc est une note de 500 ms, la densité augmente car la fréquence monte, puis 1 s de silence ».

---

## 6. Capteur à ultrason HC-SR04

**Schéma électrique** : VCC → **3V3**, GND → GND, TRIG → GPIO 13, ECHO → GPIO 14 **en direct**. Alimenté en 3,3 V (testé : fonctionne), le HC-SR04 sort un ECHO en 3,3 V, que l'ESP32 accepte : pas besoin de pont diviseur. (S'il était alimenté en 5 V, il faudrait un pont 1 kΩ / 2 kΩ sur ECHO.)

**À savoir expliquer** : une impulsion de 10 µs sur TRIG déclenche 8 salves à 40 kHz. ECHO reste à 1 pendant le trajet aller-retour du son. Distance = durée × 340 m/s ÷ 2, soit d (cm) = durée (µs) × 0,034 / 2.

**Protocole de test**
1. Envoyer une impulsion de 10 µs sur TRIG.
2. Mesurer la durée de ECHO avec pulseIn.
3. Calculer la distance, comparer avec une règle à 10, 20 et 30 cm.
4. Passer la main à moins de 10 cm, 10 fois.
Critère : erreur < 1 cm face à la règle, 10 détections sur 10.

**Algorigramme**
1. Début → TRIG en sortie, ECHO en entrée
2. TRIG à 1 pendant 10 µs puis à 0
3. Mesurer la durée de ECHO (timeout 30 ms)
4. Calculer d = durée × 0,034 / 2
5. Décision « d < 10 cm ? » → oui : afficher « MAIN DÉTECTÉE »
6. Afficher d, attendre 100 ms, retour à 2

**Code**
```cpp
#include <Arduino.h>

const int TRIG = 13, ECHO = 14;

void setup() {
  Serial.begin(115200);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
}

void loop() {
  digitalWrite(TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long duree = pulseIn(ECHO, HIGH, 30000);   // 30 ms ≈ 5 m max
  float d = duree * 0.034f / 2;
  Serial.printf("ECHO %lu us  |  %.1f cm%s\n", duree, d,
                (duree > 0 && d < 10) ? "  -> MAIN DETECTEE" : "");
  delay(100);
}
```

**Preuves** : capture du moniteur série (distances mesurées et détections), photo avec la règle. En bonus : capture oscillo de TRIG et ECHO sur 2 voies.
