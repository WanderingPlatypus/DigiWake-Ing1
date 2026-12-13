/*
  ultrason.h - Capteur HC-SR04 (FS6 : détecter l'arrêt de l'alarme)
  ----------------------------------------------------------------
  Impulsion de 10 µs sur TRIG -> le capteur émet 8 salves à 40 kHz.
  ECHO reste à 1 pendant l'aller-retour du son : d (cm) = durée (µs) * 0,034 / 2.
*/
#pragma once
#include <Arduino.h>

void  ultrasonInit();
float ultrasonMesurerCm();      // -1 si aucun écho (rien devant ou trop loin)
bool  ultrasonMainDetectee();   // true si une main passe (2 mesures < seuil de suite)
