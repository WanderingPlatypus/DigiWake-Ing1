/*
  test_ultrason.cpp - Test unitaire du module ultrason (HC-SR04, TRIG 13 / ECHO 14)
  -------------------------------------------------------------------------------
  Environnement PlatformIO : test_ultrason
      pio run -e test_ultrason -t upload && pio device monitor

  T1  câblage : ECHO est à 0 au repos
  T2  précision : objet posé à une distance mesurée à la règle, commande « m 20 »
      (20 = distance réelle en cm) -> 20 mesures, moyenne à +/- 1,5 cm
      À refaire pour 10, 20, 50 et 100 cm.
  T3  durée d'une mesure sans écho (rien devant) : < 30 ms (timeout de 25 ms)
  T4  détection de la main, commande « d » : référence mesurée, ne rien bouger
      3 s, puis passer la main devant -> détectée, pas de fausse détection avant

  Commandes : m <cm> | v | d | b (bilan)
*/
#include <Arduino.h>
#include "config.h"
#include "../ultrason.h"
#include "test_outils.h"

static void testDistance(float reelle) {
  const int N = 20;
  float somme = 0, mini = 9999, maxi = 0;
  int valides = 0;
  for (int i = 0; i < N; i++) {
    float d = ultrasonMesurerCm();
    if (d > 0) { somme += d; valides++; mini = min(mini, d); maxi = max(maxi, d); }
    delay(60);
  }
  char id[8], nom[48], detail[96];
  snprintf(id, sizeof(id), "T2");
  snprintf(nom, sizeof(nom), "Distance reelle %.0f cm", reelle);
  if (valides == 0) { verifier(id, nom, false, "aucun echo"); return; }
  float moy = somme / valides;
  snprintf(detail, sizeof(detail), "moyenne %.1f cm, min %.1f, max %.1f, %d/%d valides",
           moy, mini, maxi, valides, N);
  verifier(id, nom, fabsf(moy - reelle) <= 1.5f && valides >= N * 9 / 10, detail);
}

static void testSansEcho() {
  Serial.println("[T3] Orientez le capteur vers le vide (plafond lointain) : 10 mesures...");
  uint32_t pire = 0;
  int sansEcho = 0;
  for (int i = 0; i < 10; i++) {
    uint32_t t = micros();
    float d = ultrasonMesurerCm();
    pire = max(pire, (uint32_t)(micros() - t));
    if (d < 0) sansEcho++;
    delay(60);
  }
  char detail[64];
  snprintf(detail, sizeof(detail), "pire %lu us, %d/10 sans echo", (unsigned long)pire, sansEcho);
  verifier("T3", "Mesure jamais bloquante (< 30 ms)", pire < 30000, detail);
}

static void testDetection() {
  Serial.println("[T4] Ne mettez rien devant le capteur : mesure de la reference...");
  ultrasonCalibrer();
  Serial.println("     Ne bougez pas pendant 3 s...");
  uint32_t debut = millis();
  bool fausse = false, detectee = false, consigne = false;
  uint32_t quand = 0;
  while (millis() - debut < 15000 && !detectee) {
    uint32_t e = millis() - debut;
    if (e >= 3000 && !consigne) { consigne = true; Serial.println("     >>> PASSEZ LA MAIN DEVANT LE CAPTEUR <<<"); }
    if (ultrasonMainDetectee()) {
      if (e < 3000) fausse = true;
      else { detectee = true; quand = e - 3000; }
    }
    delay(1);
  }
  char detail[64];
  snprintf(detail, sizeof(detail), "%s, detectee %.1f s apres la consigne",
           fausse ? "FAUSSE detection avant" : "aucune fausse detection", quand / 1000.0f);
  verifier("T4", "Main detectee, pas de fausse detection", detectee && !fausse, detail);
}

void setup() {
  testEntete("CAPTEUR ULTRASON (HC-SR04)", "ultrason.cpp");
  ultrasonInit();
  delay(50);
  verifier("T1", "ECHO a 0 au repos (cablage)", digitalRead(US_ECHO) == LOW);
  Serial.println("\nCommandes :");
  Serial.println("  m 20  -> T2 : objet pose a 20 cm (mesure a la regle)");
  Serial.println("  v     -> T3 : capteur tourne vers le vide");
  Serial.println("  d     -> T4 : detection de la main");
  Serial.println("  b     -> bilan");
}

void loop() {
  if (!Serial.available()) return;
  String ligne = Serial.readStringUntil('\n');
  ligne.trim();
  float cm = atof(ligne.c_str() + 1);
  if (ligne.startsWith("m") && cm > 0) testDistance(cm);
  else if (ligne == "v") testSansEcho();
  else if (ligne == "d") testDetection();
  else if (ligne == "b") testBilan("ULTRASON");
  else Serial.println("Commandes : m <cm> | v | d | b");
}
