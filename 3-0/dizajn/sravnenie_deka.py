# -*- coding: utf-8 -*-
# Листы по гитаре с декой из Meshy: хвост «машина сзади» (снимок владельца — толстая — тонкая), пять видов, сравнение с картинками владельца.
# Запуск: python sravnenie_deka.py   →  img/deka_hvosty.png, img/deka_vidy.png, img/deka_sravnenie.png
import os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, "img"); REF = os.path.join(H, "ref")
BG = (44, 46, 52); GL = "_monolit_tolst"                                   # главный вариант: чистая дека, толщина 71 мм


def f(sz, bold=False): return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf", sz)


def kadr(n): return Image.open(os.path.join(IMG, n + ".png")).convert("RGBA")


def obrez(im, pad=10):
    bb = im.getchannel("A").getbbox(); return im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad))) if bb else im


def na_fon(im, fon=BG):
    r = Image.new("RGB", im.size, fon); r.paste(im, (0, 0), im); return r


def para(d, sh, x, y, w, h, im, podp):
    k = min(w / im.size[0], h / im.size[1]); im = im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS)
    sh.paste(im, (x + (w - im.size[0]) // 2, y + (h - im.size[1]) // 2)); d.text((x + 14, y + 10), podp, fill=(255, 255, 255), font=f(24, True), stroke_width=3, stroke_fill=(0, 0, 0))


def hvosty():
    """ответ на «отличаются»: снимок владельца и хвост модели — толстая дека и тонкая"""
    a = Image.open(os.path.join(REF, "obrazec_10_hvost_mashina.png")).convert("RGB"); b = Image.open(os.path.join(IMG, "d_11_mashina_szadi" + GL + ".png")).convert("RGB"); c = Image.open(os.path.join(IMG, "d_11_mashina_szadi_monolit.png")).convert("RGB")
    W, zaz, h = 2700, 16, 500; cw = (W - zaz * 4) // 3; sh = Image.new("RGB", (W, 70 + h + zaz), (14, 14, 15)); d = ImageDraw.Draw(sh)
    d.text((zaz, 14), "Вид с хвоста: «гитара — машина, струны — дорога»", fill=(235, 235, 235), font=f(30, True))
    for i, (im, p) in enumerate(((a, "твой снимок (сетка Futuristic)"), (b, "модель: чистая дека, толщина 71 мм"), (c, "модель: та же дека, толщина 50 мм"))): para(d, sh, zaz + i * (cw + zaz), 70, cw, h, im, p)
    sh.save(os.path.join(IMG, "deka_hvosty.png")); print("deka_hvosty.png", sh.size)


def vidy():
    PXMM = 1700 / 1010.0; PXMM_T = 1320 / 330.0
    im = [obrez(kadr(n + GL)) for n in ("d_3_speredi", "d_4_szadi", "d_5_sboku_a", "d_6_sboku_b")]
    t = obrez(kadr("d_7_hvost" + GL)); t = t.resize((int(t.size[0] * PXMM / PXMM_T), int(t.size[1] * PXMM / PXMM_T)), Image.LANCZOS)
    podp = ("спереди", "сзади", "сбоку", "сбоку: кнопки", "с хвоста")
    zaz = 90; W = sum(i.size[0] for i in im) + t.size[0] + zaz * 6; Hh = max(i.size[1] for i in im) + 190
    sh = Image.new("RGB", (W, Hh), BG); d = ImageDraw.Draw(sh); d.text((zaz, 24), "Гитара с декой из Meshy (чистая, толщина 71 мм): пять видов", fill=(235, 235, 235), font=f(34, True)); x = zaz
    for i, p in zip(im + [t], podp):
        y = 110 + (Hh - 190 - i.size[1]) // 2; sh.paste(i, (x, y), i); d.text((x + i.size[0] // 2, Hh - 52), p, fill=(190, 194, 198), font=f(22), anchor="mm"); x += i.size[0] + zaz
    sh.save(os.path.join(IMG, "deka_vidy.png")); print("deka_vidy.png", sh.size)


def sravnenie():
    """слева картинки владельца (нано банано), справа модель: спереди и сбоку, тыл"""
    r9 = Image.open(os.path.join(REF, "obrazec_9_lico_bok_chernyj.jpg")).convert("RGB"); r8 = Image.open(os.path.join(REF, "obrazec_8_tyl_chernyj.jpg")).convert("RGB")
    lico = obrez(kadr("d_8_deka_speredi" + GL), 30); bok = kadr("d_5_sboku_a" + GL); PX = 1467 / 440.0 / (1700 / 1010.0)        # вид сбоку привести к масштабу вида деки
    bok = bok.crop((0, int((470 - 20 + 85) * 1700 / 1010.0), bok.size[0], bok.size[1])); bok = obrez(bok, 30); bok = bok.resize((int(bok.size[0] * PX), int(bok.size[1] * PX)), Image.LANCZOS)
    m9 = Image.new("RGB", (lico.size[0] + bok.size[0] + 60, max(lico.size[1], bok.size[1])), BG); m9.paste(lico, (0, 0), lico); m9.paste(bok, (lico.size[0] + 60, (m9.size[1] - bok.size[1]) // 2), bok)
    m8 = na_fon(obrez(kadr("d_9_deka_szadi" + GL), 30)); W, zaz = 2400, 16; cw = (W - zaz * 3) // 2; hs = (1000, 1050)
    sh = Image.new("RGB", (W, 70 + sum(hs) + zaz * 3), (14, 14, 15)); d = ImageDraw.Draw(sh)
    d.text((zaz, 14), "Слева — твои картинки, справа — модель в Blender (дека из твоей сетки Meshy, в размер гитары)", fill=(235, 235, 235), font=f(30, True)); y = 70
    for a, b, h, pa, pb in ((r9, m9, hs[0], "твоя картинка: спереди и сбоку", "модель: спереди и сбоку"), (r8, m8, hs[1], "твоя картинка: тыл", "модель: тыл")):
        para(d, sh, zaz, y, cw, h, a, pa); para(d, sh, zaz * 2 + cw, y, cw, h, b, pb); y += h + zaz
    sh.save(os.path.join(IMG, "deka_sravnenie.png")); print("deka_sravnenie.png", sh.size)


if __name__ == "__main__":
    hvosty(); vidy(); sravnenie()


def simm():
    """идея владельца: одну половину деки убрать, другую отзеркалить — как было и как стало"""
    a = na_fon(obrez(kadr("d_8_deka_speredi" + GL), 30)); b = na_fon(obrez(kadr("d_8_deka_speredi" + GL + "_simm"), 30)); c = Image.open(os.path.join(IMG, "d_1_obshij" + GL + "_simm.png")).convert("RGB"); e = Image.open(os.path.join(IMG, "d_11_mashina_szadi" + GL + "_simm.png")).convert("RGB")
    W, zaz, h1, h2 = 2400, 16, 1150, 740; cw = (W - zaz * 3) // 2; sh = Image.new("RGB", (W, 70 + h1 + h2 + zaz * 3), (14, 14, 15)); d = ImageDraw.Draw(sh)
    d.text((zaz, 14), "Дека из одной половины и её отражения (правая половина на твоём снимке оставлена, левая убрана)", fill=(235, 235, 235), font=f(30, True))
    para(d, sh, zaz, 70, cw, h1, a, "как было: половины разные"); para(d, sh, zaz * 2 + cw, 70, cw, h1, b, "стало: симметричная")
    para(d, sh, zaz, 70 + h1 + zaz, cw, h2, c, "симметричная: общий вид"); para(d, sh, zaz * 2 + cw, 70 + h1 + zaz, cw, h2, e, "симметричная: вид с хвоста")
    sh.save(os.path.join(IMG, "deka_simm.png")); print("deka_simm.png", sh.size)


if __name__ == "__main__":
    simm()
