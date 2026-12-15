# -*- coding: utf-8 -*-
# СБОРКА БЛОКА НА ДВЕ ТЕЛЕЖКИ: ГИФКА И ПРОВЕРКА КАЖДОГО ДВИЖЕНИЯ (15.12.2026). Владелец: «и можешь сделать гиф сборки?»
# Вся сборка описана один раз — функцией plan(): кто, откуда и когда едет, куда смотрит камера, что написано сверху. По этому же списку:
#   1) proverka — каждое движение прогоняется по настоящим сеткам: едущая деталь не должна врезаться ни в одну из уже стоящих;
#   2) Blender снимает кадры (детали берутся из stl_blok2/blok2.npz, сцены владельца не нужны и не трогаются);
#   3) gif — подписи, img/blok2_sborka.gif, то же видео img/blok2_sborka.mp4 (его можно остановить) и лист шагов img/blok2_sborka_shagi.png (раньше его делал
#      отдельный blok2_4_shagi.py из неподвижных кадров — порядок с лентой там был неверный).
# Лента гнётся: плоская домашняя лента (ush_lenta_p03.stl, бобышка срезана до 2,4 мм) оборачивается вокруг ролика и венца функцией lenta().
# ПОЧЕМУ ЛЕНТА НАДЕВАЕТСЯ ДО УСТАНОВКИ СТОЛБИКА: между задним и передним столбиками 6 мм, а конец ленты с ушком шириной 8,8 мм — потом его там не продеть.
# По той же причине длину ленты 1 проверяют до мотора Б: его вал проходит сквозь столбик 1, и столбик с роликом больше не вынуть.
# Запуск (кадры и данные лежат во временной папке %TEMP%/blok2_sborka, в проект не попадают):
#   python blok2_11_sborka.py dannye <корень репозитория>
#   python blok2_11_sborka.py proverka
#   blender -b --factory-startup -P blok2_11_sborka.py -- <эта папка> [каждый N-й кадр] [с какой секунды] [до какой]
#   python blok2_11_sborka.py gif
import os, sys, math, json, tempfile
import numpy as np
try: import bpy
except ImportError: bpy = None
FPS, TEMP_ = 25, 1.18; SH, VYS, POLE = 960, 720, 100                  # кадров в секунду и во сколько раз ролик быстрее плана; размер кадра; полоса подписи сверху
TMP = os.path.join(tempfile.gettempdir(), "blok2_sborka"); KADRY = os.path.join(TMP, "kadry"); DAN = os.path.join(TMP, "dannye.npz")
XA, ZA, R0, TL, YC2 = 20.2, 12.5, 4.94, 0.4, 14.0                    # оси роликов и венцов, радиус под лентой, толщина ленты, дорожка 2
XU = 17.0                                                            # куда отводятся тележки, пока закручивается их винт: под ушками ленты — передний столбик (x −24,3…−14,6)
def pl(t): t = min(1.0, max(0.0, t)); return t * t * (3.0 - 2.0 * t)

# ------------------------------------------------------------------ лента
SM, DLIN = 58.2139778, 2 * 58.2139778
K_DL = ((XA + 1.5) + 2 * math.pi * (R0 + TL / 2) + 2 * XA + (XA + 1.5)) / DLIN      # лента +0,3 мм длиннее петли; здесь натянута ровно
def lenta(V, par, dor):
    """Плоская лента V (x вдоль, y поперёк, z от стола) → место в блоке. par: xc — середина ушек; fi — на сколько градусов приподнят короткий конец (с бобышкой); be — на сколько
    провисает нижняя ветвь; R — радиус дуги со стороны венца; th — куда смотрит длинный конец (180 — обёрнут до конца); na — ушко Б лежит на ушке А (0…1)."""
    xc, fi, be, R, th, na = par; fi, be, th = math.radians(fi), math.radians(be), math.radians(th); RN = R0 + TL / 2
    s = (SM - V[:, 0]) * K_DL; h = V[:, 2]; C1 = np.array([-XA, ZA])
    def n(a): return np.stack([np.cos(a), np.sin(a)], -1)
    L0 = xc + 1.5 + XA + RN * fi; L1 = L0 + RN * (math.pi - fi - be); D = 2 * XA + RN * be; L2 = L1 + D; L3 = L2 + (R + TL / 2) * (th + be)
    a0, a1, a3 = math.pi / 2 + fi, 1.5 * math.pi - be, 1.5 * math.pi + th; n0, n1, n3 = n(a0), n(a1), n(a3)
    A0 = C1 + R0 * n0; A1 = C1 + R0 * n1; t1 = np.array([math.cos(be), -math.sin(be)]); A2 = A1 + t1 * D; C2 = A2 - R * n1; A3 = C2 + R * n3; t3 = np.array([math.cos(th), math.sin(th)])
    P = np.zeros((len(s), 2)); N = np.zeros((len(s), 2))
    k = s < L0; P[k] = A0 + np.array([math.cos(fi), math.sin(fi)]) * (L0 - s[k])[:, None]; N[k] = n0; P[k, 1] += TL * na * np.array([pl((8.0 - x) / 5.0) for x in s[k]])
    k = (s >= L0) & (s < L1); a = a0 + (s[k] - L0) / RN; N[k] = n(a); P[k] = C1 + R0 * N[k]
    k = (s >= L1) & (s < L2); P[k] = A1 + t1 * (s[k] - L1)[:, None]; N[k] = n1
    k = (s >= L2) & (s < L3); a = a1 + (s[k] - L2) / (R + TL / 2); N[k] = n(a); P[k] = C2 + R * N[k]
    k = s >= L3; P[k] = A3 + t3 * (s[k] - L3)[:, None]; N[k] = n3
    P = P + N * h[:, None]; y = V[:, 1] + 1.9; r = np.stack([P[:, 0], y, P[:, 1]], -1)
    if dor == 2: r[:, 0] = -r[:, 0]; r[:, 1] = YC2 - r[:, 1]
    return r
SVOB = (0.0, 12.0, 8.0, 18.0, 100.0, 0.0)                            # лента только надета на ролик: длинный конец свободен
def krug(xc): return (xc, 0.0, 0.0, R0, 180.0, 1.0)                  # лента обёрнута, ушки у x = xc


