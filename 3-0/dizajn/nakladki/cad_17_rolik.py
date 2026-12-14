# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 17: ролики из кадров анимации (cad_16_animaciya.py): anim_kadry/ → img/anim_rabota.gif (вся гитара),
# anim_kadry_pl/ → img/anim_platforma.gif (крупно, камера едет вместе с платформой), anim_kadry_n/ → img/anim_nazhatie.gif (нажатие тележки в разрезе).
# Запуск: python cad_17_rolik.py   (venv .venv-b123d, нужен pillow)
import os, glob
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
for papka, imya, dl in (("anim_kadry", "anim_rabota.gif", 83), ("anim_kadry_pl", "anim_platforma.gif", 83), ("anim_kadry_n", "anim_nazhatie.gif", 125)):
    ff = sorted(glob.glob(os.path.join(H, papka, "k_*.png"))); assert ff, "нет кадров в %s: сначала cad_16_animaciya.py" % papka
    kad = [Image.open(f).convert("RGB").resize((800, 450), Image.LANCZOS) for f in ff]; pal = kad[len(kad) // 2].quantize(colors=128, method=Image.MEDIANCUT)
    gif = [k.quantize(palette=pal, dither=Image.NONE) for k in kad]; out = os.path.join(H, "img", imya)
    gif[0].save(out, save_all=True, append_images=gif[1:], duration=dl, loop=0, optimize=True); print("ролик: img/%s, кадров %d, %.1f МБ" % (imya, len(gif), os.path.getsize(out) / 1e6))
