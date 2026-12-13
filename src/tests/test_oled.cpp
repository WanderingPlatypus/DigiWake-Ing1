/*
  test_oled.cpp - Test unitaire du module OLED (SSD1306 128x64, I2C SDA 8 / SCL 9)
  -------------------------------------------------------------------------------
  Environnement PlatformIO : test_oled
      pio run -e test_oled -t upload && pio device monitor

  T1  oledInit() : l'écran répond à l'adresse 0x3C (scan du bus I2C affiché)
  T2  envoi d'une image complète (1024 octets) sans erreur et en moins de 50 ms
  T3  mires : texte petit, texte grand, ligne inversée, écran tout blanc -> à l'oeil
  T4  branchement à chaud : débrancher puis rebrancher le VCC de l'OLED
      -> « débranché » puis « rebranché » détectés, l'écran se redessine
*/
#include <Arduino.h>
#include <Wire.h>
#include "config.h"
#include "../oled.h"
#include "test_outils.h"

static bool repond() {
  Wire.beginTransmission(OLED_ADRESSE);
  return Wire.endTransmission() == 0;
}

static void mire(const char *titre, void (*dessin)()) {
  Serial.printf("      mire : %s (3 s)\n", titre);
  oledEffacer();
  dessin();
  oledEnvoyer();
  delay(3000);
}

static void mireTexte() {
  oledTexte(0, 0, "ABCDEFGHIJKLMNOPQRSTU");
  oledTexte(0, 1, "VWXYZ 0123456789 :-+.");
  oledTexte(0, 2, "</> = REVEIL 07:30");
  oledTexteGrand(0, 4, "12:34");
  oledTexte(0, 7, "PETIT ET GRAND TEXTE");
}
static void mireMenu() {
  oledTexte(0, 0, "REGLAGES      3/8");
  oledInverserPage(0);
  oledTexte(0, 2, "REVEIL : HEURE");
  oledTexteGrand(0, 4, "07:30");
  oledTexte(0, 6, "----");
  oledTexte(0, 7, "B1:SUIV B2:+ LONG:OK");
}
static void mireBlanc() { for (int p = 0; p < 8; p++) oledInverserPage(p); }

void setup() {
  testEntete("ECRAN OLED (SSD1306 I2C)", "oled.cpp");
  char detail[80];

  // ---------- T1 : présence ----------
  bool ok = oledInit();
  Serial.print("      Scan I2C (SDA 8 / SCL 9) : ");
  int nb = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf("0x%02X ", a); nb++; }
  }
  Serial.println(nb ? "" : "aucun peripherique");
  verifier("T1", "oledInit() : ecran present en 0x3C", ok);
  if (!ok) {
    Serial.println("      Verifier : VCC 3,3 V, GND, SDA -> GPIO 8, SCL -> GPIO 9");
    testBilan("OLED");
    return;
  }

  // ---------- T2 : transfert complet ----------
  oledEffacer();
  mireBlanc();
  uint32_t pire = 0;
  for (int k = 0; k < 10; k++) {
    uint32_t t = micros();
    oledEnvoyer();
    pire = max(pire, (uint32_t)(micros() - t));
  }
  snprintf(detail, sizeof(detail), "1024 octets en %lu us (pire cas sur 10)", (unsigned long)pire);
  verifier("T2", "Envoi image complete < 50 ms, sans erreur", pire < 50000 && repond(), detail);

  // ---------- T3 : mires ----------
  aVerifierALOeil("T3", "4 mires de 3 s : texte, menu (ligne inversee), tout blanc, effacement");
  mire("texte petit et grand", mireTexte);
  mire("menu des reglages (ligne inversee)", mireMenu);
  mire("ecran tout blanc (pixels morts ?)", mireBlanc);
  mire("ecran efface", [] {});

  testBilan("OLED");
  Serial.println("\n[T4] Branchement a chaud : debranchez le fil VCC de l'OLED,");
  Serial.println("     attendez le message, puis rebranchez-le.");
}

void loop() {
  static uint32_t tCompteur = 0, compteur = 0;
  static bool vuDebranche = false, fini = false;
  static bool etaitPresent = true;
  uint32_t now = millis();

  bool rebranche = oledSurveiller(now);
  bool present = repond();
  if (!present && etaitPresent) vuDebranche = true;
  etaitPresent = present;

  if (rebranche && vuDebranche && !fini) {
    fini = true;
    verifier("T4", "Debranche puis rebranche : detecte", true);
    testBilan("OLED");
  }

  // Compteur affiché 2 fois par seconde : montre que l'écran (re)fonctionne
  if (now - tCompteur >= 500) {
    tCompteur = now;
    char txt[24];
    oledEffacer();
    oledTexte(0, 0, "TEST OLED - T4");
    oledInverserPage(0);
    snprintf(txt, sizeof(txt), "%lu", (unsigned long)compteur++);
    oledTexteGrand(0, 3, txt);
    oledTexte(0, 6, fini ? "A CHAUD : OK" : "DEBRANCHER LE VCC");
    oledEnvoyer();
  }
  delay(10);
}