# ------------------------------------------------------------------ план сборки
A_PRIV = ["salazki_A", "motor_A", "vm_A", "perehodnik_A", "vp_A", "shtyk_platforma_A", "vd_A", "zvezdochka1", "vint_zvezdochki1"]
B_MOT = ["salazki_B", "motor_B", "vm_B", "perehodnik_B", "vp_B"]; B_VAL = ["platforma_B", "val_B", "vint_vala"]; B_VEN = ["vtulka_B", "venec2", "vint_venca2"]
ROT_A = ["perehodnik_A", "vp_A", "shtyk_platforma_A", "vd_A", "zvezdochka1", "vint_zvezdochki1"]; ROT_B = ["perehodnik_B", "vp_B", "platforma_B", "vd_B", "val_B", "vint_vala"] + B_VEN
KN1, KN2 = ["knopka1", "shtok1", "nozhki1", "hvost1l", "hvost1p"], ["knopka2", "shtok2", "nozhki2", "hvost2l", "hvost2p"]
class Plan: pass
def plan():
    P = Plan(); P.treki = []; P.podp = []; P.kam = []; P.srez = []; P.len = {1: [], 2: []}; P.pov = []; P.sdv = {1: [], 2: []}; P.kach = {1: [], 2: []}; P.nogi = {}; P.t0 = P.t1 = 0.0; P.list = []; P.pauzy = []
    def shag(dl, nomer, zag, podp="", srez=None):
        P.t0 = P.t1; P.t1 = P.t0 + dl; P.podp.append((P.t0, P.t1, nomer, zag, podp))
        if srez is not None: P.srez.append((P.t0, P.t1, srez))
    def hod(kto, put, a, b, oborot=0.0, otv=False, gruppa=False):
        """kto едет по ломаной put (сдвиги от своего места в блоке) и приезжает на место; a, b — секунды от начала шага. gruppa — едет уже собранное"""
        P.treki.append({"kto": kto, "seg": [(P.t0 + a, P.t0 + b, [np.array(q, float) for q in put] + [np.zeros(3)])], "ob": oborot, "otv": otv, "gr": gruppa}); return P.treki[-1]
    def stoit(tr, gde, a): tr["seg"].insert(0, (P.t0 + a, P.t0 + a, [np.array(gde, float)] * 2))                   # до поездки группа стоит в другом месте (на столе)
    def kam(a, b, c, az, el, m): P.kam.append((P.t0 + a, P.t0 + b, np.array([*c, az, el, math.log(m)], float)))
    def lnt(d, a, b, par): P.len[d].append((P.t0 + a, P.t0 + b, np.array(par, float)))
    def kadr(a, tekst): P.list.append((P.t0 + a, tekst))                # кадр для листа шагов
    def pauza(s): P.pauzy.append((P.t1 - 0.06, s))                      # в конце шага картинка стоит s секунд — дочитать подпись
    def podpis_ranshe(s): a, b = P.podp[-2:]; P.podp[-2:] = [(a[0], a[1] - s, *a[2:]), (b[0] - s, *b[1:])]          # подпись этого шага появляется на s секунд раньше

    # 0. что соберём
    shag(3.0, "", "Блок на две тележки: вот что соберём", "Нужны детали со столов 165, 166, 167, винты М2 и отвёртка"); P.konec0 = P.t1
    kam(0, 0, (0, -12, 8), 236, 34, 132); kam(0, 3.0, (0, -12, 8), 214, 34, 124); pauza(1.6)

    # 1. кнопки
    shag(5.2, "1", "Кнопки — ножками в отверстия стенок", "Тонкие провода припаять к ножкам заранее. Сзади ножки отогнуть"); P.poyav0 = P.t0
    kam(0, 0, (0, -12, 4), 140, 36, 118); kam(0.3, 1.3, (0, 7.2, 8), 128, 38, 46)
    hod(KN1, [(0, 15, 0)], 1.0, 2.1); P.nogi[1] = (P.t0 + 2.3, P.t0 + 2.8); hod(KN2, [(0, -15, 0)], 2.2, 3.3); P.nogi[2] = (P.t0 + 3.5, P.t0 + 4.1); kadr(1.75, "Кнопки — ножками в отверстия стенок. Тонкие провода припаять к ножкам заранее; сзади ножки отогнуть"); pauza(0.9)

    # 2. ролик + лента + задний столбик
    shag(7.4, "2", "Ролик — на трубку столбика, лента — вокруг ролика", "Лента — той стороной внутрь, что лежала на столе. Ушко с бобышкой — сверху")
    kam(0, 0.9, (-12, 0, 43), 130, 24, 92)
    g = hod(["stolbik_zad1", "rolik1", "lenta1"], [(0, 0, 32)], 4.6, 6.2, gruppa=True)
    hod(["stolbik_zad1"], [(0, 0, 0)], 0.3, 0.4); hod(["rolik1"], [(0, 17, 0)], 0.9, 1.8); hod(["lenta1"], [(-34, 0, 0)], 2.1, 3.5); lnt(1, 0, 0, SVOB); lnt(2, 0, 0, SVOB)
    kam(3.9, 4.8, (-2, 0, 22), 130, 30, 100); P.pauzy.append((P.t0 + 3.75, 1.4)); kadr(2.85, "Ролик — на трубку столбика, ЛЕНТУ — вокруг ролика (стороной, что лежала на столе, внутрь)")
    shag(3.6, "2", "Всё вместе — сверху в основание", "Сначала лента, потом столбик: между столбиками ушко уже не пролезет")
    podpis_ranshe(2.95); hod(["stolbik_zad2", "rolik2", "lenta2"], [(0, 0, 34)], 0.5, 2.4); kam(0, 1.0, (4, 7, 18), 130, 34, 112); kadr(1.5, "Столбик вместе с роликом и лентой — СВЕРХУ в карман основания. Потом между столбиками ушко уже не пролезет")

    # 3. перевернуть, винты снизу
    shag(6.7, "3", "Перевернуть и закрепить столбики снизу", "4 винта М2 × 6 с потайной головкой")
    kam(0, 1.2, (0, 4, 36), 130, 34, 134); P.pov.append((P.t0 + 0.2, P.t0 + 1.7, 0.0, 1.0)); P.pov.append((P.t0 + 5.1, P.t0 + 6.5, 1.0, 0.0)); kadr(2.55, "Перевернуть, придержав столбики; снизу 4 винта М2 × 6 потайных")
    for i, v in enumerate(("vst2.0", "vst2.1", "vst1.0", "vst1.1")): hod([v], [(0, 0, -20)], 1.8 + 0.65 * i, 2.75 + 0.65 * i, 4, True)

    # 4. мотор А на столе
    shag(10.6, "4", "Мотор А собираем на столе", "Мотор, переходник, платформа — по 4 винта. Венец — 1 винт М2 × 6 потайной", srez=A_PRIV)
    kam(0, 0, (20, -34, 9), 226, 26, 80); kam(2.7, 3.9, (20, -20, 10), 120, 24, 82); kam(3.9, 10.6, (20, -20, 10), 114, 24, 82)
    sA = hod(A_PRIV, [(0, 0, 38)], 11.0, 12.6, gruppa=True); stoit(sA, (0, 0, -3), 0.0)
    hod(["salazki_A"], [(0, 0, 0)], 0.1, 0.2); hod(["motor_A"], [(0, 34, 0)], 0.5, 1.5); hod(["vm_A"], [(0, -22, 0)], 1.5, 2.7, 5); hod(["perehodnik_A"], [(0, 34, 0)], 3.6, 4.4); hod(["vp_A"], [(0, 32, 0)], 4.3, 5.2, 5)
    hod(["shtyk_platforma_A"], [(0, 34, 0)], 5.4, 6.2); hod(["vd_A"], [(0, 32, 0)], 6.1, 7.0, 5); hod(["zvezdochka1"], [(0, 26, 0)], 7.2, 8.0); hod(["vint_zvezdochki1"], [(0, 26, 0)], 8.1, 9.4, 5, True)
    kadr(6.62, "Мотор А на столе: салазки — мотор — переходник — платформа, по 4 винта; венец — 1 винт М2 × 6 потайной")
    shag(4.4, "4", "Мотор А — сверху, венцом внутрь ленты", "2 винта М2 × 6 с цилиндрической головкой. Сразу проверить длину ленты")
    kam(0, 0, (4, -14, 24), 140, 34, 138); kam(1.7, 2.6, (6, -20, 25), 150, 38, 130); hod(["vs_A"], [(0, 0, 18)], 2.3, 3.6, 5, True); kadr(1.05, "Мотор А — СВЕРХУ, венцом внутрь ленты; 2 винта М2 × 6 с цилиндрической головкой. Сразу проверить длину ленты: когда встанет мотор Б, её уже не сменить"); pauza(1.6)

    # 5. мотор Б на столе
    shag(9.4, "5", "Мотор Б: вал — хвостом в платформу, винт сзади", "Винт М2 × 6 потайной. Остальное — как у мотора А", srez=B_MOT + B_VAL + ["vd_B"])
    kam(0, 0, (-20, 2, 10), 122, 24, 70); kam(1.8, 2.9, (-20, -14, 12), 232, 28, 80); kam(4.8, 5.9, (-20, -16, 10), 120, 24, 92); kam(5.9, 9.4, (-20, -16, 10), 114, 24, 90)
    sB = hod(B_MOT + B_VAL + ["vd_B"], [(0, -74, 0)], 9.7, 12.0, gruppa=True); stoit(sB, (0, 0, -3), 0.0)
    hod(["platforma_B"], [(0, 0, 0)], 0.1, 0.2); hod(["val_B"], [(0, 30, 0)], 0.5, 1.7); hod(["vint_vala"], [(0, -20, 0)], 2.8, 4.3, 5, True); hod(B_MOT, [(0, -52, 0)], 5.2, 6.6); hod(["vd_B"], [(0, 32, 0)], 6.8, 8.0, 5)
    kadr(3.75, "Мотор Б: вал — хвостом в платформу, винт М2 × 6 потайной СЗАДИ, до установки на мотор; остальное — как у А")
    shag(5.0, "5", "Мотор Б — сзади: вал проходит сквозь столбики", "2 винта М2 × 6 с цилиндрической головкой")
    kam(0, 0, (-4, -30, 12), 140, 32, 160); kam(0.6, 2.6, (-2, -20, 20), 150, 38, 130); hod(["vs_B"], [(0, 0, 26)], 2.9, 4.2, 5, True); kadr(1.5, "Мотор Б — СЗАДИ: вал проходит сквозь трубку столбика, ролик и передний столбик; 2 винта М2 × 6 с цилиндрической головкой"); pauza(0.5)
    shag(5.0, "5", "На конец вала — втулка и второй венец", "Винт М2 × 6 с потайной головкой")
    kam(0.1, 1.1, (-18, 10, 12), 118, 30, 62); hod(["vtulka_B"], [(0, 26, 0)], 0.9, 1.8); hod(["venec2"], [(0, 26, 0)], 1.8, 2.7); hod(["vint_venca2"], [(0, 26, 0)], 2.8, 4.2, 5, True); kadr(2.3, "На конец вала — втулка и второй венец, винт М2 × 6 потайной")

    # 6. концы лент
    shag(6.0, "6", "Концы лент обвести вокруг венцов", "Ушко с бобышкой — сверху. Оба ушка лежат на переднем столбике")
    kam(0.1, 1.1, (0, 6, 15), 138, 36, 92)
    for d, a in ((1, 1.0), (2, 2.3)):
        zn = 1 if d == 1 else 1
        lnt(d, a, a + 0.9, (0.0, 26.0, 4.0, 9.0, 150.0, 0.0)); lnt(d, a + 0.9, a + 1.5, (0.0, 22.0, 0.0, R0 + 0.15, 178.0, 0.0)); lnt(d, a + 1.5, a + 2.0, krug(0.0)); lnt(d, a + 2.2, a + 3.2, krug(-XU)); P.sdv[d].append((P.t0 + a + 2.2, P.t0 + a + 3.2, -XU))
    kadr(2.35, "Концы лент обвести вокруг венцов: ушко с бобышкой — сверху, оба ушка положить на передний столбик")

    # 7. доски с тележками
    shag(5.6, "7", "Тележку — на доску с торца, планку — в карман", "Проверить: тележка должна ездить по доске свободно")
    kam(0, 1.0, (-10, 1, 54), 132, 30, 72)
    g1 = hod(["doska1", "telezhka1", "planka1"], [(0, 0, 34)], 5.8, 7.4, gruppa=True); hod(["doska1"], [(0, 0, 0)], 0.4, 0.5); hod(["telezhka1"], [(-32, 0, 0)], 1.1, 2.7); hod(["planka1"], [(0, 14, 0)], 3.0, 4.4); kadr(3.35, "Тележку — на доску с торца, планку — в карман тележки"); pauza(0.5)
    shag(4.6, "7", "Доски — сверху на опоры: стоят сами", "Бобышка ленты входит в паз тележки снизу")
    kam(0, 1.1, (0, 6, 18), 138, 34, 96); hod(["doska2", "telezhka2", "planka2"], [(0, 0, 36)], 1.9, 3.9); kadr(1.35, "Доски с тележками — СВЕРХУ на опоры: стоят сами, бобышка ленты входит в паз тележки"); pauza(0.6)

    # 8. боковины
    shag(5.4, "8", "Боковины — дырками на кончики досок", "По 2 винта М2 × 6 с потайной головкой")
    kam(0, 1.0, (0, 4, 10), 152, 32, 124); hod(["bokovina_L"], [(-26, 0, 0)], 0.7, 2.0); hod(["bokovina_P"], [(26, 0, 0)], 0.7, 2.0); hod(["vb_L"], [(-24, 0, 0)], 2.3, 3.7, 5, True); hod(["vb_P"], [(24, 0, 0)], 2.3, 3.7, 5, True); kadr(1.35, "Боковины — с боков, дырками на кончики досок; по 2 винта М2 × 6 потайных")

    # 9. винты тележек
    shag(5.2, "9", "Винты тележек — сверху, отвёрткой сквозь прорезь", "По 1 винту М2 × 5 с потайной головкой, в бобышку ленты")
    kam(0, 1.0, (0, 7, 25), 138, 42, 92); hod(["vint_tel1"], [(0, 0, 24)], 0.9, 2.4, 5, True); hod(["vint_tel2"], [(0, 0, 24)], 2.5, 4.0, 5, True); kadr(1.7, "Винты тележек М2 × 5 потайные — СВЕРХУ, отвёрткой сквозь прорезь"); pauza(0.8)

    # 10. готово
    shag(8.0, "✓", "Готово: тележки ездят, доски щёлкают", "")
    kam(0, 1.4, (0, -12, 8), 150, 34, 124); kam(1.4, 8.0, (0, -12, 8), 236, 34, 132)
    for a, b, x in ((0.4, 1.9, 19.0), (2.1, 3.6, -19.0), (3.8, 4.7, 0.0)):
        for d, zn in ((1, 1), (2, 1 if x == 0.0 else -1)): P.sdv[d].append((P.t0 + a, P.t0 + b, x * zn)); lnt(d, a, b, krug(x * zn))
    for d, ts in ((1, (5.1, 6.1)), (2, (5.6, 6.6))): P.kach[d] = [P.t0 + t for t in ts]
    kadr(5.3, "Готово: тележки ездят, доски щёлкают"); pauza(1.6); P.dlina = P.t1; return P


