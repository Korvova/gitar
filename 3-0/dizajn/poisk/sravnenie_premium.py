# -*- coding: utf-8 -*-
"""Листы сравнения «итогового вида» трёх вариантов: гитары, поезда крупно, профиль, вид сверху, вид снизу. Запуск: python sravnenie_premium.py"""
import os
from PIL import Image, ImageDraw, ImageFont

H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, "img")
F = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 44); FS = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 30)
V = ((1, "Вариант 1 · моторы вдоль грифа", "ровная площадка 27 мм; у моторов шире грифа — 66 мм"),
     (2, "Вариант 2 · плашмя, моторы стоя", "под пальцами 22 мм; по краям «гири» 48 мм"),
     (3, "Вариант 3 · моторы снизу", "сверху ровно 22 мм, по ширине грифа; блоки снизу — планки для руки"))
BG = (18, 18, 20)


def kadr(n, vid, box=None):
    im = Image.open(os.path.join(I, "p_%d_%s.png" % (n, vid))).convert("RGB"); return im.crop(box) if box else im


def shapka(im, title, sub):
    r = Image.new("RGB", (im.width, im.height + 118), BG); r.paste(im, (0, 118)); d = ImageDraw.Draw(r)
    d.text((28, 8), title, font=F, fill=(235, 235, 235)); d.text((28, 66), sub, font=FS, fill=(170, 170, 175)); return r


def ryadom(ims, name, k):
    s = Image.new("RGB", (sum(i.width for i in ims) + 14 * (len(ims) - 1), max(i.height for i in ims)), BG); x = 0
    for i in ims: s.paste(i, (x, 0)); x += i.width + 14
    s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS).save(os.path.join(I, name))


def stopkoj(ims, name, k):
    s = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims) + 14 * (len(ims) - 1)), BG); y = 0
    for i in ims: s.paste(i, (0, y)); y += i.height + 14
    s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS).save(os.path.join(I, name))


ryadom([shapka(kadr(n, "gitara", (150, 0, 1450, 1000)), t, s) for n, t, s in V], "premium_1_gitary.png", 0.5)
ryadom([shapka(kadr(n, "poezd", (150, 0, 1450, 1000)), t, s) for n, t, s in V], "premium_2_poezda.png", 0.5)
stopkoj([shapka(kadr(n, "sboku", (0, 200, 1600, 720)), t, s) for n, t, s in V], "premium_3_profil.png", 0.7)
stopkoj([shapka(kadr(n, "sverhu", (0, 260, 1600, 740)), t, s) for n, t, s in V], "premium_4_sverhu.png", 0.7)
ryadom([shapka(kadr(n, "snizu", (150, 0, 1450, 1000)), t, s) for n, t, s in V], "premium_5_snizu.png", 0.5)
print("готово: premium_1…5")
