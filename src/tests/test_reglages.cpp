/*
  test_reglages.cpp - Test unitaire du module réglages (sauvegarde en Flash, Preferences/NVS)
  ----------------------------------------------------------------------------------------
  Environnement PlatformIO : test_reglages
      pio run -e test_reglages -t upload && pio device monitor

  1er lancement :
    T1  reglagesCharger() lit des valeurs dans les plages autorisées
    T2  écriture de valeurs d'essai puis relecture identique
    T3  valeurs incohérentes en Flash (99 h, 77 min, snooze 0) -> corrigées
    puis on écrit les valeurs d'essai et on demande de débrancher l'USB.
  2e lancement (après la coupure) :
    T4  les valeurs d'essai sont toujours là -> persistance après coupure
    puis les réglages d'origine de l'utilisateur sont remis.
*/
#include <Arduino.h>
#include <Preferences.h>
#include "config.h"
#include "../reglages.h"
#include "test_outils.h"

static Preferences test;                      // espace séparé "test_regl" pour le test
static const Reglages ESSAI = { 21, 45, true, false, 3, 17 };

static void afficher(const char *titre, const Reglages &r) {
  Serial.printf("      %s reveil %02u:%02u %s | %s | melodie %u | snooze %u min\n", titre,
                r.reveilH, r.reveilM, r.reveilActif ? "ON" : "OFF", r.format24h ? "24h" : "12h",
                r.melodie, r.snoozeMin);
}

static bool egaux(const Reglages &a, const Reglages &b) {
  return a.reveilH == b.reveilH && a.reveilM == b.reveilM && a.reveilActif == b.reveilActif &&
         a.format24h == b.format24h && a.melodie == b.melodie && a.snoozeMin == b.snoozeMin;
}

void setup() {
  testEntete("REGLAGES (Flash / Preferences)", "reglages.cpp");
  test.begin("test_regl", false);

  // ---------- 2e lancement : T4 ----------
  if (test.getBool("attente", false)) {
    reglagesCharger();
    afficher("Relu apres coupure :", reglages);
    afficher("Attendu            :", ESSAI);
    verifier("T4", "Reglages conserves apres coupure", egaux(reglages, ESSAI));
    // Remise des réglages d'origine
    test.getBytes("origine", &reglages, sizeof(Reglages));
    reglagesSauvegarder();
    afficher("Reglages d'origine remis :", reglages);
    test.putBool("attente", false);
    testBilan("REGLAGES (2e partie)");
    return;
  }

  // ---------- T1 : lecture ----------
  reglagesCharger();
  Reglages origine = reglages;
  test.putBytes("origine", &origine, sizeof(Reglages));     // pour les remettre à la fin
  afficher("Reglages actuels :", origine);
  bool plages = origine.reveilH <= 23 && origine.reveilM <= 59 &&
                origine.snoozeMin >= 1 && origine.snoozeMin <= 30;
  verifier("T1", "Lecture : valeurs dans les plages", plages);

  // ---------- T2 : écriture puis relecture ----------
  reglages = ESSAI;
  uint32_t t = micros();
  reglagesSauvegarder();
  uint32_t duree = micros() - t;
  memset(&reglages, 0, sizeof(reglages));                   // on efface la copie en RAM
  reglagesCharger();
  afficher("Ecrit puis relu :", reglages);
  char detail[48];
  snprintf(detail, sizeof(detail), "sauvegarde en %lu ms", (unsigned long)(duree / 1000));
  verifier("T2", "Ecriture puis relecture identiques", egaux(reglages, ESSAI), detail);

  // ---------- T3 : valeurs incohérentes ----------
  Preferences p;
  p.begin("digiwake", false);
  p.putUChar("revH", 99); p.putUChar("revM", 77); p.putUChar("snooze", 0);
  p.end();
  reglagesCharger();
  afficher("Apres valeurs 99h / 77min / snooze 0 :", reglages);
  verifier("T3", "Valeurs incoherentes corrigees (7h, 0min, 5)",
           reglages.reveilH == 7 && reglages.reveilM == 0 && reglages.snoozeMin == 5);

  // ---------- Préparation de T4 ----------
  reglages = ESSAI;
  reglagesSauvegarder();
  test.putBool("attente", true);
  testBilan("REGLAGES (1re partie)");
  Serial.println("\n[T4] Debranchez l'USB 10 s, rebranchez, puis rouvrez le moniteur serie.");
}

void loop() {}