def interp(sp, t, nach):
    """значение дорожки [(t0, t1, куда)] в момент t"""
    v = nach
    for a, b, k in sp:
        if t >= b: v = k
        elif t > a: return v + (k - v) * pl((t - a) / (b - a))
        else: break
    return v
def interp_kam(sp, t):
    v = sp[0][2]
    for a, b, k in sp:
        if t >= b: v = k
        elif t > a: q = pl((t - a) / (b - a)); return v + (k - v) * q
        else: break
    return v
def put_v(t, seg):
    """сдвиг по ломаной; возвращает (сдвиг, доля пути, едет ли)"""
    tek = seg[0]
    for s in seg:
        if t >= s[0]: tek = s
    a, b, pts = tek
    if t <= a: return pts[0], 0.0, False
    if t >= b: return pts[-1], 1.0, False
    p = pl((t - a) / (b - a)); d = [float(np.linalg.norm(pts[i + 1] - pts[i])) for i in range(len(pts) - 1)]; s = p * sum(d)
    for i, q in enumerate(d):
        if s <= q or i == len(d) - 1: return pts[i] + (pts[i + 1] - pts[i]) * (s / q if q else 1.0), p, True
        s -= q
def T4(v): m = np.eye(4); m[:3, 3] = v; return m
def R4(os_, ug):
    a = np.asarray(os_, float); a = a / np.linalg.norm(a); c, s = math.cos(ug), math.sin(ug); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); m = np.eye(4); m[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; return m
def vokrug(m, c): return T4(c) @ m @ T4(-np.asarray(c, float))

class Sborka:
    """Состояние сборки в любой момент: какие детали видны и где стоят."""
    def __init__(s):
        Z = np.load(DAN, allow_pickle=False); s.Z = Z; s.im = [str(x) for x in Z["imena"]]; s.V = {n: np.asarray(Z["v_" + n], float) for n in s.im}; s.F = {n: np.asarray(Z["f_" + n], int) for n in s.im}; s.cv = {n: tuple(float(c) for c in q) for n, q in zip(s.im, Z["cvet"])}
        s.P = plan(); s.par = json.loads(str(Z["param"])); s.lv, s.lf = np.asarray(Z["lenta_v"], float), np.asarray(Z["lenta_f"], int); s.c = {n: 0.5 * (s.V[n].min(0) + s.V[n].max(0)) for n in s.im}
        for tr in s.P.treki: tr["im"] = [q for k in tr["kto"] for q in ([k] if k.startswith("lenta") else s.razv(k))]
        s.tr = {n: [t for t in s.P.treki if n in t["im"]] for n in s.im + ["lenta1", "lenta2"]}; s.vid = {n: min([t["seg"][-1][0] for t in s.tr[n] if not t["gr"]], default=s.P.poyav0) for n in s.tr}
        for n in s.tr:                                               # деталь, у которой нет своей поездки, видна с начала сборки
            if not any(not t["gr"] for t in s.tr[n]): assert n == "osnovanie", n
    def razv(s, k): r = [n for n in s.im if n == k or n.startswith(k + ".")]; assert r, k; return r
    def lenta_par(s, d, t): return krug(s.sdvig(d, t)) if t < s.P.konec0 else tuple(interp([q if not (i == 0) else q for i, q in enumerate(s.P.len[d])], t, np.array(SVOB, float)))
    def sdvig(s, d, t):                                              # где тележка и ушки ленты вдоль дорожки (в осях дорожки: у второй всё повёрнуто на 180°)
        if t < s.P.konec0: return 14.0 * math.sin(2 * math.pi * t / s.P.konec0) * (1 if d == 1 else -1)
        return float(interp(s.P.sdv[d], t, 0.0))
    def nazh(s, d, t):
        if t < s.P.konec0: return 0.0
        return max([s.par["TH_M"] * math.sin(math.pi * (t - a) / 0.55) for a in s.P.kach[d] if a < t < a + 0.55], default=0.0)
    def oborot(s, t):                                                # основание переворачивают: поворот вокруг оси x с подъёмом над столом
        u = float(interp([(a, b, k) for a, b, _, k in s.P.pov], t, 0.0)); return None if u == 0.0 else T4((0, 0, 27.0 * math.sin(math.pi * u / 2))) @ vokrug(R4((1, 0, 0), -math.pi * u), (0, 4, 6))
    def sost(s, t):
        """{имя: (4×4, едет ли)} видимых деталей, {дорожка: (параметры ленты, 4×4, едет ли)}, [отвёртки: (4×4)], размер «проявления» {имя: 0…1}"""
        fin = t < s.P.konec0; srez = None
        for a, b, q in s.P.srez:
            if a <= t < b: srez = [x for k in q for x in s.razv(k)]
        G = s.oborot(t); M, otv, pop, L = {}, [], {}, {}
        for n in s.im + ["lenta1", "lenta2"]:
            if not fin and (t < s.vid[n] or (srez is not None and n not in srez)): continue
            m = np.eye(4); edet = False
            if not fin:
                pop[n] = min(1.0, (t - s.vid[n]) / 0.16 + 0.15) if s.vid[n] > s.P.poyav0 else 1.0
                D = np.zeros(3); vn = None                                # сначала винт поворачивается вокруг своей оси, потом складываются все сдвиги
                for tr in s.tr[n]:
                    d, p, e = put_v(t, tr["seg"]); edet |= e; D = D + d
                    if tr["ob"]: dv = tr["seg"][-1][2][-1] - tr["seg"][-1][2][0]; m = vokrug(R4(dv, 2 * math.pi * tr["ob"] * (p - 1.0)), s.c[n]); vn = (tr, dv, p)
                for d in (1, 2):
                    if n == "vint_tel%d" % d: D = D + np.array([s.sdvig(d, t) * (1 if d == 1 else -1), 0, 0])
                m = T4(D) @ m
                if vn is not None and vn[0]["otv"]:
                    tr, dv, p = vn; b = tr["seg"][-1][1]; u = dv / np.linalg.norm(dv); ot = 40.0 * pl((t - b) / 0.45) if t > b else 0.0
                    if t < b + 0.45: kon = s.c[n] + u * (float((s.V[n] @ u).min()) - float(s.c[n] @ u)); otv.append(T4(D) @ T4(kon - u * (ot + 0.05)) @ s.osi(-u) @ R4((0, 0, 1), -2 * math.pi * tr["ob"] * p))
            elif n.startswith("vint_tel"): d = int(n[-1]); m = T4((s.sdvig(d, t) * (1 if d == 1 else -1), 0, 0))
            for d in (1, 2):                                         # тележка с лентой вдоль дорожки; вращение венцов; нажатие
                zn = 1 if d == 1 else -1; x = s.sdvig(d, t) * zn
                if n in ("telezhka%d" % d, "planka%d" % d): m = m @ T4((x, 0, 0))
                if n.split(".")[0] in (ROT_A if d == 1 else ROT_B): m = m @ vokrug(R4((0, 1, 0), x / (R0 + TL / 2)), (XA * zn, 0.0, ZA))
                th = s.nazh(d, t)
                if th and n in ("doska%d" % d, "telezhka%d" % d): m = vokrug(R4((1, 0, 0), -zn * th), (0, (s.par["Y_OS"] if d == 1 else YC2 - s.par["Y_OS"]), s.par["Z_OS"])) @ m
                if th and n == "shtok%d" % d: m = T4((0, -zn * s.par["PLECHO"] * math.sin(th), 0)) @ m
            if n.startswith("hvost"):                                # ножки кнопки: входят прямыми, потом отгибаются
                d = int(n[5]); a, b = s.P.nogi[d]; ug = math.pi / 2 * (1.0 - (1.0 if fin else pl((t - a) / (b - a)))); lev = n[6] == "l"; zn = 1 if d == 1 else -1; ox = (-7.1 if lev else 0.1) * zn; oy = -10.1 if d == 1 else YC2 + 10.1
                m = m @ vokrug(R4((0, 0, 1), -ug if lev else ug), (ox, oy, ZA)); edet |= a < t < b
            m = m if G is None else G @ m
            if n.startswith("lenta"): d = int(n[5]); q = s.lenta_par(d, t); L[d] = (q, m, edet or any(abs(a_ - b_) > 1e-6 for a_, b_ in zip(q, s.lenta_par(d, t + 1e-3))))
            else: M[n] = (m, edet or G is not None)
        return M, L, [(o if G is None else G @ o) for o in otv], pop
    @staticmethod
    def osi(z):
        z = np.asarray(z, float); x = np.cross((0, 0, 1.0), z) if abs(z[2]) < 0.9 else np.array([1.0, 0, 0]); x = x - z * (x @ z); x /= np.linalg.norm(x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, np.cross(z, x), z; return m


# ------------------------------------------------------------------ данные: винты по одному, плоская лента, ножки кнопок, отвёртка
def dannye(koren):
    import manifold3d as m3, trimesh
    H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(TMP, exist_ok=True); Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=False); IM = [str(x) for x in Z["imena"]]
    def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
    def vf(m): q = m.to_mesh(); return np.asarray(q.vert_properties)[:, :3].astype(np.float32), np.asarray(q.tri_verts).astype(np.int32)
    M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}; C = {n: tuple(float(x) for x in Z["cvet"][i]) for i, n in enumerate(IM)}; D = {}; VINT = (0.24, 0.26, 0.30)
    def kub(a, b): return m3.Manifold.cube([b[i] - a[i] for i in range(3)]).translate(list(a))
    def razb(n, pravilo):
        sch = {}
        for q in M[n].decompose(): k = pravilo(np.array(q.bounding_box())); sch[k] = sch.get(k, -1) + 1; D["%s.%d" % (k, sch[k])] = (q, VINT)
    for n in IM:
        if n.startswith(("lenta", "ushko")): continue
        if n == "vinty_stolbikov": razb(n, lambda b: "vst1" if b[0] < 0 else "vst2")
        elif n.startswith("vinty_salazok"): razb(n, lambda b, n=n: "vs_" + n[-1])
        elif n.startswith("vinty_bok"): razb(n, lambda b, n=n: "vb_" + n[-1])
        elif n.startswith("vint_motora"): razb(n, lambda b, n=n: ("vp_" if b[1] < -20 else "vd_") + n[-1])
        elif n.startswith("knopka"):
            zn = 1 if n[-1] == "1" else -1; tk = max(M[n].decompose(), key=lambda q: q.volume()); D[n] = (tk, C[n])                          # корпус; ножки — отдельно: прямая часть и хвост, который отгибается
            def mesto(m): return m if zn > 0 else m.rotate([0, 0, 180.0]).translate([0, YC2, 0])
            D["nozhki" + n[-1]] = (mesto(kub((-7.4, -10.25, 11.5), (-7.1, -8.8, 12.5)) + kub((0.1, -10.25, 11.5), (0.4, -8.8, 12.5))), (0.78, 0.78, 0.80))
            D["hvost%sl" % n[-1]] = (mesto(kub((-7.4, -10.4, 11.5), (-5.25, -10.1, 12.5))), (0.78, 0.78, 0.80)); D["hvost%sp" % n[-1]] = (mesto(kub((-1.75, -10.4, 11.5), (0.4, -10.1, 12.5))), (0.78, 0.78, 0.80))
        else: D[n] = (M[n], VINT if "vint" in n else C[n])
    for k, x in (("A", XA), ("B", -XA)):                              # четыре винта мотора: сзади сквозь пластину салазок в стакан (4 из 6 отверстий по кругу Ø18)
        for i, (dx, dz) in enumerate(((7.8, 4.5), (-7.8, 4.5), (7.8, -4.5), (-7.8, -4.5))):
            v = m3.Manifold.cylinder(1.0, 1.95, 1.0, 32).rotate([-90.0, 0, 0]).translate([0, -40.45, 0]) + m3.Manifold.cylinder(9.0, 1.0, 1.0, 32).rotate([-90.0, 0, 0]).translate([0, -39.5, 0]); D["vm_%s.%d" % (k, i)] = (v.translate([x + dx, 0, ZA + dz]), VINT)
    ot = m3.Manifold.cylinder(25.0, 1.2, 1.2, 24) + m3.Manifold.cylinder(2.0, 1.2, 3.8, 6).translate([0, 0, 24.0]) + m3.Manifold.cylinder(15.0, 3.8, 3.8, 6).translate([0, 0, 26.0]); D["otvertka"] = (ot, (0.85, 0.16, 0.12))
    t = trimesh.load(os.path.join(koren, "3-0", "remni", "lenta_kanat", "stl", "ush_lenta_p03.stl")); t.merge_vertices(); L = (mf(t.vertices, t.faces) ^ kub((-150, -30, 0), (150, 30, 2.4))).refine_to_length(1.0); lv, lf = vf(L)
    arr = {"lenta_v": lv, "lenta_f": lf, "param": open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8").read()}; im = list(D)
    for n in im: arr["v_" + n], arr["f_" + n] = vf(D[n][0])
    arr["imena"] = np.array([n for n in im if n != "otvertka"]); arr["cvet"] = np.array([D[n][1] for n in im if n != "otvertka"], np.float32); np.savez_compressed(DAN, **arr); print("данные: %s — предметов %d, лента: вершин %d" % (DAN, len(im), len(lv)))


# ------------------------------------------------------------------ проверка: едущее не врезается в стоящее
def proverka(shag=0.08):
    import manifold3d as m3, time
    S = Sborka(); B = {n: m3.Manifold(m3.Mesh(vert_properties=S.V[n].astype(np.float32), tri_verts=S.F[n].astype(np.uint32))) for n in S.im}; P = S.P
    def mesh_l(q, d): return m3.Manifold(m3.Mesh(vert_properties=lenta(S.lv, q, d).astype(np.float32), tri_verts=S.lf.astype(np.uint32)))
    def stoit(m, G): return m.transform(G[:3, :4].tolist())
    def gab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
    # пары, которые пересекаются на своём месте (резьба, посадка, зубья в дырках ленты): по дороге можно не больше, чем на месте
    t1 = P.dlina - 0.001; M, L, _, _ = S.sost(t1); fin = {n: stoit(B[n], m) for n, (m, _) in M.items()}; fin.update({"lenta%d" % d: stoit(mesh_l(q, d), m) for d, (q, m, _) in L.items()}); baza = {}; G = {n: gab(m) for n, m in fin.items()}; im = list(fin)
    for i, a in enumerate(im):
        for b in im[i + 1:]:
            if np.any(G[a][0] > G[b][1]) or np.any(G[b][0] > G[a][1]): continue
            v = (fin[a] ^ fin[b]).volume()
            if v > 0.004: baza[frozenset((a, b))] = v
    def nomer(t): return next((i for i, q in enumerate(P.podp) if q[0] <= t < q[1]), len(P.podp) - 1)
    hud = {}; t = P.poyav0; tic = time.time(); sch = 0; LENT = ("lenta1", "lenta2"); obm = lambda n: n.split(".")[0]
    while t < P.dlina:
        M, L, _, _ = S.sost(t)
        if S.oborot(t) is not None and not any(tr["seg"][-1][0] <= t <= tr["seg"][-1][1] for tr in P.treki): t += shag; continue
        go = S.oborot(t); Gi = np.linalg.inv(go) if go is not None else np.eye(4); mesta = {n: stoit(B[n], Gi @ m) for n, (m, _) in M.items()}; ed = {n for n, (_, e) in M.items() if e and go is None}
        if go is not None: ed = {n for tr in P.treki if tr["seg"][-1][0] <= t <= tr["seg"][-1][1] for n in tr["im"]}
        for d, (q, m, e) in L.items():
            n = "lenta%d" % d; mesta[n] = stoit(mesh_l(q, d), Gi @ m)
            if e and go is None: ed.add(n)
        if t >= P.podp[-1][0]: ed |= {n for n in M if obm(n) in ("telezhka1", "planka1", "vint_tel1", "telezhka2", "planka2", "vint_tel2", "doska1", "doska2", "shtok1", "shtok2")}
        G = {n: gab(m) for n, m in mesta.items()}; vmeste = [set(tr["im"]) for tr in P.treki if tr["gr"] and tr["seg"][-1][0] < t < tr["seg"][-1][1]]
        for a in ed:
            for b in mesta:
                if a == b or (b in ed and b < a): continue
                if any(a in g and b in g for g in vmeste): continue                                              # едут вместе
                if a[-1 if not a.startswith("hvost") else 5] == b[-1 if not b.startswith("hvost") else 5] and all(q.startswith(("hvost", "nozhki", "knopka", "shtok")) for q in (a, b)): continue   # части одной кнопки
                if np.any(G[a][0] > G[b][1]) or np.any(G[b][0] > G[a][1]): continue
                v = (mesta[a] ^ mesta[b]).volume(); sch += 1; par = frozenset((obm(a), obm(b))); lish = v - baza.get(frozenset((a, b)), 0.0)
                if lish > 0.02 and lish > hud.get((nomer(t), par), (0.0,))[0]: hud[(nomer(t), par)] = (lish, v, t)
        t += shag
    print("=== КАЖДОЕ ДВИЖЕНИЕ СБОРКИ: %.0f с, шаг %.2f с, пересечений посчитано %d (%.0f с счёта)" % (P.dlina - P.poyav0, shag, sch, time.time() - tic)); plohoe = 0
    ZUB = [({"lenta1", "zvezdochka1"}, 4.0), ({"lenta2", "venec2"}, 4.0), ({"lenta1", "rolik1"}, 0.6), ({"lenta2", "rolik2"}, 0.6), ({"lenta1", "shtyk_platforma_A"}, 0.6), ({"lenta2", "val_B"}, 0.6), ({"lenta2", "vtulka_B"}, 0.6)]
    for i, q in enumerate(P.podp):
        if q[1] <= P.poyav0: continue
        r = sorted(((v, sorted(p)) for (k, p), v in hud.items() if k == i), key=lambda z: -z[0][0]); tx = []
        for (lish, v, tt), p in r:
            ok = any(set(p) == z and lish < pr for z, pr in ZUB); plohoe += not ok; tx.append("%s %.2f мм3 на %.1f с%s" % (" × ".join(p), lish, tt, " (лента гнётся вокруг зубьев — норма)" if ok else "   <-- СМОТРЕТЬ"))
        print("%2s. %-58s %s" % (q[2], q[3], "ничего не задевает" if not tx else "; ".join(tx)))
    print("ИТОГ: мест, на которые надо смотреть, %d" % plohoe)


# ------------------------------------------------------------------ съёмка в Blender
def snyat(kazhdyj, s0, s1):
    from mathutils import Matrix, Vector
    S = Sborka(); P = S.P; os.makedirs(KADRY, exist_ok=True)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    def obj(n, v, f, cv):
        me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); me.update(); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.color = (*cv, 1.0); return o
    O = {n: obj(n, S.V[n], S.F[n], S.cv[n]) for n in S.im}; LN = {d: obj("lenta%d" % d, lenta(S.lv, SVOB, d), S.lf, (0.95, 0.35, 0.10)) for d in (1, 2)}; OT = [obj("otvertka%d" % i, S.Z["v_otvertka"], S.Z["f_otvertka"], (0.85, 0.16, 0.12)) for i in range(4)]
    fon = (1.55, 1.56, 1.60); r_ = 3000.0; pol = obj("stol", [(-r_, -r_, -2.05), (r_, -r_, -2.05), (r_, r_, -2.05), (-r_, r_, -2.05)], [(0, 1, 2, 3)], fon)
    cd = bpy.data.cameras.new("k"); cd.type = 'ORTHO'; cd.clip_start = 1.0; cd.clip_end = 3000.0; cd.shift_y = POLE / 2 / SH; cam = bpy.data.objects.new("k", cd); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.cavity_type = 'SCREEN'; sh.show_object_outline = True; sh.object_outline_color = (0.08, 0.08, 0.10); sh.show_shadows = True; sh.shadow_intensity = 0.22; sc.display.light_direction = (0.35, -0.35, 0.87)
    sc.display.render_aa = '8'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.45; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = SH, VYS, 100; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20; r.image_settings.color_mode = 'RGB'; r.dither_intensity = 0.0  # и без зерна: затенение в углах (WORLD) и рябь делают гифку вчетверо тяжелее
    n0, n1 = int(round(s0 / TEMP_ * FPS)), int(round(min(s1, P.dlina) / TEMP_ * FPS)); import time; tic = time.time(); sch = 0; pred = {}
    for n in range(n0, n1, kazhdyj):
        t = n / FPS * TEMP_ + 1e-4; M, L, otv, pop = S.sost(t)
        for im, o in O.items():
            o.hide_render = im not in M
            if im in M:
                m = M[im][0]; k = pop.get(im, 1.0)
                if k < 1.0: m = m @ vokrug(np.diag([k, k, k, 1.0]), S.c[im])
                o.matrix_world = Matrix(m.tolist())
        for d, o in LN.items():
            o.hide_render = d not in L
            if d in L:
                q, m, _ = L[d]
                if pred.get(d) != q: o.data.vertices.foreach_set("co", lenta(S.lv, q, d).astype(np.float32).ravel()); o.data.update(); pred[d] = q
                o.matrix_world = Matrix(m.tolist())
        for i, o in enumerate(OT):
            o.hide_render = i >= len(otv)
            if i < len(otv): o.matrix_world = Matrix(otv[i].tolist())
        c = interp_kam(P.kam, t); az, el = math.radians(c[3]), math.radians(c[4]); v = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); cam.location = Vector(c[:3]) + v * 900.0; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); cd.ortho_scale = math.exp(c[5])
        r.filepath = os.path.join(KADRY, "k%05d.png" % n); bpy.ops.render.render(write_still=True); sch += 1
    print("КАДРОВ %d (из %d), %.2f с на кадр; длина ролика %.1f с" % (sch, int(P.dlina / TEMP_ * FPS), (time.time() - tic) / max(1, sch), P.dlina / TEMP_))


