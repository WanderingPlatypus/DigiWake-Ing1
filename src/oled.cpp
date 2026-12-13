#include "oled.h"
#include "config.h"
#include <Wire.h>

static uint8_t buffer[128 * 8];
static bool    present = false;

// Police 5x7 (une colonne par octet, bit 0 = pixel du haut)
static const char CARS[] = " 0123456789:=-ABCDEFGHIJKLMNOPQRSTUVWXYZ></.+";
static const uint8_t POLICE[][5] = {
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
  {0x00,0x41,0x22,0x14,0x08}, {0x08,0x14,0x22,0x41,0x00}, {0x20,0x10,0x08,0x04,0x02}, // > < /
  {0x00,0x60,0x60,0x00,0x00}, {0x08,0x08,0x3E,0x08,0x08},                             // . +
};

static void commande(uint8_t c) {
  Wire.beginTransmission(OLED_ADRESSE);
  Wire.write(0x00);              // octet de contrôle : commande
  Wire.write(c);
  Wire.endTransmission();
}

// Démarre (ou redémarre) le bus I2C. Timeout court : si l'écran est
// débranché pendant un envoi, on ne bloque pas le reste du réveil.
static void demarrerBus() {
  static bool demarre = false;
  if (demarre) Wire.end();                         // on repart d'un bus propre
  demarre = true;
  Wire.begin(OLED_SDA, OLED_SCL);
  Wire.setClock(400000);                           // I2C à 400 kHz
  Wire.setTimeOut(20);                             // 20 ms max par transaction
}

// L'écran répond-il à son adresse ? (ACK)
static bool repond() {
  Wire.beginTransmission(OLED_ADRESSE);
  return Wire.endTransmission() == 0;
}

// Séquence d'initialisation du SSD1306 (à refaire à chaque rebranchement :
// un écran qui a perdu l'alimentation a tout oublié)
static void configurer() {
  const uint8_t init[] = {
    0xAE,         // écran éteint pendant la configuration
    0xD5, 0x80,   // horloge interne
    0xA8, 0x3F,   // 64 lignes
    0xD3, 0x00,   // pas de décalage
    0x40,         // ligne de départ 0
    0x8D, 0x14,   // pompe de charge activée
    0x20, 0x00,   // adressage horizontal
    0xA1, 0xC8,   // orientation
    0xDA, 0x12,   // broches COM pour 128x64
    0x81, 0xCF,   // contraste
    0xD9, 0xF1,   // pré-charge
    0xDB, 0x40,   // VCOMH
    0xA4, 0xA6,   // affiche la RAM, mode normal
    0xAF          // écran allumé
  };
  for (uint8_t c : init) commande(c);
}

bool oledInit() {
  demarrerBus();
  present = repond();
  if (!present) return false;
  configurer();
  oledEffacer();
  oledEnvoyer();
  return present;
}

// Branchement à chaud ("plug and play") : à appeler dans loop().
// Une fois par seconde, on vérifie que l'écran répond :
//  - il vient d'apparaître  -> on le réinitialise, renvoie true (redessiner)
//  - il vient de disparaître -> on le marque absent et on remet le bus à zéro
bool oledSurveiller(uint32_t now) {
  static uint32_t tTest = 0;
  if (now - tTest < 1000) return false;
  tTest = now;

  bool ok = repond();
  if (ok && !present) {
    delay(50);                                     // laisse l'écran s'alimenter
    demarrerBus();
    if (!repond()) return false;
    present = true;
    configurer();
    Serial.println("[OLED] ecran rebranche -> reinitialise");
    return true;
  }
  if (!ok && present) {
    present = false;
    demarrerBus();                                 // débloque le bus si besoin
    Serial.println("[OLED] ecran debranche (le reste continue)");
  }
  return false;
}

void oledEffacer() { memset(buffer, 0, sizeof(buffer)); }

static int indexCar(char c) {
  if (c >= 'a' && c <= 'z') c -= 32;               // minuscules -> majuscules
  const char *p = strchr(CARS, c);
  return (p && c) ? (p - CARS) : 0;
}

void oledTexte(uint8_t x, uint8_t page, const char *txt) {
  if (page > 7) return;
  for (; *txt && x <= 122; txt++) {
    int i = indexCar(*txt);
    for (int c = 0; c < 5; c++) buffer[page * 128 + x + c] = POLICE[i][c];
    x += 6;
  }
}

// Agrandit chaque pixel en 2x2 : un caractère fait 10x14 pixels sur 2 pages
void oledTexteGrand(uint8_t x, uint8_t page, const char *txt) {
  if (page > 6) return;
  for (; *txt && x <= 117; txt++) {
    int i = indexCar(*txt);
    for (int c = 0; c < 5; c++) {
      uint8_t col = POLICE[i][c];
      uint16_t etire = 0;                           // chaque bit est doublé
      for (int b = 0; b < 8; b++) if (col & (1 << b)) etire |= (3 << (2 * b));
      for (int d = 0; d < 2; d++) {
        buffer[page * 128 + x + 2 * c + d]       = etire & 0xFF;
        buffer[(page + 1) * 128 + x + 2 * c + d] = etire >> 8;
      }
    }
    x += 12;
  }
}

void oledInverserPage(uint8_t page) {
  if (page > 7) return;
  for (int x = 0; x < 128; x++) buffer[page * 128 + x] ^= 0xFF;
}

void oledEnvoyer() {
  if (!present) return;
  commande(0x21); commande(0); commande(127);      // colonnes 0..127
  commande(0x22); commande(0); commande(7);        // pages 0..7
  for (int i = 0; i < 1024; i += 16) {             // paquets de 16 octets
    Wire.beginTransmission(OLED_ADRESSE);
    Wire.write(0x40);                              // octet de contrôle : données
    Wire.write(&buffer[i], 16);
    if (Wire.endTransmission() != 0) {             // écran arraché pendant l'envoi
      present = false;
      demarrerBus();
      Serial.println("[OLED] erreur I2C -> ecran considere absent");
      return;
    }
  }
}
