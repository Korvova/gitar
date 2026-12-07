# -*- coding: utf-8 -*-
"""
Сборка готовых 3mf-проектов для Bambu Studio из STL + наших настроек печати.
Результат: Print3mf\01..05*.3mf — открыть, нарезать, печатать.

Запуск: .venv-b123d\Scripts\python make_3mf.py
"""
import json, os, shutil, subprocess, sys, math
import numpy as np
import trimesh

BS = r"C:\Program Files\Bambu Studio"
EXE = BS + r"\bambu-studio.exe"
PROF = BS + r"\resources\profiles\BBL"
SRC = r"C:\App\gitar\2-0\Print\Print"
OUT = r"C:\App\gitar\2-0\Print3mf"
TMP = OUT + r"\_tmp"
os.makedirs(TMP, exist_ok=True)

# ---------- разрешение наследования профилей ----------
def resolve(folder, name, seen=None):
    seen = seen or set()
    path = os.path.join(PROF, folder, name + ".json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    parent_name = data.pop("inherits", None)
    if parent_name and parent_name not in seen:
        seen.add(parent_name)
        parent = resolve(folder, parent_name, seen)
        parent.update(data)
        data = parent
    return data

def tweak(profile, deltas):
    ref_len = 1
    for v in profile.values():
        if isinstance(v, list) and len(v) > 1:
            ref_len = len(v)
            break
    for k, val in deltas.items():
        cur = profile.get(k)
        if isinstance(cur, list):
            profile[k] = [str(val)] * len(cur)
        elif cur is not None:
            profile[k] = str(val)          # скалярный ключ — оставить скаляром
        else:
            profile[k] = str(val)          # нет в базе — писать скаляром,
    return profile                          # список CLI молча отвергает

def write_json(profile, fname):
    p = os.path.join(TMP, fname)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=1)
    return p

# ---------- профили ----------
machine = resolve("machine", "Bambu Lab P2S 0.4 nozzle")
machine_j = write_json(machine, "machine.json")

fila = resolve("filament", "Bambu PETG HF @BBL P2S 0.4 nozzle")
tweak(fila, {"fan_min_speed": 40, "fan_max_speed": 80})
fila_j = write_json(fila, "filament.json")

# усиленное охлаждение для столов с 1-2 мелкими деталями
fila_cool = resolve("filament", "Bambu PETG HF @BBL P2S 0.4 nozzle")
tweak(fila_cool, {"fan_min_speed": 60, "fan_max_speed": 100,
                  "slow_down_layer_time": 15})
fila_cool_j = write_json(fila_cool, "filament_cool.json")

COMMON = {  # для всех столов
    "outer_wall_speed": 45,
    "small_perimeter_speed": "50%",
    "small_perimeter_threshold": 20,
    "reduce_crossing_wall": 1,
}
SMALL = dict(COMMON, **{  # мелочь: колёсики, тележки, плавники
    "brim_type": "outer_only",
    "brim_width": 3,
    "brim_object_gap": 0.1,
    "wall_loops": 4,
})

p020 = tweak(resolve("process", "0.20mm Standard @BBL P2S"), COMMON)
p020_j = write_json(p020, "p020.json")

p012 = tweak(resolve("process", "0.12mm High Quality @BBL P2S"), SMALL)
p012_j = write_json(p012, "p012.json")

p012fin = tweak(resolve("process", "0.12mm High Quality @BBL P2S"),
                dict(SMALL, sparse_infill_density="99%",   # CLI падает ровно на 100%
                     sparse_infill_pattern="zig-zag", wall_loops=6))
p012fin_j = write_json(p012fin, "p012fin.json")

# кривошип R14 стенда-сектора: диск шире ступицы на 4 мм — поддержка ТОЛЬКО от стола под кольцом диска
p020sup = tweak(resolve("process", "0.20mm Standard @BBL P2S"), COMMON)
p020sup = tweak(p020sup,
                dict(enable_support=1, support_on_build_plate_only=1,
                     support_type="normal(auto)", support_top_z_distance=0.2))
p020sup_j = write_json(p020sup, "p020sup.json")

# барабаны вверх ногами: поддержка ТОЛЬКО от стола (кольцо под юбкой)
p012drum = tweak(resolve("process", "0.12mm High Quality @BBL P2S"),
                 dict(SMALL, sparse_infill_density="99%",
                      sparse_infill_pattern="zig-zag", wall_loops=6,
                      enable_support=1, support_on_build_plate_only=1,
                      support_type="normal(auto)", support_top_z_distance=0.2))
p012drum_j = write_json(p012drum, "p012drum.json")
# полоса дна грифа (опыт 20.8): заполнение 100%, без кайм — по диагонали стола впритык
p020full = tweak(resolve("process", "0.20mm Standard @BBL P2S"), dict(COMMON, **{"sparse_infill_density": "100%", "sparse_infill_pattern": "zig-zag", "brim_type": "no_brim"}))
p020full_j = write_json(p020full, "p020full.json")

# ---------- ориентация STL ----------
def prep(name, transform=None, copies=1, tag=""):
    """Вернуть список путей к STL, при необходимости повернув деталь."""
    src = os.path.join(SRC, name + ".stl")
    if transform is None:
        return [src] * copies
    m = trimesh.load(src)
    m.apply_transform(transform)
    m.apply_translation([0, 0, -m.bounds[0][2]])   # на стол
    p = os.path.join(TMP, name + tag + "_orient.stl")
    m.export(p)
    return [p] * copies

def grid(names, cols, step, cx=128.0, cy=128.0):
    """Разложить детали сеткой (строка за строкой, первая строка — сверху/дальняя) — стол собирать без автоукладки (флаг "grid")."""
    rows = (len(names) + cols - 1) // cols
    out = []
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        m = trimesh.load(os.path.join(SRC, name + ".stl"))
        x = cx + (c - (cols - 1) / 2) * step
        y = cy + ((rows - 1) / 2 - r) * step
        m.apply_translation([x - m.bounds[:, 0].mean(), y - m.bounds[:, 1].mean(), -m.bounds[0][2]])
        p = os.path.join(TMP, "%s_grid%d.stl" % (os.path.basename(name), i))
        m.export(p)
        out.append(p)
    return out

FLIP = trimesh.transformations.rotation_matrix(math.pi, [1, 0, 0])      # вверх ногами
ID = np.eye(4)                                          # только положить на стол
LAY = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0])  # лёжа (Y->Z)
LAYY = trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0])  # на бок (X->Z)

