# -*- coding: utf-8 -*-
# БЛОК НА ДВЕ ТЕЛЕЖКИ ДЛЯ СБОРКИ ДОМА (14.12.2026). Владелец после проверки сборки (заход 20): «покажи в блендер вариант, который буду дома собирать».
# Это дорожки 1 и 2 платформы с двумя лежащими моторами с одного конца — половина блока на четыре пальца. Что изменено против блока на четыре
# тележки (platforma_10_kreplenie.py), чтобы его можно было собрать руками и напечатать без поддержек:
#   1) ДОСКА БЕЗ БОЛТА. Болта, втулки и язычка с щелью нет. Ребро доски на торцах выходит «хвостиками» из-под плиты (плита кончается раньше, на x ±24,3);
#      хвостики входят в ЗАКРЫТЫЕ окна боковин: снизу и спереди то же угловое гнездо (ось качания прежняя), сверху крыша, сзади упор.
#      Боковины надвигаются сбоку последними и привинчиваются двумя винтами каждая — к ним есть подход.
#   2) ДЕРЖАТЕЛЬ КНОПКИ без консоли под болт, заодно с основанием; под ребро доски две опоры (слева и справа от палки) — доска стоит на них
#      сама, пока боковины не надеты.
#   3) ТЕЛЕЖКА цельная, как была, но зуб только на средних 6 мм (у края хода он иначе бьёт в ухо боковины). Планка — плоская 5,6 × 3,9 × 1,0 без
#      зенковки (вместо неё годится стальная шайба М2 Ø5): кладётся в карман тележки на столе, до установки доски.
#   4) ОПОРА ПОД КОНЦЫ ЛЕНТЫ: передний столбик ролика поднят до 16,7 — у края хода на нём лежат ушки ленты, пока сверху закручивается винт.
#   5) ОСНОВАНИЕ макета — пол 3 мм (в изделии — пол 1 мм на плите грифа): карманы под столбики, винты столбиков снизу, уши под винты боковин.
#   6) ПРИВОД ВТОРОЙ ДОРОЖКИ: вал мотора Б — круглый Ø5,4 — идёт сквозь трубку заднего столбика 1 (на ней ролик 1) и передний столбик 1;
#      на его квадратном конце венец такой же, как у мотора А, только с барабаном-втулкой со стороны вала (одна деталь).
# Детали привода, которые не менялись (лента с ушками, венец 1, ролики, задние столбики, платформа А, переходники, салазки), взяты сетками из
# stl_platforma/blok_klavishi_x2.npz. Чужие модули только читаются.
# Вход: корень репозитория (как у platforma_10). Выход: stl_blok2/*.stl, stl_blok2/blok2.npz, stl_blok2/SPISOK.txt.
# Запуск: python blok2_1_detali.py <корень репозитория>      потом: blender -b --factory-startup -P blok2_2_blender.py -- <эта папка>
import os, sys, json, math, numpy as np
sys.dont_write_bytecode = True
import platforma_10_kreplenie as p
from build123d import *
import trimesh, manifold3d as m3
kp, bl, mk = p.kp, p.bl, p.mk
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "stl_blok2"); os.makedirs(OUT, exist_ok=True)
UZ = (("1", 0.0, -1), ("2", 14.0, 1))                              # дорожки блока: ось ленты y и поворот (как bl.UZLY)
X_PLECH = 24.3                                                     # плита доски кончается на x ±24,3: дальше в боковину идёт только хвостик ребра
DY_PR = 0.7                                                        # прорезь над винтом длиннее назад на 0,7 (до задней стенки кармана): при нажатии верх тележки уходит вперёд на 0,8 мм, а головка винта стоит
X_ZUB = 3.0                                                        # зуб тележки только на средних 6 мм: у края хода он кончается на x 24,1 — перед ухом боковины
T_PL2, X_PL2, Y_PL20, Y_PL21 = 1.0, 2.8, 2.5, 6.4                  # планка: плоская, без зенковки
Z_PLN2 = bl.Z_BOB; Z_PLV2 = Z_PLN2 + T_PL2
Y_ZAD, Z_ZAD = -5.45, 17.9                                         # задний упор за хвостиком (0,35 мм за ребром); его верх — под задней стенкой тележки (18,15 в худшем случае)
Y_KR, Z_KR0, Z_KR1, Z_UHO, Y_UP = -4.95, 18.77, 18.99, 20.75, -1.35   # крыша над хвостиком: от стенки гнезда назад до y −4,95; низ 18,77 спереди, 18,99 сзади; верх уха 20,75
Y_BK0, Y_BK1 = -8.0, 22.0                                          # пластина боковины вдоль грифа
Z_OPORA = 16.7                                                     # верх переднего столбика-опоры: ушки ленты (низ 17,44) идут над ним, при сборке ложатся на него
Z_NIZ, Y_OSN1 = -2.0, 24.6                                         # низ основания макета (пол 3 мм) и его край у деки
XA, ZA, KV = 20.2, 12.5, 3.8                                       # оси валов: x ±20,2, z 12,5; квадрат на конце вала мотора Б
VINTY_BOK = {-1: ((-5.8, 6.5), (8.75, 4.0)), 1: ((19.6, 6.5), (5.25, 4.0))}                      # винты боковин (y, z): в задний столбик ролика и в ухо основания
USHKO = {-1: (-24.3, -20.5, 6.6, 10.9, kp.Z_POL - 0.01, 6.3), 1: (20.5, 24.3, 3.1, 7.4, kp.Z_POL - 0.01, 6.3)}   # уши основания под винты боковин: ниже венца звёздочки (его низ 6,7)
STOLB = {"zad1": (-24.3, -16.1, -8.6, -3.0), "per1": (-24.3, -16.1, 3.0, 6.05), "zad2": (16.1, 24.3, 17.0, 21.0), "per2": (16.1, 24.3, 7.95, 11.0)}   # следы столбиков на полу
V_STOLB = ((-22.8, -4.4), (-17.6, -4.4), (-22.8, 4.4), (-17.6, 4.4), (22.8, 18.4), (17.6, 18.4), (22.8, 9.6), (17.6, 9.6))
V_SAL = ((9.95, -45.95), (30.45, -45.95), (-9.95, -45.95), (-30.45, -45.95))


