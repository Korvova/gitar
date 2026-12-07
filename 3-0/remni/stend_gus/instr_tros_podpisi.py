# -*- coding: utf-8 -*-
r"""Подписи к рендерам инструкции «как завести нить» (после instr_tros_blender.py).
python instr_tros_podpisi.py <папка_с_рендерами> <папка_вывода>  → instr_nit_1.png … instr_nit_7.png + instr_nit.pdf"""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

SRC, DST = sys.argv[1], sys.argv[2]; os.makedirs(DST, exist_ok=True)
F = lambda n, b=False: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("arialbd" if b else "arial"), n)
TITLES = {1: "Нити в тележку (пока тележка не на доске)",
          2: "Тележку — на доску, доску — на уголки",
          3: "Нить А — в ближний отсек барабана и зажать винтом М2×4",
          4: "Крутить барабан: нить А наматывается, тележка едет к барабану",
          5: "Нить Б — вокруг ролика в дальний отсек",
          6: "Натянуть нить Б и зажать винтом М2×6",
          7: "Проверка и подтяжка"}
LAB = json.load(open(os.path.join(SRC, "labels.json"), encoding="utf-8"))
pages = []
for i in range(1, 8):
    im = Image.open(os.path.join(SRC, "step%d.png" % i)).convert("RGB"); W, H = im.size
    top = 90; out = Image.new("RGB", (W, H + top), "white"); out.paste(im, (0, top)); d = ImageDraw.Draw(out)
    d.rectangle([0, 0, W, top], fill=(35, 40, 52))
    d.ellipse([20, 15, 80, 75], fill=(230, 60, 40)); d.text((50, 45), str(i), font=F(38, True), fill="white", anchor="mm")
    d.text((100, 45), TITLES[i], font=F(36, True), fill="white", anchor="lm")
    d.text((W - 20, 45), "шаг %d из 7" % i, font=F(24), fill=(190, 195, 205), anchor="rm")
    for lab in LAB.get("step%d" % i, []):
        ax, ay = lab["x"] * W, lab["y"] * H + top
        lines = textwrap.wrap(lab["text"], 38); f = F(27)
        tw = max(d.textlength(t, font=f) for t in lines); th = 34 * len(lines)
        bx = min(max(ax + lab["off"][0], 10), W - tw - 30); by = min(max(ay + lab["off"][1], top + 10), H + top - th - 20)
        cx, cy = min(max(ax, bx), bx + tw + 20), min(max(ay, by), by + th + 12)          # ближняя к якорю точка рамки
        d.line([(ax, ay), (cx, cy)], fill=(230, 60, 40), width=4); d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], fill=(230, 60, 40))
        d.rounded_rectangle([bx, by, bx + tw + 20, by + th + 12], radius=10, fill=(255, 255, 240), outline=(230, 60, 40), width=3)
        for k, t in enumerate(lines): d.text((bx + 10, by + 8 + 34 * k), t, font=f, fill=(20, 20, 20))
    lx, ly = 20, H + top - 50                                                             # легенда
    for col, txt in (((255, 128, 13), "нить А"), ((26, 115, 255), "нить Б"), ((230, 13, 13), "куда / что делать")):
        d.rectangle([lx, ly + 10, lx + 40, ly + 22], fill=col); d.text((lx + 50, ly + 16), txt, font=F(24), fill=(30, 30, 30), anchor="lm")
        lx += 90 + d.textlength(txt, font=F(24))
    p = os.path.join(DST, "instr_nit_%d.png" % i); out.save(p); pages.append(out)
pages[0].save(os.path.join(DST, "instr_nit.pdf"), save_all=True, append_images=pages[1:], resolution=150)
print("готово:", len(pages), "листов")
