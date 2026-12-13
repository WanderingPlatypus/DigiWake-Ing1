/*
  ultrason.h - Capteur HC-SR04 (FS6 : détecter l'arrêt de l'alarme)
  ----------------------------------------------------------------
  Impulsion de 10 µs sur TRIG -> le capteur émet 8 salves à 40 kHz.
  ECHO reste à 1 pendant l'aller-retour du son : d (cm) = durée (µs) * 0,034 / 2.

  Principe de détection de la main :
   1. juste avant que l'alarme sonne, on mesure la distance "au repos"
      (le mur, le plafond...) = distance de référence ;
   2. pendant la sonnerie, si la distance mesurée devient nettement plus
      courte que la référence 2 fois de suite, c'est qu'une main est passée.
*/
#pragma once
#include <Arduino.h>

void  ultrasonInit();
float ultrasonMesurerCm();      // -1 si aucun écho (rien devant ou trop loin)
float ultrasonCalibrer();       // mesure et renvoie la distance de référence (≈ 0,3 s, -1 si aucun écho)
bool  ultrasonMainDetectee();   // true si la distance a changé (main devant le capteur)
