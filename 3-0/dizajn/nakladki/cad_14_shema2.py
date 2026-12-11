# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 14 (11.12.2026): СХЕМА 2 — гриф-плита, толкатель под ней, мотор привода над толкателем.
# Слова владельца 11.12: «сам гриф, по которому ездит тележка, очень тонкий, буквально 2 мм; снизу толкатель толкает нашу платформу с тележками»;
# «толкатель будет только под началом платформы, чтобы под тележками и грифом было минимальное расстояние, чтобы руке удобно было обхватить»;
# «ширина-то должна быть 52 мм»; на вопрос, переделывать ли гриф и привод под эту схему, — «Да, переделывай».
#
# Что получается (размеры — в cad_shema2_param.py):
#   гриф           — одна плита 52 × 2 мм от пятки с телефоном до короба; лады I–XII и струны — метками сверху. В коробе плита расширяется
#                    «лопаткой» до 65 мм: ложится на борта салазок, на ней же стоит мотор привода. По расчёту это сталь (допущение модели);
#   салазки        — дно и два борта в коробе у грифа: в них скользит толкатель. 4 винта M3×25 сверху стягивают плиту и салазки с дном короба;
#   мотор          — LDO 36STH17 (NEMA 14 из вики) стоит на плите валом вниз, два винта М3 снизу сквозь плиту; до крышки-«бутылки» 0,45 мм;
#   шестерня       — m1 z12 на шестерёнке вала, под плитой, ходит в пазу толкателя;
#   толкатель      — брус 52 × 12 мм под плитой: паз с рейкой и канал проводов открыты вверх (их закрывает плита), печатается дном вниз.
#                    Из двух частей: задняя с рейкой (295 мм, на стол по диагонали) и передняя (к платформе); стык внахлёст в плане, два винта сбоку.
#                    Передний торец — под парой моторов платформы у деки; дальше под грифом толкателя нет. Упор сверху на заднем торце;
#   платформа      — условно: два блока из узла ленты с доской и флажками (stl_platforma/blok_flazhki_x2.npz, platforma_8_flazhki.py), здесь только место и ход;
#   корпус         — (11.12, владелец: «давай в корпус двигатели, чтобы было эстетично и красиво, чтобы только тележки были видны») над каждой парой моторов
#                    платформы — гранёный кожух, под плитой грифа — его низ (у деки это широкий передний конец толкателя 2, у порожка отдельная деталь,
#                    он же выступ под руку). Кожух с низом обхватывают плиту кругом и стянуты 4 винтами M3 снизу, между ними зажат широкий пол платформы;
#                    по бокам области пальцев — стенки-пластины в прорезях кожухов. На виду остаются доски и тележки.
# Вход: nakladki_cad.FCStd и stl_nakladki/detali.npz (cad_4). Выход: shema2.FCStd, stl_shema2/*.stl, stl_shema2/detali.npz, cad_shema2_log.txt.
# Запуск (после cad_4):  set NAKL_DIR=<эта папка>;  "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cad_14_shema2.py
import os, sys, math, time, traceback, numpy as np
import FreeCAD as App, Part
from FreeCAD import Vector as V
H = os.environ.get("NAKL_DIR") or os.path.dirname(os.path.abspath(__file__)); LOG = open(os.path.join(H, "cad_shema2_log.txt"), "w", encoding="utf-8")
sys.path.insert(0, H); import cad_shema2_param as S


def P(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()


def kub(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cil(x, y, z, d, h, os_=(0, 0, 1)): return Part.makeCylinder(d / 2.0, h, V(x, y, z), V(*os_))


def prizma(pts, z0, z1):
    q = [V(float(x), float(y), z0) for x, y in pts]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(0, 0, z1 - z0))


def skrugl(y_kr, vpered, zn, r, x0=-99.0, x1=99.0):
    """вырез, скругляющий нижнюю поперечную кромку радиусом r: кромка на y = y_kr, тело лежит по +y (vpered=True) или по −y"""
    zn_ = 1.0 if vpered else -1.0; yc = y_kr + zn_ * r
    return kub(x0, x1, min(y_kr, yc), max(y_kr, yc), zn - 0.01, zn + r).cut(Part.makeCylinder(r, x1 - x0, V(x0, yc, zn + r), V(1, 0, 0)))


def profil_xz(pts, y0, y1):
    """многоугольник (x, z) в плоскости y = y0, вытянутый вдоль грифа до y1"""
    q = [V(float(x), y0, float(z)) for x, z in pts]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(0, y1 - y0, 0))


def profil_yz(pts, x0, x1):
    """многоугольник (y, z) в плоскости x = x0, вытянутый поперёк грифа до x1"""
    q = [V(x0, float(y), float(z)) for y, z in pts]; return Part.Face(Part.makePolygon(q + [q[0]])).extrude(V(x1 - x0, 0, 0))


