#include "boutons.h"
#include "config.h"

Bouton btn1 = { BTN1_PIN, false, false, 0, 0, false, 0 };
Bouton btn2 = { BTN2_PIN, false, false, 0, 0, false, 0 };

void boutonsInit() {
  pinMode(BTN1_PIN, INPUT_PULLUP);
  pinMode(BTN2_PIN, INPUT_PULLUP);
}

bool boutonAppuye(const Bouton &b) { return b.etat; }

EvtBouton boutonLire(Bouton &b) {
  uint32_t now = millis();
  bool lu = (digitalRead(b.pin) == LOW);       // LOW = appuyé (pull-up)

  // Anti-rebond : on n'accepte un changement que s'il reste stable 30 ms
  if (lu != b.brut) { b.brut = lu; b.tChange = now; }
  if (b.brut != b.etat && now - b.tChange >= 30) {
    b.etat = b.brut;
    if (b.etat) {                               // on vient d'appuyer
      b.tAppui = now;
      b.longEnvoye = false;
    } else {                                    // on vient de relâcher
      if (!b.longEnvoye) return EVT_COURT;
    }
  }

  // Bouton maintenu
  if (b.etat) {
    if (!b.longEnvoye && now - b.tAppui >= APPUI_LONG_MS) {
      b.longEnvoye = true;
      b.tRepete = now;
      return EVT_LONG;
    }
    if (b.longEnvoye && now - b.tRepete >= 150) {
      b.tRepete = now;
      return EVT_REPETE;
    }
  }
  return EVT_AUCUN;
}
