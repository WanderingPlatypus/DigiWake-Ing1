#include "ultrason.h"
#include "config.h"

void ultrasonInit() {
  pinMode(US_TRIG, OUTPUT);
  pinMode(US_ECHO, INPUT);
  digitalWrite(US_TRIG, LOW);
}

float ultrasonMesurerCm() {
  digitalWrite(US_TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(US_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(US_TRIG, LOW);
  // Timeout 12 ms (~2 m) : la mesure ne bloque jamais longtemps la boucle
  unsigned long duree = pulseIn(US_ECHO, HIGH, 12000);
  if (duree == 0) return -1;
  return duree * 0.034f / 2.0f;
}

bool ultrasonMainDetectee() {
  static uint32_t tDerniere = 0;
  static uint8_t  proches   = 0;
  // Une mesure toutes les 60 ms (temps conseillé entre deux salves)
  if (millis() - tDerniere < 60) return false;
  tDerniere = millis();

  float d = ultrasonMesurerCm();
  if (d > 0 && d < US_SEUIL_CM) proches++;
  else proches = 0;

  // 2 mesures proches d'affilée (~120 ms) pour éviter les faux déclenchements
  if (proches >= 2) {
    proches = 0;
    Serial.printf("[HC-SR04] main detectee a %.1f cm\n", d);
    return true;
  }
  return false;
}
