# -*- coding: utf-8 -*-
# СХЕМА «СИГНАЛЫ БОЛЬШОГО ПАЛЬЦА» — решение владельца 17.12.2026: один моторчик на кончике, струну называет вид дрожи.
# Числа берутся из 3-0/perchatka/signaly.json, здесь их не менять. Прежнее сравнение четырёх способов — в истории git этого файла.
# Запуск из корня репозитория: python tools/perchatka_signaly.py      → wiki/img/perchatka_signaly.png
import os, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
KOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); F = os.path.join(KOR, "wiki", "img", "perchatka_signaly.png")
D = json.load(open(os.path.join(KOR, "3-0", "perchatka", "signaly.json"), encoding="utf-8"))["struny"]
plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]; TEMN, SERT, KR = "#16181e", "#5b616d", "#d6342c"
fig = plt.figure(figsize=(18, 10), dpi=100, facecolor="#fbfbfd"); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 180); ax.set_ylim(0, 100); ax.axis("off")
def txt(x, y, t, r=17, b=False, c=TEMN, ha="left", va="center", **k): ax.text(x, y, t, fontsize=r, fontweight="bold" if b else "normal", color=c, ha=ha, va=va, **k)
X0, MS, H = 62.0, 106.0 / 260, 6.2                                     # начало времени, единиц рисунка на миллисекунду, высота всплеска
def vsplesk(t, ms, y):                                                 # одна дрожь: подложка и волна внутри
    x, w = X0 + t * MS, ms * MS; ax.add_patch(FancyBboxPatch((x, y - H), w, 2 * H, boxstyle="round,pad=0,rounding_size=%.2f" % min(1.0, w * 0.2), facecolor=KR, alpha=0.15, edgecolor="none", zorder=4))
    q = np.linspace(0, 1, 1200); ax.plot(x + q * w, y + np.sin(q * 2 * np.pi * max(2, round(ms / 6))) * H * 0.84 * np.clip(np.minimum(q, 1 - q) * ms / 5, 0, 1), color=KR, lw=2.0, zorder=5)
txt(6, 93.5, "Большой палец: какую струну щипнуть", 28, True); txt(6, 87, "Один моторчик на кончике, сила полная. Струну называет вид дрожи. Решено 17.12.2026.", 17, False, SERT)
ax.add_patch(FancyBboxPatch((6, 12), 168, 69, boxstyle="round,pad=0,rounding_size=2.4", facecolor="white", edgecolor="#d5d9e2", lw=2))
for ms in range(0, 251, 50): ax.plot([X0 + ms * MS] * 2, [20.5, 77], color="#e3e6ec", lw=1.6, zorder=1); txt(X0 + ms * MS, 17.4, "%d" % ms + (" мс" if ms == 250 else ""), 14, False, SERT, "center")
POD = {"6": "%d мс", "5": "шесть толчков: 18 мс дрожит, 24 мс молчит, всего %d мс", "4": "%d мс подряд"}
for k, (s, v) in enumerate(D.items()):
    y = 67.5 - 18.2 * k; txt(11, y + 2.4, s + "-я струна", 24, True); txt(11, y - 3.6, {"6": "верхняя", "5": "вторая сверху", "4": "третья сверху"}[s], 15, False, SERT); txt(36, y, v["drozh"], 24, True, KR)
    assert v["vsego_ms"] == sum(v["uzor_ms"]) and (s != "5" or v["uzor_ms"] == [18, 24] * 5 + [18]); t = 0
    for i, ms in enumerate(v["uzor_ms"]):
        if i % 2 == 0: vsplesk(t, ms, y)
        t += ms
    txt(X0 + (v["vsego_ms"] * MS + 2.5 if s == "6" else 0), y if s == "6" else y + 8.4, POD[s] % v["vsego_ms"], 14.5, False, SERT, zorder=3, bbox=dict(facecolor="white", edgecolor="none", pad=2))
txt(6, 6.2, "Числа и файл для прошивки: папка 3-0/perchatka. Выбрано на ощупь на телефоне, на моторчике ещё не проверено.", 15, False, SERT)
fig.savefig(F, facecolor=fig.get_facecolor()); print("готово", os.path.normpath(F))
