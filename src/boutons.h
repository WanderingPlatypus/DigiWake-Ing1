/*
  boutons.h - Les 2 boutons de réglage (FS3)
  -----------------------------------------
  Chaque bouton est câblé entre la broche et GND, avec la pull-up interne :
  repos = 1, appui = 0. Anti-rebond logiciel de 30 ms.
  Événements produits : appui court, appui long, répétition (bouton maintenu).
*/
#pragma once
#include <Arduino.h>

enum EvtBouton : uint8_t {
  EVT_AUCUN = 0,
  EVT_COURT,      // relâché avant APPUI_LONG_MS
  EVT_LONG,       // maintenu APPUI_LONG_MS (envoyé une seule fois)
  EVT_REPETE      // maintenu au-delà de l'appui long : un événement toutes les 150 ms
};

struct Bouton {
  uint8_t  pin;
  bool     etat;          // état stable (true = appuyé)
  bool     brut;          // dernière lecture
  uint32_t tChange;       // instant du dernier changement brut
  uint32_t tAppui;        // instant de l'appui
  bool     longEnvoye;
  uint32_t tRepete;
};

extern Bouton btn1, btn2;

void      boutonsInit();
EvtBouton boutonLire(Bouton &b);       // à appeler à chaque tour de loop()
bool      boutonAppuye(const Bouton &b);
