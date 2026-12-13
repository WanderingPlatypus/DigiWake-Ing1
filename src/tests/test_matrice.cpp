/*
  test_matrice.cpp - Test unitaire du module matrice (4 x MAX7219 en carré 16x16)
  -----------------------------------------------------------------------------
  Environnement PlatformIO : test_matrice
      pio run -e test_matrice -t upload && pio device monitor

  T1  les 256 LEDs s'allument (mode test du MAX7219)            -> à l'oeil
  T2  les 10 chiffres sont dessinés correctement dans les 4 cases (image 16x16)
  T3  barre des secondes : bon nombre de LEDs pour 0, 1, 14, 29, 30, 45, 59 s
  T4  indicateurs : coin haut-gauche = réveil, coin haut-droit = PM
  T5  matriceRafraichir() est rapide (< 5 ms : n'empêche pas le reste de tourner)
  T6  démonstration : 12:58:50 -> 13:00 en accéléré (barre + rebond) -> à l'oeil
*/
#include <Arduino.h>
#include "config.h"
#include "../matrice.h"
#include "test_outils.h"

// Police de référence 5x7 (cahier des charges de l'affichage) : sert à vérifier
// que le module dessine exactement ces pixels.
static const uint8_t REF[10][5] = {
  { 0x3E, 0x41, 0x41, 0x41, 0x3E }, { 0x00, 0x42, 0x7F, 0x40, 0x00 },
  { 0x42, 0x61, 0x51, 0x49, 0x46 }, { 0x21, 0x41, 0x45, 0x4B, 0x31 },
  { 0x18, 0x14, 0x12, 0x7F, 0x10 }, { 0x27, 0x45, 0x45, 0x45, 0x39 },
  { 0x3C, 0x4A, 0x49, 0x49, 0x30 }, { 0x01, 0x71, 0x09, 0x05, 0x03 },
  { 0x36, 0x49, 0x49, 0x49, 0x36 }, { 0x06, 0x49, 0x49, 0x29, 0x1E },
};
static const uint8_t CASE_X[4] = { 2, 9, 2, 9 }, CASE_Y[4] = { 0, 0, 9, 9 };

static bool pixel(int x, int y) { return matriceImage()[y] & (1u << x); }

static AffichageMatrice ecran(uint8_t a, uint8_t b, uint8_t c, uint8_t d, int8_t s) {
  AffichageMatrice e;
  e.chiffres[0] = a; e.chiffres[1] = b; e.chiffres[2] = c; e.chiffres[3] = d;
  e.seconde = s; e.cloche = false; e.clocheClignote = false; e.pm = false;
  e.champClignotant = 0; e.sonnerie = false; e.animer = false;
  return e;
}

static void montrer(const AffichageMatrice &e) { matriceAfficher(e); matriceRafraichir(); }

// Dessine l'image 16x16 en texte sur le moniteur série (preuve lisible)
static void imprimerImage() {
  for (int y = 0; y < 16; y++) {
    Serial.print("      ");
    for (int x = 0; x < 16; x++) Serial.print(pixel(x, y) ? "#" : ".");
    Serial.println();
  }
}

