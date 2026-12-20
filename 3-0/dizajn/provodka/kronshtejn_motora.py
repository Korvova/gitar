# -*- coding: utf-8 -*-
r"""КРОНШТЕЙН МОТОРА С КРУГЛЫМИ ОТВЕРСТИЯМИ вместо салазок (20.12.2026), для блока на две тележки (nakladki/blok2).
Владелец при сборке: «тут надо делать не салазки, а просто дырки, просто надо точное расстояние рассчитать».

Что давали прорези: мотор двигался вдоль своего вала (y), чтобы венец встал вровень с роликом. Натяжение ленты от них не зависит — его задаёт
длина ленты. Поэтому прорези можно убрать, если расстояние от отверстий до края венца известно. По модели оно 48,45 мм:
отверстия y −45,95; пластина −41,45…−38,95; мотор 20,5; переходник 5,0; край венца и край ролика — y 2,5.
Неточно известно одно: настоящая длина мотора (в модели 20,5). Поэтому есть поправка DL: на сколько собранный узел длиннее модели от задней
плоскости пластины до края венца (по модели 43,95 мм). DL > 0 — пластина уходит назад на DL, венец остаётся на месте.

Хвост: сплошная плита 3,5 мм вместо бортиков, рёбер и дна 1 мм. Отверстия Ø2,2 — над теми же отверстиями основания, основание не
перепечатывать; головка лежит на той же высоте 4,5, винт тот же — М2 × 6. Задний край вровень с краем основания. Нижнее, шестое
отверстие мотора убрано: оно упиралось бы в плиту. Деталь одна и та же для моторов А и Б.
Чужие файлы (nakladki) только читаются.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python -B kronshtejn_motora.py [DL] → kronshtejn/kronshtejn_motora.stl, 2-0/Print3mf/168_kronshtejn_motora_PLA.3mf
"""
import json, os, re, subprocess, sys, tempfile, zipfile
import numpy as np, manifold3d as m3, trimesh
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "kronshtejn"); os.makedirs(OUT, exist_ok=True)
DL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
Z = np.load(os.path.join(H, "..", "nakladki", "stl_blok2", "blok2.npz"), allow_pickle=False); IM = [str(x) for x in Z["imena"]]
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
def kub(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cz(r, x, y, z0, z1): return m3.Manifold.cylinder(z1 - z0, r, r, 64).translate([x, y, z0])
def cy(r, x, z, y0, y1): return m3.Manifold.cylinder(y1 - y0, r, r, 64).rotate([-90, 0, 0]).translate([x, y0, z])
XM, ZM = 20.2, 12.5                                                  # ось мотора А; мотор Б — на −20,2
X0, X1, Y_PZ, Y_PP, Y_KR = 6.7, 33.7, -41.45, -38.95, -50.45         # ширина; пластина под мотор; край основания
VX, VY = (9.95, 30.45), -45.95                                       # отверстия основания под винты
Z0, Z_PL, R_OTV = 1.0, 4.5, 1.1                                      # низ; верх плиты = высота головок; Ø2,2


def kronshtejn():
    pered = (M["salazki_A"] ^ kub(0, 40, Y_PZ, -20, 0, 30)) + (kub(XM - 2.4, XM + 2.4, Y_PZ, Y_PP, 1.0, 6.0))      # пластина с ложем мотора; нижнее отверстие закрыто
    b = pered.translate([0, -DL, 0]) + kub(X0, X1, Y_KR, Y_PZ - DL + 0.01, Z0, Z_PL)
    for x in VX: b -= cz(R_OTV, x, VY, 0, 6)
    return b


# ---------- слайсер: те же профили, что у столов 165–166 (nakladki/blok2_9_stoly.py)
BS = r"C:\Program Files\Bambu Studio"; EXE = BS + r"\bambu-studio.exe"; PROF = BS + r"\resources\profiles\BBL"; BED = "Textured PEI Plate"; TMP = os.path.join(tempfile.gettempdir(), "kronshtejn_3mf")
def resolve(folder, name, seen=None):
    seen = seen or set(); data = json.load(open(os.path.join(PROF, folder, name + ".json"), encoding="utf-8")); p = data.pop("inherits", None)
    if p and p not in seen: seen.add(p); parent = resolve(folder, p, seen); parent.update(data); data = parent
    return data
def tweak(profile, deltas):
    for k, v in deltas.items(): cur = profile.get(k); profile[k] = [str(v)] * len(cur) if isinstance(cur, list) else str(v)
    return profile
def wj(profile, fname): p = os.path.join(TMP, fname); json.dump(profile, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return p
def bambu(args): return subprocess.run([EXE] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, stdin=subprocess.DEVNULL, cwd=TMP)


def stol(det, imya):
    os.makedirs(TMP, exist_ok=True); stl = []
    for i, m in enumerate(det):
        b = m.bounding_box(); m = m.translate([128 - (b[0] + b[3]) / 2 + (i - (len(det) - 1) / 2) * 40, 128 - (b[1] + b[4]) / 2, -b[2]]); q = m.to_mesh(); p = os.path.join(TMP, "kronshtejn_%d.stl" % (i + 1))
        trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False).export(p); stl.append(p)
    COMMON = {"outer_wall_speed": 45, "small_perimeter_speed": "50%", "small_perimeter_threshold": 20, "reduce_crossing_wall": 1, "curr_bed_type": BED}
    mj = wj(resolve("machine", "Bambu Lab P2S 0.4 nozzle"), "machine.json"); pj = wj(tweak(resolve("process", "0.12mm High Quality @BBL P2S"), dict(COMMON, brim_type="outer_only", brim_width=3, brim_object_gap=0.1, wall_loops=4)), "proc.json"); fj = wj(resolve("filament", "Bambu PLA Basic @BBL P2S"), "pla.json")
    base = ["--load-settings", "%s;%s" % (mj, pj), "--load-filaments", fj, "--curr-bed-type", BED, "--arrange", "0"]; pr, nz = os.path.join(TMP, imya + ".3mf"), os.path.join(TMP, imya + "_narezan.3mf")
    for p in (pr, nz):
        if os.path.exists(p): os.remove(p)
    r = bambu(base + ["--export-3mf", pr] + stl); assert os.path.exists(pr), (r.stdout + r.stderr)[-800:]
    r = bambu(base + ["--slice", "0", "--export-3mf", nz] + stl); assert os.path.exists(nz), (r.stdout + r.stderr)[-800:]
    with zipfile.ZipFile(nz) as zf: info = zf.read("Metadata/slice_info.config").decode("utf-8", "replace")
    j = json.load(open(os.path.join(TMP, "result.json"), encoding="utf-8")); pred = [pl["warning_message"] for pl in j.get("sliced_plates", []) if pl.get("warning_message")]
    sek = int(re.search(r'key="prediction" value="(\d+)"', info).group(1)); ves = re.search(r'key="weight" value="([\d.]+)"', info).group(1)
    print("СТОЛ %s: деталей %d, %d ч %02d мин, %s г; предупреждения слайсера: %s" % (imya, len(det), sek // 3600, sek % 3600 // 60, ves, "; ".join(pred) or "нет")); return pr


if __name__ == "__main__":
    k = kronshtejn(); b = k.bounding_box(); st = M["salazki_A"]; plohoe = 0
    print("КРОНШТЕЙН: DL %+.2f, %.1f × %.1f × %.1f мм, объём %.0f (салазки %.0f) мм³, частей %d" % (DL, b[3] - b[0], b[4] - b[1], b[5] - b[2], k.volume(), st.volume(), len(k.decompose())))
    print("  отверстия → край венца %.2f мм; задняя плоскость пластины → край венца %.2f мм (по модели 43,95)" % (2.5 - VY, 2.5 - Y_PZ + DL))
    def prov(im, q, nado):
        global plohoe
        v = (k ^ q).volume(); d = k.min_gap(q, 8.0) if v < 1e-4 else 0.0; ok = v < 0.02 and d >= nado - 1e-3; plohoe += not ok; print("  %-34s пересечение %.3f, зазор %.2f %s" % (im, v, d, "" if ok else "  <-- ПЛОХО"))
    for n in IM:                                                     # против всего блока; мотор с винтами — своя сборка, при DL ≠ 0 едет вместе с пластиной
        if n in ("salazki_A",): continue
        q = M[n].translate([0, -DL, 0]) if n in ("motor_A",) else M[n]; v = (k ^ q).volume(); d = k.min_gap(q, 3.0) if v < 1e-4 else 0.0
        if d < 3.0 - 1e-6: prov(n, q, 0.0 if n in ("osnovanie", "motor_A", "vinty_salazok_A") else 0.5)
    for i, (dx, dz) in enumerate(((7.8, 4.5), (-7.8, 4.5), (7.8, -4.5), (-7.8, -4.5))):                                          # длинные винты мотора М2 × 12: стержень и головка Ø3,8 × 2
        y = -40.25 - DL; prov("винт мотора %d" % (i + 1), cy(1.0, XM + dx, ZM + dz, y, y + 5) + cy(1.9, XM + dx, ZM + dz, y - 2, y - 0.01), 0.0)
        prov("ключ к винту мотора %d" % (i + 1), cy(1.5, XM + dx, ZM + dz, -75, y - 2.1), 0.3)
    for x in VX: prov("головка винта x = %.2f" % x, cz(1.9, x, VY, Z_PL + 0.01, Z_PL + 2), 0.0); prov("ключ сверху x = %.2f" % x, cz(1.5, x, VY, Z_PL + 2.1, 60), 0.5)
    lob = k.mirror([1, 0, 0]).translate([2 * XM, 0, 0]); print("  зеркало совпадает с деталью (годится для А и Б): отличие %.2f мм³" % ((k - lob).volume() + (lob - k).volume()))
    o = M["osnovanie"]; print("  винт М2 × 6: сквозь плиту %.1f мм, в основание %.1f мм из %.1f" % (Z_PL - Z0, 6 - (Z_PL - Z0), 3.0))
    print("ИТОГ: %s" % ("ЧИСТО" if not plohoe else "ЗАМЕЧАНИЙ %d" % plohoe)); assert not plohoe
    q = k.translate([-XM, 0, 0]).to_mesh(); trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False).export(os.path.join(OUT, "kronshtejn_motora.stl"))
    import shutil; shutil.copyfile(stol([k, k], "168_kronshtejn_motora_PLA"), os.path.join(H, "..", "..", "..", "2-0", "Print3mf", "168_kronshtejn_motora_PLA.3mf")); print("готово")