# ------------------------------------------------------------------ подписи, gif, mp4
def shrift(r, zh=False):
    from PIL import ImageFont
    return ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if zh else ""), r)
def podpisat(im, t, P):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); a, b, nm, zag, pod = next((q for q in P.podp if q[0] <= t < q[1]), P.podp[-1]); d.rectangle((0, 0, SH, POLE), fill=(250, 250, 252)); d.line((0, POLE, SH, POLE), fill=(205, 208, 216), width=2); x = 24
    if nm:
        d.ellipse((20, 20, 80, 80), fill=(36, 150, 84) if nm == "✓" else (40, 110, 200)); f = shrift(36, True) if nm != "✓" else None
        if f: w = d.textlength(nm, font=f); d.text((50 - w / 2, 24), nm, font=f, fill=(255, 255, 255))
        else: d.line((34, 51, 46, 63, 67, 38), fill=(255, 255, 255), width=7, joint="curve")
        x = 98
    r = 31
    while d.textlength(zag, font=shrift(r, True)) > SH - x - 16: r -= 1
    d.text((x, 12 if pod else 28), zag, font=shrift(r, True), fill=(22, 24, 30)); r = 23
    while pod and d.textlength(pod, font=shrift(r)) > SH - x - 16: r -= 1
    if pod: d.text((x, 57), pod, font=shrift(r), fill=(84, 88, 100))
    n = [q[2] for q in P.podp]; uz = sorted({int(q) for q in n if q.isdigit()}); w = SH / len(uz); tek = int(nm) if nm.isdigit() else (0 if not nm else 99)   # полоска хода внизу
    for i, u in enumerate(uz): d.rectangle((i * w + 2, VYS - 7, (i + 1) * w - 2, VYS - 2), fill=(40, 110, 200) if u <= tek else (212, 216, 224))
    return im