void setup() {
  testEntete("MATRICE (4 x MAX7219, 16x16)", "matrice.cpp");
  char detail[80];
  matriceInit();

  // ---------- T1 : toutes les LEDs ----------
  aVerifierALOeil("T1", "les 256 LEDs sont allumees pendant 3 s (aucune eteinte)");
  matriceTest(true);  delay(3000);  matriceTest(false);

  // ---------- T2 : les chiffres ----------
  montrer(ecran(0, 0, 0, 0, -1));                // 1er appel (initialise le module)
  int fautes = 0;
  for (int n = 0; n <= 9; n++) {
    montrer(ecran(n, n, n, n, -1));
    for (int i = 0; i < 4; i++)
      for (int c = 0; c < 5; c++)
        for (int r = 0; r < 7; r++)
          if (pixel(CASE_X[i] + c, CASE_Y[i] + r) != (bool)(REF[n][c] & (1 << r))) fautes++;
    delay(300);
  }
  snprintf(detail, sizeof(detail), "%d pixel(s) faux sur 10 x 4 x 35", fautes);
  verifier("T2", "Chiffres 0 a 9 dans les 4 cases", fautes == 0, detail);

  // ---------- T3 : barre des secondes ----------
  const int8_t SEC[7] = { 0, 1, 14, 29, 30, 45, 59 };
  bool barreOk = true;
  for (int k = 0; k < 7; k++) {
    int s = SEC[k];
    montrer(ecran(1, 2, 3, 4, s));
    int n1 = 0, n2 = 0;                          // LEDs de barre (hors 4 LEDs centrales)
    for (int x = 0; x < 16; x++) {
      if (x == 7 || x == 8) continue;
      n1 += pixel(x, 7); n2 += pixel(x, 8);
    }
    int a1 = (s < 30) ? s * 14 / 30 + 1 : 14;    // attendu (14 LEDs pour 30 s)
    int a2 = (s < 30) ? 0 : (s - 30) * 14 / 30 + 1;
    bool ok = (n1 == a1 && n2 == a2);
    barreOk &= ok;
    Serial.printf("      s = %2d : ligne 7 = %2d LEDs (attendu %2d), ligne 8 = %2d (attendu %2d) %s\n",
                  s, n1, a1, n2, a2, ok ? "" : "<- FAUX");
    delay(300);
  }
  verifier("T3", "Barre des secondes (7 valeurs)", barreOk);
  Serial.println("      Image envoyee pour 12:34 et 59 s :");
  imprimerImage();

  // ---------- T4 : indicateurs ----------
  AffichageMatrice e = ecran(1, 2, 3, 4, 10);
  montrer(e);
  bool eteints = !pixel(0, 0) && !pixel(15, 0);
  e.cloche = true; e.pm = true;
  montrer(e);
  bool allumes = pixel(0, 0) && pixel(15, 0);
  verifier("T4", "Indicateurs reveil (0,0) et PM (15,0)", eteints && allumes);
  delay(1000);

  // ---------- T5 : durée d'un rafraîchissement complet ----------
  uint32_t pire = 0;
  for (int k = 0; k < 20; k++) {
    matriceReinit();                             // force l'envoi complet aux MAX7219
    uint32_t t = micros();
    matriceRafraichir();
    pire = max(pire, (uint32_t)(micros() - t));
  }
  snprintf(detail, sizeof(detail), "pire cas %lu us", (unsigned long)pire);
  verifier("T5", "matriceRafraichir() < 5 ms", pire < 5000, detail);

  testBilan("MATRICE");

  // ---------- T6 : démonstration visuelle ----------
  aVerifierALOeil("T6", "12:58:50 -> 13:00 en accelere : barre, 4 LEDs centrales, rebond des chiffres");
}

void loop() {
  // Horloge accélérée : 1 seconde affichée toutes les 250 ms, en boucle à partir de 12:58:50
  static uint16_t secondesJour = 12 * 3600 + 58 * 60 + 50;
  static uint32_t tSec = 0, tImage = 0;
  uint32_t now = millis();
  if (now - tSec >= 250) {
    tSec = now;
    secondesJour++;
    if (secondesJour > 13 * 3600 + 0 * 60 + 20) secondesJour = 12 * 3600 + 58 * 60 + 50;
    uint8_t h = secondesJour / 3600, m = (secondesJour / 60) % 60, s = secondesJour % 60;
    AffichageMatrice e = ecran(h / 10, h % 10, m / 10, m % 10, s);
    e.cloche = true;
    e.animer = true;
    matriceAfficher(e);
    Serial.printf("      affiche %02u:%02u:%02u\n", h, m, s);
  }
  if (now - tImage >= 15) { tImage = now; matriceRafraichir(); }
}