def cyl_x(r, x0, x1, y, z): return Pos(min(x0, x1), y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0), align=(Align.CENTER, Align.CENTER, Align.MIN))
def cyl_z(r, z0, z1, x, y): return Pos(x, y, min(z0, z1)) * Cylinder(r, abs(z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))


def doska():
    """Доска: плита, палка, паз под зуб, скос низа, ребро — как klavisha_osnova() блока; язычка и щели нет. На торцах плита над ребром вырезана:
    ребро выходит хвостиками 1,9 × 1,5 мм в окна боковин (плита кончается на x ±24,3; тележка у края хода свисает с неё на 1 мм). Низ палки сзади со скосом: опускаясь, доска сама отжимает шток кнопки."""
    b = p.klavisha_osnova()
    b -= kp.prizma([(kp.Y_Z - 0.01, kp.Z_PLN - 0.01), (kp.Y_Z + 0.7, kp.Z_PLN - 0.01), (kp.Y_Z - 0.01, kp.Z_PLN + 0.7)], kp.PL_X0 - 0.1, kp.PL_X1 + 0.1)
    f = 0.35
    for s in (1, -1):
        xe = s * kp.X_D
        b -= kp.kub(s * X_PLECH, s * (kp.X_D + 0.2), kp.Y_Z - 0.3, kp.Y_P + 0.3, kp.Z0, kp.Z1 + 1.0)                                         # плита срезана: остаётся хвостик ребра
        b -= bl.prizma_y([(xe + s * 0.01, p.Z_OS - 0.01), (xe + s * 0.01, p.Z_OS + f), (xe - s * f, p.Z_OS - 0.01)], kp.Y_Z - 0.1, p.Y_OS + 0.1)   # заходные фаски на конце хвостика
        b -= bl.prizma_y([(xe + s * 0.01, kp.Z0 + 0.02), (xe + s * 0.01, kp.Z0 - f), (xe - s * f, kp.Z0 + 0.02)], kp.Y_Z - 0.1, p.Y_OS + 0.1)
        b -= kp.stolb([(xe + s * 0.01, p.Y_OS + 0.01), (xe + s * 0.01, p.Y_OS - f), (xe - s * f, p.Y_OS + 0.01)], p.Z_OS - 0.1, kp.Z0 + 0.1)
        b -= kp.stolb([(xe + s * 0.01, kp.Y_Z - 0.01), (xe + s * 0.01, kp.Y_Z + f), (xe - s * f, kp.Y_Z - 0.01)], p.Z_OS - 0.1, kp.Z0 + 0.1)
    return b