plates = [
    ("01_grif_L1-L5", p020_j, sum([prep(f"neckL{i}_v9") for i in range(1, 6)], [])),
    ("02_deka_rail_stop", p020_j,
     prep("deck_v9", FLIP) + prep("rail_v9", FLIP, 2) + prep("stop_v9", FLIP)),
    ("03_telezhki_roliki", p012_j,
     prep("cart_body_v9", copies=4) + prep("roller_corner_v9", copies=8)),
    ("04_guides", p012_j,
     sum([prep(f"guide_m{i}_v9", copies=2) for i in range(1, 5)], [])),
    ("05_plavniki_100pct", p012fin_j,      # плавники: A и B РАЗНЫЕ (палец зеркально)
     sum([prep(f"fin_f{i}_v9", LAY) for i in range(1, 5)], []) +
     sum([prep(f"fin_b{i}_v1", LAY) for i in range(1, 5)], [])),
    ("06_vtulki_vremennye", p012_j,
     sum([prep(f"bush_m{i}_v9", copies=3) for i in range(1, 5)], [])),
    ("07_cart_body_fix", p012_j, prep("cart_body_v9", copies=4)),
    # v9.7 СБОРНЫЙ барабан (все 4 одинаковые: 2 кольца + крышка) + подъёмные
    # столбики под уши моторов m2/m3/m4 (по 2 шт + запас); всё плоское
    ("08_barabany_fix", p012fin_j,
     prep("drum_ring_v9", copies=9) + prep("drum_top_v9", copies=5) +
     sum([prep(f"riser_m{i}_v9", copies=3) for i in (2, 3, 4)], []), "cool"),
    ("09_drum_test", p012fin_j,
     prep("drum_ring_v9", copies=2) + prep("drum_top_v9"), "cool"),
    ("14_disk_final", p012fin_j,             # ФИНАЛ: диск Ø27 с гнёздами ключей
     prep("bigdrum27_v9") + prep("keylock_key_v2", copies=3), "cool"),
    ("15_disk54", p012fin_j,               # диск Ø54 гладкий (прототип-фаза)
     prep("disk54_v1") + prep("keylock_key_v2", copies=3), "cool"),
    ("16_tier_disks", p012fin_j,           # ЯРУС-ДИСКИ v3: стопка на 2 винтах M2
     prep("tier_disk_v3", copies=2) + prep("keylock_key_v2", copies=3), "cool"),
    ("19_tier_disks_x4", p012fin_j,        # ПОЛНЫЙ КОМПЛЕКТ: 4 стопки на все моторы
     prep("tier_disk_v3", copies=8) + prep("keylock_key_v2", copies=9), "cool"),
    ("20_test_noga", p020_j,               # тест-нога 20 см на шестерню (+линейка до 40)
     prep("test_leg_v1") + prep("test_leg_ext_v1")),
    ("21_palka_test", p020_j,              # ТЕСТ-СТЕНД «палка» ФИНАЛ: кулиса-вилка,
     prep("ptest_plate_v2") + prep("ptest_triangle_v2") +      # 7 кривошипов
     prep("ptest_spica_v2") +                                  # r6..r10 (ход =
     prep("ptest_cart_v2") +                                   # 6.15*r - 10.6),
     prep("ptest_crank_r60_v2") + prep("ptest_crank_r65_v2") + # замки всех узлов
     prep("ptest_crank_r70_v2") + prep("ptest_crank_r80_v2") + # (мосты, шайба)
     prep("ptest_crank_r85_v2") + prep("ptest_crank_r90_v2") +
     prep("ptest_crank_r100_v2") + prep("ptest_leg_v1", copies=4) +
     prep("ptest_bridge_v1", copies=2) + prep("ptest_bridge_low_v1") +
     prep("ptest_bridge_high_v1", copies=2) + prep("ptest_washer_v1") +
     prep("ptest_plug_v2", FLIP)),
    ("30_gitara_joints", p020_j,           # ГИТАРА: тест узлов сборности —
     prep("git_spica_seg_a") + prep("git_spica_seg_b") +   # стык спицы-ленты
     prep("git_neck_joint_a") + prep("git_neck_joint_b", FLIP)),  # и стык грифа
    ("31_gitara_sec1_plity", p020_j,       # ГИТАРА секция-1: 5 плит стопки
     prep("gs1_p0_base") + prep("gs1_p1_mid") +
     prep("gs1_p2_mid") + prep("gs1_p3_mid")),
    ("72_zatvor", p020_j,                  # «затвор» под большой палец: пластина под дно + ползунок
     prep("zatvor_plate_v0") + prep("zatvor_slide_v0")),
    ("70_hall_stend", p020_j,              # стенд датчика положения: основание со стойкой + палка с магнитом
     prep("hall_stend_base_v1") + prep("hall_stend_bar_v1")),
    ("71_hall_posts", p020_j,              # стойки 49E в деку v3, этажи 0-3 (клей на дно хребта)
     prep("gdk_hall_post0_v1") + prep("gdk_hall_post1_v1") + prep("gdk_hall_post2_v1") + prep("gdk_hall_post3_v1")),
    ("65_kupon_posadok", p020_j,           # купон посадок Ø5 (стад) и Ø6 (MR63): 15 минут печати
     prep("gs1_kupon") + prep("gs1_kupon_stud")),
    ("32_gitara_sec1_meh", p012_j,         # палуба + механика (штыри с бримом)
     prep("gs1_p4_deck") + prep("gs1_cart", copies=4) +
     prep("gs1_arm0") + prep("gs1_arm1") + prep("gs1_arm2") + prep("gs1_arm3") +
     prep("gs1_spica0") + prep("gs1_spica1") + prep("gs1_spica2") + prep("gs1_spica3")),
    ("33_gitara_sec2", p020_j,             # секция-2 РАЗБОРНАЯ: дно + 4 П-рейки
     prep("gs2_base") + prep("gs2_tray", copies=4) + prep("gs2_fret") +
     prep("gs2_cap")),                     # потолок верхней ленты (дно фретборда плоское)
    ("34_gitara_sec3", p020_j,             # секция-3 (низ грифа): то же + свои лады
     prep("gs3_base") + prep("gs2_tray", copies=4) + prep("gs3_fret") +
     prep("gs2_cap")),                     # потолок верхней ленты
    ("35_gitara_deka1", p020_j,            # ДЕКА-1: дно (3 мотора NEMA17) +
     prep("gdk1_base") + prep("gdk_comb", copies=3) +          # кривошипы, втулки,
     prep("gdk_crank0") + prep("gdk_crank1") + prep("gdk_crank2") +   # гребёнки
     prep("gdk_sleeve0") + prep("gdk_sleeve1") + prep("gdk_sleeve2")),
    # ---- ДЕКА v3 (13.09.2026): полный оборот кривошипа (кулиса) под моторы
    # Ø36. Кривошип: пальцем на стол (FLIP), под диском поддержка от стола.
    # Ленты-продолжения со стола 36 не перепечатывать
    ("66_kupon_shesternya", p020_j,        # купон: 4 круглые трубки (риски 1-4)
     prep("gdk_kupon_shesternya", ID)),    # + 2 звёздочки z10 (риски 5-6)
    ("67_deka1_v3", p020_j,                # хребет Д1, кривошипы 0-2, проставка
     prep("gdk1_base_v3", ID) +            # мотора 0, 3 гребёнки «Е» (лёжа)
     prep("gdk_crank0_v3", FLIP) + prep("gdk_crank1_v3", FLIP) + prep("gdk_crank2_v3", FLIP) +
     prep("gdk_spacer0_v3", FLIP) + prep("gdk_comb_v3", LAY, copies=3) +
     prep("gdk_comb_key_v3", ID, copies=3) +   # фиксаторы гребёнок
     prep("gdk_tail0_v3", ID) + prep("gdk_tail1_v3", ID) + prep("gdk_tail2_v3", ID)),
     # ↑ ленты 0-2 здесь: со стола 67 сразу проверяется первый мотор целиком
    ("68_deka2_v3", p020_j,                # хребет Д2, кривошип 3, лента 3
     prep("gdk2_base_v3", ID) + prep("gdk_crank3_v3", FLIP) + prep("gdk_tail3_v3", ID)),
    # ---- ложа для пальцев (26.09.2026): тележка секции-1 + ложе сверху, замена gs1_cart
    ("69_lozhe_palcy", p020_j,             # 4 одинаковых, низом тележки на стол,
     prep("gs1_cart_lozhe", ID, copies=3) + prep("gs1_cart_lozhe_kraj", ID)),   # 3 обычных + крайнее (тележка 3), полозьями на стол
    ("75_lozhe_proba", p020_j,             # проба: плоское ложе без тележки, бортиками на стол (FLIP)
     prep("gs1_cart_lozhe_plosk", FLIP)),
    ("78_crank3_big", p020_j,              # кривошип 3 R7.5 (пальцем вниз, поддержки от стола под диском) + хвост 3 под него
     prep("gdk_crank3_big", FLIP) + prep("gdk_tail3_big", ID)),
    ("79_crank3_big_zub", p020_j,          # только кривошип 3 R7.5, посадка по зубьям шестерни z10 (круглая проворачивалась)
     prep("gdk_crank3_big", FLIP)),
    ("80_etazh3_r16", p012_j,              # этаж 3 (мизинец), рычаг 52:16: плечо + спица секции-1, кривошип 3 R10 (пальцем вниз) + хвост 3 R10
     prep("gs1_arm3_r16") + prep("gs1_spica3_r16") + prep("gdk_crank3_r10", FLIP) + prep("gdk_tail3_r10", ID)),
    ("81_stend_odin_palec", p020_j,        # стенд одного пальца (указательный, ×2), всё без поддержек: дно, середина, палуба, плечо, лента,
     prep("mini1_base", ID) + prep("mini1_mid", ID) + prep("mini1_deck", ID) + prep("mini1_arm", ID) +
     prep("mini1_lenta", ID) + prep("gdk_crank0_x2", ID) + prep("gdk_spacer0_x2", ID) + prep("gs1_lozhe_v3", FLIP)),
     # ↑ кривошип R10 плоским дном на стол, пальцем вверх; проставка-кольцо; ложе бортиками на стол (дно мостом)
    ("82_stend_shatun", p020_j,            # стенд одного пальца v2: шатун прямо на кривошипе, без ленты и прорезей, всё без поддержек
     prep("mini2_base", ID) + prep("mini2_mid", ID) + prep("mini2_deck", ID) + prep("mini2_arm", ID) +
     prep("mini2_shatun", ID) + prep("mini2_crank", ID) + prep("gdk_spacer0_x2", ID) + prep("mini2_lozhe", FLIP)),
    ("83_stend_shatun_dyrki", p020_j,      # стенд v2: перепечатка шатуна и плеча — дырки шире (5.5 / 5.4), напечатанные туго
     prep("mini2_arm", ID) + prep("mini2_shatun", ID)),
    ("84_stad_osi_zapas", p012fin_j,       # стенд v2: 3 запасных стада оси плеча Ø5 × 3.3 (отломился — клеить на место), плотные
     prep("mini2_stad_osi", ID, copies=3), "cool"),
    ("85_stend_paluba_lozhe", p020_j,      # стенд v2: палуба с южным бортиком дальше + длинное ложе (лежит по обе стороны прорези)
     prep("mini2_deck", ID) + prep("mini2_lozhe", FLIP)),
    ("86_magnit_proba", p020_j,            # проба магнитного русла (20×10×5 N52): 2 оправки для намотки, рамка катушек (лёжа), основа, U-скоба
     prep("mag_opravka_a", ID, copies=2) + prep("mag_opravka_b", ID, copies=2) + prep("mag_ramka", LAY) +
     prep("mag_osnova", ID) + prep("mag_skoba", ID)),
    ("87_sterzhen_proba", p012_j,          # опыт «магнитный стержень + бегущая катушка» (диски 4×2): 10 кассет (8 + 2 запас), 2 заглушки,
     prep("sz_sterzhen", ID, copies=2) +                                                                # стержень одной деталью (2: запас), 2 гильзы,
     prep("sz_gilza_trubka", ID) + prep("sz_gilza_nasadka", ID, copies=4) + prep("sz_lozhe", ID) + prep("sz_osnova", ID) + prep("sz_os_namotki", ID)),   # ложе, основа, ось для намотки — без поддержек
    ("123_remen_TPU", p012_j,             # ремни TPU: профили A (обычный), B (глубокий), C (трапеция), D (прямой) × ширина 2/3/4/5 (3-0/remni/remen_tpu.py) — в слайсере выбрать TPU; сеткой без автоукладки
     grid(["C:/App/gitar/3-0/remni/remen_tpu/remen_%s_%dmm" % (p, w) for p in ("A_obychnyj", "B_glubokij", "C_trapecija", "D_pryamoj") for w in (2, 3, 4, 5)], 4, 45), "grid"),   # ряд = профиль A..D сверху вниз, столбец = ширина 2..5 слева направо
    ("125_remen_TPU_04", p012_j,          # ремни TPU под сопло 0.4: 39 зубьев шагом 2.66, зуб прямой 0.9 × 0.7, спинка 0.9, ушки-пилы под зуб тележки; ширина 2/3/4/5 слева направо (3-0/remni/remen_04.py) — в слайсере выбрать TPU
     grid(["C:/App/gitar/3-0/remni/remen_04/%s_%dmm" % (k, w) for k in ("remen04", "remen04_bez_ushek") for w in (2, 3, 4, 5)], 4, 45), "grid"),   # верхний ряд — с ушками-пилами, нижний — без
    ("126_roliki_04", p012_j,             # ролики к ремням 0.4: 6 зубьев Ø5, по 2 на ремень; ряд = ширина 2/3/4/5 сверху вниз; + 4 пробные тележки с зубом под ушки-пилы; PLA/PETG, сопло 0.4
     grid(["C:/App/gitar/3-0/remni/remen_04/rolik04_%dmm" % w for w in (2, 3, 4, 5) for _ in range(2)], 2, 14, cx=112) +
     grid(["C:/App/gitar/3-0/remni/remen_04/telezhka04_%dmm" % w for w in (2, 3, 4, 5)], 1, 14, cx=150), "grid"),   # справа столбик пробных тележек с зубом (ширина 2→5 сверху вниз)
    ("130_shesterni_i_osi", p012_j,       # шестерни и оси к ним на все ширины ремня (печать дома): ряд = ширина 2/3/4/5 сверху вниз; в ряду слева 2 концевых ролика под болт М2 (Ø2.2), в середине ведущий ролик стенда (штыри Ø1.6), справа 2 концевых ролика под очковый винт М1.4 (Ø1.8); PLA/PETG, сопло 0.4
     grid([n for w in (2, 3, 4, 5) for n in ["C:/App/gitar/3-0/remni/remen_04/rolik04_%dmm" % w] * 2 + ["C:/App/gitar/3-0/remni/stend/stl/ved_rolik_%dmm" % w] + ["C:/App/gitar/3-0/remni/remen_04/rolik04_m14_%dmm" % w] * 2], 5, 13), "grid"),   # в ряду: 2 ролика под М2 | ведущий | 2 ролика под М1.4
    ("142_gus_vilka", p012_j,             # стенд гусеницы v5 (29.11): низкие направляющие с шипом 0.8 под первое дно (стакан кнопки срезать на ~1.5), упоры на обоих концах, без козырьков (тележку прижимает ремень); 2 тележки (вилка 1.5 + накладка 16 под палец со стенками 4 мм); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_relsy7_uzkij"], 1, 10, cy=145) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_vilka7", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_vilka7"], 2, 20, cy=120), "grid"),
    ("144_klepka_stend", p012_j,          # «клёпка» (21.29–21.30): стенд на одну тележку и один мотор — дно с кронштейном, короб 52 двумя половинками плашмя, переходник, платформа со штыком 4.6, ведущая шестерня, свободный ролик, 2 тележки, 2 фиксатора; PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_klepka/kl_osnova", "C:/App/gitar/3-0/remni/stend_gus/stl_klepka/kl_salazki"], 2, 52, cy=198) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_klepka/kl_korob_pered", "C:/App/gitar/3-0/remni/stend_gus/stl_klepka/kl_korob_zad"], 2, 56, cy=148) +   # короб двумя половинками плашмя; салазки — поддержка под ушки (только от стола)
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_klepka/" + n for n in ("kl_perehodnik", "kl_platforma", "kl_ved_shesternya", "kl_svob_rolik_kanavka", "kl_telezhka_btn", "kl_kryshka_btn", "kl_telezhka_btn", "kl_kryshka_btn", "kl_fiksator", "kl_fiksator")], 5, 28, cy=100), "grid"),   # 01.12: тележка с кнопкой и таблеткой + крышка (по 2), свободный ролик с канавкой под провод
    ("150_lenta_kolco_stend", p020_j,     # 07.12: «клёпка» с лентой PETG кольцом (lenta_kolco.py): основа 52, звёздочка (подкладкой на стол), ролик, тележка; PLA
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/lk_osnova"], 1, 100, cy=150) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/" + n for n in ("lk_zvezdochka", "lk_rolik", "lk_telezhka")], 3, 30, cy=95), "grid"),
    ("151_lenta_kolco_lenty_PETG", p020_j,  # 07.12: ленты 0.4 × 5 (ушки на концах) к столу 150 — в размер, +0.3, +0.5 (выбрать: ходит до краёв без заедания); PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/lk_lenta_" + n for n in ("0", "p03", "p05")], 1, 14, cy=150), "grid"),
    ("148_lenta_stend", p020_j,           # 07.12: стенд-проба ленты в 52 (lenta_stend.py): одна лента со стороны звёздочки, ход ±21; основа, звёздочка (подкладкой на стол), тележка; PLA
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/ls_osnova"], 1, 100, cy=150) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/" + n for n in ("ls_zvezdochka", "ls_telezhka")], 2, 32, cy=70), "grid"),
    ("149_lenta_lenty_PETG", p020_j,      # 07.12: ленты к стенду 148 — ширина 8/10/12 × толщина 0.2/0.4 (+12 × 0.6), плашмя; PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/ls_lenta_w%02d_t%02d" % wt for wt in ((8, 2), (8, 4), (10, 2), (10, 4), (12, 2), (12, 4), (12, 6))], 1, 18, cy=190), "grid"),
    ("147_lenta_proba", p020_j,           # 07.12: проба ленты вместо нити — 4 полоски 0.2/0.4/0.6/0.8 (1–4 слоя) плашмя + оправка Ø30/20/10 стоя; PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/lenta_%02d" % t for t in (2, 4, 6, 8)], 1, 18, cy=150) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_lenta/opravka_10_20_30"], 1, 40, cy=80), "grid"),
    ("146_tros_stend", p012_j,            # трос (21.35–21.38): полный стенд на одну тележку — размеры не как у 144; тележка — с поддержкой от стола; PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_k4/k4_osnova", "C:/App/gitar/3-0/remni/stend_gus/stl_k4/k4_salazki"], 2, 52, cy=198) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_k4/" + n for n in ("k4_perehodnik", "k4_platforma", "k4_rolik", "k4_stolbik", "k4_stolbik_p", "k4_telezhka", "k4_telezhka")], 6, 28, cy=106) +   # 04.12: платформа = штык + барабан одной деталью (половинок, разделителя и фиксатора нет)
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_k4/k4_rejka"], 1, 60, cy=66) +

     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_k4/k4_ugolok"] * 2, 2, 20, cy=40), "grid"),   # 04.12: уголки-стойки × 2
    ("145_klepka_remen_TPU", p012_j,      # «клёпка»: ремень-кольцо 41 зуб, ширина 5, с выступом-гнездом под Т-лапку тележки; ×2; TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl_klepka/kl_remen_kolco41_dyrka_TPU"] * 2, 2, 50), "grid"),   # 01.12: с дыркой под провод (1.5 шага от гнезда)
    ("143_gus_kolco45_TPU", p012_j,       # ремень-кольцо 45 зубьев под вилку (натяг ~1.2 % сам, дальше натяжной ролик); ×2; TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_kolco45"] * 2, 2, 46), "grid"),
    ("141_gus_pryazhka_test", p012_j,     # пряжка для теста — по одной: направляющие (упор −x заодно; шип 0.8 внизу — под первое дно с узким пазом), заглушка-упор +x, тележка-пряжка, накладка (винт М1.4 × 6); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_relsy4_uzkij"], 1, 10, cy=145) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nakladka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_zaglushka4"], 3, 15, cy=122), "grid"),
    ("139_gus_pryazhka", p012_j,          # стенд гусеницы v4 (29.11): направляющие (упор −x заодно) + 2 заглушки-упора +x, 2 тележки-пряжки, 2 накладки (очковый М1.4 × 6 сквозь дырку в кольце); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_relsy4"], 1, 10, cy=150) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nakladka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nakladka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_zaglushka4", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_zaglushka4"], 6, 14, cy=125), "grid"),
    ("140_gus_kolco47_TPU", p012_j,       # ремень-кольцо 47 зубьев с одной дыркой Ø1.6 под винт пряжки; ×2 (одна запасная); TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_remen_kolco4"] * 2, 2, 48), "grid"),
    ("137_gus_telezhka_relsy", p012_j,    # стенд гусеницы v3 (29.11, владелец: «нормальная тележка», без кнопки): направляющие (стенка в паз дна + 2 планки + упоры), 2 тележки с С-пазами, 2 прижима (2 очковых винта М1.4 × 6 сквозь дырки в ремне); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_relsy"], 1, 10, cy=150) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka3", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka3", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_prizhim3", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_prizhim3"], 4, 15, cy=125), "grid"),
    ("138_gus_remen_dyrki_TPU", p012_j,   # ремень-полоска 132 мм: по одной дырке Ø1.6 (очковый М1.4) на концах, хвосты 12 мм без зубьев; натяг — натяжным роликом; ×2 (одна запасная); TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_remen_polosa4"] * 2, 1, 8), "grid"),
    ("135_gus_razomknutyj", p012_j,       # стенд гусеницы, разомкнутый ремень (29.11, владелец): крышка-клавиша с широкой прорезью ±1.9, 2 тележки с каналами под концы ремня, 2 прижимные пластины (винты М2 × 5); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_klavisha2"], 1, 10, cy=150) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka2", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka2", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_prizhim", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_prizhim"], 4, 14, cy=125), "grid"),
    ("136_gus_remen_polosa_TPU", p012_j,  # ремень-полоска 145 мм (зубья с одной стороны, на ребро) ×3 — концы в тележку под прижим, лишнее отрезать; TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_remen_polosa"] * 3, 1, 8), "grid"),
    ("134_gus_ved_shtyri", p012_j,        # ведущий ролик стенда гусеницы со штырями толще (29.11, домашний принтер: 1.6 вошли слишком легко): слева 1.7 (1 насечка), справа 1.75 (2 насечки); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_ved_rolik_pin17", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_ved_rolik_pin175"], 2, 18), "grid"),
    ("132_stend_gusenica", p012_j,        # стенд «гусеницы» на один мотор (3-0/remni/stend_gus): дно с кронштейном мотора и столбиками, стенка+крышка-клавиша (крышкой на стол), ведущий и свободный ролики Ø10, 2 тележки; PLA/PETG, сопло 0.4
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_osnova"], 1, 10, cy=160) + grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_klavisha"], 1, 10, cy=118) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_ved_rolik", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_svob_rolik", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_telezhka"], 4, 17, cy=96) +
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_nat_rolik", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nat_trubka", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nat_rolik", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_nat_trubka"], 4, 12, cy=80), "grid"),   # 29.11: натяжной ролик + трубка (×2, запас); стенка 2.0, язычок 1.0
    ("133_gus_remen_TPU", p012_j,         # ремни к стенду гусеницы: 43 зуба, ширина 3; слева с ушками-пилами, справа без; TPU
     grid(["C:/App/gitar/3-0/remni/stend_gus/stl/gus_remen_3mm", "C:/App/gitar/3-0/remni/stend_gus/stl/gus_remen_3mm_bez_ushek"], 2, 48), "grid"),
    ("131_stend_3mm_m14", p012_j,             # то же, что 129, но оси концевых роликов — очковые винты М1.4 × 6: палуба с отверстиями Ø1.1, ролики Ø1.8; ровно один комплект: основа, палуба, ведущий ролик (штыри 1.6), рельс, тележка, 2 концевых ролика (оси — винты М1.4 × 6); PLA/PETG, сопло 0.4
     grid(["C:/App/gitar/3-0/remni/stend/stl/stend_osnova"], 1, 10, cy=175) + grid(["C:/App/gitar/3-0/remni/stend/stl/stend_paluba_m14"], 1, 10, cy=137) + grid(["C:/App/gitar/3-0/remni/stend/stl/relsa_3mm"], 1, 10, cy=106) +
     grid(["C:/App/gitar/3-0/remni/stend/stl/ved_rolik_3mm", "C:/App/gitar/3-0/remni/stend/stl/telezhka_stend_3mm", "C:/App/gitar/3-0/remni/remen_04/rolik04_m14_3mm", "C:/App/gitar/3-0/remni/remen_04/rolik04_m14_3mm"], 4, 15, cy=86), "grid"),   # 28.11: оси концевых роликов — очковые винты М1.4 × 6 (в палубу Ø1.1 как саморез)
    ("129_stend_3mm", p012_j,             # стенд одной ленты целиком под ремень 3 мм — ровно один комплект: основа, палуба, ведущий ролик (штыри 1.6), рельс, тележка, 2 концевых ролика (оси — болты М2 × 6); PLA/PETG, сопло 0.4
     grid(["C:/App/gitar/3-0/remni/stend/stl/stend_osnova"], 1, 10, cy=175) + grid(["C:/App/gitar/3-0/remni/stend/stl/stend_paluba"], 1, 10, cy=137) + grid(["C:/App/gitar/3-0/remni/stend/stl/relsa_3mm"], 1, 10, cy=106) +
     grid(["C:/App/gitar/3-0/remni/stend/stl/ved_rolik_3mm", "C:/App/gitar/3-0/remni/stend/stl/telezhka_stend_3mm", "C:/App/gitar/3-0/remni/remen_04/rolik04_3mm", "C:/App/gitar/3-0/remni/remen_04/rolik04_3mm"], 4, 15, cy=86), "grid"),   # 28.11: оси концевых роликов — болты М2 × 6 (в палубу Ø1.7 как саморез), печатные оси не нужны
    ("128_ved_rolik_shtyri", p012_j,      # подбор штырей ведущего ролика стенда (3-0/remni/stend): столбцы — штыри Ø1.4/1.5/1.6/1.7/1.8 (насечек на проставке 1…5), только под ремень 3 мм (5 деталей, пока тестим посадку на мотор); PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend/stl/ved_rolik_%dmm_pin%d" % (w, d) for w in (3,) for d in (14, 15, 16, 17, 18)], 5, 14), "grid"),
    ("127_stend_remen", p012_j,           # стенд одной ленты (3-0/remni/stend/stend_remen.py): основа под GB1806, палуба на ножках (оси роликов — филамент 1.75), рельсы, ведущие ролики и тележки стенда под ремни 2/3/4/5 (слева направо); концевые ролики — стол 126; PLA/PETG
     grid(["C:/App/gitar/3-0/remni/stend/stl/stend_osnova"], 1, 10, cy=205) + grid(["C:/App/gitar/3-0/remni/stend/stl/stend_paluba"], 1, 10, cy=165) +
     grid(["C:/App/gitar/3-0/remni/stend/stl/relsa_%dmm" % w for w in (2, 3, 4, 5)], 1, 9, cy=112) +
     grid(["C:/App/gitar/3-0/remni/stend/stl/ved_rolik_%dmm" % w for w in (2, 3, 4, 5)], 4, 14, cy=72) +
     grid(["C:/App/gitar/3-0/remni/stend/stl/telezhka_stend_%dmm" % w for w in (2, 3, 4, 5)], 4, 14, cy=48), "grid"),
    ("124_roliki_k_remnyam", p012_j,       # ролики к ремням: по 2 на каждый ремень (A/B/C/D × 2/3/4/5), PLA/PETG, лучше сопло 0.2–0.25
     prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_A_obychnyj_2mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_A_obychnyj_3mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_A_obychnyj_4mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_A_obychnyj_5mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_B_glubokij_2mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_B_glubokij_3mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_B_glubokij_4mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_B_glubokij_5mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_C_trapecija_2mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_C_trapecija_3mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_C_trapecija_4mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_C_trapecija_5mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_D_pryamoj_2mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_D_pryamoj_3mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_D_pryamoj_4mm", copies=2) + prep("C:/App/gitar/3-0/remni/remen_tpu/rolik_D_pryamoj_5mm", copies=2), "cool"),
    ("122_okantovka8_Z", p012_j,          # модуль З в окантовке 8 на пробу клика (3-0/19.70_pechat_okantovka8_Z), с макетом мотора
     prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/01_okantovka_Z", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/02_platforma_Z", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/03a_noga_balki_prav", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/03b_noga_balki_lev", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/03c_balka_Z", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/04_rejka_stolik_Z", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/05_brusok", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/06_polzun", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/07_shest_plav_x2", copies=2) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/08_shest_motora", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/09_platforma_rotora", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/10_stojka_49E_x2", copies=2) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/11_telezhka_Z", copies=1) + prep("C:/App/gitar/3-0/19.70_pechat_okantovka8_Z/12_maket_motora", copies=1), "cool"),
    ("121_para", p012_j,                  # пара на 2 пальца: варианты 2 и 2Б на общем основании, тележки на шаге 24 (3-0/19.58_variant2/para.py)
     prep("C:/App/gitar/3-0/19.58_variant2/stl_para/01_osnovanie_para", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/02_rejka_nepodvizhnaja_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/03a_kolpak_rotora_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/03b_shest_motora_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/05_polzun_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/06_shest_plav_x4", copies=4) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/08_telezhka_A", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/08_telezhka_B_dlinnaja", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/10_brusok_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_para/12_perekladina", copies=1), "cool"),
    ("120_variant2b", p012_j,              # вариант 2Б: тележка вынесена вперёд на стойку, под ней место для мотора соседа (3-0/19.58_variant2)
     prep("C:/App/gitar/3-0/19.58_variant2/stl_b/01_osnovanie", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/02_rejka_nepodvizhnaja", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/03a_kolpak_rotora_s_magnitami", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/03b_shest_motora", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/05_polzun", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/06_shest_plav_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/08_telezhka_dlinnaja", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/10_brusok", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/11_stojka", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl_b/12_perekladina", copies=1), "cool"),
    ("119_variant2", p012_j,               # вариант 2: тележка спереди над шестернями, рейка зубьями внутрь (3-0/19.58_variant2)
     prep("C:/App/gitar/3-0/19.58_variant2/stl/01_osnovanie", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/02_rejka_nepodvizhnaja", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/03a_kolpak_rotora_s_magnitami", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/03b_shest_motora", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/05_polzun", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/06_shest_plav_x2", copies=2) + prep("C:/App/gitar/3-0/19.58_variant2/stl/08_telezhka", copies=1) + prep("C:/App/gitar/3-0/19.58_variant2/stl/10_brusok", copies=1), "cool"),
    ("118_teleskop_v6_A", p012_j,          # телескоп v6 вариант А (вики 19.55): магниты Ø4 на роторе, 2×49E над ними; без макета мотора; подушки пока из PLA (вибро нет)
     prep("C:/App/gitar/2-0/teleskop_v6/stl/01_osnovanie", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/02_most", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/03a_platforma_rotora", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/03b_shest_motora", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/05_polzun", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/06_shest_plav_x2", copies=2) + prep("C:/App/gitar/2-0/teleskop_v6/stl/07_planka_osej", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/08_telezhka", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/09_bort_x2", copies=2) + prep("C:/App/gitar/2-0/teleskop_v6/stl/10_brusok", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/11_nozhka_mosta_L", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/12_nozhka_mosta_P", copies=1) + prep("C:/App/gitar/2-0/teleskop_v6/stl/13a_podushka_niz_x2", copies=2) + prep("C:/App/gitar/2-0/teleskop_v6/stl/13b_podushka_verh_x2", copies=2), "cool"),
    ("117_balka_v2", p012_j,                # проба балки v2, вики 19.54 (most_test/most_test.py): STL уже лежат как печатать
     sum([prep("C:/App/gitar/2-0/most_test/stl/" + n) for n in ("01_korpus", "02_plastina_jachejki", "03_kryshka", "04_lenta_PLA_ili_TPU", "05_telezhka")], []), "cool"),
    ("116_grif_4_palca", p012_j,           # проба на 4 пальца (kasseta/grif_4_telezhki_116.py): платформа на 4, вкладки, 2 тележки без мотора, площадки со сдвигом
     prep("gt4_platforma", ID) + prep("gt4_vkladka", ID, copies=2) + prep("gt_upor", ID, copies=4) + prep("gt_kubik", FLIP, copies=4) + prep("gt_niz", FLIP, copies=4) + prep("gt_plastina", FLIP, copies=4) + prep("gt_shesternya", ID, copies=4) + prep("gt_flanec", ID, copies=4) + prep("gt4_lozhe_9", FLIP, copies=2) + prep("gt4_lozhe_3", FLIP, copies=2) + prep("gt4_bort", LAYY, copies=8), "cool"),
    ("115_stoyka_nizkaya", p012_j, prep("gt_vkladka", ID, copies=2), "cool"),   # только две вкладки вместо стойки
    ("114_grif_telezhka", p012_j,          # стенд на одну тележку по вики 19.42/19.43 (kasseta/grif_telezhka_114.py): мотор перевёрнут, всё без поддержек
     prep("gt_platforma", ID) + prep("gt_upor", ID) + prep("gt_vkladka", ID, copies=2) + prep("gt_shesternya", ID, copies=2) + prep("gt_flanec", ID, copies=2) + prep("gt_kubik", FLIP) + prep("gt_plastina", FLIP) + prep("gt_bort", LAYY, copies=2) + prep("gt_niz", FLIP), "cool"),
    ("113_disk_ruchnoj", p012_j, prep("disk_osnovanie", ID) + prep("disk_disk", ID) + prep("disk_rels", ID, copies=2) + prep("disk_telezhka", FLIP), "cool"),
    ("112_plashmya_2204", p012_j,         # мотор плашмя в тележке (kasseta/plashmya_2204.py): кусок грифа с рейкой и рельсами, тележка вверх ногами,
     prep("pl_grif", ID) + prep("pl_telezhka", FLIP) + prep("pl_kryshka", ID) + prep("pl_shesternya", ID, copies=2) + prep("pl_lozhe", FLIP), "cool"),   # крышка, шестерня ×2, ложе
    ("111_baraban_ruchnoj", p012_j,       # барабан — ручная проба без мотора: рама с втулкой под вал, сплошной барабан (стоя, гнездом вниз), ручка (диском на стол),
     prep("bar_rama_ruchnaja", ID) + prep("bar_baraban_ruchnoj", ID) + prep("bar_ruchka", ID) + prep("bar_rels", ID) +           # рельс, тележка вверх ногами, ось ×2
     prep("bar_telezhka", FLIP) + prep("bar_os", ID, copies=2), "cool"),
    ("110_baraban_2204", p012_j,          # барабанный кулачок на 2204 (kasseta/baraban_2204.py): рама дном на стол, барабан стоя глухим торцом вниз,
     prep("bar_rama", ID) + prep("bar_baraban", FLIP) + prep("bar_rels", ID) + prep("bar_telezhka", FLIP) + prep("bar_os", ID, copies=2), "cool"),   # рельс, тележка вверх ногами, ось ×2
    ("108_rolgang_osnovanie", p012_j,      # рольганг 2204 (kasseta/rolgang_2204.py): основание из двух частей на клей — без поддержек (идея владельца):
     prep("rg_osnovanie_niz", ID) + prep("rg_osnovanie_verh", ID), "cool"),                                        # низ дном на стол, верх палубой на стол
    ("109_rolgang_detali", p012_j,         # рольганг: крышка, рельс (полоской на стол, гребень вверх), средняя шестерня (шестернёй на стол), крайние правая • и левая ••,
     prep("rg_kryshka", ID) + prep("rg_probka", ID, copies=2) + prep("rg_rels", ID) + prep("rg_shesternya_centr", FLIP) + prep("rg_shesternya_kraj_prav", ID) +   # промежуточные ×3 (1 запас),
     prep("rg_shesternya_kraj_lev", ID) + prep("rg_promezh", ID, copies=3) + prep("rg_telezhka", FLIP) + prep("kas2204_flanec", ID), "cool"),   # тележка, фланец
    ("107_kasseta_2204", p012_j,          # кассета под 2204 (kasseta/kasseta_2204.py) — БЕЗ поддержек (04.11): основание стоя (мосты ~30 мм), фланец, ножка с шестернёй
     prep("kas2204_osnovanie", ID) + prep("kas2204_flanec", ID) + prep("kas2204_nozhka_shesternya", FLIP, copies=2) +           # шестернёй на стол ×2;
     prep("kas_polzun_plita", FLIP) + prep("kas_polzun_greben", ID, copies=2) + prep("kas_telezhka_fdm", FLIP) +                # ползун: пластина вверх ногами + гребень ×2 (вклеить);
     prep("kas_plav_fdm", ID, copies=4) + prep("kas2204_upor", ID, copies=2) + prep("kas_podstavka", ID), "cool"),             # тележка, плавающие ×4, упор ×2, подставка
    ("106_kasseta_maket_motora", p012drum_j,  # кассета целиком + макет мотора (kasseta/fdm_kasseta.py, maket_motora.py): основание, ползун, тележка,
     prep("kas_osnovanie", ID) + prep("kas_polzun_fdm", FLIP) + prep("kas_telezhka_fdm", FLIP) + prep("kas_plav_fdm", ID, copies=4) +   # плавающие ×4 (2 запас),
     prep("kas_shesternya_motora", ID, copies=2) + prep("kas_upor", ID, copies=2) +                                                # шестерня мотора ×2, упоры;
     prep("kas_maket_korpus", ID) + prep("kas_maket_vystup", ID) + prep("kas_maket_os", ID, copies=2) + prep("kas_maket_ruchka", ID) +   # макет мотора:
     prep("kas_podstavka", ID), "cool"),                                                                                              # корпус, выступ, ось, ручка, подставка
    ("105_kasseta_proba", p012drum_j,     # кассета владельца (kasseta/fdm_kasseta.py): проба хода тележки без мотора; 0.12, поддержки только от стола
     prep("kas_osnovanie", ID) + prep("kas_polzun_fdm", FLIP) + prep("kas_telezhka_fdm", FLIP) + prep("kas_plav_fdm", ID, copies=4) +   # плавающие шестерни ×4 (2 запас)
     prep("kas_shesternya_motora", ID) + prep("kas_upor", ID, copies=2), "cool"),                                                  # шестерня мотора — на потом
    ("104_polosa_grifa", p020full_j,     # опыт «дно грифа в руках» (test_polosa_grifa.py, вики 20.8): полоса 2.5 × 295, 52 → 58, по диагонали
     prep("test_polosa_grifa", ID)),
    ("103_stend_gb1806", p020_j,          # стенд одного пальца под GB1806 (gitara_motor2.py): плита, рейка m1 на гребне, тележка-клетка стоя,
     prep("m2_osnova", ID) + prep("m2_telezhka", ID) + prep("m2_kryshka", FLIP) + prep("m2_shesternya", ID, copies=2) + prep("m2_lozhe", ID)),   # крышка крышей на стол, шестерня z14 (+ запас), ложе
    ("102_telezhka_shire", p020_j,        # стенд 101: только рама-тележка с полозьями по ширине коробки (±16.8 вместо ±12) — против перекоса, зазор вокруг рейки 1.5 (было 0.5)
     prep("m1_telezhka", ID)),
    ("101_motor_v_telezhke", p020_j,      # стенд одного пальца «мотор в тележке» (gitara_motor1.py) под гимбал 2204: плита с Т-рельсами и рейкой m1,
     prep("m1_osnova", ID) + prep("m1_telezhka", ID) + prep("m1_kryshka", FLIP) + prep("m1_shesternya", ID, copies=2) + prep("m1_lozhe", ID)),   # рама-клетка стоя, крышка на защёлках крышей на стол, шестерня z26 (+ запас), ложе
    ("100_maket_disk_u_telezhki", p020_j,  # макет «второй диск у тележки» (gitara_sparnik2.py), один мотор: дно, диск на мотор + ступица, второй диск с высоким пальцем,
     prep("spar2_base", ID) + prep("spar_disk_motor", ID) + prep("spar_stupica", ID) + prep("spar2_disk", ID) +   # планка без щели (+ запас), мостик с окном,
     prep("spar2_planka", ID, copies=2) + prep("spar2_most", ID) + prep("spar2_salazki", ID)),                      # салазки-тележка; всё без поддержек
    ("99_stend_sparnik", p020_j,           # стенд «спарник» (gitara_sparnik.py): дно 52×170, 2 диска R20 (мотор + свободный), ступица мотора, планка со щелью ×2 (1 запас)
     prep("spar_base", ID) + prep("spar_disk_motor", ID) + prep("spar_disk_svob", ID) + prep("spar_stupica", ID) + prep("spar_planka", ID, copies=2) +
     prep("spar_most", ID) + prep("spar_telezhka", FLIP)),   # мостик с поперечной прорезью, Т-тележка бортиками на стол (дно мостом), штырь вверх
    ("98_shatun_dyrki_menshe", p020_j,     # шатун стенда 95 с дырками 5.3 и 5.2 (было 5.5) — против люфта; какой сядет плотно, но крутится
     prep("mini2s_shatun_d53", ID) + prep("mini2s_shatun_d52", ID)),
    ("97_cilindr_r8_3", p020_j,            # цилиндр R8.3 × 3 с глухой дыркой Ø5 × 1.2 сверху (shaiba_8_3.py), дыркой вверх
     prep("cilindr_r8_3", ID)),
    ("95_stend_nema_sektor", p020_j,       # стенд с мотором, кривошип R14 качается сектором ±46° (gitara_mini2_sektor.py): дно, середина, палуба 170, плечо 36:18,
     prep("mini2s_base", ID) + prep("mini2s_mid", ID) + prep("mini2s_deck", ID) + prep("mini2s_arm", ID) +   # шатун 95, кривошип R14 (ступица как R10),
     prep("mini2s_shatun", ID) + prep("mini2s_lozhe", FLIP)),                                                 # ложе ±22 без полозьев (ведут бортики русла); проставка — со стенда 82
    ("96_krivoshyp_r14", p020sup_j,        # к столу 95: кривошип R14 (ступица Ø27 как у R10 + диск Ø35 выше проставки) — поддержка только от стола под кольцом диска
     prep("mini2s_crank", ID)),
    ("94_paluba_v2_dlinnoe_lozhe", p020_j,  # к стендам 90/93 вместо палубы и ложа стола 91: короткое ложе v3 проваливалось в прорезь —
     prep("mini1_deck_v2", ID) + prep("mini2_lozhe_v2", FLIP)),   # палуба v2 (северный бортик +17) + длинное ложе с длинными полозьями (штырь зажат по высоте), бортиками на стол
    ("93_stend_pribluda_shatun", p020_j,   # стенд «приблуда + шатун» (gitara_mini4.py): дно, шатун 110 (круглые дырки, стад вверх) + запас, плечо с круглой дыркой;
     prep("mini4_base", ID) + prep("mini4_shatun", ID, copies=2) + prep("mini4_arm", ID)),   # середина/палуба/ложе — стол 91, седло/палец — стол 90, приблуда — стол 89
    ("92_stend_shatun_100", p020_j,        # стенд v2 с длинным шатуном ~97 мм (gitara_mini2_dlinnyj.py): дно, середина, палуба 170 мм, плечо, шатун;
     prep("mini2d_base", ID) + prep("mini2d_mid", ID) + prep("mini2d_deck", ID) + prep("mini2d_arm", ID) +   # кривошип R10, проставка и ложе —
     prep("mini2d_shatun", ID)),                                                                               # со стенда 82/85 (есть у владельца)
    ("90_stend_pribluda", p020_j,          # стенд одного пальца на магнитной приблуде (gitara_mini3.py): дно + площадка приблуды одной деталью 56×214,
     prep("mini3_base", ID) + prep("mini3_lenta", ID) + prep("mini3_sedlo", ID) + prep("mini3_palec", ID, copies=2)),   # 09.10: седло пластиной на стол (вилки вверх, без поддержек), палец отдельно шляпкой на стол (2: запас)
    ("91_stend_pribluda_verh", p020_j,     # к столу 90, если стенд 81 не печатался: середина, палуба, плечо (от mini1), ложе v3 бортиками на стол
     prep("mini1_mid", ID) + prep("mini1_deck", ID) + prep("mini1_arm", ID) + prep("gs1_lozhe_v3", FLIP)),
    ("89_sterzhen_15", p020_j,             # настоящий стержень на дисках 15×5 + шайбы М5: стержень, гильза (трубка + 4 насадки + 1 запас), ложе, основа, ось намотки
     prep("s15_sterzhen", ID) + prep("s15_trubka", ID) + prep("s15_nasadka", ID, copies=5) + prep("s15_lozhe", ID) +
     prep("s15_osnova", ID) + prep("s15_os_namotki", ID)),
    ("88_gilza_sekcii", p012_j,            # только гильза из секций-стаканчиков: трубка со щёчкой + 4 насадки (щёчка + втулка), щёчкой на стол; дырка 7.5; ось для намотки
     prep("sz_gilza_trubka", ID) + prep("sz_gilza_nasadka", ID, copies=4) + prep("sz_os_namotki", ID)),
    ("77_lozhe_v2_plosk", p020_j,     # 4 плоских ложа под секцию-1 v2, бортиками на стол
     prep("gs1_cart_lozhe_v2_plosk", FLIP, copies=4)),
    ("76_lozhe_plosk_3", p020_j,           # ещё 3 плоских ложа к пробному: 2 обычных + крайнее (тележка 3)
     prep("gs1_cart_lozhe_plosk", FLIP, copies=2) + prep("gs1_cart_lozhe_plosk_kraj", FLIP)),
    # ---- СЕКЦИЯ-1 v2 (26.09.2026): тележки на шаге V позиции 26/25/24, у каждой своё русло
    ("73_sec1_v2_plity", p020_j,           # 4 плиты стопки (дно + 3 межэтажки)
     prep("gs1_p0_base_v2") + prep("gs1_p1_mid_v2") + prep("gs1_p2_mid_v2") + prep("gs1_p3_mid_v2")),
    ("74_sec1_v2_meh", p012_j,             # палуба + плечи + спицы + 4 тележки с ложем
     prep("gs1_p4_deck_v2") + prep("gs1_cart_lozhe_v2", ID, copies=4) +
     prep("gs1_arm0_v2") + prep("gs1_arm1_v2") + prep("gs1_arm2_v2") + prep("gs1_arm3_v2") +
     prep("gs1_spica0_v2") + prep("gs1_spica1_v2") + prep("gs1_spica2_v2") + prep("gs1_spica3_v2")),
    ("36_gitara_deka2", p020_j,            # ДЕКА-2 + ленты: сегменты и хвосты
     prep("gdk2_base") + prep("gdk_crank3") + prep("gdk_sleeve3") +
     prep("gdk_comb") + prep("gdk_ext", copies=8) +
     prep("gdk_tail0") + prep("gdk_tail1") + prep("gdk_tail2") + prep("gdk_tail3")),
    # ---- КОРПУС в настоящих размерах: дно 4 куска (тумбами вверх),
    # крышка 4 куска (печать ВВЕРХ НОГАМИ: лицо на столе, бортики вверх),
    # обечайка: 7 плоских лент 95x~209 (PETG, гнутся при сборке)
    ("37_korpus_dno_nw", p020_j, prep("gk_dno_nw", ID)),
    ("38_korpus_dno_ne", p020_j, prep("gk_dno_ne", ID)),
    ("39_korpus_dno_sw", p020_j, prep("gk_dno_sw", ID)),
    ("40_korpus_dno_se", p020_j, prep("gk_dno_se", ID)),
    ("41_korpus_top_wn", p020_j, prep("gk_top_wn", FLIP)),
    ("42_korpus_top_ws", p020_j, prep("gk_top_ws", FLIP)),
    ("43_korpus_top_e", p020_j, prep("gk_top_en", FLIP) + prep("gk_top_es", FLIP)),
    ("44_korpus_lenty_a", p020_j, sum([prep(f"gk_band{i}", ID) for i in (0, 1)], [])),
    ("45_korpus_lenty_b", p020_j, sum([prep(f"gk_band{i}", ID) for i in (2, 3)], [])),
    ("46_korpus_lenty_c", p020_j,
     sum([prep(f"gk_band{i}", ID) for i in (4, 5, 6)], [])),
    ("48_struna_test", p020_j,             # ТЕСТ-СТЕНД струны: плита + прижим +
     prep("gst_test_plate") + prep("gst_test_klamp") +   # струна лёжа + столбик +
     prep("gst_struna", LAYY) + prep("gst_stolb") +      # 4 гармошки (2 жёсткости)
     prep("gst_garm", copies=2) + prep("gst_garm_soft", copies=2)),
    ("49_struna_test2", p020_j,            # ТЕСТ v2 «как струна»: без потенца —
     prep("gst_test2_plate") + prep("gst_struna2", LAYY) +
     prep("gst_stolb") + prep("gst_skoba", LAY, copies=2) +  # Г-обойма (+запас)
     prep("gst_garm", copies=2) + prep("gst_garm_soft", copies=2) +  # пружины!
     prep("gst_nozhka", copies=4)),        # ножки: снизу место дюпон-разъёмам
    ("50_skoba6_test", p020_j,             # обойма с ХВОСТОМ (вынос магнита) +
     prep("gst_skoba6", ID, copies=2) +    # подставка платы: прикрутить к
     prep("gst_podstavka", ID)),           # текущему стенду 49 и проверить
    ("51_struny6_rama", p020_j,            # ШЕСТИСТРУНКА: рама v3 (финал)
     prep("gst_rama6", ID)),
    ("52_struny6_detali", p020_j,          # вся мелочь шестиструнки:
     prep("gst_struna2", LAYY, copies=6) +           # 6 струн лёжа
     prep("gst_stolb", copies=12) +                  # 12 столбиков
     prep("gst_garm", copies=14) +                   # 12 пружин + запас
     prep("gst_garm_soft", copies=4) +               # мягкие на подбор
     prep("gst_skoba", ID, copies=3) +               # обоймы центр (2+1)
     prep("gst_skoba6", ID, copies=5) +              # обоймы с хвостом (4+1)
     prep("gst_kryshka_mag", ID, copies=5) +         # крышечки магнитов
     prep("gst_kryshka_big", ID) +                   # общая крышка плат
     prep("gst_shayba", copies=6)),                  # проставки рамы
    ("54_garm_mid", p020_j,                # гармошки 0.7: чередование жёсткостей
     prep("gst_garm_mid", copies=5)),      # против звона соседних струн
    ("56_modul1", p020_j,                  # МОДУЛЬ-картридж струны на 49E:
     prep("gst_modul", ID) +               # планка со столбиками и гнездом
     prep("gst_palka07", ID) +             # + палка 0.7 + обойма магнита
     prep("gst_skoba", LAY)),              # НАПЕЧАТАН, работает = СТРУНА 3
    ("64_vstavki", p020_j,                 # вставки-фиксаторы проводов
     prep("gst_vstavka", ID, copies=8)),   # в прорези модулей (6 + запас)
    ("63_baza_elektro", p020_j,            # ОСНОВАНИЕ на 6 картриджей: гребёнка
     prep("gst_baza6", ID) +               # с балками и окном проводки,
     prep("gst_elektro", ID) +             # площадка ESP32 + клеммники,
     prep("gst_stoyka", copies=4)),        # 4 ножки Ø12
    ("62_moduli5_vse", p020_j,             # ВСЕ 5 оставшихся картриджей разом:
     prep("gst_modul", ID, copies=5) +     # модули 12x175 стоят рядом по X
     prep("gst_palka08", ID, copies=2) +   # струны 1,4
     prep("gst_palka06", ID, copies=2) +   # струны 2,5
     prep("gst_palka07", ID) +             # струна 6
     prep("gst_skoba", LAY, copies=5)),    # обоймы магнитов
    # ниже — те же картриджи по одному на стол (если печатать порознь);
    # жёсткости чередуются: струны 1,4 = 0.8 (3 риски), 2,5 = 0.6 (1), 6 = 0.7 (2)
    ("57_modul_str1", p020_j,
     prep("gst_modul", ID) + prep("gst_palka08", ID) + prep("gst_skoba", LAY)),
    ("58_modul_str2", p020_j,
     prep("gst_modul", ID) + prep("gst_palka06", ID) + prep("gst_skoba", LAY)),
    ("59_modul_str4", p020_j,
     prep("gst_modul", ID) + prep("gst_palka08", ID) + prep("gst_skoba", LAY)),
    ("60_modul_str5", p020_j,
     prep("gst_modul", ID) + prep("gst_palka06", ID) + prep("gst_skoba", LAY)),
    ("61_modul_str6", p020_j,
     prep("gst_modul", ID) + prep("gst_palka07", ID) + prep("gst_skoba", LAY)),
    ("55_palki6", p020_j,                  # ПАЛКИ-моноблоки на все 6 струн:
     prep("gst_palka08", ID, copies=2) +   # 3 риски - струны 1,4
     prep("gst_palka06", ID, copies=2) +   # 1 риска - струны 2,5
     prep("gst_palka07", ID, copies=2)),   # 2 риски - струны 3,6
    ("53_cell_test", p020_j,               # тест-ячейка платы AS5600: карман,
     prep("gst_test_cell", ID)),           # посадка платы: ПРОВЕРЕН 02.08
    ("17_liners", p012fin_j,               # вкладыши: A/B зеркальные, с башмаком —
     sum([prep(f"liner_f{i}_v1") for i in range(1, 5)], []) +       # печать КАК ЕСТЬ
     sum([prep(f"liner_b{i}_v1") for i in range(1, 5)], []), "cool"),
    ("18_etazh1_test", p012fin_j,          # ЭТАЖ 1 руками: слой + тележка + оба
     prep("neckL1_v9") + prep("cart_body_v9") +                    # плавника (A и B),
     prep("fin_f1_v9", LAY) + prep("fin_b1_v1", LAY) +             # оба вкладыша,
     prep("liner_f1_v1") + prep("liner_b1_v1") +                   # 2 угловых ролика
     prep("roller_corner_v9", copies=2), "cool"),
    ("13_keylock", p012fin_j,                     # тест поворотного ключа (идея юзера)
     prep("keylock_plate_v3") + prep("keylock_key_v2", copies=2) + prep("toggle_peg_v1", copies=2), "cool"),
    ("10_kalibr_kupony", p012fin_j,
     sum([prep(f"coupon_spline_{i}") for i in range(1, 5)], []) +
     sum([prep(f"coupon_pilot_{i}") for i in range(1, 4)], []), "cool"),
]

# ---------- сборка 3mf ----------
ONLY = sys.argv[1:]          # python make_3mf.py 31 32  -> только эти столы
for plate in plates:
    name, proc_j, stls = plate[0], plate[1], plate[2]
    if ONLY and not any(name.startswith(o) for o in ONLY):
        continue
    fj = fila_cool_j if "cool" in plate[3:] else fila_j
    out = os.path.join(OUT, name + ".3mf")
    if os.path.exists(out):
        os.remove(out)
    cmd = [EXE,
           "--load-settings", f"{machine_j};{proc_j}",
           "--load-filaments", fj,
           "--arrange", "0" if "grid" in plate[3:] else "1",
           "--export-3mf", out] + stls
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    ok = os.path.exists(out)
    print(f"{name}: exit={r.returncode} file={'OK' if ok else 'НЕТ!'} ({len(stls)} дет.)")
    if not ok:                                   # почему не собрался — хвост вывода слайсера
        print(*(r.stdout + r.stderr).strip().splitlines()[-8:], sep="\n")

print("done")
