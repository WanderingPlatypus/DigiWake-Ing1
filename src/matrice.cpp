#include "matrice.h"
#include "config.h"
#include <MD_MAX72xx.h>

// SPI logiciel : même configuration que le code "digiwake rtc" qui fonctionne
static MD_MAX72XX mx(MD_MAX72XX::FC16_HW, MATRICE_DIN, MATRICE_CLK, MATRICE_CS, MATRICE_NB);

// Police 5x7, un octet par colonne, bit 0 = ligne du haut
static const uint8_t POLICE[11][5] = {
  { 0x3E, 0x41, 0x41, 0x41, 0x3E }, // 0
  { 0x00, 0x42, 0x7F, 0x40, 0x00 }, // 1
  { 0x42, 0x61, 0x51, 0x49, 0x46 }, // 2
  { 0x21, 0x41, 0x45, 0x4B, 0x31 }, // 3
  { 0x18, 0x14, 0x12, 0x7F, 0x10 }, // 4
  { 0x27, 0x45, 0x45, 0x45, 0x39 }, // 5
  { 0x3C, 0x4A, 0x49, 0x49, 0x30 }, // 6
  { 0x01, 0x71, 0x09, 0x05, 0x03 }, // 7
  { 0x36, 0x49, 0x49, 0x49, 0x36 }, // 8
  { 0x06, 0x49, 0x49, 0x29, 0x1E }, // 9
  { 0x00, 0x00, 0x00, 0x00, 0x00 }, // vide
};

// Emplacement des 4 chiffres sur l'écran 16x16 (coin haut-gauche de chaque chiffre 5x7)
//   H H  : lignes 0-6     colonnes 2-6 et 9-13
//   M M  : lignes 9-15
static const uint8_t CHIFFRE_X[4] = { 2, 9, 2, 9 };
static const uint8_t CHIFFRE_Y[4] = { 0, 0, 9, 9 };
static const uint8_t LIGNE_BARRE_1 = 7;    // secondes 0 à 29  : bas des modules du haut
static const uint8_t LIGNE_BARRE_2 = 8;    // secondes 30 à 59 : haut des modules du bas

// Durées de l'animation rebondissante (ms)
static const uint32_t SORTIE_MS   = 300;   // l'ancien chiffre fait un petit saut puis tombe
static const uint32_t ENTREE_DEB  = 150;   // le nouveau commence à tomber
static const uint32_t ENTREE_MS   = 900;   // durée du rebond du nouveau
static const uint32_t DECALAGE_MS = 140;   // décalage entre chiffres (droite d'abord)

// Position de chaque module dans le carré (voir config.h)
// (noms "POS_..." : TX et RX sont déjà des broches définies par le core ESP32)
static const uint8_t POS_X[4] = TUILE_X, POS_Y[4] = TUILE_Y, POS_ROT[4] = TUILE_ROT180;

static AffichageMatrice aff;
static bool     premier = true;
static uint8_t  ancien[4];
static uint32_t debutAnim[4];
static bool     anim[4];
static int8_t   derniereSeconde = -1;
static uint32_t debutSeconde = 0;     // instant où la seconde actuelle a commencé
static uint16_t img[16];          // image 16x16 : bit x de img[y] = pixel (x, y)
static uint8_t  dernierFb[32];
static bool     forcer = true;
static int      intensite = -1;

static uint8_t inverserBits(uint8_t b) {
  b = (b & 0xF0) >> 4 | (b & 0x0F) << 4;
  b = (b & 0xCC) >> 2 | (b & 0x33) << 2;
  b = (b & 0xAA) >> 1 | (b & 0x55) << 1;
  return b;
}

// ---------------------------------------------------------------------
//  Courbes de l'animation
// ---------------------------------------------------------------------
// Ressort amorti : part de 0, dépasse 1 (rebond), revient, se stabilise à 1.
static float ressort(float t) {
  return 1.0f - expf(-3.5f * t) * cosf(2.5f * PI * t);
}

