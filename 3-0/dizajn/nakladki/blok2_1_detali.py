# -*- coding: utf-8 -*-
# БЛОК НА ДВЕ ТЕЛЕЖКИ ДЛЯ СБОРКИ ДОМА (14.12.2026; доска на кончиках балки — 15.12.2026). Владелец после проверки сборки (заход 20): «покажи в блендер
# вариант, который буду дома собирать». Это дорожки 1 и 2 платформы с двумя лежащими моторами с одного конца — половина блока на четыре пальца.
# ЗАХОДЫ 22–23 (15.12.2026), как держится доска. Хвостики в закрытых окнах боковин (заход 21) владельцу не понравились: «как она войдёт?»; он нарисовал болты
# М2 с боков в торцы доски, потом попросил утопить их головки: «это же грань гитары, будет там рука цеплять их» (заход 22, коммит d81c3a2). Затем сам же:
# «можно на боковинах сразу сделать выступ и просто боковину приставлять, но болт, наверно, будет более надёжней?» ЧТО ТЕПЕРЬ (заход 23):
#   1) БОЛТОВ НЕТ. Вдоль всей задней кромки доски снизу — круглая балка Ø2,8, её середина и есть ось качания (y −4,6, z 17,75). У торцов балка толще
#      (Ø3,3) и выходит из торца доски круглым КОНЧИКОМ на 1,5 мм; кончик входит в дырку Ø3,6 щёчки боковины и крутится в ней. Выступ сделан на доске, а не
#      на боковине: под гнездо в торце доски места нет (над ним ходит стенка тележки, впереди лента), влез бы штырёк меньше Ø2, а напечатанный стоя он
#      ломается по слоям; кончик балки печатается лёжа, вдоль слоёв (расчёт — blok2_8_prochnost.py). Плиту сзади и балку срезает одна плоскость 45°:
#      над ней ходит стенка тележки.
#   2) ГРАНЬ ГРИФА ГЛАДКАЯ: кончик не доходит до неё 0,2 мм, винты боковин потайные, вровень. Ширина блока под рукой ровно 52 мм.
#   3) СБОРКА: доска с тележкой опускается сверху на две опоры-ложемента и стоит на них сама; потом с боков приставляются боковины — дырками на кончики
#      обеих досок сразу — и привинчиваются двумя винтами каждая. Снять доску — снять одну боковину, сдвинуть доску на 1,6 мм и вынуть вверх.
#   4) КНОПКА опущена на 1,25 мм: ось качания ушла назад, и с прежней палкой нажатие стало бы слишком лёгким (владелец: тугое — правильно, «имитация струны»).
#   5) СТЕНКА ТЕЛЕЖКИ ниже крыши — шириной 6 мм, как зуб (было 8,5): у края хода она кончается перед щёчкой; крыша проходит над щёчкой.
# Прежнее (заход 21):
#   6) ДЕРЖАТЕЛЬ КНОПКИ заодно с основанием; под балку две опоры (слева и справа от палки).
#   7) ТЕЛЕЖКА цельная плавающая; планка — плоская 5,6 × 3,9 × 1,0 без зенковки (вместо неё годится стальная шайба М2 Ø5): кладётся в карман тележки
#      на столе, до установки доски.
#   8) ПЕРЕДНИЕ СТОЛБИКИ РОЛИКОВ — заодно с основанием (перед печатью, 15.12): задний столбик с роликом вставляется сверху, они ему не мешают. Верх 16,7: у края
#      хода на нём лежат ушки ленты, пока сверху закручивается винт. Отверстие Ø5,7 под вал — с плоским верхом, печатается без поддержки.
#   9) ОСНОВАНИЕ макета — пол 3 мм (в изделии — пол 1 мм на плите грифа): карманы под задние столбики, их винты снизу, уши под винты боковин.
#  10) ПАРНЫЕ ДЕТАЛИ ОДИНАКОВЫЕ (15.12): вторая дорожка — первая, повёрнутая на 180°. Боковины, доски, тележки, столбики, ролики, венцы, салазки, переходники и
#      ленты печатаются по две одинаковых — левую с правой не перепутать.
#  11) ПРИВОД ВТОРОЙ ДОРОЖКИ. Владелец (15.12): «всегда можешь одну деталь разбить на две и закрепить их, например, квадрат в квадрат или болтиком, если это
#      облегчит печать». Вал мотора Б отделён от платформы: раньше он печатался стоя (Ø5,4 × 24 мм, рвётся по слоям), теперь лежит на столе лыской вниз — слои идут
#      вдоль. Прямоугольный хвост вала входит в гнездо платформы, стянуты винтом М2 × 6 сзади. Вал идёт сквозь трубку заднего столбика 1 (на ней ролик 1) и передний
#      столбик 1; на его квадратном конце — втулка-барабан и такой же венец, как на моторе А (у обоих моторов квадрат 3,8).
# Детали привода, которые не менялись (лента с ушками, венец 1, ролики, платформа А, переходники, салазки), взяты сетками из
# stl_platforma/blok_klavishi_x2.npz; у задних столбиков срезан верх под балку (16,7 → 15,85) и добавлена площадка 0,2 мм под боковину, у венцов квадрат 3,8 вместо 4,6, у платформы
# мотора А шейка под балкой Ø7,0 вместо 7,6. Чужие модули только читаются.
# Вход: корень репозитория (как у platforma_10). Выход: stl_blok2/*.stl, stl_blok2/blok2.npz, stl_blok2/param.json (ось и углы), stl_blok2/SPISOK.txt.
# Запуск: python blok2_1_detali.py <корень репозитория>      потом: blender -b --factory-startup -P blok2_2_blender.py -- <эта папка>
import os, sys, json, math, numpy as np
sys.dont_write_bytecode = True
import platforma_10_kreplenie as p
from build123d import *
import trimesh, manifold3d as m3
kp, bl, mk = p.kp, p.bl, p.mk
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "stl_blok2"); os.makedirs(OUT, exist_ok=True)
UZ = (("1", 0.0, -1), ("2", 14.0, 1))                              # дорожки блока: ось ленты y и поворот (как bl.UZLY)
X_PLECH = 24.3                                                     # торцы доски x ±24,3: до щёчек боковин (24,5) по 0,2 мм
# --- ось качания: круглые кончики балки доски в дырках щёчек. Числа доски и тележки считаются от оси, поэтому её место подменяется в модулях до построения
p.Y_OS, p.Z_OS = -4.6, 17.75                                       # середина балки: ниже мешает шейка платформы мотора А, выше — над дыркой щёчки остаётся мало пластика; вперёд не пускает угол ленты у ролика
DZ_KN = -1.25                                                      # кнопка ниже прежнего (ось 12,0 вместо 13,25): ось качания ушла назад, и с прежней палкой щелчок стал бы легче — в MuJoCo кнопка щёлкала сама под лежащим пальцем; нажатие по решению владельца тугое, «как зажатие струны»
kp.Z_KN += DZ_KN; kp.Z_PLN += DZ_KN; kp.Z_POLKA += DZ_KN           # ось кнопки, низ палки, полка под корпусом кнопки
p.PLECHO = p.Z_OS - kp.Z_KN; kp.Y_OS = p.Y_OS
kp.X_ST0 -= 0.15                                                   # стенка кнопки шире на 0,15: между отверстием под ножку и краем стенки было 0,40 — тоньше линии сопла, слайсер считал всё над ней висящим в воздухе («floating regions»)
kp.A0, kp.TH, kp.TH_M, kp.TH_K = kp.NATYAG / p.PLECHO, kp.KN_HOD / p.PLECHO, kp.KN_MAX / p.PLECHO, (kp.KN_MAX + kp.NATYAG + 0.1) / p.PLECHO
p.TH_UP = (kp.KN_HOD + 0.3 + 0.05) / p.PLECHO
R_BAL, R_KON, X_KON = 1.4, 1.65, 21.5                              # балка; её концы от x ±21,5 толще и выходят из торцов доски кончиками
X_KC, F_KC, X_SK = 25.8, 0.35, 25.0                                # кончик балки: до x 25,8 (до грани грифа 0,2), фаска 0,35; сверху от x 25,0 скос 45° — при печати лицом вниз кончик свисает с торца всего на 0,7 мм, дальше растёт по скосу
K_DOS, K_TEL, ZUB_V = 24.1, 24.33, 0.18                            # плоскость 45° (z − y): верх балки и низ паза доски; низ стенки и зуба тележки — на 0,16 мм дальше; зазор зуба до губы паза. Кончик зуба 0,44 мм — ровно одна линия сопла (при 0,2 слайсер его выбрасывал)
PAL_X1, PAL_Y, PAL_Z0, PAL_Z1 = -0.4, -5.95, 14.3, 16.6            # палка к кнопке: правый край (было −2,2) и косынка сзади у корня — над корпусом кнопки (его верх 13,75). Доска печатается лицом вниз, палка растёт стоя: у корня её рвёт по слоям
REB_X, REB_Y, REB_Z = 1.2, 1.9, 15.5                               # ребро сзади стенки кнопки, посередине между ножками: полуширина, глубина, верх; подпирает стенку 1 мм, в которую упирается нажатая до упора кнопка
D_SCH, F_SCH = 3.6, 0.2                                            # дырка в щёчке: на сторону 0,15 мм; фаска изнутри — боковина сама находит кончики (доска лежит на ложементах на 0,15 ниже)
Z_SCH, Y_SCH0, Y_SCH1 = 20.8, -6.8, -3.0                           # верх щёчки (под крышей тележки 21,15) и края ровного верха; дальше скосы 45°
KROMKA = 0.8                                                       # пластика между дыркой щёчки и окном ленты в самом тесном месте (угол у ролика), до ленты 0,35
Z_LOZH, ZAZ_LOZH = 17.4, 0.15                                      # опора-ложемент под балкой: верх задней губы; зазор вокруг балки (в работе доску держат щёчки, под сильным нажатием балка прогибается и ложится сюда)
Z_STZ = 15.85                                                      # верх задних столбиков ролика (был 16,7): под концом балки 0,25
R_SHEJ = 3.5                                                       # шейка платформы мотора А под балкой (была 3,8): между ними 0,35
DY_PR = 0.7                                                        # прорезь над винтом длиннее назад на 0,7 (до задней стенки кармана): при нажатии верх тележки уходит вперёд на 0,8 мм, а головка винта стоит
X_ZUB = 3.0                                                        # задняя стенка тележки с зубом — только на средних 6 мм: у края хода она кончается на x 24,1 — перед щёчкой; промахнётся лента на 0,4 — стенка упрётся в щёчку, это упор хода
ZAZ_PER, H_NAPR = 0.25, 1.0                                        # передняя направляющая тележки: зазор до передней грани доски и высота
ST_NAPR = 0.13                                                     # нижняя половина направляющей отступает на один слой: тележка печатается на задней грани, и язычок 1 мм вырастает за два слоя по 0,5 мм, а не висит сразу весь — поддержка не нужна
T_PL2, X_PL2, Y_PL20, Y_PL21 = 1.0, 2.8, 2.5, 6.4                  # планка: плоская, без зенковки
Z_PLN2 = bl.Z_BOB; Z_PLV2 = Z_PLN2 + T_PL2
Y_BK0, Y_BK1 = -8.0, 22.0                                          # пластина боковины вдоль грифа
Z_OPORA = 16.7                                                     # верх переднего столбика (заодно с основанием): ушки ленты (низ 17,44) идут над ним, при сборке ложатся на него
Z_NIZ, Y_OSN1 = -2.0, 26.2                                         # низ основания макета (пол 3 мм) и его край у деки
XA, ZA, KV = 20.2, 12.5, 3.8                                       # оси валов: x ±20,2, z 12,5; квадрат под венец на обоих валах
KV_Z, HV, Y_HV, Y_PLV, Y_VK = 0.3, (5.0, 3.8), (-11.95, -8.95), 12.6, 14.69   # вал мотора Б: зазор квадрата венца; хвост в гнездо платформы и его место вдоль вала; плечо под втулку-барабан; конец
R_PER = 2.85                                                       # отверстие переднего столбика Ø5,7 (было 6,0): вал мотора Б Ø5,4 под сильным натягом ленты ложится на него, а не гнётся у платформы
VINTY_BOK = {-1: ((-5.6, 6.5), (8.75, 4.0)), 1: ((19.6, 6.5), (5.25, 4.0))}                      # винты боковин (y, z): в задний столбик ролика и в ухо основания
USHKO = {-1: (-24.5, -20.5, 6.0, 10.9, kp.Z_POL - 0.01, 6.3), 1: (20.5, 24.5, 3.1, 8.0, kp.Z_POL - 0.01, 6.3)}   # уши основания под винты боковин: ниже венца звёздочки (его низ 6,7); вплотную к боковине
STOLB = {"zad1": (-24.3, -16.1, -8.6, -3.0), "zad2": (16.1, 24.3, 17.0, 22.6)}                       # следы задних столбиков на полу
V_STOLB = ((-22.8, -4.4), (-17.6, -4.4), (22.8, 18.4), (17.6, 18.4))
V_SAL = ((9.95, -45.95), (30.45, -45.95), (-9.95, -45.95), (-30.45, -45.95))