def klin_yz(yk, zy, zk, zz, f, x0, x1):
    """вырез-фаска f поперечной кромки: кромка на y = yk, z = zk; тело лежит от неё по zy вдоль y и по zz вдоль z"""
    return profil_yz([(yk + zy * f, zk), (yk, zk + zz * f), (yk - zy, zk + zz * f), (yk - zy, zk - zz), (yk + zy * f, zk - zz)], x0, x1)


def niz_kozhuha(y0, y1, k_palcam_y1, nar_ot_x=0.0):
    """низ кожуха под плитой грифа (он же выступ под руку): брусок шириной с кожух, нижние кромки с фасками; k_palcam_y1 — область пальцев со стороны y1.
    По бокам от плиты — плечи до её верха: на них лежит широкий пол платформы, а сами они входят между стенками кожуха.
    nar_ot_x > 0 — фаска наружного торца только при |x| больше этого (у деки между уступами идёт брус толкателя)"""
    X, zn, zv, f, t = S.KOZH_X, S.Z_TN, S.Z_TV, S.KOZH_FN, S.KOZH_T; b = kub(-X, X, y0, y1, zn, zv)
    for zx in (-1, 1): b = b.cut(profil_xz([(zx * (X - f), zn), (zx * X, zn + f), (zx * (X + 1), zn + f), (zx * (X + 1), zn - 1), (zx * (X - f), zn - 1)], y0 - 1, y1 + 1))
    (yp, yn, zy) = (y1, y0, -1.0) if k_palcam_y1 else (y0, y1, 1.0)                                                    # yp — торец к пальцам (в него упирается рука), yn — наружный; zy — от yp внутрь детали
    b = b.cut(klin_yz(yp, zy, zn, 1.0, S.KOZH_FNP, -X - 1, X + 1))
    if nar_ot_x <= 0.0: b = b.cut(klin_yz(yn, -zy, zn, 1.0, S.KOZH_FNT, -X - 1, X + 1))
    else:
        for zx in (-1, 1): b = b.cut(klin_yz(yn, -zy, zn, 1.0, S.KOZH_FNT, *sorted((zx * nar_ot_x, zx * (X + 1)))))
    ya, yb = sorted((yp + zy * (t + 0.15), yn - zy * (t + 0.15)))                                                      # плечи — между торцевыми стенками кожуха
    for zx in (-1, 1): b = b.fuse(kub(*sorted((zx * S.KOZH_PLECHO, zx * (X - t - 0.1))), ya, yb, zv - 0.01, 0.0))
    return b.removeSplitter()


def kozhuh(y0, y1, k_palcam_y1, ys_bob):
    """кожух моторов: гранёная оболочка над зоной моторов от y0 до y1; боковые стенки спускаются мимо кромок плиты до низа кожуха.
    Торец к пальцам — стенка от высоты KOZH_YUB (под ней проходят столбик ролика и валы к звёздочкам), по бокам она спускается до низа, в ней
    прорези под концы боковых стенок; наружный торец — с проёмом под плиту грифа. Над широким полом платформы — бобышки с втулками M3 (ys_bob — где по y)"""
    X, Zk, t, f, zv = S.KOZH_X, S.KOZH_Z, S.KOZH_T, S.KOZH_FAS, S.Z_TV; d = t * 2 ** 0.5; pr = S.KOZH_PROEM
    nar = [(-X, zv), (X, zv), (X, Zk - f), (X - f, Zk), (-X + f, Zk), (-X, Zk - f)]
    xi = X - t; zi = Zk - t; ci = (X + Zk - f) - d                                                                    # внутренний контур: стенка, потолок и фаска на толщину t внутрь
    vn = [(-xi, zv - 1), (xi, zv - 1), (xi, ci - xi), (ci - zi, zi), (-ci + zi, zi), (-xi, ci - xi)]
    yn, yp, zy = (y0, y1, -1.0) if k_palcam_y1 else (y1, y0, 1.0)                                                      # yn — наружный торец, yp — торец к пальцам; zy — направление от yp внутрь кожуха
    k = profil_xz(nar, min(y0, y1), max(y0, y1)); pol = profil_xz(vn, min(yn - zy * t, yp + zy * t), max(yn - zy * t, yp + zy * t))
    for yk, zn_, fk in ((yn, -zy, S.KOZH_FT), (yp, zy, S.KOZH_FV)):                                                    # фаски верхних кромок торцов; полость под ними — с тем же скосом, стенка везде t
        k = k.cut(klin_yz(yk, zn_, Zk, -1.0, fk, -X - 1, X + 1)); pol = pol.cut(klin_yz(yk, zn_, Zk, -1.0, fk + d, -X - 1, X + 1))
    k = k.cut(pol); ya, yb_ = min(yp, yp + zy * (t + 0.5)) - 0.1, max(yp, yp + zy * (t + 0.5)) + 0.1; xm, zm = S.KOZH_MEH
    k = k.cut(kub(-pr, pr, ya, yb_, zv - 1, zm)).cut(kub(-xm, xm, ya, yb_, zv - 1, S.KOZH_YUB))                                                                     # проёмы в торце к пальцам: плита с полом и механика
    for zx in (-1, 1): k = k.cut(kub(*sorted((zx * (S.ST_X[0] - 0.1), zx * (S.ST_X[1] + 0.1))), ya, yb_, zv - 1, S.ST_Z1 + 0.2))                                    # прорези под концы боковых стенок
    k = k.cut(kub(-pr, pr, min(yn, yn - zy * (t + 0.5)) - 0.1, max(yn, yn - zy * (t + 0.5)) + 0.1, zv - 1, 0.4))                                                    # проём под плиту грифа в наружном торце
    (bx0, bz), xv, _, bl = S.KOZH_BOB; dv, _, _, dg, hg = S.KOZH_VINT; z0 = S.PLAT_POL                                                                              # бобышки стоят на широком полу платформы
    for yb in ys_bob:
        for zx in (-1, 1):
            k = k.fuse(profil_xz([(zx * bx0, z0), (zx * (xi + 0.2), z0), (zx * (xi + 0.2), bz + (xi + 0.2 - bx0)), (zx * bx0, bz)], yb - bl, yb + bl)).cut(cil(zx * xv, yb, z0 - 0.01, dg, hg))
    return k.removeSplitter()