// Position verticale (pixels, + = vers le bas) de l'ANCIEN chiffre :
// petit saut vers le haut (anticipation) puis chute accélérée hors de sa case.
static int yAncien(int32_t e) {
  if (e <= 0) return 0;
  if (e >= (int32_t)SORTIE_MS) return 8;
  float u = (float)e / SORTIE_MS;
  return (int)lroundf(14.0f * u * u - 6.0f * u);
}

// Position du NOUVEAU chiffre : arrive d'en haut (-8) et rebondit autour de 0.
// Une valeur > 0 = le chiffre s'écrase sur le sol au lieu de descendre.
static int yNouveau(int32_t e) {
  int32_t d = e - (int32_t)ENTREE_DEB;
  if (d <= 0) return -8;
  if (d >= (int32_t)ENTREE_MS) return 0;
  return (int)lroundf(-8.0f * (1.0f - ressort((float)d / ENTREE_MS)));
}

static inline void allumer(int x, int y) {
  if (x >= 0 && x < 16 && y >= 0 && y < 16) img[y] |= (1u << x);
}

// Dessine le chiffre n dans la case i, décalé de dy lignes (coupé au bord de la case).
// ecrase = 1 ou 2 : on retire 1 ou 2 lignes au milieu, le haut descend (effet d'écrasement).
static void dessinerChiffre(int i, uint8_t n, int dy, int ecrase) {
  for (int c = 0; c < 5; c++) {
    uint8_t col = POLICE[n][c];
    if (ecrase > 0) {                       // retire les lignes 3 (et 2)
      uint8_t bas  = col & 0x70;            // lignes 4-6 gardées en place
      uint8_t haut = col & (ecrase >= 2 ? 0x03 : 0x07);
      col = bas | (haut << ecrase);
    }
    for (int r = 0; r < 7; r++) {
      int yy = r + dy;
      if (yy < 0 || yy > 6) continue;
      if (col & (1u << r)) allumer(CHIFFRE_X[i] + c, CHIFFRE_Y[i] + yy);
    }
  }
}

static void dessinerCase(int i, uint32_t now) {
  uint8_t n = aff.chiffres[i];
  if (!anim[i]) { dessinerChiffre(i, n, 0, 0); return; }

  int32_t e = (int32_t)(now - debutAnim[i]);
  if (e < 0) { dessinerChiffre(i, ancien[i], 0, 0); return; }        // attend son tour
  if (e >= (int32_t)(ENTREE_DEB + ENTREE_MS)) { anim[i] = false; dessinerChiffre(i, n, 0, 0); return; }

  int ya = yAncien(e);
  if (ya < 8) dessinerChiffre(i, ancien[i], ya, 0);
  int yn = yNouveau(e);
  if (yn > 0) dessinerChiffre(i, n, 0, yn > 2 ? 2 : yn);              // écrasé au sol
  else        dessinerChiffre(i, n, yn, 0);
}

void matriceInit() {
  mx.begin();
  mx.control(MD_MAX72XX::UPDATE, MD_MAX72XX::OFF);   // on envoie l'image nous-mêmes
  mx.clear();
  matriceLuminosite(LUM_JOUR);
}

void matriceLuminosite(uint8_t niveau) {
  if (niveau == intensite) return;
  intensite = niveau;
  mx.control(MD_MAX72XX::INTENSITY, niveau);
}

// Si un parasite a mis un MAX7219 en veille ou en test, ceci le répare
void matriceReinit() {
  mx.control(MD_MAX72XX::SHUTDOWN, MD_MAX72XX::OFF);
  mx.control(MD_MAX72XX::TEST, MD_MAX72XX::OFF);
  mx.control(MD_MAX72XX::DECODE, MD_MAX72XX::OFF);
  mx.control(MD_MAX72XX::SCANLIMIT, 7);
  if (intensite >= 0) mx.control(MD_MAX72XX::INTENSITY, intensite);
  forcer = true;
}

void matriceTest(bool on) {
  mx.control(MD_MAX72XX::TEST, on ? MD_MAX72XX::ON : MD_MAX72XX::OFF);
  forcer = true;
}

const uint16_t *matriceImage() { return img; }