def telezhka2(xc=0.0):
    """Тележка — та же цельная плавающая (platforma_10.telezhka), но зуб в пазу доски только на средних 2·X_ZUB мм."""
    zs, yw, zt = kp.Z1, kp.Y_Z - kp.RAIL_Z, kp.Z_PZ1 - p.ZUB_UP; x0, x1 = -p.TX, p.TX; yv = kp.Y_P + kp.RAIL_P; zn = 14.0
    b = kp.kub(x0, x1, p.TY0, kp.Y_P, zs, 30.0) + kp.kub(x0, x1, p.TY0, yw, kp.Z0 - 0.25, 30.0)
    b += kp.prizma([(yw - 0.05, zt), (yw + kp.ZB_L, zt), (yw + kp.ZB_L, zt - 0.2), (yw - 0.05, zt - 0.68)], -X_ZUB, X_ZUB)
    b += kp.kub(x0, x1, kp.Y_P - 0.01, p.TY1 + 1.0, zn, 30.0)
    b -= kp.prizma([(kp.Y_P - 0.02, zn - 0.1), (yv + (zs - zn) + 0.1, zn - 0.1), (yv, zs), (kp.Y_P - 0.02, zs)], x0 - 0.1, x1 + 0.1)
    b = kp.nazhat(b, -kp.A0)
    b &= kp.kub(x0 - 1, x1 + 1, p.TY0 - 1.0, p.TY1 + 1.0, 10.0, p.Z_VERH)
    b -= kp.prizma([(p.Y_KAR - 0.2, 9.0), (p.TY1 + 1, 9.0), (p.TY1 + 1, p.z_niza(p.TY1 + 1)), (p.Y_KAR - 0.2, p.z_niza(p.Y_KAR - 0.2))], x0 - 0.1, x1 + 0.1)
    b -= kp.prizma([(p.Y_KAR, p.Z_UV), (p.TY1 + 1, p.Z_UV), (p.TY1 + 1, p.z_potolka(p.TY1 + 1)), (p.Y_KAR, p.z_potolka(p.Y_KAR))], -p.X_SHCH, p.X_SHCH)
    b -= kp.kub(-p.X_SL, p.X_SL, p.Y_KAR, p.TY1 + 1, 9.0, p.Z_UV + 0.01)
    for s_ in (-1, 1):
        b -= kp.stolb([(s_ * p.X_SL, p.Y_KAR), (s_ * p.X_SHCH, p.Y_KAR), (s_ * p.X_SHCH, p.Y_U0 - (p.X_SHCH - p.X_SL)), (s_ * p.X_SL, p.Y_U0)], 9.0, p.Z_UV + 0.01)
    b -= Pos(0, bl.Y_V - DY_PR, p.Z_PLV + 0.3) * Cylinder(p.D_OTV / 2, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) + kp.kub(-p.D_OTV / 2, p.D_OTV / 2, bl.Y_V - DY_PR, p.TY1 + 2, p.Z_PLV + 0.3, 30.0)
    b -= kp.prizma([(p.TY0 - 2.0, p.Z_VERH - 1.0), (p.TY0 - 2.0, p.Z_VERH + 0.05), (p.TY0 + 0.75, p.Z_VERH + 0.05), (p.TY0 - 0.3, p.Z_VERH - 1.0)], x0 - 0.1, x1 + 0.1)
    b = kp.nazhat(kp.nazhat(b, p.TH_UP) & kp.kub(x0 - 1, x1 + 1, -20.0, p.Y_PERED, 0.0, 40.0), -p.TH_UP)
    return Pos(xc, 0, 0) * b


