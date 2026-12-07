# -*- coding: utf-8 -*-
r"""Столы на печать «лента-канат» (к стенду троса, стол 146) — готовые 3mf для Bambu Studio, тем же способом, что 2-0/make_3mf.py в репо.
- 152_lenta_kanat_stend_PLA.3mf — платформа со штыком (платформой на стол), зубчатый венец (зубьями на стол), ролик, задний столбик ролика со срезанным углом (трубкой вверх), тележка × 2 (верхом на стол, зубья вверх); слой 0.12, кайма 3 мм; PLA
- 153_lenta_kanat_lenty_PETG.3mf — ленты плашмя: −0.3 / 0 / +0.3 / +0.6 мм (зарубок на кромке посередине 0 / 1 / 2 / 3); слой 0.2 (лента = 2 слоя), без каймы; PETG; ~8 мин, 0.9 г
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python make_3mf_lk.py   (сначала lenta_kanat.py → stl/*.stl); столы ложатся в 2-0/Print3mf
"""
import json, math, os, shutil, subprocess, tempfile
import numpy as np
import trimesh

BS = r"C:\Program Files\Bambu Studio"
EXE = BS + r"\bambu-studio.exe"
PROF = BS + r"\resources\profiles\BBL"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "stl")
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "2-0", "Print3mf"))      # в репо столы лежат в 2-0/Print3mf
if not os.path.isdir(os.path.dirname(OUT)): OUT = HERE                              # рабочая копия вне репо — рядом со скриптом
os.makedirs(OUT, exist_ok=True)
TMP = tempfile.mkdtemp(prefix="lk3mf_")          # слайсеру — пути без кириллицы


def resolve(folder, name, seen=None):            # наследование профилей Bambu
    seen = seen or set()
    with open(os.path.join(PROF, folder, name + ".json"), encoding="utf-8") as f:
        data = json.load(f)
    parent_name = data.pop("inherits", None)
    if parent_name and parent_name not in seen:
        seen.add(parent_name); parent = resolve(folder, parent_name, seen); parent.update(data); data = parent
    return data


def tweak(profile, deltas):
    for key, val in deltas.items():
        cur = profile.get(key)
        profile[key] = [str(val)] * len(cur) if isinstance(cur, list) else str(val)
    return profile


def write_json(profile, fname):
    p = os.path.join(TMP, fname)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=1)
    return p


def grid(names, cols, step_x, step_y, cx=128.0, cy=128.0):
    rows = (len(names) + cols - 1) // cols; out = []
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        m = trimesh.load(os.path.join(SRC, name + ".stl"))
        x = cx + (c - (cols - 1) / 2) * step_x; y = cy + ((rows - 1) / 2 - r) * step_y
        m.apply_translation([x - m.bounds[:, 0].mean(), y - m.bounds[:, 1].mean(), -m.bounds[0][2]])
        p = os.path.join(TMP, "%s_%d.stl" % (name, i)); m.export(p); out.append(p)
    return out


BED = "Textured PEI Plate"                       # на холодной пластине (по умолчанию) слайсер PETG не режет; другая пластина — сменить в Bambu Studio
machine_j = write_json(resolve("machine", "Bambu Lab P2S 0.4 nozzle"), "machine.json")
COMMON = {"outer_wall_speed": 45, "small_perimeter_speed": "50%", "small_perimeter_threshold": 20, "reduce_crossing_wall": 1}
p_small = write_json(tweak(resolve("process", "0.12mm High Quality @BBL P2S"),
                           dict(COMMON, brim_type="outer_only", brim_width=3, brim_object_gap=0.1, wall_loops=4, curr_bed_type=BED)), "p012_small.json")
p_lenta = write_json(tweak(resolve("process", "0.20mm Standard @BBL P2S"),                 # лента 0.4 = 2 слоя; 8 периметров — все линии идут ВДОЛЬ ленты
                           dict(COMMON, brim_type="no_brim", wall_loops=8, initial_layer_print_height=0.2, curr_bed_type=BED)), "p020_lenta.json")
f_pla = write_json(resolve("filament", "Bambu PLA Basic @BBL P2S"), "pla.json")
f_petg = write_json(tweak(resolve("filament", "Bambu PETG HF @BBL P2S 0.4 nozzle"), {"fan_min_speed": 40, "fan_max_speed": 80}), "petg.json")

plates = [
    ("152_lenta_kanat_stend_PLA", p_small, f_pla, grid(["kanat_platforma", "kanat_venec", "kanat_rolik", "kanat_stolbik", "kanat_telezhka", "kanat_telezhka"], 6, 26, 28)),
    ("153_lenta_kanat_lenty_PETG", p_lenta, f_petg, grid(["kanat_lenta_m03", "kanat_lenta_0", "kanat_lenta_p03", "kanat_lenta_p06"], 1, 0, 14)),
    ("154_lenta_kanat_ruchnoj_PLA", p_small, f_pla,                                # ручной стенд без винтов и мотора (ruchnoj_stend.py): основа, доска,
     grid(["ruch_osnova"], 1, 0, 0, cy=150) + grid(["ruch_doska"], 1, 0, 0, cy=128) +   # звёздочка с ручкой + те же ролик и тележка × 2; ленты — стол 153
     grid(["ruch_zvezdochka", "kanat_rolik", "kanat_telezhka", "kanat_telezhka"], 4, 24, 0, cy=108)),
    ("155_lenta_kanat_vint_PLA", p_small, f_pla,                                   # вариант «винт сверху» (ruchnoj_vint.py): основа с вилками под рейку,
     grid(["vint_osnova"], 1, 0, 0, cy=150) + grid(["vint_doska"], 1, 0, 0, cy=130) +   # рейка 4 × 2.7, звёздочка с ручкой, ролик, тележка-брусок × 2
     grid(["ruch_zvezdochka", "kanat_rolik", "vint_telezhka", "vint_telezhka"], 4, 24, 0, cy=112)),
    ("156_lenta_kanat_vint_lenty_PETG", p_lenta, f_petg, grid(["vint_lenta_m03", "vint_lenta_0", "vint_lenta_p03", "vint_lenta_p06"], 1, 0, 14)),   # ленты с ушком под винт М2
]
for name, proc_j, fila_j, stls in plates:
    tmp_out = os.path.join(TMP, name + ".3mf"); out = os.path.join(OUT, name + ".3mf")
    cmd = [EXE, "--load-settings", f"{machine_j};{proc_j}", "--load-filaments", fila_j, "--curr-bed-type", BED, "--arrange", "0", "--export-3mf", tmp_out] + stls
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    ok = os.path.exists(tmp_out)
    if ok: shutil.copyfile(tmp_out, out)
    print("%s: exit=%s file=%s (%d дет.)" % (name, r.returncode, "OK" if ok else "НЕТ!", len(stls)))
    if not ok: print(*(r.stdout + r.stderr).strip().splitlines()[-8:], sep="\n")
shutil.rmtree(TMP, ignore_errors=True)
print("done")
