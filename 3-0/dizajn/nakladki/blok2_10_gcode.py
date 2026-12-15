# -*- coding: utf-8 -*-
# ПРОВЕРКА НАРЕЗАННЫХ СТОЛОВ ПО G-КОДУ (15.12.2026): слой за слоем сравнивается, что велит печатать слайсер и что есть в модели.
#  1) тонкие места модели (уже 1,8 мм) должны быть закрыты линиями — слайсер молча выбрасывает стенки, которые не влезают;
#  2) ни один островок слоя не должен начинаться в воздухе (не опираясь на прошлый слой);
#  3) отверстия под винты и валы не должны быть залиты.
# Вход: G-код, который оставляет blok2_9_stoly.py (во временной папке).   Запуск: python blok2_10_gcode.py <корень репозитория>
import os, sys, re, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni
import blok2_9_stoly as st
PX = 0.05; GDIR = st.TMP
def chitat(p):
    """слои G-кода: [(z верха слоя, высота, [(x0, y0, x1, y1, ширина, что)])]"""
    sl, cur, x, y, w, feat, z, h, rel = [], None, 0.0, 0.0, 0.42, "", 0.0, 0.12, True
    for ln in open(p, encoding="utf-8", errors="replace"):
        if ln.startswith(";"):
            if ln.startswith("; CHANGE_LAYER"): cur = []; sl.append([0.0, 0.12, cur])
            elif ln.startswith("; Z_HEIGHT:"): sl[-1][0] = float(ln.split(":")[1])
            elif ln.startswith("; LAYER_HEIGHT:") and sl: sl[-1][1] = float(ln.split(":")[1])
            elif ln.startswith("; LINE_WIDTH:"): w = float(ln.split(":")[1])
            elif ln.startswith("; FEATURE:"): feat = ln.split(":")[1].strip()
            continue
        c = ln.split(";")[0].split()
        if not c or c[0] not in ("G0", "G1", "G2", "G3"): continue
        a = {q[0]: float(q[1:]) for q in c[1:] if len(q) > 1 and q[0] in "XYZEIJF" and re.fullmatch(r"-?\d*\.?\d+", q[1:])}; nx, ny = a.get("X", x), a.get("Y", y)
        if cur is not None and a.get("E", 0.0) > 0 and (nx != x or ny != y or c[0] in ("G2", "G3")) and feat not in ("Brim", "Custom", "Prime tower", "Skirt"):
            if c[0] in ("G0", "G1"): cur.append((x, y, nx, ny, w, feat))
            else:                                                     # дуга
                cx, cy = x + a.get("I", 0.0), y + a.get("J", 0.0); r = math.hypot(x - cx, y - cy); a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                if c[0] == "G3" and a1 <= a0 + 1e-9: a1 += 2 * math.pi
                if c[0] == "G2" and a1 >= a0 - 1e-9: a1 -= 2 * math.pi
                n = max(2, int(abs(a1 - a0) * r / 0.15) + 1); px, py = x, y
                for k in range(1, n + 1): t = a0 + (a1 - a0) * k / n; qx, qy = cx + r * math.cos(t), cy + r * math.sin(t); cur.append((px, py, qx, qy, w, feat)); px, py = qx, qy
        x, y = nx, ny
    return [s for s in sl if s[2]]
plohoe = 0
for name, _, det in st.STOLY:
    sloi = chitat(os.path.join(GDIR, name + ".gcode")); print("%s: слоёв %d, высота %.2f мм" % (name, len(sloi), sloi[-1][0]))
    for dn, m in det:
        b = m.bounding_box(); X0, Y0 = b[0] - 1.0, b[1] - 1.0; W, Hh = int((b[3] - b[0] + 2) / PX), int((b[4] - b[1] + 2) / PX); vse = tonk_vs = poter = 0.0; mesta = []; ostr = []; zal = []; pred = None
        for z, h, seg in sloi:
            if z - h / 2 > b[5]: break
            im = Image.new("1", (W, Hh)); d = ImageDraw.Draw(im)
            for x0, y0, x1, y1, w, f in seg:
                if max(x0, x1) < b[0] - 0.5 or min(x0, x1) > b[3] + 0.5 or max(y0, y1) < b[1] - 0.5 or min(y0, y1) > b[4] + 0.5: continue
                p0, p1 = ((x0 - X0) / PX, (y0 - Y0) / PX), ((x1 - X0) / PX, (y1 - Y0) / PX); r = w / PX / 2; d.line([p0, p1], fill=1, width=max(1, int(round(2 * r))))
                for q in (p0, p1): d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=1)
            G = np.array(im); md = Image.new("1", (W, Hh)); dm = ImageDraw.Draw(md); pol = [np.asarray(p) for p in m.slice(float(min(z - h / 2, b[5] - 0.01))).to_polygons()]; ar = [0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])) for p in pol]
            for p, a in sorted(zip(pol, ar), key=lambda q: -abs(q[1])): dm.polygon([((q[0] - X0) / PX, (q[1] - Y0) / PX) for q in p], fill=1 if a > 0 else 0)
            S = np.array(md); vn = ni.distance_transform_edt(S) * PX; tolst = ni.distance_transform_edt(~(vn > 0.9)) * PX <= 0.92; tonk = S & ~tolst; bliz = ni.distance_transform_edt(~G) * PX <= 0.16; net = tonk & ~bliz; tonk_vs += tonk.sum() * PX * PX; poter += net.sum() * PX * PX; vse += S.sum() * PX * PX
            lb, n = ni.label(net)
            if n:
                for k, s in enumerate(ni.sum(net, lb, range(1, n + 1)), 1):
                    if s * PX * PX > 0.12: cy, cx = ni.center_of_mass(lb == k); mesta.append((round(z, 2), round(s * PX * PX, 2), round(cx * PX - 1.0, 1), round(cy * PX - 1.0, 1)))
            if pred is not None:                                      # островки, которые не опираются на прошлый слой
                lb, n = ni.label(G); op = ni.maximum(ni.distance_transform_edt(~pred) * PX <= 0.05, lb, range(1, n + 1)) if n else []
                for k, o in enumerate(op, 1):
                    if not o and (lb == k).sum() * PX * PX > 0.05: ostr.append((round(z, 2), round((lb == k).sum() * PX * PX, 2)))
            pred = G
            dyr = ni.binary_fill_holes(S) & ~S; lb, n = ni.label(dyr)   # отверстия: сколько осталось свободным
            for k in range(1, n + 1):
                q = lb == k; s = q.sum() * PX * PX
                if 1.5 < s < 40 and (q & ~G).sum() / q.sum() < 0.62: zal.append((round(z, 2), round(2 * math.sqrt(s / math.pi), 2), round((q & ~G).sum() / q.sum(), 2)))
        bad = bool(ostr) or poter > 0.02 * tonk_vs + 0.3 or bool(zal); plohoe += bad
        print("   %-20s тонкие места закрыты на %5.1f%%%s%s%s%s" % (dn, 100.0 * (1 - poter / max(tonk_vs, 1e-9)), ("; не закрыто: " + "; ".join("z %.2f — %.2f мм2 у (%.1f, %.1f)" % q for q in sorted(mesta, key=lambda q: -q[1])[:3])) if mesta else "", ("; В ВОЗДУХЕ: %s" % ostr[:3]) if ostr else "", ("; отверстия заужены: %s" % zal[:3]) if zal else "", "   <-- СМОТРЕТЬ" if bad else ""), flush=True)
print("ИТОГ: деталей под вопросом %d" % plohoe)
