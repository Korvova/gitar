# -*- coding: utf-8 -*-
# Документ nakladki.FCStd собран без окна, поэтому при открытии окно пустое: все детали сохранены СКРЫТЫМИ, нет ни камеры, ни цветов
# (вид смотрит в начало координат, а детали лежат в 47–88 см от него). Этот скрипт открывает документ в окне FreeCAD, включает детали,
# красит их, прячет сетку деки, ставит вид «уместить всё», сохраняет как nakladki_v2.FCStd, снимает картинку и закрывает FreeCAD.
# Запуск:  set NAKL_DIR=<эта папка> & "C:\Program Files\FreeCAD 1.1\bin\freecad.exe" nakladki_freecad_vid.py
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
H = os.environ["NAKL_DIR"]
CV = {"Verhnyaya": (0.95, 0.55, 0.15), "Nizhnyaya": (0.20, 0.72, 0.35), "Bokovaya": (0.25, 0.50, 0.95), "Zadnyaya_kryshka": (0.80, 0.25, 0.30), "Dno": (0.75, 0.70, 0.30), "Korob": (0.82, 0.82, 0.84)}


def shag():
    log = open(os.path.join(H, "freecad_vid_log.txt"), "w", encoding="utf-8")
    try:
        doc = App.openDocument(os.path.join(H, "nakladki.FCStd")); gd = Gui.getDocument(doc.Name); v = gd.ActiveView
        os.makedirs(os.path.join(H, "img"), exist_ok=True); v.saveImage(os.path.join(H, "img", "freecad_do.png"), 1200, 750, "White")      # как видно сразу после открытия
        for o in doc.Objects:
            vo = o.ViewObject; k = next((k for k in CV if o.Name.startswith(k)), None)
            if vo is None: continue
            vo.Visibility = True                                           # в документе, собранном без окна, всё сохраняется скрытым — включаем
            if k:
                c = CV[k] if not o.Name.endswith("_zerk") else tuple(min(1.0, x * 0.75 + 0.2) for x in CV[k])
                try: vo.ShapeColor = c
                except Exception as e: log.write("цвет %s: %s\n" % (o.Name, e))
            if o.Name == "Deka_setka":
                vo.Visibility = False                                      # сетка деки для сверки: спрятана, включается пробелом
                try: vo.ShapeColor = (0.15, 0.15, 0.17); vo.Transparency = 60
                except Exception as e: log.write("сетка: %s\n" % e)
            log.write("%-22s виден: %s\n" % (o.Name, vo.Visibility))
        v.viewIsometric(); v.fitAll(); Gui.updateGui(); v.fitAll()
        v.saveImage(os.path.join(H, "img", "freecad_posle.png"), 1600, 1000, "White")
        doc.saveAs(os.path.join(H, "nakladki_v2.FCStd")); log.write("готово: nakladki_v2.FCStd\n")
    except Exception:
        log.write(traceback.format_exc())
    finally:
        log.close()
        for n in list(App.listDocuments()): App.closeDocument(n)
        QtCore.QTimer.singleShot(600, Gui.getMainWindow().close)


QtCore.QTimer.singleShot(3000, shag)
