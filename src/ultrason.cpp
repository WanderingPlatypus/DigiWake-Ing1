#include "ultrason.h"
#include "config.h"

static float reference = -1;    // distance au repos, mesurée avant la sonnerie

void ultrasonInit() {
  pinMode(US_TRIG, OUTPUT);
  pinMode(US_ECHO, INPUT);
  digitalWrite(US_TRIG, LOW);
}

float ultrasonMesurerCm() {
  digitalWrite(US_TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(US_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(US_TRIG, LOW);
  // Timeout 25 ms (~4 m) : la mesure ne bloque jamais longtemps la boucle
  unsigned long duree = pulseIn(US_ECHO, HIGH, 25000);
  if (duree == 0) return -1;
  float d = duree * 0.034f / 2.0f;
  if (d < 2 || d > 400) return -1;               // hors de la plage du HC-SR04
  return d;
}

float ultrasonCalibrer() {
  // 5 mesures espacées de 60 ms, on garde la médiane des mesures valides
  float m[5]; int n = 0;
  for (int i = 0; i < 5; i++) {
    float d = ultrasonMesurerCm();
    if (d > 0) m[n++] = d;
    delay(60);
  }
  if (n == 0) {
    reference = -1;
    Serial.println("[HC-SR04] reference : aucun echo (rien devant a moins de 4 m)");
    return reference;
  }
  for (int i = 1; i < n; i++)                    // tri par insertion
    for (int j = i; j > 0 && m[j] < m[j - 1]; j--) { float t = m[j]; m[j] = m[j - 1]; m[j - 1] = t; }
  reference = m[n / 2];
  Serial.printf("[HC-SR04] reference = %.1f cm (%d mesures valides sur 5)\n", reference, n);
  return reference;
}

bool ultrasonMainDetectee() {
  static uint32_t tDerniere = 0, tLog = 0;
  static uint8_t  proches   = 0;
  // Une mesure toutes les 60 ms (temps conseillé entre deux salves)
  if (millis() - tDerniere < 60) return false;
  tDerniere = millis();

  float d = ultrasonMesurerCm();

  // Écart demandé : au moins US_ECART_CM, ou 20 % de la référence si elle est loin
  bool proche;
  if (reference > 0) {
    float ecart = fmaxf(US_ECART_CM, reference * 0.2f);
    proche = (d > 0 && d < reference - ecart);
  } else {
    proche = (d > 0 && d < US_PORTEE_SANS_REF_CM); // pas de référence : tout objet assez proche
  }
  if (d > 0 && d < US_SEUIL_CM) proche = true;   // très près : toujours une main

  // Trace sur le moniteur série 2 fois par seconde pour le débogage
  if (millis() - tLog >= 500) {
    tLog = millis();
    Serial.printf("[HC-SR04] d = %.1f cm (ref %.1f)%s\n", d, reference, proche ? " <- proche" : "");
  }

  if (proche) proches++;
  else proches = 0;

  // 2 mesures proches d'affilée (~120 ms) pour éviter les faux déclenchements
  if (proches >= 2) {
    proches = 0;
    Serial.printf("[HC-SR04] main detectee a %.1f cm (reference %.1f cm)\n", d, reference);
    return true;
  }
  return false;
}
