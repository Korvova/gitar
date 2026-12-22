# 22.12: проба подсветки одной струны. Струны с насечкой + файлы Partdown
import os; from build123d import *
P="cad-ca75/project/"; O="ca_stl"; os.makedirs(O,exist_ok=True)
pal=import_step("conv/str_palka.step")
def nas(m,w=.5,d=.4):
    # середины канавок: доля поверхности m*(.02+.98*(1-|y|/50)^1.5)
    ys=[0.]; y=0.
    while True:
        c=m*(.02+.98*max(0,1-y/50)**1.5); y+=w/c
        if y>46.5: break
        ys.append(y)
    return sorted({-v for v in ys}|set(ys)),w,d
import json; N={}
for k,m in ((0,0),(1,.25),(2,.5)):
    s=pal
    if m:
        ys,w,d=nas(m); N[k]=len(ys); print(k,len(ys),"min step",round(min(b-a for a,b in zip(ys,ys[1:])),2))
        s=pal-[Pos(0,y,19-d/2+.5)*Box(4,w,d+1) for y in ys]
    q=s.solids(); assert len(q)==1; s=q[0]
    export_step(s,f"ca_stl/struna_{k}.step"); open(P+f"struna_{k}_f.step.txt","w",encoding="utf-8").write(open(f"ca_stl/struna_{k}.step",encoding="utf-8",errors="replace").read())
    open(P+f"struna_{k}.part.txt","w",encoding="utf-8").write(f'''partdown 2
part "Струна {['гладкая','с редкой насечкой','с частой насечкой'][k]}" {{
  material "PETG"
  made by print(walls: 4, infill: 100)
  color "#f2f2f2"
  // why: форма и пружины взяты один в один из готовой струны, добавлена только насечка сверху
  body = import("struna_{k}_f.step")
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(origin: [0, 0, 9], z: [0, 0, -1])
}}
''')
def w(n,t): open(P+n,"w",encoding="utf-8").write("partdown 2\n"+t.strip()+"\n")
w("osnova.part.txt",'''part "Подставка с модулем" {
  material "PETG"
  made by print(walls: 3, infill: 25)
  color "#1b1c1f"
  param wide: length = 40 in 38..60 "Ширина плиты"
  param plate: length = 3 in 2..5 "Толщина плиты"
  param groove: length = 3 in 2.8..4 "Ширина желоба под ленту"
  // why: модуль настоящий, иначе тень от датчика будет не та
  body = import("str_modul_f.step")
  sketch plan on xy { outline = rect(wide, 206, corner: 3) }
  foot = extrude(plan, plate, down: true)
  // Желоб варианта А: дно и две щёчки, две половины по сторонам датчика
  sketch bed_plan on xy {
    a = rect(groove + 1.7, 50, center: [0, 30.2])
    b = rect(groove + 1.7, 50, center: [0, -33.8])
  }
  bed = extrude(bed_plan, 7.6)
  sketch slot_plan on xy(7.6) {
    a = rect(groove, 52, center: [0, 30.2])
    b = rect(groove, 52, center: [0, -33.8])
  }
  slot_cut = cut(slot_plan, depth: 3.95)
  // Бортики, которые держат крышки
  sketch rim_plan on xy { r = repeat(rect(1.2, 46, center: [0, 0]), at: [[15.1, 72.95], [-15.1, 72.95], [15.1, -72.95], [-15.1, -72.95]]) }
  rim = extrude(rim_plan, 4)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame turned = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])
  frame print_bed = place(foot.end, at: [0, 0])
}''')
w("kryshka.part.txt",'''part "Крышка с местом под диод" {
  material "PETG"
  made by print(walls: 3, infill: 25)
  color "#1b1c1f"
  param half: length = 18 in 18..30 "Половина ширины"
  // why: 3,4 мм принятый ход струны, 0,3 мм запас
  param play: length = 3.7 in 3..5 "Запас по бокам струны"
  sketch plan on xy { outline = rect(2 * half, 50.9, center: [0, 73.05]) }
  box = extrude(plan, 22.8)
  bevel = chamfer(edges(box.top), 1.2)
  sketch room_plan on xy(20.2) { room = rect(2 * half - 4, 46.7, center: [0, 72.95]) }
  room = cut(room_plan, depth: 20.2)
  sketch slit_plan on xy(20.2) { slit = rect(2 * (1 + play), 4, center: [0, 48.5]) }
  slit = cut(slit_plan, depth: 20.2)
  // Проём под планку модуля шириной 12
  sketch planka_plan on xy(3.4) { planka = rect(12.8, 4, center: [0, 48.5]) }
  planka = cut(planka_plan, depth: 3.4)
  sketch exit_plan on xy(5) { exit = rect(8, 4, center: [0, 97.5]) }
  exit = cut(exit_plan, depth: 5)
  // Площадка варианта Б: диод клеится вровень с её нижним краем
  sketch post_plan on xy(15.8) { post = rect(5, 1.6, center: [0, 54.2]) }
  post = extrude(post_plan, 5)
  sketch nook_plan on xy(21) { nook = rect(6.4, 2.9, center: [0, 51.95]) }
  nook = cut(nook_plan, depth: 21)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(box.top, at: [0, 0])
}''')
w("lenta_a.part.txt",'''part "Вариант А: лента COB 50 мм" {
  material "silicone" (density: 0.0012 g/mm3)
  bought
  designation ""
  color "#e8f4ff"
  param start: length = 5.2 "Начало от середины"
  // rough: толщина 1,5 мм принята, измерить
  sketch plan on xy(3.65) { strip = rect(2.7, 50, center: [0, start + 25]) }
  strip = extrude(plan, 1.5)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w("diod_b.part.txt",'''part "Вариант Б: SK6812 3535" {
  material "ABS"
  bought
  designation ""
  color "#f4f4f4"
  // rough: высота корпуса 1,9 мм принята, измерить
  sketch plan on xy(15.8) { led = rect(3.5, 1.9, center: [0, 52.45]) }
  led = extrude(plan, 3.5)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w("provod_a.part.txt",'''part "Провода варианта А" {
  material "silicone" (density: 0.0025 g/mm3)
  bought
  designation ""
  color "#c23a30"
  param start: length = 55.4 "Конец ленты"
  // rough: три провода показаны одним жгутом
  wire = tube(along: [[0, start, 4.6], [0, 62, 4.6], [0, 89, 4.6], [0, 94, 2], [0, 106, 2]], d: 1.8, bend: 2)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w("provod_b.part.txt",'''part "Провода варианта Б" {
  material "silicone" (density: 0.0025 g/mm3)
  bought
  designation ""
  color "#2f7fc2"
  // rough: четыре провода показаны одним жгутом
  wire = tube(along: [[3.6, 52.9, 18.5], [3.6, 58, 18.5], [10, 64, 18.5], [10, 90, 18.5], [2.6, 94.2, 14], [2.6, 94.2, 2], [2.6, 106, 2]], d: 1.4, bend: 1.5)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}''')
w("main.asm.txt",'''assembly "Гитара: проба подсветки струны" {
  use osnova = part("osnova.part")
  use struna = part("struna_0.part")
  // rough: струна показана в покое. Крышки проверены при сдвиге всей струны на 3,4 мм в обе стороны
  joint hod = fixed(osnova.base, struna.base, same_way: true)
  use skoba = part("str_skoba.part")
  joint j_skoba = fixed(struna.base, skoba.base, same_way: true)
  // Две запасные струны лежат рядом на столе
  frame ryadom_1 = place(origin: [36, 0, -9.4], z: [0, 0, 1])
  frame ryadom_2 = place(origin: [54, 0, -9.4], z: [0, 0, 1])
  use struna_r = part("struna_1.part")
  joint j_r = fixed(ryadom_1, struna_r.base, same_way: true)
  use struna_ch = part("struna_2.part")
  joint j_ch = fixed(ryadom_2, struna_ch.base, same_way: true)
  use skoba_r = part("str_skoba.part")
  joint j_sr = fixed(struna_r.base, skoba_r.base, same_way: true)
  use skoba_ch = part("str_skoba.part")
  joint j_sc = fixed(struna_ch.base, skoba_ch.base, same_way: true)
  use kryshka_1 = part("kryshka.part")
  joint j_kr1 = fixed(osnova.base, kryshka_1.base, same_way: true)
  use kryshka_2 = part("kryshka.part")
  joint j_kr2 = fixed(osnova.turned, kryshka_2.base, same_way: true)
  use lenta_1 = part("lenta_a.part", start: 5.2)
  joint j_l1 = fixed(osnova.base, lenta_1.base, same_way: true)
  use lenta_2 = part("lenta_a.part", start: 8.8)
  joint j_l2 = fixed(osnova.turned, lenta_2.base, same_way: true)
  use diod_1 = part("diod_b.part")
  joint j_d1 = fixed(kryshka_1.base, diod_1.base, same_way: true)
  use diod_2 = part("diod_b.part")
  joint j_d2 = fixed(kryshka_2.base, diod_2.base, same_way: true)
  use w_a1 = part("provod_a.part", start: 55.4)
  joint j_wa1 = fixed(osnova.base, w_a1.base, same_way: true)
  use w_a2 = part("provod_a.part", start: 59)
  joint j_wa2 = fixed(osnova.turned, w_a2.base, same_way: true)
  use w_b1 = part("provod_b.part")
  joint j_wb1 = fixed(osnova.base, w_b1.base, same_way: true)
  use w_b2 = part("provod_b.part")
  joint j_wb2 = fixed(osnova.turned, w_b2.base, same_way: true)
}''')

w("str_skoba.part.txt",'''part "Держатель магнита" {
  material "PETG"
  made by print(walls: 4, infill: 100)
  color "#1b1c1f"
  // why: деталь из готового модуля без изменений
  body = import("str_skoba_f.step")
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(origin: [3, 0, 10], z: [1, 0, 0])
}''')
open(P+"change.json","w",encoding="utf-8").write('{"title": "Стенд на одну струну", "reason": "Сначала свет снизу, потом с торцов, на одной подставке."}')
