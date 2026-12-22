// Проба подсветки одной струны. ESP32 + Adafruit NeoPixel.
// GPIO4 -> 74AHCT125 (питание 5 В) -> два резистора 330 Ом -> два конца струны.
// Команды в мониторе порта, 115200:  a - лента снизу, b - диоды с торцов,
//   n - следующий адрес (счёт до реза ленты), + и - - яркость щипка, 0 - погасить.
// После включения свет погашен: послать a или b.
// Кнопка BOOT - щипок: бирюзовый и тёплый жёлтый по очереди.
#include <Adafruit_NeoPixel.h>

const int PIN_LED = 4, PIN_BOOT = 0;
const int MAX_LED = 20;          // не больше 20 адресов сразу, чтобы не перегрузить USB
Adafruit_NeoPixel led(MAX_LED, PIN_LED, NEO_GRB + NEO_KHZ800);

int count = MAX_LED;             // a: все адреса отрезка, b: один диод на конец
int level = 160;                 // яркость щипка, 0..200
int probe = -1;                  // номер адреса при счёте
bool dark = true, warm = false, prev = false;
unsigned long hit = 0;
bool ringing = false;

void show(float r, float g, float b) {
  led.clear();
  for (int i = 0; i < count; i++) led.setPixelColor(i, led.Color(r, g, b));
  led.show();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BOOT, INPUT_PULLUP);
  led.begin();
  led.clear();
  led.show();
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'a') { count = MAX_LED; probe = -1; dark = false; }
    if (c == 'b') { count = 1; probe = -1; dark = false; }
    if (c == '0') { dark = true; probe = -1; }
    if (c == '+') level = min(200, level + 20);
    if (c == '-') level = max(20, level - 20);
    if (c == 'n') {
      probe = (probe + 1) % MAX_LED;
      led.clear();
      led.setPixelColor(probe, led.Color(0, 60, 60));
      led.show();
      Serial.printf("адрес %d\n", probe);
    }
    if (c == '+' || c == '-') Serial.printf("яркость %d\n", level);
  }
  if (probe >= 0) { delay(10); return; }
  if (dark) { led.clear(); led.show(); delay(20); return; }

  bool now = digitalRead(PIN_BOOT) == LOW;
  if (now && !prev) { hit = millis(); ringing = true; warm = !warm; }
  prev = now;

  // k: 1 сразу после щипка, плавно к 0 за полторы секунды
  float k = 0;
  if (ringing) {
    k = 1.0f - (millis() - hit) / 1500.0f;
    if (k <= 0) { k = 0; ringing = false; }
    k = k * k;
  }
  float s = level / 10.0f;       // фон в 10 раз слабее щипка
  float r = warm ? 1.0f : 0.1f, g = warm ? 0.6f : 0.85f, b = warm ? 0.1f : 1.0f;
  show(k * r * level, k * g * level + (1 - k) * 0.4f * s, k * b * level + (1 - k) * s);
  delay(15);
}
