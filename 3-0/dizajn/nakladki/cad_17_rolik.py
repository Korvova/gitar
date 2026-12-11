# -*- coding: utf-8 -*-
# CAD-МОДЕЛЬ ДЕКИ, шаг 17: ролик из кадров анимации (anim_kadry/k_NNN.png из cad_16_animaciya.py) → img/anim_rabota.gif.
# Запуск: python cad_17_rolik.py   (venv .venv-b123d, нужен pillow)
import os, glob
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); ff = sorted(glob.glob(os.path.join(H, "anim_kadry", "k_*.png"))); assert ff, "нет кадров: сначала cad_16_animaciya.py"
kad = [Image.open(f).convert("RGB").resize((800, 450), Image.LANCZOS) for f in ff]; pal = kad[len(kad) // 2].quantize(colors=128, method=Image.MEDIANCUT)
gif = [k.quantize(palette=pal, dither=Image.NONE) for k in kad]; out = os.path.join(H, "img", "anim_rabota.gif")
gif[0].save(out, save_all=True, append_images=gif[1:], duration=83, loop=0, optimize=True); print("ролик: img/anim_rabota.gif, кадров %d, %.1f МБ" % (len(gif), os.path.getsize(out) / 1e6))
