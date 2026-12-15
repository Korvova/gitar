# -*- coding: utf-8 -*-
# СТОЛЫ НА ПЕЧАТЬ ДЛЯ БЛОКА НА ДВЕ ТЕЛЕЖКИ (15.12.2026). Владелец: «Да, готовь 3mf». Принтер Bambu Lab P2S, сопло 0,4, пластина Textured PEI; столы делаются
# через Bambu Studio из командной строки — тем же способом и с теми же настройками, что 3-0/remni/lenta_kanat/make_3mf_lk.py (PLA: слой 0,12, 4 стенки,
# кайма 3 мм; PETG-ленты: слой 0,2, 8 стенок, без каймы).
#   165_blok2_melkie_PLA    — всё мелкое: доски, тележки, планки, боковины, задние столбики, ролики, венцы, вал со втулкой, платформы моторов, переходники. Печатать ПЕРВЫМ.
#   166_blok2_krupnye_PLA   — основание (с держателями кнопок и передними столбиками) и салазки моторов.
#   167_blok2_lenty_PETG    — восемь лент: по две каждой длины (−0,3 / 0 / +0,3 / +0,6 мм — зарубок на кромке 0 / 1 / 2 / 3), бобышка сразу 2,4 мм.
# Положение каждой детали на столе — то же, что проверено в blok2_3_proverka.py (раздел 5) или уже печаталось дома.
# После сборки стола он нарезается для проверки: время, вес, предупреждения; по G-коду видно, что ни одна тонкая стенка не потерялась (blok2_10_gcode.py).
# Предупреждения слайсера («floating regions», «enable support») лежат в result.json, поле warning_message, — а не в slice_info.config внутри 3mf: там их нет, и
# первая версия этого файла (15.12, 12:30) одно пропустила — стенка кнопки тоньше линии сопла.
# Вход: stl_blok2/blok2.npz, param.json; ленты — <корень репозитория>/3-0/remni/lenta_kanat/stl/ush_lenta_*.stl. Выход: stoly_3mf/*.3mf, stoly_3mf/OTCHET.txt, картинка
# с подписями img/blok2_stoly.png.
# Запуск: python blok2_9_stoly.py <корень репозитория>
import os, sys, json, math, shutil, subprocess, tempfile, zipfile, re, numpy as np, manifold3d as m3, trimesh
H = os.path.dirname(os.path.abspath(__file__)); KOREN = sys.argv[1]; OUT = os.path.join(H, "stoly_3mf"); os.makedirs(OUT, exist_ok=True)
BS = r"C:\Program Files\Bambu Studio"; EXE = BS + r"\bambu-studio.exe"; PROF = BS + r"\resources\profiles\BBL"; BED = "Textured PEI Plate"
TMP = os.path.join(tempfile.gettempdir(), "blok2_3mf")              # слайсеру — пути без кириллицы; здесь же остаётся G-код для проверки
Z = np.load(os.path.join(H, "stl_blok2", "blok2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]; P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8")); A0 = P["A0"]
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
M = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}
# ---------- профили Bambu (как в make_3mf_lk.py)
def resolve(folder, name, seen=None):
    seen = seen or set(); data = json.load(open(os.path.join(PROF, folder, name + ".json"), encoding="utf-8")); parent_name = data.pop("inherits", None)
    if parent_name and parent_name not in seen: seen.add(parent_name); parent = resolve(folder, parent_name, seen); parent.update(data); data = parent
    return data
def tweak(profile, deltas):
    for key, val in deltas.items(): cur = profile.get(key); profile[key] = [str(val)] * len(cur) if isinstance(cur, list) else str(val)
    return profile
