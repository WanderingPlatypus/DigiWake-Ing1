#include "horloge.h"
#include "config.h"

static ThreeWire rtcFil(RTC_DAT, RTC_CLK, RTC_RST);   // DAT, CLK, RST
static RtcDS1302<ThreeWire> rtc(rtcFil);

void horlogeInit() {
  rtc.Begin();
  if (rtc.GetIsWriteProtected()) rtc.SetIsWriteProtected(false);
  if (!rtc.GetIsRunning())       rtc.SetIsRunning(true);

  // Si la RTC n'a jamais été réglée (ou pile vide), on part de l'heure de compilation
  RtcDateTime compile(__DATE__, __TIME__);
  if (!rtc.IsDateTimeValid() || rtc.GetDateTime() < compile) {
    Serial.println("[RTC] heure invalide -> heure de compilation");
    rtc.SetDateTime(compile);
  }
}

RtcDateTime horlogeLire()                        { return rtc.GetDateTime(); }
void        horlogeRegler(const RtcDateTime &t)  { rtc.SetDateTime(t); }
bool        horlogeValide()                      { return rtc.IsDateTimeValid(); }

void horlogeReglerHeureMinute(uint8_t h, uint8_t m) {
  RtcDateTime t = rtc.GetDateTime();
  rtc.SetDateTime(RtcDateTime(t.Year(), t.Month(), t.Day(), h, m, 0));
}