def vinty_niza(niz, ys_bob):
    """в низе кожуха: отверстия под винты M3 снизу (сквозь плечи) и гнёзда под головки (выходят на скос нижней кромки)"""
    _, xv, _, _ = S.KOZH_BOB; dv, dgol, telo, _, _ = S.KOZH_VINT; zn, zv = S.Z_TN, S.Z_TV
    for yb in ys_bob:
        for zx in (-1, 1): niz = niz.cut(cil(zx * xv, yb, zn - 1.0, dv, 1.5 - zn)).cut(cil(zx * xv, yb, zn - 1.0, dgol, zv - zn - telo + 1.0))
    return niz


def ys_bobyshek(sd, u_deki):
    """где по y стоят бобышки кожуха (у порожка — как в KOZH_BOB, у деки — зеркально относительно середины области пальцев); sd — сдвиг платформы"""
    zer = S.PLAT_KOR_NPZ[0] + S.PLAT_KOR_NPZ[1]; return [(zer - y_ if u_deki else y_) + sd for y_ in S.KOZH_BOB[2]]


def paz_provodov(sd):
    """паз для проводов в широком конце толкателя: между винтами кожуха у деки, со стороны кнопок; возвращает (y0, y1) в координатах гитары"""
    ys = ys_bobyshek(sd, True); w = abs(ys[0] - ys[1]) - S.KOZH_VINT[1] - 1.6; yc = 0.5 * (ys[0] + ys[1]); return yc - w / 2, yc + w / 2


def shesternya(fi):
    """шестерня m·z со смещением профиля; при fi = 0 ВПАДИНА смотрит на +x (на рейку). Низ на z = 0, высота SH_B; отверстие — «звёздочка» под шестерёнку вала"""
    m, z, x, al = S.M, S.ZSH, S.XSM, math.radians(S.ALFA); r = S.RD; rb = r * math.cos(al); ra, rf = S.RA, S.RF
    inv = lambda a: math.tan(a) - a; s2 = (math.pi / 2 + 2 * x * math.tan(al)) / z; psi = lambda R: s2 + inv(al) - inv(math.acos(min(1.0, rb / R)))
    pts = []
    for k in range(z):
        t0 = 2 * math.pi * k / z + math.pi / z + fi; Rs = np.linspace(max(rb, rf), ra, 12)
        lev = [(R, t0 - psi(R)) for R in Rs]; prav = [(R, t0 + psi(R)) for R in Rs[::-1]]
        if rf < rb: lev = [(rf, t0 - psi(rb))] + lev; prav = prav + [(rf, t0 + psi(rb))]
        pts += lev + prav
    venec = prizma([(R * math.cos(t), R * math.sin(t)) for R, t in pts], 0.0, S.SH_B); zv = []
    for k in range(10):
        t0 = 2 * math.pi * k / 10 + fi
        zv += [(2.2, t0 - math.radians(12.5)), (S.SHM[0] / 2 + 0.12, t0 - math.radians(5.5)), (S.SHM[0] / 2 + 0.12, t0 + math.radians(5.5)), (2.2, t0 + math.radians(12.5))]
    return venec.cut(prizma([(R * math.cos(t), R * math.sin(t)) for R, t in zv], -1.0, S.SH_B + 1.0)), 2 * ra * psi(ra)


