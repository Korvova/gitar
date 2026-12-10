# -*- coding: utf-8 -*-
# Схема для обсуждения (10.12.2026): как разделить деку на накладки вокруг короба. Рисуется поверх вида деки спереди.
# Запуск: python shema_nakladok.py   →  img/deka_nakladki_shema.png
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); SRC = "d_8_deka_speredi_monolit_tolst_simm_v3.png"
K, CY = 1467 / 440.0, 675.0                                                   # пикселей на мм; середина кадра по y (мм)
def f(sz, bold=False): return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", sz)
im = Image.open(os.path.join(IMG, SRC)).convert("RGBA"); W, Hh = im.size; P = lambda x, y: (W / 2 - x * K, Hh / 2 + (y - CY) * K)     # на картинке вправо — к −x
vst = [(-29, 470), (-35.6, 484), (-35.6, 573), (-53.4, 603), (-53.4, 745), (-42, 830), (-50, 876)]; vst = vst + [(-x, y) for x, y in vst[::-1]]
m_vst = Image.new("L", im.size, 0); ImageDraw.Draw(m_vst).polygon([P(x, y) for x, y in vst], fill=255); sil = im.getchannel("A").point(lambda v: 255 if v > 128 else 0)
m_lev = Image.new("L", im.size, 0); ImageDraw.Draw(m_lev).rectangle([0, 0, W / 2, Hh], fill=255)
from PIL import ImageChops
kr = ImageChops.subtract(sil, m_vst); kr_l = ImageChops.multiply(kr, m_lev); kr_p = ImageChops.subtract(kr, m_lev); vs = ImageChops.multiply(sil, m_vst)
fon = Image.new("RGBA", (W + 760, Hh + 90), (26, 27, 31, 255)); fon.paste(im, (20, 80), im)
for mask, col in ((vs, (70, 150, 255)), (kr_l, (255, 150, 60)), (kr_p, (90, 210, 120))):
    sl = Image.new("RGBA", im.size, col + (0,)); sl.putalpha(mask.point(lambda v: 95 if v else 0)); fon.alpha_composite(sl, (20, 80))
d = ImageDraw.Draw(fon); ox, oy = 20, 80
a, b = P(72.5, 516), P(-72.5, 865); x0, y0, x1, y1 = a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy
for t in range(int(x0), int(x1), 22): d.line([(t, y0), (min(t + 12, x1), y0)], fill=(255, 255, 255), width=3); d.line([(t, y1), (min(t + 12, x1), y1)], fill=(255, 255, 255), width=3)
for t in range(int(y0), int(y1), 22): d.line([(x0, t), (x0, min(t + 12, y1))], fill=(255, 255, 255), width=3); d.line([(x1, t), (x1, min(t + 12, y1))], fill=(255, 255, 255), width=3)
d.text((20, 18), "Как разделить деку на накладки вокруг короба — предложение для обсуждения", fill=(240, 240, 240), font=f(30, True))
tx = W + 50; y = 130
for col, zag, txt in (((255, 255, 255), "Короб 145 × 350 × 44 (пунктир)", "Несущая часть: в нём механика толкателя,\nэлектроника, узел струн. К нему крепится гриф.\nПростая коробка с точными размерами — её\nделаем во FreeCAD."),
                      ((70, 150, 255), "1. «Дорога» — верхняя плита", "Плоская вставка со струнами правой руки.\nЛежит прямо на коробе и служит его крышкой:\nсняли — и доступ ко всей начинке."),
                      ((255, 150, 60), "2. Крыло левое", "Лепная оболочка 2,5–3 мм: верх, бок и скос\nк тылу одним куском. Крепится к стенке\nкороба винтами изнутри."),
                      ((90, 210, 120), "3. Крыло правое", "Зеркальная деталь. На ней кнопки и гнездо.\nКрылья сходятся у грифа и у хвоста,\nстык прячется под плитой «дороги»."),
                      ((200, 200, 205), "4. Тыл", "Низ короба и есть тыльная плита — отдельная\nнакладка не нужна, крылья заходят на неё\nскосом.")):
    d.rectangle([tx, y + 6, tx + 26, y + 32], fill=col); d.text((tx + 40, y), zag, fill=(240, 240, 240), font=f(26, True)); d.multiline_text((tx + 40, y + 40), txt, fill=(190, 194, 200), font=f(21), spacing=6); y += 250
fon.convert("RGB").save(os.path.join(IMG, "deka_nakladki_shema.png")); print("deka_nakladki_shema.png", fon.size)