void matriceAfficher(const AffichageMatrice &a) {
  uint32_t now = millis();
  if (a.seconde != derniereSeconde) { derniereSeconde = a.seconde; debutSeconde = now; }
  if (premier) {
    aff = a;
    premier = false;
    return;
  }
  int k = 0;                                   // le chiffre de droite bouge en premier
  for (int i = 3; i >= 0; i--) {
    if (a.chiffres[i] != aff.chiffres[i]) {
      ancien[i]    = aff.chiffres[i];
      anim[i]      = a.animer;
      debutAnim[i] = now + k * DECALAGE_MS;
      k++;
    }
  }
  aff = a;
}

void matriceRafraichir() {
  uint32_t now = millis();
  bool demi = (now / 250) % 2;                 // clignotement 2 Hz
  memset(img, 0, sizeof(img));

  // Chiffres (le champ en cours de réglage clignote, tout clignote pendant l'alarme)
  bool toutCache = aff.sonnerie && demi;
  for (int i = 0; i < 4 && !toutCache; i++) {
    bool cache = (aff.champClignotant == 1 && i < 2 && demi) ||
                 (aff.champClignotant == 2 && i >= 2 && demi);
    if (!cache) dessinerCase(i, now);
  }

  // Secondes sur les 2 lignes du milieu (lignes 7 et 8 = 32 LEDs) (EF2 / ET2.2)
  //  - les 4 LEDs centrales (x = 7 et 8) clignotent : allumées la 1re demi-seconde
  //    de chaque seconde -> battement à la seconde près ;
  //  - les 28 autres LEDs (14 par ligne : x = 0-6 et 9-15) forment la barre,
  //    de gauche à droite : ligne 7 pour 0-29 s, ligne 8 pour 30-59 s.
  //    14 LEDs pour 30 s -> une LED de plus toutes les 30/14 ≈ 2,1 s.
  static const uint8_t BARRE_X[14] = { 0, 1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 14, 15 };
  if (aff.seconde >= 0) {
    int s = aff.seconde;
    int n1 = (s < 30) ? s * 14 / 30 + 1 : 14;           // 1 à 14
    int n2 = (s < 30) ? 0 : (s - 30) * 14 / 30 + 1;     // 0 puis 1 à 14
    for (int k = 0; k < n1; k++) allumer(BARRE_X[k], LIGNE_BARRE_1);
    for (int k = 0; k < n2; k++) allumer(BARRE_X[k], LIGNE_BARRE_2);
  }
  if (aff.seconde < 0 || now - debutSeconde < 500) {
    allumer(7, LIGNE_BARRE_1); allumer(8, LIGNE_BARRE_1);
    allumer(7, LIGNE_BARRE_2); allumer(8, LIGNE_BARRE_2);
  }

  // Réveil activé : pixels du coin haut-gauche (clignotent pendant un snooze) (ET5.2)
  if (aff.cloche && !(aff.clocheClignote && demi)) { allumer(0, 0); allumer(0, 1); }
  // PM en mode 12h : pixels du coin haut-droit
  if (aff.pm) { allumer(15, 0); allumer(15, 1); }

  // Conversion de l'image 16x16 vers les 4 modules de la chaîne.
  // fb[] = l'ancien bandeau 32x8 : colonnes 8k..8k+7 = module k (0 = gauche).
  uint8_t fb[32] = { 0 };
  for (int k = 0; k < 4; k++) {
    for (int c = 0; c < 8; c++) {
      uint8_t v = 0;
      for (int r = 0; r < 8; r++) {
        int x = POS_X[k] * 8 + (POS_ROT[k] ? 7 - c : c);
        int y = POS_Y[k] * 8 + (POS_ROT[k] ? 7 - r : r);
        if (img[y] & (1u << x)) v |= (1u << r);
      }
      fb[8 * k + c] = v;
    }
  }

  // On n'envoie aux MAX7219 que si l'image a changé (pas de scintillement, ET2.3)
  if (!forcer && memcmp(fb, dernierFb, 32) == 0) return;
  memcpy(dernierFb, fb, 32);
  forcer = false;

  for (int x = 0; x < 32; x++) {
    uint8_t v = MATRICE_FLIP_UD ? inverserBits(fb[x]) : fb[x];
    mx.setColumn(MATRICE_FLIP_LR ? x : 31 - x, v);
  }
  mx.update();
}
