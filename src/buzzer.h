/*
  buzzer.h - Buzzer passif piloté par ledcWriteTone() (FS4)
  --------------------------------------------------------
  Lecteur de mélodie NON bloquant : buzzerMettreAJour() est appelée à chaque
  tour de loop() et change de note au bon moment. Ainsi les boutons et le
  capteur ultrason restent surveillés pendant la mélodie (ET6.2, ET6.4).
*/
#pragma once
#include <Arduino.h>

void buzzerInit();
void buzzerDemarrer(uint8_t numMelodie);   // joue en boucle (cycle de 10 s)
void buzzerArreter();                      // silence immédiat
bool buzzerEnCours();
void buzzerMettreAJour();                  // à appeler très souvent
void buzzerBip(uint16_t freq, uint16_t ms);// petit bip de confirmation (bloquant, court)