def planka2(xc=0.0):
    """Планка: плоская пластинка на бобышке ушка ленты, отверстие Ø2,2 с фаской; головка винта ложится сверху. Не даёт тележке подняться (над уступами щёк)."""
    b = kp.kub(xc - X_PL2, xc + X_PL2, Y_PL20, Y_PL21, Z_PLN2, Z_PLV2)
    b -= Pos(xc, bl.Y_V, Z_PLN2 - 0.1) * Cylinder(1.1, T_PL2 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b - Pos(xc, bl.Y_V, Z_PLV2 - 0.35) * Cone(1.1, 1.46, 0.36, align=(Align.CENTER, Align.CENTER, Align.MIN))


Z_GOL = Z_PLV2 + 0.85                                              # верх головки винта тележки: 22,09 — на 1,9 мм ниже верха тележки
def vint2(xc=0.0):
    """Винт М2 × 5 с потайной головкой: головка на планке, резьба в бобышке ушка Б и в ушке А."""
    return (Pos(xc, bl.Y_V, Z_GOL - 1.2) * Cone(1.0, 1.9, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN)) + Pos(xc, bl.Y_V, Z_GOL - 0.26) * Cylinder(1.9, 0.26, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Pos(xc, bl.Y_V, Z_GOL - 5.0) * Cylinder(1.0, 3.81, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def derzhatel():
    """Держатель кнопки (в осях узла А): стенка с кнопкой и две колонны с опорами под ребро доски — справа и слева от палки. Консоли под болт нет."""
    x0 = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35; x1 = x0 + 2.5; xl1 = kp.PL_X0 - 0.3; xl0 = xl1 - 2.5
    b = kp.stenka() + kp.kub(x0, x1, -6.2, -3.5, kp.Z_POL, 16.4) + p.pol_rebra(x0, x1, -3.5, -6.2, 16.3)
    b += kp.kub(xl0, xl1, -6.2, -3.5, kp.Z_POL, 16.4) + p.pol_rebra(xl0, xl1, -3.5, -6.2, 16.3) + kp.kub(xl0, kp.PL_X0 + 0.1, -7.6, -6.19, kp.Z_POL, 16.4)    # левая колонна привязана к стенке
    return b


def uho(x0, x1):
    """Ухо боковины под хвостик ребра доски (в осях узла): прежнее угловое гнездо, над ним крыша, сзади упор."""
    yw = p.Y_OS + (p.Z_VST - p.Z_OS) * p.K_ST; y1 = p.Y_OS + (Z_KR0 - p.Z_OS) * p.K_ST
    krysha = kp.prizma([(yw, p.Z_VST), (y1, Z_KR0), (Y_KR, Z_KR1), (Y_KR, Z_UHO), (Y_UP, Z_UHO), (Y_UP, p.Z_VST - (Y_UP - yw) * p.K_NAK)], x0, x1)
    return p.gnezdo_bok(x0, x1) + krysha + kp.kub(x0, x1, Y_ZAD - 1.5, Y_ZAD, bl.Z_BK - 0.01, Z_ZAD)


def karman2(x0, x1):
    """Дно гнезда продолжается в пластину боковины только до заднего упора."""
    y17 = p.Y_OS - (p.Z_OS - bl.Z_BK) / p.K_POL
    return kp.prizma([(Y_ZAD, p.z_pola(Y_ZAD)), (y17, bl.Z_BK + 0.01), (Y_ZAD, bl.Z_BK + 0.01)], min(x0, x1) - 0.05, max(x0, x1) + 0.05)


def bokovina2(s):
    """Боковина блока на две дорожки: пластина 1,5 мм, окна под концы лент, на каждую доску — ухо с закрытым окном под хвостик ребра, два отверстия под винты."""
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, Y_BK0, Y_BK1, kp.Z_POL, bl.Z_BK)
    for _, ya, r in UZ:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D
        okno = kp.kub(sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1), bl.OK_Y0, bl.OK_Y1, bl.OK_Z0, bl.OK_Z1)
        b = b + bl.na_mesto(uho(x0, x1), ya, r) - bl.na_mesto(okno, ya, r) - bl.na_mesto(karman2(x0, x1), ya, r)
    for y, z in VINTY_BOK[s]: b -= cyl_x(1.1, s * (kp.X_OP0 - 0.1), s * (kp.X_D + 0.1), y, z)
    return b


def osnovanie():
    """Основание макета: пол 3 мм (моторная часть шире), два держателя кнопок заодно с полом, уши под винты боковин, карманы и отверстия под столбики и салазки."""
    b = kp.kub(-33.7, 33.7, -50.45, -8.95, Z_NIZ, kp.Z_POL) + kp.kub(-kp.X_D, kp.X_D, -8.96, Y_OSN1, Z_NIZ, kp.Z_POL)
    for _, ya, r in UZ: b += bl.na_mesto(derzhatel(), ya, r)
    for s in (-1, 1):
        b += kp.kub(*USHKO[s]); y, z = VINTY_BOK[s][1]; b -= cyl_x(0.85, s * 24.4, s * 19.9, y, z)
    for x0, x1, y0, y1 in STOLB.values(): b -= kp.kub(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, 0.5, kp.Z_POL + 0.5)
    for x, y in V_STOLB: b -= cyl_z(1.1, Z_NIZ - 0.1, 1.1, x, y) + Pos(x, y, Z_NIZ - 0.01) * Cone(2.0, 1.1, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in V_SAL: b -= cyl_z(0.85, Z_NIZ - 0.1, 1.1, x, y)
    return b


# ---------------------------------------------------------------- сетки: готовые детали привода и то, что из них переделано
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
def mkub(lo, hi): return m3.Manifold.cube([hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]]).translate(list(lo))
def mcy_y(r, y0, y1, x, z, n=72): return m3.Manifold.cylinder(y1 - y0, r, r, n).rotate([-90.0, 0, 0]).translate([x, y0, z])
def mcy_x(r, x0, x1, y, z, n=48): return m3.Manifold.cylinder(x1 - x0, r, r, n).rotate([0, 90.0, 0]).translate([x0, y, z])
def mcy_z(r0, r1, z0, z1, x, y, n=48): return m3.Manifold.cylinder(z1 - z0, r0, r1, n).translate([x, y, z0])
def mgab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
def tela(b):
    """тело build123d → сетка manifold"""
    pth = os.path.join(OUT, "_tmp.stl"); export_stl(b, pth, tolerance=0.01, angular_tolerance=0.1); t = trimesh.load(pth); t.merge_vertices(); os.remove(pth); return mf(t.vertices, t.faces)
def vf(m): me = m.to_mesh(); return np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.int32)