def write_json(profile, fname):
    p = os.path.join(TMP, fname); json.dump(profile, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return p
COMMON = {"outer_wall_speed": 45, "small_perimeter_speed": "50%", "small_perimeter_threshold": 20, "reduce_crossing_wall": 1, "curr_bed_type": BED}
def profili():
    machine_j = write_json(resolve("machine", "Bambu Lab P2S 0.4 nozzle"), "machine.json")
    return machine_j, {"pla012": (write_json(tweak(resolve("process", "0.12mm High Quality @BBL P2S"), dict(COMMON, brim_type="outer_only", brim_width=3, brim_object_gap=0.1, wall_loops=4)), "p012_small.json"),
                                  write_json(resolve("filament", "Bambu PLA Basic @BBL P2S"), "pla.json")),
                       "petg020": (write_json(tweak(resolve("process", "0.20mm Standard @BBL P2S"), dict(COMMON, brim_type="no_brim", wall_loops=8, initial_layer_print_height=0.2)), "p020_lenta.json"),
                                   write_json(tweak(resolve("filament", "Bambu PETG HF @BBL P2S 0.4 nozzle"), {"fan_min_speed": 40, "fan_max_speed": 80}), "petg.json"))}
# ---------- положение на столе: какая сторона вниз
def na_stol(m, vniz, vdol=None):
    """повернуть деталь стороной vniz на стол; vdol — какая ось блока ляжет вдоль x стола"""
    d = np.array(vniz, float); d /= np.linalg.norm(d); z = -d; x = np.array(vdol if vdol is not None else ((1.0, 0, 0) if abs(d[0]) < 0.9 else (0, 1.0, 0)), float); x = x - z * (x @ z); x /= np.linalg.norm(x); y = np.cross(z, x)
    m = m.transform(np.hstack([np.array([x, y, z]), np.zeros((3, 1))]).tolist()); b = m.bounding_box(); return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
ZAD = (0, -math.cos(A0), -math.sin(A0)); LIC = (0, -math.sin(A0), math.cos(A0))
MELK = [("doska1", 2, LIC), ("telezhka1", 3, ZAD), ("planka1", 4, (0, 0, -1)), ("bokovina_L", 2, (1, 0, 0)), ("stolbik_zad1", 2, (0, -1, 0)), ("rolik1", 2, (0, -1, 0)), ("zvezdochka1", 2, (0, -1, 0)),
        ("vtulka_B", 1, (0, 1, 0)), ("val_B", 1, (0, 0, -1), (0, 1, 0)), ("shtyk_platforma_A", 1, (0, -1, 0)), ("platforma_B", 1, (0, -1, 0)), ("perehodnik_A", 2, (0, -1, 0))]      # запасные: тележка и две планки
KRUP = [("osnovanie", 1, (0, 0, -1)), ("salazki_A", 2, (0, 0, -1))]
IMYA = {"doska1": "doska", "telezhka1": "telezhka", "planka1": "planka", "bokovina_L": "bokovina", "stolbik_zad1": "stolbik", "rolik1": "rolik", "zvezdochka1": "venec", "vtulka_B": "vtulka_baraban",
        "shtyk_platforma_A": "platforma_A", "platforma_B": "platforma_B", "val_B": "val", "perehodnik_A": "perehodnik", "osnovanie": "osnovanie", "salazki_A": "salazki"}
def sohranit(m, imya): me = m.to_mesh(); p = os.path.join(TMP, imya + ".stl"); trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=False).export(p); return p
def gab(m): b = m.bounding_box(); return b[3] - b[0], b[4] - b[1], b[5] - b[2]
def razlozhit(det, shirina, zazor, cx=128.0, cy=128.0):
    """полками: высокие по y — первыми; между деталями zazor (кайма 3 + 3 мм и просвет)"""
    q = sorted(det, key=lambda d: (-gab(d[1])[1], -gab(d[1])[0])); polki = []
    for n, m in q:
        w, h, _ = gab(m)
        for pl in polki:
            if pl["w"] + zazor + w <= shirina and h <= pl["h"] + 1e-6: pl["d"].append((n, m, pl["w"] + zazor)); pl["w"] += zazor + w; break
        else: polki.append({"w": w, "h": h, "d": [(n, m, 0.0)]})
    vys = sum(pl["h"] for pl in polki) + zazor * (len(polki) - 1); y = cy + vys / 2; r = []
    for pl in polki:
        for n, m, x in pl["d"]: w, h, _ = gab(m); r.append((n, m.translate([cx - pl["w"] / 2 + x + w / 2, y - pl["h"] / 2, 0.0])))
        y -= pl["h"] + zazor
    return r
