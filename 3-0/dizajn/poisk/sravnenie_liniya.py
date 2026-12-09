# -*- coding: utf-8 -*-
"""Листы сравнения дизайна «Линия», вид «как на стойке». Запуск: python sravnenie_liniya.py"""
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, "img")
F = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 40); FS = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 27); BG = (18, 18, 20)


def list_(V, name, k=0.6):
    ims = []
    for f, t, s in V:
        im = Image.open(os.path.join(I, "l_2_plakat_%s.png" % f)).convert("RGB"); r = Image.new("RGB", (im.width, im.height + 110), BG); r.paste(im, (0, 110)); d = ImageDraw.Draw(r)
        d.text((24, 8), t, font=F, fill=(235, 235, 235)); d.text((24, 62), s, font=FS, fill=(170, 170, 175)); ims.append(r)
    s = Image.new("RGB", (sum(i.width for i in ims) + 12 * (len(ims) - 1), ims[0].height), BG); x = 0
    for i in ims: s.paste(i, (x, 0)); x += i.width + 12
    s.resize((int(s.width * k), int(s.height * k)), Image.LANCZOS).save(os.path.join(I, name))


list_((("shchit", "«Щит»", "симметричный, острый хвост"), ("fara", "«Фара»", "с одной стороны острый рог"), ("mashina", "«Машина»", "клин со «стеклом кабины»")), "liniya_siluety.png")
list_((("klin_temnyj", "«Фара без острия»", "по твоей обводке: рог и тупой низ"), ("klin", "то же, белый", ""), ("klin2_temnyj", "«Клин»", "бока расходятся к хвосту, углы срезаны"), ("klin2", "то же, белый", "")), "liniya_itog.png", 0.55)
print("готово: liniya_siluety.png, liniya_itog.png")
