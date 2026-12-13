/*
  test_outils.h - Petits outils communs aux programmes de test unitaire
  ---------------------------------------------------------------------
  Chaque programme de test (src/tests/test_*.cpp) teste UN module du firmware
  en appelant ses vraies fonctions. Les résultats s'affichent sur le moniteur
  série (115200 bauds) sous la forme :
      [T2] Ecriture puis relecture de l'heure ............ OK
  puis un bilan final « MODULE VALIDE » ou « MODULE NON VALIDE ».
  Une capture de ce moniteur série sert de preuve de test.
*/
#pragma once
#include <Arduino.h>

static int testsOk = 0, testsEchec = 0;

// En-tête affiché au démarrage du test
static void testEntete(const char *module, const char *fichier) {
  Serial.begin(115200);
  delay(1500);                                   // le temps d'ouvrir le moniteur
  Serial.println();
  Serial.println("==================================================");
  Serial.printf (" DigiWake - TEST UNITAIRE : %s\n", module);
  Serial.printf (" Module teste : %s   (firmware v%s)\n", fichier, DIGIWAKE_VERSION);
  Serial.println("==================================================");
}

// Affiche une ligne de résultat et compte les OK / ECHEC
static bool verifier(const char *id, const char *nom, bool ok, const char *detail = "") {
  if (ok) testsOk++; else testsEchec++;
  char ligne[64];
  snprintf(ligne, sizeof(ligne), "%s ", nom);
  size_t n = strlen(ligne);
  while (n < 46 && n < sizeof(ligne) - 1) ligne[n++] = '.';
  ligne[n] = 0;
  Serial.printf("[%s] %s %s", id, ligne, ok ? "OK" : "ECHEC");
  if (detail && *detail) Serial.printf("   (%s)", detail);
  Serial.println();
  return ok;
}

// Étape à vérifier à l'oeil : on l'annonce clairement pour la vidéo / la photo
static void aVerifierALOeil(const char *id, const char *quoi) {
  Serial.printf("[%s] A VERIFIER A L'OEIL : %s\n", id, quoi);
}

static void testBilan(const char *module) {
  Serial.println("--------------------------------------------------");
  Serial.printf (" BILAN %s : %d OK / %d ECHEC -> %s\n", module, testsOk, testsEchec,
                 testsEchec == 0 ? "MODULE VALIDE" : "MODULE NON VALIDE");
  Serial.println("--------------------------------------------------");
}
