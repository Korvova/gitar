# Перчатка правой руки: сигналы большого пальца

**Решено 17.12.2026.** Выбрал владелец на ощупь, на телефоне, скорость «Быстро».

На большом пальце один моторчик, на кончике. Сила всегда полная. Какую струну щипнуть, говорит вид дрожи:

| Струна | Дрожь | Узор, мс: дрожит, молчит, дрожит… | Всего |
|---|---|---|---|
| 6-я, верхняя | **коротко** | 48 | 48 мс |
| 5-я | **трещит** | 18, 24, 18, 24, 18, 24, 18, 24, 18, 24, 18 | 228 мс |
| 4-я | **сильно** | 252 | 252 мс |

![Три сигнала большого пальца на шкале времени](https://raw.githubusercontent.com/Korvova/gitar/main/wiki/img/perchatka_signaly.png)

## Что здесь лежит

- [signaly.json](signaly.json) — числа для любой программы.
- [signaly_bolshoj_palec.h](signaly_bolshoj_palec.h) — те же числа и готовый проигрыватель для ESP32 (Arduino).
- [ugadaj_strunu.html](ugadaj_strunu.html) — страничка для телефона: почувствовать сигналы и угадать струну вслепую. Открывается сразу на выбранной тройке: [ссылка](https://htmlpreview.github.io/?https://github.com/Korvova/gitar/blob/main/3-0/perchatka/ugadaj_strunu.html), [QR-код](qr_ugadaj_strunu.png). Нужен Android и Chrome, на iPhone и в Firefox дрожи со странички нет.

Требования к перчатке — [wiki/t-taktilka.md](../../wiki/t-taktilka.md), номера 5.7–5.10.

## Как вставить в прошивку

```cpp
#include "signaly_bolshoj_palec.h"

void motor(bool drozhit) { digitalWrite(5, drozhit); }  // или команда драйверу
Drozh palec(motor);

void setup() { pinMode(5, OUTPUT); palec.nachat(5, millis()); }  // назвать 5-ю струну
void loop()  { palec.shag(millis()); }                           // ничего не задерживает
```

Проверено без железа: файл собирается для ESP32-C3, а узоры в эмуляторе совпали с `signaly.json` до миллисекунды.

## Что учесть в железе

- **Нужен быстрый моторчик.** «Трещит» — это толчки по 18 мс с паузами 24 мс. Обычный моторчик с грузиком (ERM) разгоняется [50–100 мс](https://www.powerelectronictips.com/haptics-components-pt-1-lra-erm-and-piezo-actuators/), и треск, скорее всего, смажется в гудение. Моторчик LRA стартует [примерно за 10 мс](https://ti.com/lit/pdf/ssztap9), но без торможения долго звенит. Значит, нужен LRA и драйвер, который сам разгоняет и тормозит, например DRV2605L — он стоит в плате для стилуса.
- **На моторчике ещё не проверено.** Телефон дрожит весь, а моторчик — одной точкой. Первая проба: один LRA на кончик большого пальца, те же три сигнала, десять раз вслепую.
- **Не решено:** за сколько до щипка начинать сигнал и как дрожат остальные пальцы. Им хватит одной дрожи: палец называет струну сам.

## Если менять числа

Они лежат в трёх местах: `signaly.json`, `signaly_bolshoj_palec.h` и `ugadaj_strunu.html`. Схемы рисуются из `signaly.json`: `python tools/perchatka_signaly.py` и `python tools/perchatka_shema.py`.
