# -*- coding: utf-8 -*-
# Листы по дизайну «Бронза»: пять видов модели (как лист-образец) и сравнение «образец — модель».
# Запуск: python sravnenie_bronza.py   →  img/bronza_vidy.png, img/bronza_vidy_chernyj.png, img/bronza_sravnenie.png, img/bronza_kontur.png
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); REF = os.path.join(H, "..", "ref")
BG = (52, 56, 60)


def f(sz, bold=False): return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", sz)


def kadr(n): return Image.open(os.path.join(IMG, n + ".png")).convert("RGBA")


def obrez(im, pad=10):
    bb = im.getchannel("A").getbbox(); return im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad))) if bb else im


def vidy(suf, zagolovok, out):
    """пять видов в одном масштабе: спереди, сзади, два сбоку, с хвоста"""
    PXMM = 1700 / 1010.0; PXMM_T = 900 / 330.0; k = 1.0
    im = [obrez(kadr(n + suf)) for n in ("b_3_speredi", "b_4_szadi", "b_5_sboku_guba", "b_6_sboku_knopki")]
    t = obrez(kadr("b_7_hvost" + suf)); t = t.resize((int(t.size[0] * PXMM / PXMM_T), int(t.size[1] * PXMM / PXMM_T)), Image.LANCZOS)
    podp = ("спереди", "сзади", "сбоку: губа", "сбоку: кнопки", "с хвоста")
    zaz = 90; W = sum(i.size[0] for i in im) + t.size[0] + zaz * 6; Hh = max(i.size[1] for i in im) + 190
    sh = Image.new("RGB", (W, Hh), BG); d = ImageDraw.Draw(sh); d.text((zaz, 24), zagolovok, fill=(235, 235, 235), font=f(34, True)); x = zaz
    for i, p in zip(im + [t], podp):
        y = 110 + (Hh - 190 - i.size[1]) // 2; sh.paste(i, (x, y), i); d.multiline_text((x + i.size[0] // 2, Hh - 52), p, fill=(190, 194, 198), font=f(22), anchor="mm", align="center"); x += i.size[0] + zaz
    sh.save(os.path.join(IMG, out)); print(out, sh.size)


def para(d, sh, x, y, w, h, im, podp):
    k = min(w / im.size[0], h / im.size[1]); im = im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS)
    sh.paste(im, (x + (w - im.size[0]) // 2, y + (h - im.size[1]) // 2)); d.text((x + 14, y + 10), podp, fill=(255, 255, 255), font=f(24, True), stroke_width=3, stroke_fill=(0, 0, 0))


def sravnenie():
    """образец слева, модель справа: два ракурса и вид корпуса спереди"""
    r1 = Image.open(os.path.join(REF, "obrazec_1.png")).convert("RGB"); r2 = Image.open(os.path.join(REF, "obrazec_2.png")).convert("RGB")
    m1 = Image.open(os.path.join(IMG, "b_1_kak_na_kartinke.png")).convert("RGB"); m2 = Image.open(os.path.join(IMG, "b_2_kak_na_kartinke.png")).convert("RGB")
    r4 = Image.open(os.path.join(REF, "obrazec_4_pyat_vidov.png")).convert("RGB").crop((40, 370, 330, 753)).resize((1160, 1532), Image.LANCZOS)
    m8 = Image.new("RGB", (1160, 1532), (56, 60, 63)); k8 = kadr("b_8_korpus_sverhu"); m8.paste(k8, (0, 0), k8)
    W, zaz = 2400, 16; cw = (W - zaz * 3) // 2; h1, h2, h3 = 700, 780, 1100
    sh = Image.new("RGB", (W, 70 + h1 + h2 + h3 + zaz * 4), (14, 14, 15)); d = ImageDraw.Draw(sh)
    d.text((zaz, 14), "Слева — твоя картинка, справа — модель в Blender", fill=(235, 235, 235), font=f(32, True)); y = 70
    for a, b, h in ((r2, m2, h1), (r1, m1, h2), (r4, m8, h3)):
        para(d, sh, zaz, y, cw, h, a, "образец"); para(d, sh, zaz * 2 + cw, y, cw, h, b, "модель"); y += h + zaz
    sh.save(os.path.join(IMG, "bronza_sravnenie.png")); print("bronza_sravnenie.png", sh.size)
    # проверка контура: модель полупрозрачно поверх образца
    r = ImageEnhance.Brightness(r4).enhance(1.5); nal = Image.blend(r, m8, 0.5); nal.save(os.path.join(IMG, "bronza_kontur.png")); print("bronza_kontur.png", nal.size)


if __name__ == "__main__":
    vidy("", "«Бронза»: пять видов модели", "bronza_vidy.png")
    vidy("_chernyj", "Тот же корпус, весь чёрный: пять видов модели", "bronza_vidy_chernyj.png")
    sravnenie()
