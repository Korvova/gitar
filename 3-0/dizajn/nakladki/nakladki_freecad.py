# -*- coding: utf-8 -*-
# НАКЛАДКИ ВО FREECAD (10.12.2026): из tela.json (его делает nakladki_podgotovka.py) собирает документ nakladki.FCStd с твёрдыми телами:
# три накладки владельца на сторону кнопок и их зеркальные копии, задняя крышка, дно, несущий короб; для сверки — упрощённая сетка деки.
# Запуск (без окна):  set NAKL_DIR=<эта папка> & "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" nakladki_freecad.py
# После него — nakladki_freecad_vid.py (цвета, вид, nakladki_v2.FCStd). Смотреть и править удобнее через MCP в открытом FreeCAD.
import os, json
import FreeCAD as App, Part
H = os.environ["NAKL_DIR"]; D = json.load(open(os.path.join(H, "tela.json"), encoding="utf-8"))
doc = App.newDocument("Nakladki")
_log = open(os.path.join(H, "freecad_log.txt"), "w", encoding="utf-8")


def print(*a):                                                            # консоль FreeCAD в Windows не печатает часть знаков — пишем в файл freecad_log.txt
    _log.write(" ".join(str(x) for x in a) + "\n"); _log.flush()


def telo(V, F):
    """замкнутая сетка треугольников → твёрдое тело с плоскими гранями"""
    gr = []
    for f in F:
        p = [App.Vector(*V[i]) for i in f]; gr.append(Part.Face(Part.makePolygon(p + [p[0]])))
    so = Part.Solid(Part.makeShell(gr))
    if so.Volume < 0: so.reverse()
    try:
        s2 = so.removeSplitter()                                           # слить треугольники, лежащие в одной плоскости
        if s2.isValid() and abs(s2.Volume - so.Volume) < 1.0: so = s2
    except Exception as e: print("  removeSplitter:", e)
    return so


IMYA = {"Верхняя накладка": "Verhnyaya", "нижняя накладка": "Nizhnyaya", "Боковая накладка": "Bokovaya", "Задняя крышка": "Zadnyaya_kryshka", "Дно": "Dno"}
gruppy = {k: doc.addObject("App::DocumentObjectGroup", n) for k, n in (("kn", "Storona_knopok"), ("zr", "Zerkalnye"), ("ob", "Obshchie"))}
gruppy["kn"].Label = "Накладки: сторона кнопок (по файлу владельца)"; gruppy["zr"].Label = "Накладки: зеркальные"; gruppy["ob"].Label = "Общие: задняя крышка, дно, короб"
vse = []
for name, t in D.items():
    zr = name.endswith("(зеркальная)"); baza = name.replace(" (зеркальная)", ""); so = telo(t["v"], t["f"])
    o = doc.addObject("Part::Feature", IMYA[baza] + ("_zerk" if zr else "")); o.Shape = so
    o.Label = (baza[0].upper() + baza[1:]) + (" — зеркальная" if zr else (" — сторона кнопок" if baza in ("Верхняя накладка", "нижняя накладка", "Боковая накладка") else ""))
    gruppy["zr" if zr else ("ob" if baza in ("Задняя крышка", "Дно") else "kn")].addObject(o); vse.append(o)
    print("  %-34s тело: %s, граней %3d, объём %7.0f мм³, габариты %.0f × %.0f × %.0f" % (o.Label, "годное" if so.isValid() else "С ОШИБКОЙ", len(so.Faces), so.Volume, so.BoundBox.XLength, so.BoundBox.YLength, so.BoundBox.ZLength))
# ---- несущий короб: обычный параметрический ящик, размеры можно править прямо в свойствах
kor = doc.addObject("Part::Box", "Korob"); kor.Label = "Короб (несущий): механика, электроника, узел струн"; kor.Length, kor.Width, kor.Height = 145.0, 349.0, 44.4
kor.Placement = App.Placement(App.Vector(-72.5, 516.0, -26.5), App.Rotation()); gruppy["ob"].addObject(kor)
# ---- сетка деки для сверки (упрощённая), если её выгрузили
p = os.path.join(H, "stl", "deka_dlya_sverki.stl")
if os.path.exists(p):
    import Mesh
    m = doc.addObject("Mesh::Feature", "Deka_setka"); m.Mesh = Mesh.Mesh(p); m.Label = "Дека — сетка для сверки (упрощённая)"; print("  сетка деки для сверки: граней", m.Mesh.CountFacets)
for o in doc.Objects:                                                     # без окна объекты сохраняются скрытыми — в окне FreeCAD документ открывался пустым
    try: o.Visibility = (o.Name != "Deka_setka")
    except Exception as e: print("  видимость", o.Name, e)
doc.recompute(); doc.saveAs(os.path.join(H, "nakladki.FCStd"))
Part.makeCompound([o.Shape for o in vse] + [kor.Shape]).exportStep(os.path.join(H, "nakladki.step"))
print("готово: nakladki.FCStd, nakladki.step; тел", len(vse) + 1)
