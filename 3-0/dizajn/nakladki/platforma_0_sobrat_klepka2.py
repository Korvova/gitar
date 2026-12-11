# klepka2 (клёпка на две ленты, ремень TPU 5 мм) из asm_klepka2 → npz; цвета как в blender_klepka2.py; тележки в середине хода
import sys, os, numpy as np, trimesh
A, out = sys.argv[1], sys.argv[2]
C = dict(GR=(0.6,0.62,0.66), BL=(0.3,0.55,0.95), GN=(0.2,0.75,0.4), BK=(0.12,0.12,0.14), YL=(0.95,0.8,0.2), WH=(0.85,0.85,0.87), SV=(0.8,0.8,0.82), RD=(0.85,0.3,0.25), NV=(0.12,0.12,0.3), TL=(0.1,0.62,0.2), KO=(0.75,0.76,0.8), OR=(0.95,0.55,0.15))
M = {"osnova":("dno","GR"), "korob":("korob_52_obshaya_stenka","KO"), "A_motor":("motor_A_lenta1","BK"), "B_motor":("motor_B_lenta2","BK"),
     "A_shest":("A_vedushaya_shesternya_lenta1","YL"), "B_shest":("B_vedushaya_shesternya_lenta2","YL"), "A_perehodnik":("A_perehodnik","BL"), "B_perehodnik":("B_perehodnik","BL"),
     "A_platforma":("A_platforma_shtyk","GN"), "B_platforma":("B_platforma_dlinnyj_shtyk","GN"), "A_vinty":("A_vinty","SV"), "B_vinty":("B_vinty","SV"),
     "A_fiks":("A_fiksator","RD"), "B_fiks":("B_fiksator","RD"), "A_fiks_vint":("A_vint_fiksatora","SV"), "svob1":("lenta1_svobodnyj_rolik","WH"), "svob2":("lenta2_svobodnyj_rolik","WH"),
     "trubka":("trubka_nepodvizhnaya","OR"), "bolt2":("bolt_M2x14_rolika2","SV"), "remen1":("remen1_TPU_5mm","NV"), "remen2":("remen2_TPU_5mm","NV"),
     "gnezdo1":("lenta1_vystup_gnezdo","NV"), "gnezdo2":("lenta2_vystup_gnezdo","NV"), "tel1":("telezhka1","TL"), "tel2":("telezhka2","TL")}
arr, im, cv, ko = {}, [], [], []
for fn in sorted(os.listdir(A)):
    n = fn[:-4]; nm, c = M[n]; m = trimesh.load(os.path.join(A, fn)); i = len(im)
    arr["v%d" % i] = np.asarray(m.vertices, float); arr["f%d" % i] = np.asarray(m.faces, int); im.append(nm); cv.append(C[c]); ko.append("klepka2_odin_blok")
    v = arr["v%d" % i]; print("%-34s x %7.2f…%7.2f y %7.2f…%7.2f z %6.2f…%6.2f" % (nm, *[a for j in range(3) for a in (v[:, j].min(), v[:, j].max())]))
arr["imena"], arr["cveta"], arr["kols"] = np.array(im), np.array(cv), np.array(ko); np.savez_compressed(out, **arr)
V = np.vstack([arr["v%d" % i] for i in range(len(im))]); print(len(im), "объектов; габарит", V.min(0).round(2), V.max(0).round(2))