def tirazh(spisok): return [(IMYA[n] + ("_%d" % (i + 1) if k > 1 else ""), na_stol(M[n], *v)) for n, k, *v in spisok for i in range(k)]
def lenty():
    """ленты с флажками — домашние (стол 163), бобышка на флажке Б сразу срезана до 2,4 мм: в блоке на ней стоит планка"""
    r = []
    for v, nz in (("m03", "minus03"), ("0", "nol"), ("p03", "plus03"), ("p06", "plus06")):
        t = trimesh.load(os.path.join(KOREN, "3-0", "remni", "lenta_kanat", "stl", "ush_lenta_%s.stl" % v)); t.merge_vertices(); m = mf(t.vertices, t.faces) ^ m3.Manifold.cube([300.0, 60.0, 2.4]).translate([-150.0, -30.0, 0.0])
        for i in (1, 2): r.append(("lenta_%s_%d" % (nz, i), m))
    return r
STOLY = [("165_blok2_melkie_PLA", "pla012", razlozhit(tirazh(MELK), 118.0, 9.0)), ("166_blok2_krupnye_PLA", "pla012", razlozhit(tirazh(KRUP), 110.0, 10.0)), ("167_blok2_lenty_PETG", "petg020", razlozhit(lenty(), 120.0, 5.0))]

NAZV = {"doska": "доска", "telezhka": "тележка", "planka": "планка", "bokovina": "боковина", "stolbik": "столбик", "rolik": "ролик", "venec": "венец", "vtulka_baraban": "втулка", "val": "вал", "platforma_A": "платформа А\n(со штыком)",
        "platforma_B": "платформа Б\n(с гнездом)", "perehodnik": "переходник", "osnovanie": "основание", "salazki": "салазки", "lenta_minus03": "лента −0,3 (без зарубок)", "lenta_nol": "лента 0 (1 зарубка)", "lenta_plus03": "лента +0,3 (2 зарубки)", "lenta_plus06": "лента +0,6 (3 зарубки)"}
def kartinka(otch):
    """вид столов сверху с подписями — чтобы узнать каждую деталь"""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch
    plt.rcParams["font.family"] = "Segoe UI"; fig, ax = plt.subplots(1, 3, figsize=(24, 11), dpi=100); CV = {"pla012": "#6fa58a", "petg020": "#e0853f"}
    for a, (name, pf, det), st, zag in zip(ax, STOLY, otch, ("Стол 165: мелкие детали, PLA — печатать первым", "Стол 166: основание и салазки, PLA", "Стол 167: ленты, PETG")):
        X = [m.bounding_box() for _, m in det]; x0, x1, y0, y1 = min(b[0] for b in X) - 4, max(b[3] for b in X) + 4, min(b[1] for b in X) - 9, max(b[4] for b in X) + 4
        for n, m in det:
            vs, cs = [], []
            for p in m.project().to_polygons(): p = np.asarray(p); vs += list(p) + [p[0]]; cs += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
            a.add_patch(PathPatch(Path(vs, cs), facecolor=CV[pf], edgecolor="#222", lw=1.0)); b = m.bounding_box(); k = re.sub(r"_\d$", "", n)
            a.text((b[0] + b[3]) / 2, b[1] - 0.8, NAZV.get(k, k), ha="center", va="top", fontsize=12 if "\n" not in NAZV.get(k, k) else 10.5, linespacing=0.95)
        w = max(x1 - x0, (y1 - y0) * 0.95); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; a.set_xlim(cx - w / 2, cx + w / 2); a.set_ylim(y0, y1); a.set_aspect("equal"); a.axis("off"); v = re.search(r"время (.*?), пластика (.*?)(;|$)", st)
        a.set_title("%s\n%s, %s пластика" % (zag, v.group(1), v.group(2)) if v else zag, fontsize=17)
    fig.tight_layout(); fig.savefig(os.path.join(H, "img", "blok2_stoly.png")); print("img/blok2_stoly.png")