def sobrat():
    """Все детали блока: {имя: (сетка, название, коллекция, цвет, печатать ли)}."""
    Z = np.load(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]
    G = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}; CV = {n: tuple(float(c) for c in Z["cveta"][i]) for i, n in enumerate(IM)}; D = {}
    def dob(imya, m, nazv, kol, cvet, pech=""): D[imya] = (m, nazv, kol, cvet, pech)
    K = ["1. Основание с держателями кнопок", "2. Кнопки", "3. Столбики и ролики", "4. Моторы, вал и звёздочки", "5. Ленты", "6. Доски с тележками и планками", "7. Винты тележек", "8. Боковины"]
    dob("osnovanie", tela(osnovanie()), "Основание с двумя держателями кнопок", K[0], (0.62, 0.63, 0.66), "PLA, полом на стол")
    for u, _, _ in UZ:
        dob("knopka" + u, G["knopka" + u], "[%s] Кнопка 6 × 3 × 4,3" % u, K[1], CV["knopka" + u]); dob("shtok" + u, G["shtok" + u], "[%s] Шток кнопки" % u, K[1], CV["shtok" + u])
    # столбики: задние — как есть, плюс отверстие под винт боковины; передние подняты до опоры под ушки ленты, выемка под вал замкнута в отверстие
    dob("stolbik_zad1", G["stolbik_rolika1"] - mcy_x(0.85, -24.4, -19.8, VINTY_BOK[-1][0][0], VINTY_BOK[-1][0][1]), "[1] Задний столбик ролика с трубкой (сквозь неё идёт вал мотора Б)", K[2], CV["stolbik_rolika1"], "PLA, трубкой вверх")
    dob("stolbik_zad2", G["stolbik_rolika2"] - mcy_x(0.85, 19.8, 24.4, VINTY_BOK[1][0][0], VINTY_BOK[1][0][1]), "[2] Задний столбик ролика с трубкой", K[2], CV["stolbik_rolika2"], "PLA, трубкой вверх")
    for u, n, sx in (("1", "stolbik_pered1", -1), ("2", "stolbik_pered2", 1)):
        lo, hi = mgab(G[n]); m = (G[n] + mkub((lo[0], lo[1], 9.0), (hi[0], hi[1], Z_OPORA))) - mcy_y(3.0, lo[1] - 0.1, hi[1] + 0.1, sx * XA, ZA)
        xk = lo[0] if sx < 0 else hi[0]                                                           # дальний верхний угол срезан 2,4 × 2,4: у края хода на него опускается косынка ленты
        ugol = m3.Manifold.hull_points([(xk - sx * 0.01, y, z) for y in (lo[1] - 0.1, hi[1] + 0.1) for z in (Z_OPORA - 2.4, Z_OPORA + 0.01)] + [(xk + sx * 2.4, y, Z_OPORA + 0.01) for y in (lo[1] - 0.1, hi[1] + 0.1)])
        dob("stolbik_per" + u, m - ugol, "[%s] Передний столбик ролика — опора под ушки ленты" % u, K[2], CV[n], "PLA, лёжа, отверстием вверх")
    dob("rolik1", G["rolik1"], "[1] Ролик", K[2], CV["rolik1"], "PLA"); dob("rolik2", G["rolik2"], "[2] Ролик", K[2], CV["rolik2"], "PLA")
    vs = None
    for x, y in V_STOLB: v = mcy_z(1.0, 1.0, -0.9, 4.0, x, y) + mcy_z(1.9, 1.0, Z_NIZ, -0.9, x, y); vs = v if vs is None else vs + v
    dob("vinty_stolbikov", vs, "Винты столбиков М2 × 6 потайные, снизу (8 шт.)", K[2], (0.33, 0.35, 0.38))
    for n, nz in (("salazki_A", "Салазки мотора А"), ("salazki_B", "Салазки мотора Б"), ("motor_A", "Мотор А (GB1806)"), ("motor_B", "Мотор Б (GB1806)"), ("perehodnik_A", "Переходник мотора А"), ("perehodnik_B", "Переходник мотора Б"),
                  ("vint_motora_A", "Винты мотора А"), ("vint_motora_B", "Винты мотора Б"), ("shtyk_platforma_A", "Платформа мотора А со штыком"), ("zvezdochka1", "[1] Венец звёздочки"), ("vint_zvezdochki1", "[1] Винт венца М2 × 6")):
        dob(n, G[n], nz, K[3], CV[n], "PLA" if n.startswith(("salazki", "perehodnik", "shtyk", "zvezd")) else "")
    konec = mcy_y(2.7, 13.19, 14.69, -XA, ZA) ^ mkub((-XA - KV / 2, 13.0, ZA - KV / 2), (-XA + KV / 2, 15.0, ZA + KV / 2))                              # конец вала — квадрат 3,8: вписан в Ø5,4 и проходит сквозь трубку и столбик
    val = G["platforma_B"] + mcy_y(2.7, -8.96, 13.2, -XA, ZA) + konec - mcy_y(0.85, 9.2, 14.7, -XA, ZA)
    dob("val_B", val, "Платформа мотора Б с длинным валом Ø5,4", K[3], CV["platforma_B"], "PLA, платформой на стол, вал вверх")
    venec2 = G["zvezdochka1"].translate([-2 * XA, 14.0, 0.0]) + mcy_y(3.6, 13.2, 15.15, -XA, ZA) - mkub((-XA - KV / 2 - 0.15, 13.19, ZA - KV / 2 - 0.15), (-XA + KV / 2 + 0.15, 15.15, ZA + KV / 2 + 0.15))   # гнездо под квадрат 3,8
    venec2 = venec2 + (mcy_y(4.94, 11.5, 13.2, -XA, ZA) - mcy_y(3.0, 11.4, 13.3, -XA, ZA))                                                              # барабан-втулка со стороны вала
    dob("venec2", venec2, "[2] Венец звёздочки с барабаном-втулкой", K[3], CV["zvezdochka1"], "PLA, ступицей на стол (как венец 1)")
    dob("vint_venca2", G["vint_zvezdochki1"].translate([-2 * XA, 14.0, 0.0]), "[2] Винт венца М2 × 6", K[3], CV["vint_zvezdochki1"])
    vs = None
    for x, y in V_SAL: v = mcy_z(1.0, 1.0, -1.8, 1.5, x, y) + mcy_z(1.9, 1.9, 1.5, 2.8, x, y); vs = v if vs is None else vs + v
    dob("vinty_salazok", vs, "Винты салазок М2 × 5 (4 шт.)", K[3], (0.33, 0.35, 0.38))
    for u, _, _ in UZ:
        dob("lenta" + u, G["lenta" + u], "[%s] Лента" % u, K[4], CV["lenta" + u], "PETG, плашмя"); dob("ushko_A" + u, G["lenta_flazhok_A" + u], "[%s] Ушко ленты А" % u, K[4], CV["lenta_flazhok_A" + u])
        dob("ushko_B" + u, G["lenta_flazhok_B" + u], "[%s] Ушко ленты Б (с бобышкой)" % u, K[4], CV["lenta_flazhok_B" + u])
    dsk, tel, pl, vn = kp.nazhat(doska(), -kp.A0), telezhka2(0.0), planka2(0.0), vint2(0.0)
    for u, ya, r in UZ:
        dob("doska" + u, tela(bl.na_mesto(dsk, ya, r)), "[%s] Доска-клавиша с хвостиками" % u, K[5], CV["klavisha1"], "PLA, на задней грани")
        dob("telezhka" + u, tela(bl.na_mesto(tel, ya, r)), "[%s] Тележка" % u, K[5], CV["telezhka1"], "PLA, на задней грани, с полями")
        dob("planka" + u, tela(bl.na_mesto(pl, ya, r)), "[%s] Планка тележки (или шайба М2 Ø5)" % u, K[5], CV["planka1"], "PLA или PETG, плашмя")
        dob("vint_tel" + u, tela(bl.na_mesto(vn, ya, r)), "[%s] Винт тележки М2 × 5 потайной" % u, K[6], CV["vint_telezhki1"])
    for s, bk in ((-1, "L"), (1, "P")):
        dob("bokovina_" + bk, tela(bokovina2(s)), "Боковина %s" % ("левая" if s < 0 else "правая"), K[7], CV["bokovina_L"], "PLA, плашмя"); vs = None
        for y, z in VINTY_BOK[s]: v = mcy_x(1.0, min(s * 20.0, s * 26.0), max(s * 20.0, s * 26.0), y, z) + mcy_x(1.9, min(s * 26.0, s * 27.3), max(s * 26.0, s * 27.3), y, z); vs = v if vs is None else vs + v
        dob("vinty_bok_" + bk, vs, "Винты боковины %s М2 × 6 (2 шт.)" % ("левой" if s < 0 else "правой"), K[7], (0.33, 0.35, 0.38))
    return D, K


