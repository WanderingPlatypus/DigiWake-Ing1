/*
  debug_ultrason.cpp - Programme annexe pour tester le HC-SR04 tout seul
  ---------------------------------------------------------------------
  Ce fichier n'est PAS compilé dans le firmware DigiWake : il a son propre
  environnement PlatformIO "debug_ultrason".
      pio run -e debug_ultrason -t upload && pio device monitor
  (ou dans VS Code : choisir l'environnement "env:debug_ultrason" en bas,
   puis Upload et Monitor)

  Toutes les 100 ms il affiche sur le moniteur série (et sur l'OLED s'il est branché) :
   - la durée brute de l'écho en µs et la distance en cm ;
   - la distance de référence (mesurée au démarrage, ou en tapant "r") ;
   - "PROCHE" quand la distance est nettement plus courte que la référence,
     exactement avec la même règle que le vrai réveil (ultrason.cpp).
  Il vérifie aussi le câblage : ECHO bloqué à 1 avant la mesure = problème.
*/
#include <Arduino.h>
#include "config.h"
#include "oled.h"
#include "ultrason.h"

static float    reference = -1;
static unsigned long nbMesures = 0, nbSansEcho = 0;

static void calibrer() {
  Serial.println("Mesure de la reference (ne rien mettre devant le capteur)...");
  reference = ultrasonCalibrer();         // même fonction que le réveil
}

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("\n=== DigiWake - debug HC-SR04 ===");
  Serial.printf("TRIG = GPIO %d, ECHO = GPIO %d (direct, HC-SR04 en 3,3 V), seuil %.0f cm, ecart %.0f cm\n",
                US_TRIG, US_ECHO, US_SEUIL_CM, US_ECART_CM);
  Serial.println("Commandes : r = refaire la reference");
  ultrasonInit();
  if (!oledInit()) Serial.println("(OLED absent : affichage sur le moniteur serie seulement)");
  calibrer();
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'r' || c == 'R') calibrer();
  }
  oledSurveiller(millis());

  // Contrôle de câblage : ECHO doit être à 0 au repos
  bool echoBloque = digitalRead(US_ECHO) == HIGH;

  // Mesure brute (même séquence que ultrasonMesurerCm, mais on garde la durée)
  digitalWrite(US_TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(US_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(US_TRIG, LOW);
  unsigned long duree = pulseIn(US_ECHO, HIGH, 25000);
  float d = duree ? duree * 0.034f / 2.0f : -1;
  nbMesures++;
  if (duree == 0) nbSansEcho++;

  bool proche = false;
  if (d > 0) {
    if (reference > 0) proche = d < reference - fmaxf(US_ECART_CM, reference * 0.2f);
    else               proche = d < US_PORTEE_SANS_REF_CM;
    if (d < US_SEUIL_CM) proche = true;
  }

  Serial.printf("echo %5lu us | d = %6.1f cm | ref %6.1f cm | sans echo %lu/%lu%s%s\n",
                duree, d, reference, nbSansEcho, nbMesures,
                proche ? " | PROCHE" : "",
                echoBloque ? " | ATTENTION : ECHO deja a 1 avant la mesure (cablage ?)" : "");

  char txt[24];
  oledEffacer();
  oledTexte(0, 0, "DEBUG HC-SR04");
  oledInverserPage(0);
  if (d > 0) snprintf(txt, sizeof(txt), "%.1f CM", d);
  else       snprintf(txt, sizeof(txt), "PAS D ECHO");
  oledTexteGrand(0, 2, txt);
  snprintf(txt, sizeof(txt), "REF %.1f CM", reference);
  oledTexte(0, 5, txt);
  if (proche)     oledTexte(0, 6, "PROCHE = SNOOZE");
  if (echoBloque) oledTexte(0, 7, "ECHO BLOQUE A 1");
  else { snprintf(txt, sizeof(txt), "SANS ECHO %lu/%lu", nbSansEcho, nbMesures); oledTexte(0, 7, txt); }
  oledEnvoyer();

  delay(100);
}