def bambu(args, t=900): return subprocess.run([EXE] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t, stdin=subprocess.DEVNULL, cwd=TMP)   # result.json слайсер кладёт в текущую папку
def preduprezhdeniya():
    """что слайсер сказал о столе: result.json последней нарезки"""
    j = json.load(open(os.path.join(TMP, "result.json"), encoding="utf-8")); r = [] if j.get("return_code") == 0 else [j.get("error_string", "?")]
    for pl in j.get("sliced_plates", []): r += [pl["warning_message"]] if pl.get("warning_message") else []
    return r
if __name__ == "__main__":
    otch = []; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP); machine_j, PR = profili()
    for name, pf, det in STOLY:
        proc_j, fila_j = PR[pf]
        for i, (a, ma) in enumerate(det):                             # детали на столе не касаются друг друга, все стоят на z = 0 и внутри стола
            b = ma.bounding_box(); assert abs(b[2]) < 1e-3 and min(b[0], b[1]) > 12 and max(b[3], b[4]) < 244, (a, b)
            for c, mc in det[i + 1:]: assert ma.min_gap(mc, 6.0) > 4.0, (a, c, ma.min_gap(mc, 6.0))
        stls = [sohranit(m, n) for n, m in det]; base = ["--load-settings", "%s;%s" % (machine_j, proc_j), "--load-filaments", fila_j, "--curr-bed-type", BED, "--arrange", "0"]
        pr = os.path.join(TMP, name + ".3mf"); r = bambu(base + ["--export-3mf", pr] + stls); ok = os.path.exists(pr)
        print("%s: деталей %d, проект %s (код %s)" % (name, len(det), "собран" if ok else "НЕ СОБРАН", r.returncode), flush=True)
        if not ok: print((r.stdout + r.stderr)[-1500:]); continue
        shutil.copyfile(pr, os.path.join(OUT, name + ".3mf"))
        nz = os.path.join(TMP, name + "_narezan.3mf"); r = bambu(base + ["--slice", "0", "--export-3mf", nz] + stls)
        if not os.path.exists(nz): print("   нарезка НЕ ПРОШЛА (код %s): %s" % (r.returncode, (r.stdout + r.stderr)[-1500:])); otch.append("%s: нарезка не прошла" % name); continue
        with zipfile.ZipFile(nz) as zf:
            info = zf.read("Metadata/slice_info.config").decode("utf-8", "replace"); g = [n for n in zf.namelist() if n.endswith(".gcode")]; open(os.path.join(TMP, name + ".gcode"), "wb").write(zf.read(g[0]))
        sek = re.search(r'key="prediction" value="(\d+)"', info); ves = re.search(r'key="weight" value="([\d.]+)"', info); pred = re.findall(r'<warning[^>]*>', info) + preduprezhdeniya()
        st = "%s: деталей %d, время %d ч %02d мин, пластика %s г%s" % (name, len(det), int(sek.group(1)) // 3600 if sek else -1, int(sek.group(1)) % 3600 // 60 if sek else -1, ves.group(1) if ves else "?", ("; предупреждения: " + " ".join(pred)) if pred else "; предупреждений нет"); print("   " + st, flush=True); otch.append(st)
    open(os.path.join(OUT, "OTCHET.txt"), "w", encoding="utf-8").write("\n".join(otch) + "\n"); kartinka(otch); print("G-код для проверки: " + TMP)
