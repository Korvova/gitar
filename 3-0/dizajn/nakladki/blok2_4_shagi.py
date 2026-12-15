# -*- coding: utf-8 -*-
# Лист «сборка блока на две тележки по шагам»: девять кадров img/blok2_shag_N.png (blok2_2_blender.py) с подписями → img/blok2_sborka_shagi.png.
# Запуск: python blok2_4_shagi.py
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img")
SHAGI = ["Основание: пол и два держателя кнопок — одна деталь", "Кнопки — ножками в стенки держателей, ножки отогнуть, провода припаять", "Столбики — винтами снизу; ролики — на трубки задних столбиков",
         "Моторы на салазках: вал мотора Б — сквозь столбики и ролик; венцы на валы, по одному винту", "Ленты — вокруг венца и ролика; концы положить на передние столбики",
         "Боковины — с боков, по два потайных винта вровень; щёчки с дырками — вверх", "Тележку надеть на доску с торца, планку — в карман; доску опустить СВЕРХУ между щёчками на опоры",
         "Болты М2 — с боков в торцы балки, до упора: головки прячутся в щёчки и крутятся в них", "Винт тележки — сверху: отвести тележку к краю, где под лентой столбик"]
def shrift(r):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, r)
    return ImageFont.load_default()
W1, H1, POD, RYAD = 800, 512, 62, 3; lst = Image.new("RGB", (W1 * RYAD, (H1 + POD) * ((len(SHAGI) + RYAD - 1) // RYAD) + 70), (245, 245, 247)); d = ImageDraw.Draw(lst); f1, f2 = shrift(21), shrift(34)
d.text((24, 14), "Блок на две тележки: сборка по шагам (всё ставится сверху или сбоку, пинцет не нужен)", font=f2, fill=(20, 20, 24))
for i, t in enumerate(SHAGI):
    im = Image.open(os.path.join(IMG, "blok2_shag_%d.png" % (i + 1))).convert("RGB").resize((W1, H1), Image.LANCZOS); x, y = (i % RYAD) * W1, 70 + (i // RYAD) * (H1 + POD); lst.paste(im, (x, y)); slova = t.split(" "); stroki = [""]
    for s in slova:
        if d.textlength(stroki[-1] + " " + s, font=f1) > W1 - 70: stroki.append(s)
        else: stroki[-1] = (stroki[-1] + " " + s).strip()
    d.ellipse((x + 10, y + H1 + 10, x + 48, y + H1 + 48), fill=(40, 110, 200)); d.text((x + 22 - (5 if i < 9 else 9), y + H1 + 12), str(i + 1), font=f1, fill=(255, 255, 255))
    for k, s in enumerate(stroki[:2]): d.text((x + 58, y + H1 + 6 + k * 26), s, font=f1, fill=(20, 20, 24))
lst.save(os.path.join(IMG, "blok2_sborka_shagi.png")); print("лист: img/blok2_sborka_shagi.png", lst.size)
