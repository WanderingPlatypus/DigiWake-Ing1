/*
  horloge.h - Module RTC DS1302 (FS1 : compter le temps)
  -----------------------------------------------------
  Le DS1302 compte l'heure grâce à son quartz 32,768 kHz et continue
  sur sa pile CR2032 quand la carte n'est plus alimentée (ET1.3).
*/
#pragma once
#include <Arduino.h>
// Ordre important : RtcDS1302.h inclut RtcUtility.h (qui définit countof)
// avant RtcDateTime.h. Inclure RtcDateTime.h seul ne compile pas avec RTC 2.5.
#include <ThreeWire.h>
#include <RtcDS1302.h>

void        horlogeInit();
RtcDateTime horlogeLire();                       // heure actuelle
void        horlogeRegler(const RtcDateTime &t); // écrit une nouvelle heure
void        horlogeReglerHeureMinute(uint8_t h, uint8_t m); // garde la date, secondes = 0
bool        horlogeValide();
