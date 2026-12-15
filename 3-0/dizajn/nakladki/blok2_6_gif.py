# -*- coding: utf-8 -*-
# АНИМАЦИЯ «КАК СТАВИТСЯ ДОСКА» (15.12.2026, вопрос владельца: «как она войдёт?»): доска 2 с тележкой опускается сверху между щёчками, с боков —
# болты, сверху винт тележки, потом два щелчка. Сцену blok2_dlya_sborki*.blend только читает: сама сцена остаётся без ключей анимации.
# Запуск: blender -b <сцена.blend> -P blok2_6_gif.py -- <эта папка>      потом: python blok2_6_gif.py   (сборка gif: img/blok2_kak_stavitsya.gif)
import os, sys, json, math
KADRY = [("Доску с тележкой и планкой опускаем сверху, между щёчками", 22), ("С боков — болты М2 в торцы доски, головки прячутся в щёчках", 20), ("Сверху — винт тележки в ушко ленты", 14), ("Щёлк: доска качается на болтах", 28)]
try: import bpy
except ImportError: bpy = None
if bpy:
    from mathutils import Matrix, Vector
    H = sys.argv[sys.argv.index("--") + 1]; OUT = os.path.join(H, "anim_kadry_blok2"); os.makedirs(OUT, exist_ok=True); P = json.load(open(os.path.join(H, "stl_blok2", "param.json"), encoding="utf-8"))
    for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 600, 100; sc.camera = bpy.data.objects["Камера: как ставится доска"]
    sc.camera.data.ortho_scale = 92.0; sc.camera.location += Vector((0.0, 0.0, -3.0))
    O = [o for o in bpy.data.objects if o.type == 'MESH']; doska = [o for o in O if o.name.startswith(("[2] Доска", "[2] Тележка", "[2] Планка"))]; vint = [o for o in O if o.name.startswith("[2] Винт тележки")]
    bolty = [(o, -1 if o.name.endswith("слева") else 1, o.name.startswith("[2] Болт")) for o in O if o.name.startswith("[2] Болт")]; shtok = [o for o in O if o.name.startswith("[2] Шток")]
    kach = [o for o in doska if not o.name.startswith("[2] Планка")] + [o for o, _, _ in bolty]; os_ = Vector((0.0, 14.0 - P["Y_OS"], P["Z_OS"]))
    plavno = lambda t: t * t * (3 - 2 * t); n = 0
    def kadr(d, b, v, th):
        """d — сколько осталось опустить доску (мм), b — сколько осталось вдвинуть болты, v — винту, th — поворот доски от покоя (рад, + передним краем вниз)"""
        global n
        for o in doska: o.location = (0, 0, d)
        for o in vint: o.location = (0, 0, v); o.hide_render = v > 26
        for o, s, bolt in bolty: o.location = (s * (b + (b / 18.0 * 5.0 if bolt else 0.0)), 0, 0); o.hide_render = b > 18
        R = Matrix.Rotation(th, 3, 'X')                                                                      # у дорожки 2 перёд смотрит в −y: поворот вокруг +x опускает перёд
        if d == 0 and b == 0:
            for o in kach: c = Vector(o.delta_location) - os_; o.rotation_euler = (th, 0, 0); o.location = R @ c - c
        for o in shtok: o.location = (0, P["PLECHO"] * math.sin(th), 0)
        r.filepath = os.path.join(OUT, "k%03d.png" % n); bpy.ops.render.render(write_still=True); n += 1
    for i in range(KADRY[0][1]): kadr(17.0 * (1 - plavno(min(1.0, i / (KADRY[0][1] - 4)))), 99, 99, 0.0)
    for i in range(KADRY[1][1]): kadr(0.0, 18.0 * (1 - plavno(min(1.0, i / (KADRY[1][1] - 4)))), 99, 0.0)
    for i in range(KADRY[2][1]): kadr(0.0, 0.0, 24.0 * (1 - plavno(min(1.0, i / (KADRY[2][1] - 4)))), 0.0)
    for i in range(KADRY[3][1]): kadr(0.0, 0.0, 0.0, P["TH_M"] * max(0.0, math.sin(2 * math.pi * i / 14.0)))
    print("КАДРОВ", n)
else:
    from PIL import Image, ImageDraw, ImageFont
    H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "anim_kadry_blok2"); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 25); ks = []; n = 0
    for j, (tekst, kol) in enumerate(KADRY):
        for i in range(kol):
            im = Image.open(os.path.join(OUT, "k%03d.png" % n)).convert("RGB"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 960, 46), fill=(244, 244, 247)); d.ellipse((10, 7, 42, 39), fill=(40, 110, 200)); d.text((20, 5), str(j + 1), font=f, fill=(255, 255, 255)); d.text((54, 4), tekst, font=f, fill=(20, 20, 24)); ks.append(im); n += 1
    mon = Image.new("RGB", (960 * 2, 600 * 2)); [mon.paste(ks[k], ((i % 2) * 960, (i // 2) * 600)) for i, k in enumerate((0, 12, 30, 48))]; pal = mon.quantize(255); ks = [k.quantize(palette=pal, dither=Image.Dither.NONE) for k in ks]; dl = []
    for j, (_, kol) in enumerate(KADRY): dl += [90] * (kol - 1) + [700 if j < 3 else 300]
    ks[0].save(os.path.join(H, "img", "blok2_kak_stavitsya.gif"), save_all=True, append_images=ks[1:], duration=dl, loop=0, optimize=True); print("gif: %.1f МБ, кадров %d" % (os.path.getsize(os.path.join(H, "img", "blok2_kak_stavitsya.gif")) / 1e6, len(ks)))
