# -*- coding: utf-8 -*-
r"""Ролик «как нажимается кнопка»: берёт кадры от blender_knopka_centr.py (img/gif_raw, вид вдоль доски) и собирает img/nazhatie.gif с подписями.
Концепт 5, доска-клавиша с палкой. Размеры хода настоящие: тележка садится на доску (0,25 мм), доска поворачивается на заднем ребре на 2,1°,
низ палки уходит назад и вдавливает шток кнопки на 0,2 мм.
Запуск: ..\..\..\2-0\.venv-b123d\Scripts\python gif_nazhatie.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "img", "gif_raw")
J = json.load(open(os.path.join(D, "gif.json"), encoding="utf-8"))
F = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 19); FB = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 24); FK = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 25)
TOP, BOT, BG, INK, RED = 46, 58, (237, 240, 245), (25, 28, 35), (200, 30, 30)
MESTA = {"тележка": (750, 150), "доска-клавиша": (40, 120), "опора: на ней доска качается": (15, 225), "палка": (150, 318), "кнопка": (110, 425), "плата кнопки": (40, 505),
         "лента": (680, 470)}                    # где стоят подписи на кадре


def faza(f):
    if f <= 8: return "1. Палец опускается на тележку", INK
    if f <= 14: return "2. Тележка садится на доску (зазор 0,25 мм)", INK
    if f <= 24: return "3. Доска качается на заднем ребре, палка идёт назад и давит на кнопку", INK
    if f <= 33: return "ЩЁЛК — кнопка нажата (ход штока 0,2 мм)", RED
    if f <= 41: return "4. Палец отпускает — кнопка сама возвращает доску", INK
    return "", INK


kadry = []
for f in range(1, J["frames"] + 1):
    raw = Image.open(os.path.join(D, "f%03d.png" % f)).convert("RGB"); W, Hh = raw.size
    im = Image.new("RGB", (W, Hh + TOP + BOT), BG); im.paste(raw, (0, TOP)); d = ImageDraw.Draw(im)
    d.text((W / 2, TOP / 2), "Доска-клавиша с палкой: вид вдоль доски, размеры хода настоящие", font=FB, fill=INK, anchor="mm")
    for text, px, py in J["labels"]:
        if text not in MESTA: continue
        tx, ty = MESTA[text]; ty += TOP; w = d.textlength(text, font=F)
        d.line([(px, py + TOP), (tx + w / 2, ty + 12)], fill=RED, width=1); d.ellipse([px - 3, py + TOP - 3, px + 3, py + TOP + 3], fill=RED)
        d.rounded_rectangle([tx - 6, ty - 3, tx + w + 6, ty + 25], 5, fill=(255, 255, 255), outline=(150, 150, 150)); d.text((tx, ty), text, font=F, fill=INK)
    t, c = faza(f); d.text((W / 2, TOP + Hh + BOT / 2), t, font=FK, fill=c, anchor="mm")
    kadry.append(im.quantize(colors=64, method=Image.Quantize.MEDIANCUT))
dl = [70] * len(kadry)
for f in (8, 14): dl[f - 1] = 500                # задержаться на «коснулся» и «сел на доску»
dl[24 - 1] = 300; dl[29 - 1] = 1200; dl[41 - 1] = 400; dl[-1] = 800
p = os.path.join(H, "img", "nazhatie.gif"); kadry[0].save(p, save_all=True, append_images=kadry[1:], duration=dl, loop=0, optimize=False)
for f, n in ((8, "n1_kasanie"), (29, "n2_nazhato")): kadry[f - 1].convert("RGB").save(os.path.join(H, "img", n + ".png"))
print("ролик %d кадров, %.0f КБ" % (len(kadry), os.path.getsize(p) / 1024))