def tolkatel(yr):
    """толкатель с задним торцом на y = yr (две части и две крышки канала); зуб рейки стоит напротив оси шестерни, когда толкатель ВДВИНУТ"""
    x0, x1 = -S.TW / 2, S.TW / 2; zn, zv = S.Z_TN, S.Z_TV; p = math.pi * S.M; tg = math.tan(math.radians(S.ALFA)); v0 = S.X_REJ; zp = zv - S.PAZ_GL
    t = kub(x0, x1, yr - S.TL, yr, zn, zv).fuse(niz_kozhuha(yr - S.TL, yr - S.TL + S.KOZH_L, False, S.TW / 2)).cut(klin_yz(yr - S.TL, 1.0, zn, 1.0, S.KOZH_FNP, -99.0, 99.0)).removeSplitter()    # передний конец — низ кожуха моторов у деки (он же выступ под руку)
    t = t.cut(kub(S.PAZ_X[0], S.PAZ_X[1], yr - S.REJ_L, yr + 1.0, zp, zv + 1.0))                                           # паз до вершин зубьев, открыт вверх и на заднем торце
    wt = p / 4 - S.BOK / 2 - S.M * tg; wr = p / 4 - S.BOK / 2 + 1.25 * S.M * tg; sd = yr - S.Y_VDV
    k0 = int(math.floor((yr - S.REJ_L - S.YM - sd) / p)) + 1; k1 = int(math.ceil((yr - S.YM - sd) / p)) + 1
    gr = [(v0 - S.M - 0.5, S.YM + sd + k0 * p - wt)]                                                                     # гребёнка впадин между зубьями
    for k in range(k0, k1):
        yk = S.YM + sd + k * p; gr += [(v0 - S.M, yk + wt), (v0 + 1.25 * S.M, yk + wr), (v0 + 1.25 * S.M, yk + p - wr), (v0 - S.M, yk + p - wt)]
    gr += [(v0 - S.M - 0.5, S.YM + sd + k1 * p - wt)]
    t = t.cut(prizma(gr, zp, zv + 1.0).common(kub(-99, 99, yr - S.REJ_L, yr + 1.0, -99, 99)))
    t = t.cut(kub(S.KAN_X[0], S.KAN_X[1], yr - S.TL + S.KAN_TOR, yr + 1.0, zn + S.KAN_DNO, zv + 1.0))                           # канал проводов и уступ под его крышку
    t = t.cut(kub(S.KAN_X[0] - S.KR_P, S.KAN_X[1] + S.KR_P, yr - S.TL + S.KAN_TOR - S.KR_P, yr + 1.0, zv - S.KR_T, zv + 1.0))
    t = t.fuse(kub(v0 - S.M, x1, yr - S.UP_L, yr, zv - 0.5, zv + S.UP_H)).removeSplitter()                                 # упор сверху на заднем торце (над рейкой)
    yj = yr - S.STYK; zs = 0.5 * (zn + zv); xn0, xn1 = S.PAZ_X[0] + 1.0, x1; xs = 0.5 * (xn0 + xn1)                         # стык: слева встык, справа (сплошная часть) — внахлёст В ПЛАНЕ: языки лежат рядом, обе части печатаются дном вниз без нависаний
    R = kub(-99, 99, yj, yr + 9, -99, 99).fuse(kub(xn0, xs, yj - S.NAHL, yj, -99, 99))
    zad = t.common(R); per = t.cut(R)
    for y_ in (yj - 7.0, yj - 18.0):
        per = per.cut(cil(xn1 + 1.0, y_, zs, 3.4, xn1 - xs + 2.0, (-1, 0, 0))).cut(cil(xn1 + 0.01, y_, zs, 6.5, 3.21, (-1, 0, 0)))      # винт М3×12 сбоку сквозь язык передней части, головка утоплена в боковую грань
        zad = zad.cut(cil(xs + 0.01, y_, zs, 4.0, 6.0, (-1, 0, 0)))                                                                     # втулка в языке задней части
    xp = S.KOZH_X - S.KOZH_T; xs_ = S.KOZH_X - S.KOZH_FN; zd = zn + S.KAN_DNO; dz = 2.0; yp0, yp1 = paz_provodov((yr - S.TL) - S.PLAT_KOR_NPZ[1])   # паз для проводов из-под кожуха в канал — в обход кромки плиты грифа, между винтами;
    per = per.cut(profil_xz([(-xp, 0.1), (-xp, zn + (xp - xs_) + dz), (-(xs_ + zd - zn - dz), zd), (S.KAN_X[0] + 1.0, zd), (S.KAN_X[0] + 1.0, 0.1)], yp0, yp1))                                   # дно паза идёт вдоль скоса нижней кромки (стенка 1,4 мм)
    kr1 = kub(S.KAN_X[0] - S.KR_P + 0.1, S.KAN_X[1] + S.KR_P - 0.1, yj + 0.1, yr - 0.2, zv - S.KR_T, zv - 0.1); kr2 = kub(S.KAN_X[0] - S.KR_P + 0.1, S.KAN_X[1] + S.KR_P - 0.1, yr - S.TL + S.KAN_TOR - S.KR_P + 0.1, yj - 0.1, zv - S.KR_T, zv - 0.1)
    per = vinty_niza(per, ys_bobyshek((yr - S.TL) - S.PLAT_KOR_NPZ[1], True))                                               # винты M3 снизу в бобышки кожуха у деки
    return zad.removeSplitter(), per.removeSplitter(), kr1, kr2, (k1 - k0, wt * 2, p - 2 * wr)