def cyl_x(r, x0, x1, y, z): return Pos(min(x0, x1), y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0), align=(Align.CENTER, Align.CENTER, Align.MIN))
def cyl_z(r, z0, z1, x, y): return Pos(x, y, min(z0, z1)) * Cylinder(r, abs(z1 - z0), align=(Align.CENTER, Align.CENTER, Align.MIN))


def balka(x0, x1, R):
    """Кусок круглой балки вокруг оси качания, сверху заходит в плиту."""
    return cyl_x(R, x0, x1, p.Y_OS, p.Z_OS) + kp.kub(x0, x1, p.Y_OS - R, p.Y_OS + R, p.Z_OS, kp.Z0 + 0.3)


def konchik(s):
    """Кончик балки: выходит из торца доски и крутится в дырке щёчки боковины. На конце фаска — заход; сверху скос 45° — чтобы печатался без поддержки."""
    y, z, R = p.Y_OS, p.Z_OS, R_KON; b = cyl_x(R, s * (X_PLECH - 0.1), s * (X_KC - F_KC), y, z) + Pos(s * (X_KC - F_KC - 0.001), y, z) * Rot(0, 90 * s, 0) * Cone(R, R - F_KC, F_KC, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b - bl.prizma_y([(s * X_SK, z + R), (s * (X_KC + 0.1), z + R - (X_KC + 0.1 - X_SK)), (s * (X_KC + 0.1), z + R + 0.1), (s * X_SK, z + R + 0.1)], y - R - 0.1, y + R + 0.1)


def doska():
    """Доска: плита 48,6 × 7,3 × 2,5, под задней кромкой круглая балка (ось качания — её середина), палка к кнопке. Сзади балку и паз под зуб тележки срезает одна
    плоскость 45°. Из торцов доски балка выходит круглыми кончиками — на них доска и качается. Низ палки сзади со скосом: опускаясь, доска сама отжимает шток кнопки.
    Печать лицом вниз: ровный верх плиты на столе; по его краям фаски — чтобы первый слой не расплылся под стенку тележки."""
    X, yz, yp, ys = X_PLECH, kp.Y_Z, kp.Y_P, p.Y_OS + R_BAL
    b = kp.kub(-X, X, yz, yp, kp.Z0, kp.Z1) + balka(-X, X, R_BAL) + balka(-X, -X_KON, R_KON) + balka(X_KON, X, R_KON) + konchik(1) + konchik(-1)
    b -= kp.prizma([(ys, kp.Z0 - 0.02), (yp + 0.05, kp.Z0 - 0.02), (yp + 0.05, kp.z_niz(yp + 0.05)), (ys, kp.Z0)], -X_KON, X_KON)                 # скос низа к переднему краю: над лентой и зубьями
    for s in (1, -1): b -= kp.prizma([(p.Y_OS + R_KON, kp.Z0 - 0.02), (yp + 0.05, kp.Z0 - 0.02), (yp + 0.05, kp.z_niz(yp + 0.05)), (p.Y_OS + R_KON, kp.z_niz(p.Y_OS + R_KON))], s * (X_KON - 0.01), s * (X + 0.1))   # то же у концов
    b += kp.kub(kp.PL_X0, PAL_X1, yz, yz + kp.PL_T, kp.Z_PLN, p.Z_OS) + kp.prizma([(yz + 0.01, PAL_Z0), (yz + 0.01, p.Z_OS), (PAL_Y, p.Z_OS), (PAL_Y, PAL_Z1), (yz, PAL_Z0)], kp.PL_X0, PAL_X1)
                                                                            # палка
    b -= kp.prizma([(yz + kp.PZ_GL, kp.Z_PZ1), (yz + kp.PZ_GL, K_DOS + yz + kp.PZ_GL), (yz - 4.0, K_DOS + yz - 4.0), (yz - 4.0, kp.Z_PZ1)], -X_KC - 0.1, X_KC + 0.1)   # паз под зуб и верх балки — одной плоскостью 45°
    b -= kp.prizma([(yz - 0.01, kp.Z_PLN - 0.01), (yz + 0.7, kp.Z_PLN - 0.01), (yz - 0.01, kp.Z_PLN + 0.7)], kp.PL_X0 - 0.1, PAL_X1 + 0.1)
    for f, y, sy in ((0.2, yz, -1), (0.3, yp, 1)): b -= kp.prizma([(y + sy * 0.01, kp.Z1 - f), (y + sy * 0.01, kp.Z1 + 0.01), (y - sy * f, kp.Z1 + 0.01)], -X - 0.1, X + 0.1)
    for s in (1, -1):
        b -= bl.prizma_y([(s * (X + 0.01), kp.Z1 - 0.3), (s * (X + 0.01), kp.Z1 + 0.01), (s * (X - 0.3), kp.Z1 + 0.01)], yz - 0.1, yp + 0.1)
    return b


def telezhka2(xc=0.0):
    """Тележка — та же цельная плавающая (platforma_10.telezhka), но задняя стенка с зубом только на средних 2·X_ZUB мм, а её низ — плоскость 45° над балкой доски."""
    zs, yw = kp.Z1, kp.Y_Z - kp.RAIL_Z; x0, x1 = -p.TX, p.TX; zn = 14.0
    b = kp.kub(x0, x1, p.TY0, kp.Y_P, zs, 30.0); yt = yw + kp.ZB_L; zn_ = 18.7; zt = kp.Z_PZ1 - ZUB_V
    b += kp.prizma([(p.TY0, zs + 0.05), (yw, zs + 0.05), (yw, zt), (yt, zt), (yt, K_TEL + yt), (zn_ - K_TEL, zn_), (p.TY0, zn_)], -X_ZUB, X_ZUB)      # задняя стенка с зубом
    b += kp.kub(x0, x1, kp.Y_P - 0.01, p.TY1 + 1.0, zn, 30.0)
    # перёд: у передней грани доски вертикальная направляющая высотой H_NAPR (со скатом от самого верха перекошенная на ходу тележка вдавливала доску, и кнопка
    # щёлкала сама), ниже отступ и скат 45° — над лентой, как было
    yn, zn1, yr = kp.Y_P + ZAZ_PER, zs - H_NAPR, kp.Y_P + kp.RAIL_P
    zst = zs - H_NAPR / 2
    b -= kp.prizma([(kp.Y_P - 0.02, zn - 0.1), (yr + (zs - zn) + 0.1, zn - 0.1), (yr + H_NAPR, zn1), (yn + ST_NAPR, zn1), (yn + ST_NAPR, zst), (yn, zst), (yn, zs), (kp.Y_P - 0.02, zs)], x0 - 0.1, x1 + 0.1)
    b = kp.nazhat(b, -kp.A0)
    b &= kp.kub(x0 - 1, x1 + 1, p.TY0 - 1.0, p.TY1 + 1.0, 10.0, p.Z_VERH)
    b -= kp.prizma([(p.Y_KAR - 0.2, 9.0), (p.TY1 + 1, 9.0), (p.TY1 + 1, p.z_niza(p.TY1 + 1)), (p.Y_KAR - 0.2, p.z_niza(p.Y_KAR - 0.2))], x0 - 0.1, x1 + 0.1)
    b -= kp.prizma([(p.Y_KAR, p.Z_UV), (p.TY1 + 1, p.Z_UV), (p.TY1 + 1, p.z_potolka(p.TY1 + 1)), (p.Y_KAR, p.z_potolka(p.Y_KAR))], -p.X_SHCH, p.X_SHCH)
    b -= kp.kub(-p.X_SL, p.X_SL, p.Y_KAR, p.TY1 + 1, 9.0, p.Z_UV + 0.01)
    for s_ in (-1, 1):
        b -= kp.stolb([(s_ * p.X_SL, p.Y_KAR), (s_ * p.X_SHCH, p.Y_KAR), (s_ * p.X_SHCH, p.Y_U0 - (p.X_SHCH - p.X_SL)), (s_ * p.X_SL, p.Y_U0)], 9.0, p.Z_UV + 0.01)
    b -= Pos(0, bl.Y_V - DY_PR, p.Z_PLV + 0.3) * Cylinder(p.D_OTV / 2, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) + kp.kub(-p.D_OTV / 2, p.D_OTV / 2, bl.Y_V - DY_PR, p.TY1 + 2, p.Z_PLV + 0.3, 30.0)
    b -= kp.prizma([(p.TY0 - 2.0, p.Z_VERH - 1.0), (p.TY0 - 2.0, p.Z_VERH + 0.05), (p.TY0 + 0.75, p.Z_VERH + 0.05), (p.TY0 - 0.3, p.Z_VERH - 1.0)], x0 - 0.1, x1 + 0.1)
    b = kp.nazhat(kp.nazhat(b, p.TH_UP) & kp.kub(x0 - 1, x1 + 1, -20.0, p.Y_PERED, 0.0, 40.0), -p.TH_UP)
    return Pos(xc, 0, 0) * b


def planka2(xc=0.0):
    """Планка: плоская пластинка на бобышке ушка ленты, отверстие Ø2,2 с фаской; головка винта ложится сверху. Не даёт тележке подняться (над уступами щёк)."""
    b = kp.kub(xc - X_PL2, xc + X_PL2, Y_PL20, Y_PL21, Z_PLN2, Z_PLV2)
    b -= Pos(xc, bl.Y_V, Z_PLN2 - 0.1) * Cylinder(1.1, T_PL2 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b - Pos(xc, bl.Y_V, Z_PLV2 - 0.35) * Cone(1.1, 1.46, 0.36, align=(Align.CENTER, Align.CENTER, Align.MIN))


Z_GOL = Z_PLV2 + 0.85                                              # верх головки винта тележки: 22,09 — на 1,9 мм ниже верха тележки
def vint2(xc=0.0):
    """Винт М2 × 5 с потайной головкой: головка на планке, резьба в бобышке ушка Б и в ушке А."""
    return (Pos(xc, bl.Y_V, Z_GOL - 1.2) * Cone(1.0, 1.9, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN)) + Pos(xc, bl.Y_V, Z_GOL - 0.26) * Cylinder(1.9, 0.26, align=(Align.CENTER, Align.CENTER, Align.MIN))
            + Pos(xc, bl.Y_V, Z_GOL - 5.0) * Cylinder(1.0, 3.81, align=(Align.CENTER, Align.CENTER, Align.MIN)))


def lozhement(x0, x1):
    """Опора под балку доски: столб от пола, сверху вырез по кругу балки (с зазором ZAZ_LOZH). Доску при сборке кладут сюда сверху — балка сама встаёт по месту.
    Передняя губа ниже задней: выше z 16,5 она тоньше сопла."""
    return kp.kub(x0, x1, -7.0, -3.1, kp.Z_POL, Z_LOZH) - cyl_x(R_BAL + ZAZ_LOZH, x0 - 0.1, x1 + 0.1, p.Y_OS, p.Z_OS) - kp.kub(x0 - 0.1, x1 + 0.1, p.Y_OS, -3.0, 16.5, Z_LOZH + 0.1)


def derzhatel():
    """Держатель кнопки (в осях узла А): стенка с кнопкой, сзади неё ребро-подпорка, и две опоры-ложемента под балку доски — справа и слева от палки."""
    x0 = kp.XK + kp.N_SHAG / 2 + kp.D_OTV / 2 + 0.35; x1 = x0 + 2.5; xl1 = kp.PL_X0 - 0.3; xl0 = xl1 - 2.5
    reb = kp.kub(kp.XK - REB_X, kp.XK + REB_X, kp.Y_ST - REB_Y, kp.Y_ST + 0.01, kp.Z_POL - 0.01, REB_Z)                                    # ножки кнопки отгибаются внутрь и до ребра не достают 0,5 мм
    return kp.stenka() + reb + lozhement(x0, x1) + lozhement(xl0, xl1) + kp.kub(xl0, kp.PL_X0 + 0.1, -7.6, -6.19, kp.Z_POL, 16.4)    # левая опора привязана к стенке


def shchechka(x0, x1):
    """Щёчка боковины (в осях узла): пластина над окном ленты и позади него; верх ровный, к краям скосы 45°; от неё перемычка над окном до столба."""
    return kp.prizma([(Y_BK0, bl.Z_BK - 0.5), (Y_BK0, Z_SCH - (Y_SCH0 - Y_BK0)), (Y_SCH0, Z_SCH), (Y_SCH1, Z_SCH), (Y_SCH1 + Z_SCH - bl.Z_BD, bl.Z_BD), (p.Y_PER, bl.Z_BD), (p.Y_PER, bl.Z_BK - 0.5)], x0, x1)


def okno_lenty(x0, x1):
    """Окно под конец ленты; верхний задний угол срезан под 45° — между ним и дыркой щёчки KROMKA мм, до края ленты 0,35. Передний угол
    тоже срезан (0,9): там перемычка над окном переходит в столб, без среза — самое большое напряжение во всей боковине."""
    d = (D_SCH / 2 + KROMKA) * math.sqrt(2.0); c = p.Y_OS - p.Z_OS + d                                                             # линия y − z = c
    return kp.prizma([(bl.OK_Y0, bl.OK_Z0), (bl.OK_Y1, bl.OK_Z0), (bl.OK_Y1, bl.OK_Z1 - 0.9), (bl.OK_Y1 - 0.9, bl.OK_Z1), (c + bl.OK_Z1, bl.OK_Z1), (bl.OK_Y0, bl.OK_Y0 - c)], x0, x1)


def bokovina2(s):
    """Боковина блока на две дорожки: пластина 1,5 мм, окна под концы лент, на каждую доску — щёчка с дыркой под кончик балки, два отверстия с зенковкой под потайные винты."""
    b = kp.kub(s * kp.X_OP0, s * kp.X_D, Y_BK0, Y_BK1, kp.Z_POL, bl.Z_BK)
    for _, ya, r in UZ:
        sx = s if r < 0 else -s; x0, x1 = sx * kp.X_OP0, sx * kp.X_D; m0, m1 = sx * (kp.X_OP0 - 0.1), sx * (kp.X_D + 0.1)
        b = b + bl.na_mesto(shchechka(x0, x1), ya, r) - bl.na_mesto(okno_lenty(m0, m1), ya, r) - bl.na_mesto(cyl_x(D_SCH / 2, m0, m1, p.Y_OS, p.Z_OS), ya, r)
        b -= bl.na_mesto(Pos(sx * (kp.X_OP0 - 0.01), p.Y_OS, p.Z_OS) * Rot(0, 90 * sx, 0) * Cone(D_SCH / 2 + F_SCH + 0.01, D_SCH / 2, F_SCH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN)), ya, r)
    for y, z in VINTY_BOK[s]: b -= cyl_x(1.1, s * (kp.X_OP0 - 0.1), s * (kp.X_D + 0.1), y, z) + cyl_x(1.98, s * (kp.X_D - 0.28), s * (kp.X_D + 0.1), y, z) + Pos(s * (kp.X_D - 0.27), y, z) * Rot(0, -90 * s, 0) * Cone(1.98, 1.1, 0.88, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return b


def stolbik_per():
    """Передний столбик ролика дорожки 1 — часть основания: стенка 3 мм, в ней отверстие Ø5,7 под вал. Верх отверстия — скосы 45° и плоский мостик 2 мм (печать без
    поддержки). Дальний верхний угол срезан 2,4 × 2,4: у края хода на него опускается косынка ленты."""
    x0, x1, y0, y1 = -24.3, -14.6, 3.0, 6.05; zv = ZA + R_PER + 0.2; a = R_PER * math.sqrt(0.5); w = R_PER * math.sqrt(2.0) - (zv - ZA)
    b = kp.kub(x0, x1, y0, y1, kp.Z_POL - 0.01, Z_OPORA) - Pos(-XA, y0 - 0.1, ZA) * Rot(-90, 0, 0) * Cylinder(R_PER, y1 - y0 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b -= bl.prizma_y([(-XA - a, ZA + a), (-XA + a, ZA + a), (-XA + w, zv), (-XA - w, zv)], y0 - 0.1, y1 + 0.1)
    return b - bl.prizma_y([(x0 - 0.01, Z_OPORA - 2.4), (x0 + 2.4, Z_OPORA + 0.01), (x0 - 0.01, Z_OPORA + 0.01)], y0 - 0.1, y1 + 0.1)


def osnovanie():
    """Основание макета: пол 3 мм (моторная часть шире), заодно с ним два держателя кнопок, передние столбики роликов и уши под винты боковин; карманы и отверстия под
    задние столбики и салазки."""
    b = kp.kub(-33.7, 33.7, -50.45, -8.95, Z_NIZ, kp.Z_POL) + kp.kub(-kp.X_D, kp.X_D, -8.96, Y_OSN1, Z_NIZ, kp.Z_POL)
    for _, ya, r in UZ: b += bl.na_mesto(derzhatel(), ya, r) + bl.na_mesto(stolbik_per(), ya, r)
    for s in (-1, 1):
        b += kp.kub(*USHKO[s]); y, z = VINTY_BOK[s][1]; b -= cyl_x(0.85, s * 24.4, s * 19.9, y, z)
    for x0, x1, y0, y1 in STOLB.values(): b -= kp.kub(x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 0.5, kp.Z_POL + 0.5)
    for x, y in V_STOLB: b -= cyl_z(1.1, Z_NIZ - 0.1, 1.1, x, y) + Pos(x, y, Z_NIZ - 0.01) * Cone(2.0, 1.1, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, y in V_SAL: b -= cyl_z(0.85, Z_NIZ - 0.1, 1.1, x, y)
    return b


# ---------------------------------------------------------------- сетки: готовые детали привода и то, что из них переделано
def mf(v, f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))
def mkub(lo, hi): return m3.Manifold.cube([hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]]).translate(list(lo))
def mcy_y(r, y0, y1, x, z, n=72): return m3.Manifold.cylinder(y1 - y0, r, r, n).rotate([-90.0, 0, 0]).translate([x, y0, z])
def mcy_x(r, x0, x1, y, z, n=48): return m3.Manifold.cylinder(x1 - x0, r, r, n).rotate([0, 90.0, 0]).translate([x0, y, z])
def mcy_z(r0, r1, z0, z1, x, y, n=48): return m3.Manifold.cylinder(z1 - z0, r0, r1, n).translate([x, y, z0])
def mgab(m): b = m.bounding_box(); return np.array(b[:3]), np.array(b[3:])
def tela(b):
    """тело build123d → сетка manifold"""
    pth = os.path.join(OUT, "_tmp.stl"); export_stl(b, pth, tolerance=0.01, angular_tolerance=0.1); t = trimesh.load(pth); t.merge_vertices(); os.remove(pth); return mf(t.vertices, t.faces)
def vf(m): me = m.to_mesh(); return np.asarray(me.vert_properties)[:, :3].astype(np.float32), np.asarray(me.tri_verts).astype(np.int32)


def sobrat():
    """Все детали блока: {имя: (сетка, название, коллекция, цвет, печатать ли)}."""
    Z = np.load(os.path.join(H, "stl_platforma", "blok_klavishi_x2.npz"), allow_pickle=True); IM = [str(x) for x in Z["imena"]]
    G = {n: mf(Z["v%d" % i], Z["f%d" % i]) for i, n in enumerate(IM)}; CV = {n: tuple(float(c) for c in Z["cveta"][i]) for i, n in enumerate(IM)}; D = {}
    def dob(imya, m, nazv, kol, cvet, pech=""): D[imya] = (m, nazv, kol, cvet, pech)
    K = ["0. Основание", "1. Кнопки (ножками в стенки)", "2. Ролики, ленты, задние столбики (всё вместе сверху)", "3. Винты столбиков (снизу)", "4. Мотор А с венцом (сверху)", "5. Мотор Б с валом (сзади), втулка, венец",
         "6. Ушки лент (концы сходятся на переднем столбике)", "7. Доски с тележками и планками (сверху)", "8. Боковины (с боков, на кончики досок)", "9. Винты тележек (сверху)"]      # номера — как в ролике сборки (blok2_11_sborka.py)
    dob("osnovanie", tela(osnovanie()), "Основание с держателями кнопок и передними столбиками", K[0], (0.62, 0.63, 0.66), "PLA, полом на стол")
    for u, _, _ in UZ:
        dob("knopka" + u, G["knopka" + u].translate([0.0, 0.0, DZ_KN]), "[%s] Кнопка 6 × 3 × 4,3" % u, K[1], CV["knopka" + u]); dob("shtok" + u, G["shtok" + u].translate([0.0, 0.0, DZ_KN]), "[%s] Шток кнопки" % u, K[1], CV["shtok" + u])
    # столбики: у задних срезан верх под балку доски, снаружи площадка 0,2 мм до боковины и отверстие под её винт; передние — часть основания
    def zadnij(n, s):
        lo, hi = mgab(G[n]); x0, x1 = sorted((s * 24.5, s * 24.29)); y0, y1 = STOLB["zad1" if s < 0 else "zad2"][2:]
        m = (G[n] - mkub((lo[0] - 1, y0 - 0.1, Z_STZ), (hi[0] + 1, y1, hi[2] + 1))) + mkub((x0, y0, 1.1), (x1, y1, 12.0))                      # срезан только корпус, трубка под роликом цела
        return m - mcy_x(0.85, min(s * 24.6, s * 19.8), max(s * 24.6, s * 19.8), VINTY_BOK[s][0][0], VINTY_BOK[s][0][1])
    def pov(m): return m.rotate([0.0, 0.0, 180.0]).translate([0.0, 14.0, 0.0])                                                                    # деталь дорожки 1 → то же место дорожки 2
    zad = zadnij("stolbik_rolika1", -1)
    for u, f in (("1", lambda m: m), ("2", pov)): dob("stolbik_zad" + u, f(zad), "[%s] Задний столбик ролика с трубкой%s" % (u, " (сквозь неё идёт вал мотора Б)" if u == "1" else ""), K[2], CV["stolbik_rolika1"], "PLA, трубкой вверх")
    dob("rolik1", G["rolik1"], "[1] Ролик", K[2], CV["rolik1"], "PLA"); dob("rolik2", G["rolik2"], "[2] Ролик", K[2], CV["rolik2"], "PLA")
    vs = None
    for x, y in V_STOLB: v = mcy_z(1.0, 1.0, -0.9, 4.0, x, y) + mcy_z(1.9, 1.0, Z_NIZ, -0.9, x, y); vs = v if vs is None else vs + v
    dob("vinty_stolbikov", vs, "Винты столбиков М2 × 6 потайные, снизу (4 шт.)", K[3], (0.33, 0.35, 0.38))
    for n, nz in (("salazki_A", "Салазки мотора А"), ("salazki_B", "Салазки мотора Б"), ("motor_A", "Мотор А (GB1806)"), ("motor_B", "Мотор Б (GB1806)"), ("perehodnik_A", "Переходник мотора А"), ("perehodnik_B", "Переходник мотора Б"),
                  ("vint_motora_A", "Винты мотора А"), ("vint_motora_B", "Винты мотора Б"), ("shtyk_platforma_A", "Платформа мотора А со штыком"), ("vint_zvezdochki1", "[1] Винт венца М2 × 6 потайной")):
        dob(n, G[n], nz, K[5 if n.endswith("B") else 4], CV[n], "PLA" if n.startswith(("salazki", "perehodnik", "shtyk", "zvezd")) else "")
    sh = mcy_y(6.0, -6.4, -2.85, XA, ZA) - mcy_y(R_SHEJ, -6.5, -3.15, XA, ZA) - m3.Manifold.cylinder(3.8 - R_SHEJ + 0.02, R_SHEJ - 0.01, 3.81, 72).rotate([-90.0, 0, 0]).translate([XA, -3.16, ZA])
    def kvadr(x, a, b, y0, y1): return mkub((x - a / 2, y0, ZA - b / 2), (x + a / 2, y1, ZA + b / 2))
    plA = (D["shtyk_platforma_A"][0] - sh - mkub((XA - 10, -0.8, ZA - 10), (XA + 10, 5.0, ZA + 10))) + (kvadr(XA, KV, KV, -0.81, 0.69) - mcy_y(0.85, -0.9, 0.8, XA, ZA))   # шейка под балкой доски тоньше, вперёд — прежний конус 45°; квадрат 3,8
    D["shtyk_platforma_A"] = (plA,) + D["shtyk_platforma_A"][1:]
    venec = (G["zvezdochka1"] + mcy_y(3.6, -0.8, 1.15, XA, ZA)) - kvadr(XA, KV + KV_Z, KV + KV_Z, -0.81, 1.15)                                          # домашний венец, гнездо под квадрат 3,8
    dob("zvezdochka1", venec, "[1] Венец звёздочки", K[4], CV["zvezdochka1"], "PLA, зубьями на стол")
    plB = (G["platforma_B"] ^ mkub((-XA - 20, -14.0, -5.0), (-XA + 20, -9.95, 30.0))) + mcy_y(5.0, -9.96, Y_HV[1], -XA, ZA)                              # диск с четырьмя отверстиями и шейка; в них гнездо под хвост вала
    plB = plB - kvadr(-XA, HV[0] + 0.24, HV[1] + 0.24, Y_HV[0], Y_HV[1] + 0.1) - mcy_y(1.1, -13.5, Y_HV[0] + 0.1, -XA, ZA) - m3.Manifold.cylinder(0.91, 2.01, 1.1, 48).rotate([-90.0, 0, 0]).translate([-XA, -13.46, ZA])
    dob("platforma_B", plB, "Платформа мотора Б с гнездом под вал", K[5], CV["platforma_B"], "PLA, диском на стол, гнездом вверх")
    val = (mcy_y(2.7, Y_HV[1], Y_PLV, -XA, ZA) - mkub((-XA - 5, -10.0, ZA - 5), (-XA + 5, 15.0, ZA - KV / 2))) + kvadr(-XA, KV, KV, Y_PLV - 0.01, Y_VK) + kvadr(-XA, HV[0], HV[1], Y_HV[0], Y_HV[1] + 0.01)   # круг Ø5,4 с лыской
    val = val - mcy_y(0.85, 9.2, Y_VK + 0.1, -XA, ZA) - mcy_y(0.85, Y_HV[0] - 0.1, -5.95, -XA, ZA)
    dob("val_B", val, "Вал мотора Б Ø5,4: хвост — в платформу, квадрат — под венец", K[5], CV["platforma_B"], "PLA, лёжа, лыской на стол")
    dob("vint_vala", m3.Manifold.cylinder(0.9, 1.9, 1.0, 48).rotate([-90.0, 0, 0]).translate([-XA, -13.45, ZA]) + mcy_y(1.0, -12.56, -7.45, -XA, ZA), "Винт вала М2 × 6 потайной, сзади платформы Б", K[5], (0.33, 0.35, 0.38))
    dob("vtulka_B", mcy_y(4.94, 11.5, 13.2, -XA, ZA) - mcy_y(3.0, 11.4, Y_PLV, -XA, ZA) - kvadr(-XA, KV + KV_Z, KV + KV_Z, Y_PLV - 0.1, 13.3), "[2] Втулка-барабан на вал", K[5], CV["zvezdochka1"], "PLA, плашмя, стенкой на стол")
    dob("venec2", venec.translate([-2 * XA, 14.0, 0.0]), "[2] Венец звёздочки", K[5], CV["zvezdochka1"], "PLA, зубьями на стол")
    dob("vint_venca2", G["vint_zvezdochki1"].translate([-2 * XA, 14.0, 0.0]), "[2] Винт венца М2 × 6 потайной", K[5], CV["vint_zvezdochki1"])
    for m, zn in (("A", 1), ("B", -1)):
        vs = None
        for x, y in V_SAL:
            if x * zn > 0: v = mcy_z(1.0, 1.0, -1.5, 4.5, x, y) + mcy_z(1.9, 1.9, 4.5, 5.8, x, y); vs = v if vs is None else vs + v
        dob("vinty_salazok_" + m, vs, "Винты салазок %s М2 × 6 с цилиндрической головкой (2 шт.)" % ("А" if m == "A" else "Б"), K[4 if m == "A" else 5], (0.33, 0.35, 0.38))
    for u, _, _ in UZ:
        dob("lenta" + u, G["lenta" + u], "[%s] Лента" % u, K[2], CV["lenta" + u], "PETG, плашмя — стол 167 (бобышка сразу 2,4 мм); этот stl — уже согнутая, только для сцены"); dob("ushko_A" + u, G["lenta_flazhok_A" + u], "[%s] Ушко ленты А" % u, K[6], CV["lenta_flazhok_A" + u])
        dob("ushko_B" + u, G["lenta_flazhok_B" + u], "[%s] Ушко ленты Б (с бобышкой)" % u, K[6], CV["lenta_flazhok_B" + u])
    dsk, tel, pl, vn = kp.nazhat(doska(), -kp.A0), telezhka2(0.0), planka2(0.0), vint2(0.0)
    for u, ya, r in UZ:
        dob("doska" + u, tela(bl.na_mesto(dsk, ya, r)), "[%s] Доска-клавиша с балкой" % u, K[7], CV["klavisha1"], "PLA, лицом вниз")
        dob("telezhka" + u, tela(bl.na_mesto(tel, ya, r)), "[%s] Тележка" % u, K[7], CV["telezhka1"], "PLA, на задней грани, с полями")
        dob("planka" + u, tela(bl.na_mesto(pl, ya, r)), "[%s] Планка тележки (или шайба М2 Ø5)" % u, K[7], CV["planka1"], "PLA или PETG, плашмя")
        dob("vint_tel" + u, tela(bl.na_mesto(vn, ya, r)), "[%s] Винт тележки М2 × 5 потайной" % u, K[9], CV["vint_telezhki1"])
    for s, bk in ((-1, "L"), (1, "P")):
        if s < 0: levaya = tela(bokovina2(-1))
        dob("bokovina_" + bk, levaya if s < 0 else pov(levaya), "Боковина %s" % ("левая" if s < 0 else "правая"), K[8], CV["bokovina_L"], "PLA, внутренней стороной на стол (зенковки вверх)"); vs = None
        for y, z in VINTY_BOK[s]:                                                                                          # потайные: головка вровень с боковиной (x ±25,95)
            kon = m3.Manifold.cylinder(0.9, 1.0, 1.9, 48).rotate([0, 90.0 * s, 0]).translate([s * 24.85, y, z]); lo_, hi_ = sorted((s * 25.74, s * 25.95))
            v = mcy_x(1.0, min(s * 19.95, s * 24.9), max(s * 19.95, s * 24.9), y, z) + kon + mcy_x(1.9, lo_, hi_, y, z) - mkub((min(s * 25.5, s * 26.1), y - 0.25, z - 3.0), (max(s * 25.5, s * 26.1), y + 0.25, z + 3.0)); vs = v if vs is None else vs + v
        dob("vinty_bok_" + bk, vs, "Винты боковины %s М2 × 6 потайные (2 шт.)" % ("левой" if s < 0 else "правой"), K[8], (0.33, 0.35, 0.38))
    return D, K


if __name__ == "__main__":
    D, K = sobrat(); arr = {}; imena = []
    for i, (n, (m, nazv, kol, cvet, pech)) in enumerate(D.items()):
        v, f = vf(m); arr["v%d" % i] = v; arr["f%d" % i] = f; imena.append(n)
        if pech: trimesh.Trimesh(v, f, process=False).export(os.path.join(OUT, n + ".stl"))
    arr["imena"] = np.array(imena); arr["nazv"] = np.array([D[n][1] for n in imena]); arr["kol"] = np.array([D[n][2] for n in imena]); arr["cvet"] = np.array([D[n][3] for n in imena], np.float32); arr["kols"] = np.array(K)
    np.savez_compressed(os.path.join(OUT, "blok2.npz"), **arr)
    json.dump({"Y_OS": p.Y_OS, "Z_OS": p.Z_OS, "PLECHO": p.PLECHO, "A0": kp.A0, "TH": kp.TH, "TH_M": kp.TH_M, "TH_K": kp.TH_K, "TH_UP": p.TH_UP, "R_BAL": R_BAL, "R_KON": R_KON, "X_KON": X_KON, "X_PLECH": X_PLECH, "K_DOS": K_DOS,
               "D_SCH": D_SCH, "X_KC": X_KC, "X_SK": X_SK, "ZAZ_LOZH": ZAZ_LOZH, "Z_LOZH": Z_LOZH, "X_ZUB": X_ZUB, "Z_SCH": Z_SCH, "Z_VERH": p.Z_VERH, "TY0": p.TY0, "TY1": p.TY1, "D_OTV": p.D_OTV, "DY_PR": DY_PR, "Z_PLV": p.Z_PLV, "Z_PALKI": kp.Z_PLN, "Z_KN": kp.Z_KN, "PAL_X0": kp.PL_X0, "PAL_X1": PAL_X1, "PAL_Y": PAL_Y, "PAL_Z0": PAL_Z0, "Z_POLKA": kp.Z_POLKA, "REB_X": REB_X, "REB_Y": REB_Y, "X_ST0": kp.X_ST0, "X_ST1": kp.X_ST1, "Y_K2": kp.Y_K2, "KN_X": kp.KN_X},
              open(os.path.join(OUT, "param.json"), "w", encoding="utf-8"), indent=1)
    for f in os.listdir(OUT):                                      # убрать stl деталей, которых больше нет
        if f.endswith(".stl") and f[:-4] not in imena: os.remove(os.path.join(OUT, f))
    with open(os.path.join(OUT, "SPISOK.txt"), "w", encoding="utf-8") as fo:
        fo.write("Блок на две тележки для сборки дома: детали по порядку сборки (stl — в положении, как стоят в блоке)\n")
        for k in K:
            fo.write("\n%s\n" % k)
            for n in imena:
                if D[n][2] == k: lo, hi = mgab(D[n][0]); fo.write("   %-18s %-62s %5.1f × %5.1f × %5.1f мм  %s\n" % (n + (".stl" if D[n][4] else ""), D[n][1], *(hi - lo), ("печать: " + D[n][4]) if D[n][4] else ("часть ленты" if n.startswith("ushko") else "покупное")))
    print("деталей %d, из них печатных %d; файлы: stl_blok2/blok2.npz, SPISOK.txt" % (len(imena), sum(1 for n in imena if D[n][4])))
    for n in imena:
        m = D[n][0]; lo, hi = mgab(m); print("   %-18s x %6.1f…%5.1f y %6.1f…%5.1f z %5.1f…%4.1f  объём %7.1f  тел %d  %s" % (n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], m.volume(), len(m.decompose()), "" if m.status() == m3.Error.NoError else "ОШИБКА СЕТКИ"))
