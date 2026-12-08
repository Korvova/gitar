# -*- coding: utf-8 -*-
"""Кадры движения блока (img/b_kadry/k*.png — их пишет blender_blok_stoja.py -- render) → GIF для вики.
Запуск: python blok_gif.py  →  wiki/img/lenta_kanat_blok_stoja_dvizhenie.gif (40 кадров, цикл 4 с; пустой фон обрезан)."""
import glob, os
from PIL import Image, ImageChops

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(H, "..", "..", "..", "wiki", "img", "lenta_kanat_blok_stoja_dvizhenie.gif"))
fr = sorted(glob.glob(os.path.join(H, "img", "b_kadry", "k*.png")))
assert fr, "нет кадров: сначала blender -b --factory-startup -P blender_blok_stoja.py -- render"
ims = [Image.open(f).convert("RGB").resize((640, 400), Image.LANCZOS) for f in fr]
fon = Image.new("RGB", ims[0].size, ims[0].getpixel((2, 2))); box = None  # обрезка пустого фона: общая рамка по всем кадрам + поля 10
for im in ims:
    b = ImageChops.difference(im, fon).convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
    box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
box = (max(0, box[0] - 10), max(0, box[1] - 10), min(640, box[2] + 10), min(400, box[3] + 10)); ims = [im.crop(box) for im in ims]
w, h = ims[0].size
obr = Image.new("RGB", (w * 4, h))                                        # общая палитра по четырём кадрам, чтобы цвета не мигали
for i, im in enumerate(ims[::max(1, len(ims) // 4)][:4]): obr.paste(im, (w * i, 0))
pal = obr.quantize(255, method=Image.Quantize.MEDIANCUT, kmeans=3)
kadry = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in ims]
kadry[0].save(OUT, save_all=True, append_images=kadry[1:], duration=100, loop=0, optimize=False)
print("готово: %d кадров %d × %d → %s, %.0f кБ" % (len(kadry), w, h, OUT, os.path.getsize(OUT) / 1024))
