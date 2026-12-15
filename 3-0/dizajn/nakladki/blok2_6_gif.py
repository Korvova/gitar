# -*- coding: utf-8 -*-
# АНИМАЦИЯ «КАК СТАВИТСЯ ДОСКА» (15.12.2026, вопрос владельца: «как она войдёт?»): доски с тележками кладутся сверху на опоры, с боков приставляются
# боковины — дырками на кончики досок, потом винты боковин и винты тележек, в конце два щелчка. Сцену blok2_dlya_sborki*.blend только читает: сама сцена
# остаётся без ключей анимации.
# Запуск: blender -b <сцена.blend> -P blok2_6_gif.py -- <эта папка>      потом: python blok2_6_gif.py   (сборка gif: img/blok2_kak_stavitsya.gif)
import os, sys, json, math
KADRY = [("Доски с тележками кладём сверху на опоры — стоят сами", 26), ("Боковины приставляем с боков: дырками на кончики досок", 24), ("По два потайных винта в каждую боковину", 14), ("Сверху — винты тележек в ушки лент", 14), ("Щёлк: доска качается на своих кончиках", 28)]
try: import bpy
except ImportError: bpy = None
if bpy:
    from mathutils import Matrix, Vector
    H = sys.argv[sys.argv.index("--") + 1]; OUT = os.path.join(H, "anim_kadry_blok2"); os.makedirs(OUT, exist_ok=True); P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
    for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 600, 100; sc.camera = bpy.data.objects["Камера: как ставится доска"]; sc.camera.location += Vector((0.0, 0.0, 8.0)); sc.camera.data.ortho_scale = 110.0
    O = [o for o in bpy.data.objects if o.type == 'MESH']; nach = lambda *n: [o for o in O if o.name.startswith(n)]
    doski = {u: nach("[%s] Доска" % u, "[%s] Тележка" % u, "[%s] Планка" % u) for u in "12"}; vinty = nach("[1] Винт тележки", "[2] Винт тележки"); bok = [(o, -1 if "лев" in o.name else 1) for o in nach("Боковина")]; vb = [(o, -1 if "лев" in o.name else 1) for o in nach("Винты боковины")]
    kach = [o for o in doski["2"] if not o.name.startswith("[2] Планка")]; shtok = nach("[2] Шток"); os_ = Vector((0.0, 14.0 - P["Y_OS"], P["Z_OS"])); n = 0
    def pl(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
    def kadr(d1, d2, b, w, v, th):
        """сколько осталось: d1, d2 — опустить доски (мм), b — придвинуть боковины, w — их винты, v — винты тележек; th — поворот доски 2 от покоя (рад, + передним краем вниз)"""
        global n
        for u, d in (("1", d1), ("2", d2)):
            for o in doski[u]: o.location = (0, 0, d)
        for o, s in bok: o.location = (s * b, 0, 0); o.hide_render = b > 90
        for o, s in vb: o.location = (s * w, 0, 0); o.hide_render = w > 90
        for o in vinty: o.location = (0, 0, v); o.hide_render = v > 90
        if th or (d2 == 0 and v == 0):
            R = Matrix.Rotation(th, 3, 'X')                                                                  # у дорожки 2 перёд смотрит в −y: поворот вокруг +x опускает перёд
            for o in kach: c = Vector(o.delta_location) - os_; o.rotation_euler = (th, 0, 0); o.location = R @ c - c
        for o in shtok: o.location = (0, P["PLECHO"] * math.sin(th), 0)
        r.filepath = os.path.join(OUT, "k%03d.png" % n); bpy.ops.render.render(write_still=True); n += 1
    K = [k for _, k in KADRY]
    for i in range(K[0]): kadr(19.0 * (1 - pl(i / 12)), 19.0 * (1 - pl((i - 8) / 13)), 99, 99, 99, 0.0)
    for i in range(K[1]): kadr(0, 0, 20.0 * (1 - pl(i / (K[1] - 4))), 99, 99, 0.0)
    for i in range(K[2]): kadr(0, 0, 0, 14.0 * (1 - pl(i / (K[2] - 4))), 99, 0.0)
    for i in range(K[3]): kadr(0, 0, 0, 0, 22.0 * (1 - pl(i / (K[3] - 4))), 0.0)
    for i in range(K[4]): kadr(0, 0, 0, 0, 0, P["TH_M"] * max(0.0, math.sin(2 * math.pi * i / 14.0)))
    print("КАДРОВ", n)
else:
    from PIL import Image, ImageDraw, ImageFont
    H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "anim_kadry_blok2"); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 25); ks = []; n = 0; dl = []
    for j, (tekst, kol) in enumerate(KADRY):
        for i in range(kol):
            im = Image.open(os.path.join(OUT, "k%03d.png" % n)).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 960, 46), fill=(244, 244, 247)); d.ellipse((10, 7, 42, 39), fill=(40, 110, 200))
            d.text((20, 5), str(j + 1), font=f, fill=(255, 255, 255)); d.text((54, 4), tekst, font=f, fill=(20, 20, 24)); ks.append(im); n += 1
        dl += [90] * (kol - 1) + [700 if j < len(KADRY) - 1 else 300]
    mon = Image.new("RGB", (960 * 2, 600 * 2)); [mon.paste(ks[k], ((i % 2) * 960, (i // 2) * 600)) for i, k in enumerate((0, 12, 40, n - 1))]; pal = mon.quantize(255); ks = [k.quantize(palette=pal, dither=Image.Dither.NONE) for k in ks]
    ks[0].save(os.path.join(H, "img", "blok2_kak_stavitsya.gif"), save_all=True, append_images=ks[1:], duration=dl, loop=0, optimize=True); print("gif: %.1f МБ, кадров %d" % (os.path.getsize(os.path.join(H, "img", "blok2_kak_stavitsya.gif")) / 1e6, len(ks)))