try:
    t00 = time.time(); D = np.load(os.path.join(H, "stl_nakladki", "detali.npz"), allow_pickle=True); XI, Y0k, YZ, ZPOL, ZKR, XBK = [float(v) for v in D["korob_vnutri"]]
    deka = {o.Label: o.Shape.copy() for o in App.openDocument(os.path.join(H, "nakladki_cad.FCStd")).Objects if hasattr(o, "Shape")}
    w = S.GW / 2; us = S.MOT_USHI / 2.0; det = {}
    assert S.SAL_X < XI and S.MOT_H < ZKR and S.Y_VDV < YZ - 5.0 and S.Z_TN > ZPOL + 3.0, "схема не помещается в короб"
    # ---------------------------------------------------------------- гриф: плита с «лопаткой» в коробе, метки ладов и струн
    pl = kub(-w, w, S.Y_KONEC, S.KOR_Y[0], -S.PL_T, 0.0).fuse(kub(-S.KOR_SH, S.KOR_SH, S.KOR_Y[0], S.KOR_Y[1], -S.PL_T, 0.0)).removeSplitter(); zr = -S.RIS_GL
    for y_ in S.LAD_Y[:-1]: pl = pl.cut(kub(-w - 1, w + 1, y_ - S.LAD_SH / 2, y_ + S.LAD_SH / 2, zr, 1.0))
    pl = pl.cut(kub(-w - 1, w + 1, S.Y_POR - S.POR_SH / 2, S.Y_POR + S.POR_SH / 2, zr, 1.0))
    for xs in S.STRUNY_X: pl = pl.cut(kub(xs - S.STR_SH / 2, xs + S.STR_SH / 2, S.Y_POR, S.Y_DEKA - 1.0, zr, 1.0))
    for x_, y_ in S.VINT: pl = pl.cut(cil(x_, y_, -S.PL_T - 1.0, 3.4, S.PL_T + 2.0))
    pl = pl.cut(cil(S.XA, S.YM, -S.PL_T - 1.0, S.MOT_PIL[0] + 0.3, S.PL_T + 2.0))                                          # отверстие под буртик мотора и вал с шестернёй
    for zn_ in (-1, 1): pl = pl.cut(cil(S.XA, S.YM + zn_ * us, -S.PL_T - 1.0, 3.4, S.PL_T + 2.0)).cut(Part.makeCone(3.2, 1.7, 1.5, V(S.XA, S.YM + zn_ * us, -S.PL_T - 0.01), V(0, 0, 1)))   # винты М3 мотора снизу, потай
    for xs in (-12.0, 12.0): pl = pl.cut(cil(xs, S.Y_KONEC + 8.0, -S.PL_T - 1.0, 3.4, S.PL_T + 2.0))                       # два отверстия под пятку с креплением телефона
    det["Гриф (плита 2 мм)"] = pl.removeSplitter()
    # ---------------------------------------------------------------- салазки привода: дно и два борта
    y0, y1 = S.SAL_Y; xb = S.TW / 2 + S.ZAZ_B; sal = kub(-S.SAL_X, S.SAL_X, y0, y1, ZPOL, S.Z_TN).fuse(kub(-S.SAL_X, -xb, y0, y1, S.Z_TN, -S.PL_T)).fuse(kub(xb, S.SAL_X, y0, y1, S.Z_TN, -S.PL_T)).removeSplitter()
    for x_, y_ in S.VINT: sal = sal.cut(cil(x_, y_, ZPOL - 1.0, 3.4, -S.PL_T - ZPOL + 2.0))
    det["Салазки привода"] = sal
    # ---------------------------------------------------------------- мотор (условное тело): на плите, вал вниз
    mot = cil(S.XA, S.YM, 0.0, S.MOT_D, S.MOT_H).fuse(kub(S.XA - 4.5, S.XA + 4.5, S.YM - us, S.YM + us, 0.0, 4.0))
    for zn_ in (-1, 1): mot = mot.fuse(cil(S.XA, S.YM + zn_ * us, 0.0, 9.0, 4.0))
    mot = mot.fuse(cil(S.XA, S.YM, -S.MOT_PIL[1], S.MOT_PIL[0], S.MOT_PIL[1])).fuse(cil(S.XA, S.YM, -S.VAL_L, 2.5, S.VAL_L)).fuse(cil(S.XA, S.YM, -S.SHM[1] - S.SHM[2], 4.2, S.SHM[2])).removeSplitter()
    det["Мотор NEMA 14 (LDO 36STH17)"] = mot
    # ---------------------------------------------------------------- шестерня и толкатель в двух положениях
    zsh = -S.SH_OT - S.SH_B; sh, zub_v = shesternya(0.0); sh.translate(V(S.XA, S.YM, zsh)); det["Шестерня m%g z%d" % (S.M, S.ZSH)] = sh
    T1, T2, K1, K2, (nz, zub_r, vp_r) = tolkatel(S.Y_VDV); det["Толкатель 1 (с рейкой)"] = T1; det["Толкатель 2 (к платформе)"] = T2; det["Крышка канала 1"] = K1; det["Крышка канала 2"] = K2
    det["Место под платы и шлейф (условно)"] = kub(-30.0, 30.0, S.SAL_Y[1] + 12.0, YZ - 8.0, 1.5, ZKR - 2.0)
    def korpus(yr):
        """кожухи моторов и низ кожуха у порожка для положения толкателя yr (низ кожуха у деки — часть толкателя 2)"""
        sd = (yr - S.TL) - S.PLAT_KOR_NPZ[1]; yp0, yp1 = S.Y_K_NPZ[0] + sd, S.PLAT_KOR_NPZ[0] + sd; yd0, yd1 = S.PLAT_KOR_NPZ[1] + sd, S.Y_K_NPZ[1] + sd
        st = lambda zx: kub(*sorted((zx * S.ST_X[0], zx * S.ST_X[1])), yp1 - S.ST_ZAH, yd0 + S.ST_ZAH, S.Z_TV, S.ST_Z1)                      # боковая стенка у тележек: пластина, концы в вырезах кожухов
        return {"Кожух моторов у порожка": kozhuh(yp0, yp1, True, ys_bobyshek(sd, False)), "Кожух моторов у деки": kozhuh(yd0, yd1, False, ys_bobyshek(sd, True)),
                "Низ кожуха у порожка (выступ под руку)": vinty_niza(niz_kozhuha(yp0, yp1, True), ys_bobyshek(sd, False)), "Стенка у тележек левая": st(-1), "Стенка у тележек правая": st(1)}

    det.update(korpus(S.Y_VDV))
    V1, V2, VK1, VK2, _ = tolkatel(S.Y_VYD); sh2, _ = shesternya(-S.HOD / S.RD); sh2.translate(V(S.XA, S.YM, zsh))
    vyd = {"Толкатель 1 (с рейкой)": V1, "Толкатель 2 (к платформе)": V2, "Крышка канала 1": VK1, "Крышка канала 2": VK2, "Шестерня m%g z%d" % (S.M, S.ZSH): sh2}; vyd.update(korpus(S.Y_VYD))
    # ---------------------------------------------------------------- отчёт
    P("СХЕМА 2: гриф — плита %.0f × %.0f мм от y = %.0f (торец за порожком) до %.0f (в коробе), длина %.0f мм; порожек y = %.1f, от порожка до деки %.0f мм; корень в коробе %.0f × %.1f мм"
      % (S.GW, S.PL_T, S.Y_KONEC, S.KOR_Y[1], S.KOR_Y[1] - S.Y_KONEC, S.Y_POR, S.Y_DEKA - S.Y_POR, 2 * S.KOR_SH, S.KOR_Y[1] - S.KOR_Y[0]))
    P("ДЕТАЛИ:")
    for k, s in det.items():
        bb = s.BoundBox
        try: s.check(True); prv = "без замечаний"
        except Exception as e: prv = "%d замечаний" % str(e).count("Error")
        P("  %-36s годна %s, тел %d, объём %6.1f см³, габариты %5.1f × %5.1f × %4.1f мм%s; проверка: %s" % (k + ":", s.isValid(), len(s.Solids), s.Volume / 1000, bb.XLength, bb.YLength, bb.ZLength, "  (ДЛИННЕЕ 256 мм)" if max(bb.XLength, bb.YLength) > 256 else "", prv))
    P("уровни: верх плиты z = 0; толкатель z %.1f…%.1f (дно короба %.2f — под толкателем салазки %.1f мм); мотор на плите, верх z = %.1f, до крышки-«бутылки» %.2f мм; шестерня z %.1f…%.1f в пазу глубиной %.1f (дно паза z = %.1f, конец вала z = %.1f — вылет вала взят оценкой)"
      % (S.Z_TN, S.Z_TV, ZPOL, S.Z_TN - ZPOL, S.MOT_H, ZKR - S.MOT_H, zsh, zsh + S.SH_B, S.PAZ_GL, S.Z_TV - S.PAZ_GL, -S.VAL_L))
    P("зацепление: m %g, шестерня z %d (делительный Ø%.0f), рейка — %d зубьев на %.0f мм, вершина зуба рейки %.2f мм, впадина %.2f мм; боковой зазор %.2f мм" % (S.M, S.ZSH, 2 * S.RD, nz, S.REJ_L, zub_r, vp_r, S.BOK))
    P("ход %.1f мм — платформа %.1f мм (с кожухами длиннее на %.1f мм) от деки (кожух в %.1f мм от неё) до порожка: задний торец толкателя y %.1f (выдвинут, упор в край плиты) … %.1f (вдвинут; до задней стенки короба %.1f мм); передний торец y %.1f … %.1f. За оборот мотора %.1f мм; при 300 об/мин %.0f мм/с — весь ход за %.1f с"
      % (S.HOD, S.PLAT_L, 2 * S.KOZH_ZA, S.PLAT_OT_DEKI, S.Y_VYD, S.Y_VDV, YZ - S.Y_VDV, S.Y_VYD - S.TL, S.Y_VDV - S.TL, 2 * math.pi * S.RD, 2 * math.pi * S.RD * 5, S.HOD / (2 * math.pi * S.RD * 5)))
    P("сила на рейке (расчёт, не замер): удержание 0,10 Н·м → %.1f Н; в движении при 0,06–0,07 Н·м → %.0f–%.0f Н" % (S.SILA(0.10), S.SILA(0.06), S.SILA(0.07)))
    kw = S.KAN_X[1] - S.KAN_X[0]; kh = S.TH - S.KAN_DNO - S.KR_T; P("канал проводов в толкателе: %.1f × %.1f мм = %.0f мм²; 40 проводов Ø1 мм с зазорами занимают %.0f мм²" % (kw, kh, kw * kh, 40 * math.pi / 4 / 0.6))
    E_ST, E_PLA = 200000.0, 2500.0; Iz = S.GW * S.PL_T ** 3 / 12.0; L1 = S.Y_DEKA - S.Y_KONEC; a = S.Y_DEKA - (S.Y_POR + 2.0 + S.PLAT_L / 2)
    prog = lambda E: (2.0 * L1 ** 3 / (3 * E * Iz), 2.0 * a * a * (3 * L1 - a) / (6 * E * Iz))
    P("жёсткость плиты %.0f × %.0f (расчёт балки, НЕ замер), провис конца грифа: от телефона 200 г на торце и от платформы 200 г у порожка — сталь %.1f + %.1f мм; печатный PLA %.0f + %.0f мм (не годится)" % (S.GW, S.PL_T, *prog(E_ST), *prog(E_PLA)))

    def obsh(a_, b_):
        try: return a_.common(b_).Volume
        except Exception: return -1.0
    P("корпус платформы (слова владельца 11.12: «давай в корпус двигатели, чтобы было эстетично и красиво, чтобы только тележки были видны»): в каждой зоне моторов кожух %.0f × %.1f мм, верх %.1f мм над плитой грифа, стенка %.1f, фаски верхних боковых кромок %.1f мм; под плитой — низ кожуха %.0f мм (у деки это передний конец толкателя, у порожка отдельная деталь) — он же выступ под руку. Между кожухами область пальцев %.1f мм шириной 52. Кожух с низом стянут 4 винтами M3×10 снизу во втулки в бобышках; между бобышками и плечами низа зажат широкий пол платформы (в нём 4 отверстия) — это и есть крепление платформы: кожух у деки стоит на широком конце толкателя. По бокам области пальцев — стенки-пластины %.1f мм (верх %.1f мм над плитой, концы на %.1f мм в вырезах кожухов), с ними область пальцев шириной %.1f мм"
      % (2 * S.KOZH_X, S.KOZH_L, S.KOZH_Z, S.KOZH_T, S.KOZH_FAS, S.TH, S.PLAT_KOR_NPZ[1] - S.PLAT_KOR_NPZ[0], S.ST_T, S.ST_Z1, S.ST_ZAH, 2 * S.ST_X[1]))
    mx, mz, mr = S.MOT_PL; d2 = S.KOZH_T * 2 ** 0.5; mzap = ((S.KOZH_X + S.KOZH_Z - S.KOZH_FAS) - d2 - (mx + mz)) / 2 ** 0.5 - mr; (bx0, bz), _, _, _ = S.KOZH_BOB
    P("  просветы кожуха до мотора платформы Ø%.0f (ось x ±%.2f, z %.1f) по расчёту: до бокового скоса %.2f мм, до боковой стенки %.2f мм, до потолка %.2f мм, до скоса наружного торца %.2f мм, до скоса торца у пальцев (фланец штыка) %.2f мм, до бобышки %.2f мм"
      % (2 * mr, mx, mz, mzap, S.KOZH_X - S.KOZH_T - mx - mr, S.KOZH_Z - S.KOZH_T - mz - mr, ((S.PLAT_KR[1] - S.Y_K_NPZ[0]) + (S.KOZH_Z - mz - mr) - S.KOZH_FT - d2) / 2 ** 0.5,
         ((S.PLAT_KOR_NPZ[0] - S.PLAT_FLANEC) + (S.KOZH_Z - mz - mr) - S.KOZH_FV - d2) / 2 ** 0.5, abs((mx - mz) - (bx0 - bz)) / 2 ** 0.5 - mr))
    pary = []; svoi = [k for k in det if "Место" not in k]
    for sost, nab in (("вдвинут", det), ("выдвинут", dict(det, **vyd))):
        for i, a_ in enumerate(svoi):
            for b_ in svoi[i + 1:]:
                if sost == "выдвинут" and a_ not in vyd and b_ not in vyd: continue
                pary.append(("%s — %s (%s)" % (a_, b_, sost), obsh(nab[a_], nab[b_])))
            for b_, sb in deka.items():
                if sost == "выдвинут" and a_ not in vyd: continue
                if nab[a_].BoundBox.intersect(sb.BoundBox): pary.append(("%s — %s (%s)" % (a_, b_, sost), obsh(nab[a_], sb)))
    ploh = [q for q in pary if abs(q[1]) > 0.05]
    P("пересечения: проверено пар %d (детали схемы между собой и с деталями деки, два положения толкателя) — %s" % (len(pary), "НЕТ НИ ОДНОГО" if not ploh else "ЕСТЬ у %d:" % len(ploh)))
    for nm, v in ploh: P("    %s: %.2f мм³" % (nm, v))
    for sost, a_, b_ in (("вдвинут", sh, T1), ("выдвинут", sh2, V1)): P("  шестерня — рейка (%s): наименьший просвет %.3f мм" % (sost, a_.distToShape(b_)[0]))
    # ---------------------------------------------------------------- файлы
    if "shema2" in App.listDocuments(): App.closeDocument("shema2")
    doc = App.newDocument("shema2"); vse = []
    for i, (k, s) in enumerate(det.items()):
        o = doc.addObject("Part::Feature", "Sh%02d" % i); o.Label = k; o.Shape = s; vse.append((k, s))
    for k, s in vyd.items():
        o = doc.addObject("Part::Feature", "Vyd%02d" % len(vse)); o.Label = k + " — выдвинут"; o.Shape = s; vse.append((k + " — выдвинут", s))
    doc.recompute(); doc.saveAs(os.path.join(H, "shema2.FCStd")); os.makedirs(os.path.join(H, "stl_shema2"), exist_ok=True)
    import MeshPart
    arr = {}; imena = [k for k, _ in vse]
    open(os.path.join(H, "stl_shema2", "SPISOK.txt"), "w", encoding="utf-8").write("Схема 2 (cad_14_shema2.py), мм. Печатаются: салазки, шестерня, толкатель 1 и 2, крышки канала 1 и 2, два кожуха моторов, низ кожуха у порожка и две стенки у тележек. Гриф — плита 2 мм (по расчёту сталь). Мотор и «место под платы» — условные тела.\n" + "".join("shema2_%02d.stl — %s\n" % (i, nm) for i, nm in enumerate(imena)))
    for i, (k, s) in enumerate(vse):
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.1, Relative=False).write(os.path.join(H, "stl_shema2", "shema2_%02d.stl" % i))
        vs, fs, n0 = [], [], 0
        for fc in s.Faces:
            m = fc.tessellate(0.03); pv_ = np.array([[p.x, p.y, p.z] for p in m[0]]); tf = np.array(m[1], dtype=int).reshape(-1, 3)
            if not len(tf): continue
            if fc.Orientation == "Reversed": tf = tf[:, ::-1]
            vs.append(pv_); fs.append(tf + n0); n0 += len(pv_)
        arr["v%d" % i] = np.vstack(vs); arr["f%d" % i] = np.vstack(fs); rb = [np.array([[p.x, p.y, p.z] for p in e.discretize(Deflection=0.1)]) for e in s.Edges if e.Length > 0.3]
        arr["rn%d" % i] = np.array([len(r) for r in rb]); arr["r%d" % i] = np.vstack(rb)
    arr["imena"] = np.array(imena); np.savez_compressed(os.path.join(H, "stl_shema2", "detali.npz"), **arr)
    P("сохранено: shema2.FCStd, stl_shema2/*.stl, stl_shema2/detali.npz; всего %.0f с" % (time.time() - t00)); P("ГОТОВО")
except Exception:
    P("ОШИБКА\n" + traceback.format_exc())
LOG.close()
