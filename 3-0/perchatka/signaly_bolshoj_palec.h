// СИГНАЛЫ БОЛЬШОГО ПАЛЬЦА ПРАВОЙ РУКИ: какую струну щипнуть. Решено 17.12.2026, выбрал владелец на ощупь.
// Один моторчик на кончике пальца, сила полная, струну называет вид дрожи:
//   6-я (верхняя) — коротко, 5-я — трещит, 4-я — сильно.
// Числа те же, что в signaly.json. Менять сразу в трёх местах: здесь, в signaly.json и в ugadaj_strunu.html.
// «Трещит» — толчки по 18 мс: обычный моторчик (ERM) их смажет, нужен LRA с драйвером, который умеет тормозить.
// На настоящем моторчике ещё не проверено.
//
// Как пользоваться (Arduino, ESP32):
//   void motor(bool drozhit) { digitalWrite(5, drozhit); }     // или команда драйверу
//   Drozh palec(motor);
//   ... palec.nachat(5, millis());                             // назвать 5-ю струну
//   void loop() { palec.shag(millis()); }                      // ничего не задерживает
#pragma once
#include <stdint.h>

struct SignalStruny { uint8_t struna; uint8_t dlina; uint16_t uzor[11]; };   // узор: дрожит, молчит, дрожит… мс
static const SignalStruny SIGNALY[] = {
  { 6, 1, { 48 } },                                              // коротко
  { 5, 11, { 18, 24, 18, 24, 18, 24, 18, 24, 18, 24, 18 } },     // трещит
  { 4, 1, { 252 } },                                             // сильно
};

class Drozh {
  void (*motor)(bool);
  const SignalStruny *s = nullptr;
  uint8_t i = 0;
  uint32_t t = 0;
public:
  explicit Drozh(void (*m)(bool)) : motor(m) {}
  bool nachat(uint8_t struna, uint32_t seychas) {                // прежний сигнал обрывается
    for (const SignalStruny &q : SIGNALY)
      if (q.struna == struna) { s = &q; i = 0; t = seychas; motor(true); return true; }
    return false;
  }
  void shag(uint32_t seychas) {
    while (s && seychas - t >= s->uzor[i]) {
      t += s->uzor[i++];
      if (i < s->dlina) motor(i % 2 == 0);
      else { motor(false); s = nullptr; }
    }
  }
  bool idet() const { return s != nullptr; }
};
