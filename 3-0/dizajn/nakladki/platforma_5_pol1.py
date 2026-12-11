# -*- coding: utf-8 -*-
# Платформа на 4 тележки из klepka2 с полом 1 мм, дном ±26 и центральной балкой.
# 1) генератор запускается в КОПИИ k2pol1 (исходники репо не тронуты) с параметрами окружения:
#    KL_TB    — толщина дна T_B (в klepka.py: Z_M = T_B + R_M + 0.5, от Z_M считаются все высоты: ролики, ремень, планки, тележка, короб, кронштейн)
#    KL_DNO_X — полуширина плиты дна в klepka2.osnova (было 31.0)
#    KL_KR_X  — обрезка кронштейна моторов по |x| (было X_R ± 13.5 = ±32.78; 99 = не резать)
# 2) STL блока → зеркало относительно y = ZERK → + балка balka_centr → npz; проверка пересечений балки с деталями.
# Запуск: python sobrat_klepka2_pol1.py [TB=1.0] [DNO_X=26] [KR_X=26] [BALKA_X=0]
import os, sys, subprocess, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, "k2pol1"); PY = sys.executable
a = dict(TB=1.0, DNO_X=26.0, KR_X=26.0, BALKA_X=0.0)
for s in sys.argv[1:]: k_, v_ = s.split("="); a[k_] = float(v_)
env = dict(os.environ, KL_TB=str(a["TB"]), KL_DNO_X=str(a["DNO_X"]), KL_KR_X=str(a["KR_X"]), PYTHONIOENCODING="utf-8")
r = subprocess.run([PY, "-X", "utf8", "klepka2.py"], cwd=G, env=env, capture_output=True, text=True, encoding="utf-8")
print("\n".join(l for l in r.stdout.splitlines() if "leaked" not in l)); assert r.returncode == 0, r.stderr[-2000:]
A = os.path.join(G, "asm_klepka2"); ZERK = 16.875; TB = a["TB"]
C = dict(GR=(0.6,0.62,0.66), BL=(0.3,0.55,0.95), GN=(0.2,0.75,0.4), BK=(0.12,0.12,0.14), YL=(0.95,0.8,0.2), WH=(0.85,0.85,0.87), SV=(0.8,0.8,0.82), RD=(0.85,0.3,0.25), NV=(0.12,0.12,0.3), TL=(0.1,0.62,0.2), KO=(0.75,0.76,0.8), OR=(0.95,0.55,0.15))
M = {"osnova":("dno_i_kronshtejn","GR"), "korob":("korob_52_obshaya_stenka","KO"), "A_motor":("motor_A_lenta1","BK"), "B_motor":("motor_B_lenta2","BK"),
     "A_shest":("A_vedushaya_shesternya_lenta1","YL"), "B_shest":("B_vedushaya_shesternya_lenta2","YL"), "A_perehodnik":("A_perehodnik","BL"), "B_perehodnik":("B_perehodnik","BL"),
     "A_platforma":("A_platforma_shtyk","GN"), "B_platforma":("B_platforma_dlinnyj_shtyk","GN"), "A_vinty":("A_vinty","SV"), "B_vinty":("B_vinty","SV"),
     "A_fiks":("A_fiksator","RD"), "B_fiks":("B_fiksator","RD"), "A_fiks_vint":("A_vint_fiksatora","SV"), "svob1":("lenta1_svobodnyj_rolik","WH"), "svob2":("lenta2_svobodnyj_rolik","WH"),
     "trubka":("trubka_nepodvizhnaya","OR"), "bolt2":("bolt_M2x14_rolika2","SV"), "remen1":("remen1_TPU_5mm","NV"), "remen2":("remen2_TPU_5mm","NV"),
     "gnezdo1":("lenta1_vystup_gnezdo","NV"), "gnezdo2":("lenta2_vystup_gnezdo","NV"), "tel1":("telezhka1","TL"), "tel2":("telezhka2","TL")}
arr, im, cv, ko, meshes = {}, [], [], [], {}
def add(nm, m, c, kol):
    i = len(im); arr["v%d" % i] = np.asarray(m.vertices, float); arr["f%d" % i] = np.asarray(m.faces, int); im.append(nm); cv.append(c); ko.append(kol); meshes[nm] = m
for zerk in (False, True):
    for fn in sorted(os.listdir(A)):
        nm, c = M[fn[:-4]]; m = trimesh.load(os.path.join(A, fn))
        if zerk:
            m = m.copy(); m.apply_transform(np.diag([1, -1, 1, 1])); m.vertices[:, 1] += 2 * ZERK; m.invert() if m.volume < 0 else None
        add(nm + ("_zerk" if zerk else ""), m, C[c], "blok2_zerkalnyj" if zerk else "blok1")
V = np.vstack(list(arr[k] for k in arr if k.startswith("v")))
y0, y1 = V[:, 1].min(), V[:, 1].max(); bx = a["BALKA_X"]
balka = trimesh.creation.box(bounds=[[bx - 1.5, y0, TB], [bx + 1.5, y1, TB + 2.5]]); add("balka_centr", balka, (0.9, 0.3, 0.6), "balka")
arr["imena"], arr["cveta"], arr["kols"] = np.array(im), np.array(cv), np.array(ko)
out = os.path.join(H, "blok_lenta_pol1_x2.npz"); np.savez_compressed(out, **arr)
V = np.vstack([arr["v%d" % i] for i in range(len(im))])
print("платформа: %d объектов; x %.2f…%.2f, y %.2f…%.2f (длина %.2f), z %.2f…%.2f" % (len(im), V[:,0].min(), V[:,0].max(), V[:,1].min(), V[:,1].max(), np.ptp(V[:,1]), V[:,2].min(), V[:,2].max()))
def bb(n): v = meshes[n].vertices; return v.min(0), v.max(0)
for n in ("dno_i_kronshtejn", "korob_52_obshaya_stenka", "motor_A_lenta1", "remen1_TPU_5mm", "telezhka1", "lenta1_vystup_gnezdo"):
    lo, hi = bb(n); print("  %-26s x %7.2f…%7.2f y %7.2f…%7.2f z %6.2f…%6.2f" % (n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
# нижняя ветвь ремня: минимум z ремня около x = 0
rv = meshes["remen1_TPU_5mm"].vertices; low = rv[:, 2].min(); print("  нижняя ветвь ремня: низ z = %.2f, над верхом балки %.2f" % (low, low - (TB + 2.5)))
# перекрытие передних стенок блоков (короба и дна)
for n in ("korob_52_obshaya_stenka", "dno_i_kronshtejn"):
    print("  перекрытие %s и зеркала по y: %.2f мм" % (n, bb(n)[1][1] - bb(n + "_zerk")[0][1]))
print("ПЕРЕСЕЧЕНИЯ балки:")
for n, m in meshes.items():
    if n == "balka_centr": continue
    lo, hi = m.bounds
    if hi[0] < bx - 1.5 or lo[0] > bx + 1.5 or lo[2] > TB + 2.5 or hi[2] < TB: continue
    try: v = trimesh.boolean.intersection([m, balka], engine="manifold").volume
    except Exception as e: v = float("nan"); print("   ошибка", n, e)
    if v > 1e-3 or v != v:
        inter = trimesh.boolean.intersection([m, balka], engine="manifold"); b_ = inter.bounds
        print("   %-34s объём %.2f мм³, x %.2f…%.2f y %.2f…%.2f z %.2f…%.2f" % (n, v, b_[0][0], b_[1][0], b_[0][1], b_[1][1], b_[0][2], b_[1][2]))
print("готово:", out)