def kadr_n(n, P):
    from PIL import Image
    return podpisat(Image.open(os.path.join(KADRY, "k%05d.png" % n)).convert("RGB"), n / FPS * TEMP_ + 1e-4, P)
def gif(shir=720, kazhdyj=2, cveta=96):
    """mp4 — все кадры, полный размер; gif — каждый второй кадр, шириной shir; лист шагов — по кадру на шаг"""
    import subprocess; from PIL import Image
    H = os.path.dirname(os.path.abspath(__file__)); P = plan(); N = len([f for f in os.listdir(KADRY) if f.endswith(".png")]); assert N == int(round(P.dlina / TEMP_ * FPS)), (N, P.dlina / TEMP_ * FPS)
    def truba(args): return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error"] + args, stdin=subprocess.PIPE)
    mp4, gf, pal = os.path.join(H, "img", "blok2_sborka.mp4"), os.path.join(H, "img", "blok2_sborka.gif"), os.path.join(TMP, "palitra.png"); vh = int(round(VYS * shir / SH / 2)) * 2
    vhod = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (shir, vh), "-r", str(FPS / kazhdyj), "-i", "-"]; mal = lambda im: im.resize((shir, vh), Image.LANCZOS).tobytes()
    b = truba(vhod + ["-vf", "palettegen=max_colors=%d:stats_mode=full" % cveta, "-update", "1", "-frames:v", "1", pal])       # палитра — по каждому 24-му кадру; кадры идут потоком, в памяти не копятся
    for n in range(0, N, 24): b.stdin.write(mal(kadr_n(n, P)))
    b.stdin.close(); b.wait()
    a = truba(["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SH, VYS), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4])
    c = truba(vhod + ["-i", pal, "-lavfi", "paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", gf]); sch = 0; stoyat = {}
    for tp, sek in P.pauzy: stoyat[min(N - 1, int(tp / TEMP_ * FPS))] = int(round(sek * FPS))
    for n in range(N):
        im = kadr_n(n, P)
        for _ in range(1 + stoyat.get(n, 0)):
            a.stdin.write(im.tobytes()); sch += 1
            if sch % kazhdyj == 1: c.stdin.write(mal(im))
    for q in (a, c): q.stdin.close(); q.wait()
    print("gif: %.1f МБ, %d кадров %dx%d, %.0f с с паузами; mp4: %.1f МБ" % (os.path.getsize(gf) / 1e6, sch // kazhdyj, shir, vh, sch / FPS, os.path.getsize(mp4) / 1e6)); list_shagov()
def list_shagov():
    """лист «сборка по шагам»: по одному кадру ролика на шаг → img/blok2_sborka_shagi.png"""
    from PIL import Image, ImageDraw
    H = os.path.dirname(os.path.abspath(__file__)); P = plan(); RYAD, W1, H1, POD = 4, 800, 516, 122; k = P.list; st = (len(k) + RYAD - 1) // RYAD; L = Image.new("RGB", (W1 * RYAD, 84 + (H1 + POD) * st), (250, 250, 252)); d = ImageDraw.Draw(L); f = shrift(22)
    d.text((24, 16), "Блок на две тележки: сборка по шагам. То же в движении — blok2_sborka.gif", font=shrift(36, True), fill=(22, 24, 30))
    for i, (t, tekst) in enumerate(k):
        n = int(round(t / TEMP_ * FPS)); nm = next(q[2] for q in P.podp if q[0] <= t < q[1]); im = Image.open(os.path.join(KADRY, "k%05d.png" % n)).convert("RGB").crop((0, POLE, SH, VYS - 1)).resize((W1, H1), Image.LANCZOS); x, y = (i % RYAD) * W1, 84 + (i // RYAD) * (H1 + POD); L.paste(im, (x, y)); d.rectangle((x, y, x + W1 - 1, y + H1), outline=(250, 250, 252), width=4)
        d.ellipse((x + 12, y + H1 + 10, x + 56, y + H1 + 54), fill=(36, 150, 84) if nm == "✓" else (40, 110, 200))
        if nm == "✓": d.line((x + 23, y + H1 + 32, x + 31, y + H1 + 41, x + 46, y + H1 + 22), fill=(255, 255, 255), width=5, joint="curve")
        else: w = d.textlength(nm, font=shrift(27, True)); d.text((x + 34 - w / 2, y + H1 + 13), nm, font=shrift(27, True), fill=(255, 255, 255))
        st_ = [""]
        for s in tekst.split(" "):
            if d.textlength(st_[-1] + " " + s, font=f) > W1 - 92: st_.append(s)
            else: st_[-1] = (st_[-1] + " " + s).strip()
        for j, s in enumerate(st_[:4]): d.text((x + 70, y + H1 + 5 + j * 27), s, font=f, fill=(22, 24, 30))
    L.save(os.path.join(H, "img", "blok2_sborka_shagi.png")); print("лист шагов: кадров %d, %s" % (len(k), L.size))

if __name__ == "__main__":
    if bpy:
        a = sys.argv[sys.argv.index("--") + 1:]; snyat(int(a[1]) if len(a) > 1 else 1, float(a[2]) if len(a) > 2 else 0.0, float(a[3]) if len(a) > 3 else 1e9)
    elif sys.argv[1] == "dannye": dannye(sys.argv[2])
    elif sys.argv[1] == "proverka": proverka(float(sys.argv[2]) if len(sys.argv) > 2 else 0.08)
    elif sys.argv[1] == "gif": gif(*[int(q) for q in sys.argv[2:]])
    elif sys.argv[1] == "list": list_shagov()