if __name__ == "__main__":
    D, K = sobrat(); arr = {}; imena = []
    for i, (n, (m, nazv, kol, cvet, pech)) in enumerate(D.items()):
        v, f = vf(m); arr["v%d" % i] = v; arr["f%d" % i] = f; imena.append(n)
        if pech: trimesh.Trimesh(v, f, process=False).export(os.path.join(OUT, n + ".stl"))
    arr["imena"] = np.array(imena); arr["nazv"] = np.array([D[n][1] for n in imena]); arr["kol"] = np.array([D[n][2] for n in imena]); arr["cvet"] = np.array([D[n][3] for n in imena], np.float32); arr["kols"] = np.array(K)
    np.savez_compressed(os.path.join(OUT, "blok2.npz"), **arr)
    with open(os.path.join(OUT, "SPISOK.txt"), "w", encoding="utf-8") as fo:
        fo.write("Блок на две тележки для сборки дома: детали по порядку сборки (stl — в положении, как стоят в блоке)\n")
        for k in K:
            fo.write("\n%s\n" % k)
            for n in imena:
                if D[n][2] == k: lo, hi = mgab(D[n][0]); fo.write("   %-18s %-62s %5.1f × %5.1f × %5.1f мм  %s\n" % (n + (".stl" if D[n][4] else ""), D[n][1], *(hi - lo), ("печать: " + D[n][4]) if D[n][4] else "покупное"))
    print("деталей %d, из них печатных %d; файлы: stl_blok2/blok2.npz, SPISOK.txt" % (len(imena), sum(1 for n in imena if D[n][4])))
    for n in imena:
        m = D[n][0]; lo, hi = mgab(m); print("   %-18s x %6.1f…%5.1f y %6.1f…%5.1f z %5.1f…%4.1f  объём %7.1f  тел %d  %s" % (n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], m.volume(), len(m.decompose()), "" if m.status() == m3.Error.NoError else "ОШИБКА СЕТКИ"))
