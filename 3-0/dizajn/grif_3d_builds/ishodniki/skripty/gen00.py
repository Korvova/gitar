import shutil,os,subprocess
S=os.path.dirname(os.path.abspath(__file__)); C=S+"/conv/"; P=S+"/cad-00a4/project/"; E8=S+"/cad-e58d/project/"
SH=373.55
TPU='material "TPU"\n  made by print(walls: 4, infill: 100, layer: 0.12)'
PLA='material "PLA"\n  made by print(walls: 4, infill: 40, layer: 0.12)\n  or made by print(process: "SLS"), material "PA12"'
PET='material "PETG"\n  made by print(walls: 8, infill: 100)\n  or made by print(process: "SLS"), material "PA12"'
def bought(m,d): return ('material "%s"\n  bought\n  designation "%s"'%(m,d)).replace('#"','')
ST="1018 steel"
# имя файла: (step, заголовок, цвет, материал, сдвиг y, комментарий)
D={
"plita":("shema2_00","Плита грифа 52 × 2","#aab0ba",'material "1018 steel"\n  made by laser then drill\n  or made by waterjet then drill, material "304 stainless"',SH,"Ладовая разметка нарисована на плите; материал - допущение: сталь"),
"osnovanie":("osn7","Основание платформы","#9aa0ab",PLA,0,"Пол 1 мм на весь блок: четыре одинаковых держателя кнопок и опоры досок, передние столбики; приливы под винты кожухов и низа"),
"kozh_porozhek":("kozh09d","Кожух моторов у порожка","#5d6472",PLA,0,"У кромки прорези под боковины и подрезка под опору доски; надевается сверху, держат три винта М2 с боков и торца"),
"kozh_deka":("kozh10d","Кожух моторов у деки","#5d6472",PLA,0,"У кромки прорези под боковины и ниша под передок четвёртой тележки; надевается сверху, держат три винта М2 с боков и торца"),
"niz_porozhek":("shema2_11","Низ кожуха, выступ под руку","#5d6472",PLA,SH,"Вместе с кожухом обхватывает плиту грифа"),
"tolkatel_2":("tol2n","Толкатель, часть у платформы","#6d7584",PLA,0,"Паз под жгут перенесён назад, к задней стенке: прежний закрывал мотор"),
"tolkatel_1":("shema2_04","Толкатель, часть с рейкой","#6d7584",PLA,SH,"Рейка под шестерню привода"),
"salazki_privoda":("shema2_01","Салазки толкателя в деке","#8d93a0",PLA,SH,"В них скользит толкатель"),
"motor_grifa":("shema2_02","Мотор хода вдоль грифа","#777d88",bought(ST,"LDO-36STH17-1004AHG, круглый NEMA 14"),SH,"Условное тело мотора"),
"shesternya":("shema2_03","Шестерня m1, 12 зубьев","#c9a04a",PLA,SH,"Гонит рейку толкателя"),
"nakonechnik":("nakonechnik","Накладка на конец грифа","#5d6472",PLA,SH,"Форма владельца: прямоугольник со скосом"),
"bokovina_l":("bok5l","Боковина, сторона 1","#8f97a6",PLA,0,"Дырки под кончики досок с одним шагом: все доски качаются в одну сторону"),
"bokovina_p":("bok5p","Боковина, сторона 2","#8f97a6",PLA,0,"Зеркальная по дыркам досок; винты стоят в других местах"),
"kronshtein":("kron5","Кронштейн мотора","#8d93a0",PLA,0,"Хвост поднят на приливы: винт М2 × 5 не доходит до плиты грифа; верхние углы срезаны под скосы кожуха"),
"stolbik":("stolbik_zad1","Задний столбик ролика","#a9aeb8",PLA,0,"Сквозь трубку идёт длинный вал соседней дорожки"),
"rolik":("rolik1","Ролик ленты","#d5d8de",PLA,0,"Крутится на трубке столбика"),
"venec":("zvezdochka1","Венец, 8 зубьев","#d5d8de",PLA,0,"Тянет ленту за отверстия"),
"vtulka":("vtulka_B","Втулка-барабан","#d5d8de",PLA,0,"Вторая половина барабана под лентой"),
"val":("val_B","Длинный вал","#7f8796",PLA,0,"Крутит среднюю дорожку сквозь ролик крайней"),
"disk_a":("disk_a4","Диск мотора А с квадратом","#7f8796",PLA,0,"Венец крайней дорожки сидит прямо на нём"),
"disk_b":("platforma_B","Диск мотора Б","#7f8796",PLA,0,"Гнездо под длинный вал"),
"perehodnik":("perehodnik_A","Переходник на ротор","#9aa0ab",PLA,0,"Привинчен к колоколу мотора"),
"motor":("pokupnoe_motor_A","Мотор тележки GB1806","#777d88",bought(ST,"GB1806 с датчиком AS5600"),0,"Условное тело мотора"),
"vinty_motora":("vinty_m1","Винты переходника","#c8ccd4",bought(ST,"Винты М2 x 6 потайные, 4 шт."),0,"Переходник к мотору"),
"vinty_diska":("vinty_m2","Винты диска","#c8ccd4",bought(ST,"Винты М2 x 6 потайные, 4 шт."),0,"Диск к переходнику"),
"vint_venca":("pokupnoe_vint_zvezdochki1","Винт венца","#c8ccd4",bought(ST,"Винт М2 x 6 потайной"),0,"Держит венец на квадрате"),
"vint_vala":("pokupnoe_vint_vala","Винт вала","#c8ccd4",bought(ST,"Винт М2 x 6 потайной"),0,"Стягивает вал с диском"),
"vinty_bok_l":("pokupnoe_vinty_bok_L","Винты боковины, пара 1","#c8ccd4",bought(ST,"Винты М2 x 6 потайные, 2 шт."),0,"Один винт заодно держит столбик ролика"),
"vinty_bok_p":("pokupnoe_vinty_bok_P","Винты боковины, пара 2","#c8ccd4",bought(ST,"Винты М2 x 6 потайные, 2 шт."),0,"Один винт заодно держит столбик ролика"),
"knopka":("pokupnoe_knopka1","Кнопка 6 × 3 × 4,3","#3f62c4",bought("ABS","Тактовая кнопка 6 x 3 x 4,3 мм, боковая, усилие 160 гс"),0,"Щёлкает, когда доску нажали"),
"shtok":("pokupnoe_shtok1","Шток кнопки","#e8e8ea",bought("ABS",""),0,"Идёт вместе с кнопкой"),
"lenta":("lenta_kolco","Лента на роликах","#ff9560",bought("PETG",""),0,"rough: лента стоит на месте, едет только её замок"),
}
# DEKA
WO="#a9754f"; EL="bought"
W=lambda d: 'material "PVC" (density: 3000 kg/m3)\n  bought\n  designation "%s"'%d
R="rough: провод в модели жёсткий, путь показан для сборки"
D.update({
"bok_grif":("bok_grif_f","Бок деки у грифа",WO,PLA,0,"rough: с гнездом фары и каналом провода; левый, правый - его отражение; поверхность упрощена, местами отличие от исходной до 1,4 мм. Печатать из git: detal_00-03"),
"bok_hvost":("bok_hvost_f","Бок деки у хвоста",WO,PLA,0,"rough: с гнездом красной полосы и каналом провода; поверхность упрощена, местами отличие от исходной до 1,4 мм. Печатать из git: detal_00-03"),
"bok_hvost_vhod":("bok_hvost_vh_f","Бок деки у хвоста, со входом питания",WO,PLA,0,"rough: гнездо под планку входа и красную полосу, канал 9 мм к коробу. Поверхность упрощена; те же вырезы перенести в печатную деталь из git"),
"vhod_planka":("vhod_planka","Планка входа USB-C","#3a3f4a",PLA,0,"Съёмная, с двумя полками под край платы триггера. Печатать лицом вниз"),
"vhod_modul":("vhod_modul","Плата PD-триггера","#2467b0",bought("FR4","PD-триггер USB-C на CH224K (PDSink), 11 x 25,7 мм, с переключателями и клеммником"),0,"Модуль, испытанный 30.10.2026. Высоты деталей сняты с фото: сверить штангенциркулем"),
"vhod_razem":("vhod_razem","Гнездо USB-C","#c8ccd4",bought(ST,""),0,"На плате триггера"),
"vhod_dip":("vhod_dip","Переключатели напряжения","#d23b34",bought("ABS",""),0,"Выставить до сборки. На 12 В включён только первый"),
"vhod_dip_r":("vhod_dip_r","Рычажки переключателей","#f2f2f2",bought("ABS",""),0,"На плате триггера"),
"vhod_klemma":("vhod_klemma","Клеммник VBUS и GND","#5fb35a",bought("ABS",""),0,"Сюда провод питания, VBUS - плюс"),
"vint_kozh_l":("vint_kozh_l","Винт кожуха М2 × 6, левый","#c8ccd4",bought(ST,"Винт М2 x 6 потайной"),0,"Прямо в прилив основания"),
"vint_kozh_p":("vint_kozh_p","Винт кожуха М2 × 6, правый","#c8ccd4",bought(ST,"Винт М2 x 6 потайной"),0,"Прямо в прилив основания"),
"vint_kozh_t":("vint_kozh_t","Винт кожуха М2 × 6, с торца","#c8ccd4",bought(ST,"Винт М2 x 6 потайной"),0,"Прямо в прилив основания"),
"vhod_vinty":("vhod_vinty","Винты планки М3 × 10","#c8ccd4",bought(ST,"Винты М3 x 10 потайные, 2 шт."),0,"Прямо в пластик бока"),
"w_pitanie":("w_pitanie","Провод питания от USB-C","#e05a2b",W("Двойной провод 2 x 0,75 мм2"),0,R),
"fara_plata":("fara_plata","Платки диодов в чашках","#2f7d4f",'material "FR4" (density: 1850 kg/m3)\n  bought\n  designation "Своя платка 8 мм под один SK6812 3535, 2 шт. на фару, заказать"',0,"rough: круглые платки 8 мм под один диод, их ещё надо сделать"),
"fara_led":("fara_led","Диоды ближнего и дальнего света","#f4f8ff",bought("ABS",""),0,"Из списка git. По одному в чашке, каждый управляется отдельно"),
"fara_chashki":("fara_chashki","Чашки фар на держателе","#c9ccd2",PLA,0,"Обе чашки смотрят вдоль грифа: левая по ходу луча - ближний свет, правая - дальний. На той же детали полка под белую ленту"),
"fara_linza_b":("fara_linza_b","Линза ближнего света","#eef4fa",bought("PMMA",""),0,"rough: размер линзы проверить, продавец пишет и 10, и 8 мм"),
"fara_linza_d":("fara_linza_d","Линза дальнего света","#eef4fa",bought("PMMA",""),0,"rough: размер линзы проверить, продавец пишет и 10, и 8 мм"),
"fara_kob":("fara_kob","Белая лента COB фары","#fff6dc",bought("silicone\" (density: 1200 kg/m3)#",""),0,"rough: толщина ленты 1,5 мм принята"),
"w_fara_v":("w_fara_v","Провода внутри фары","#4f9dde",W("Провод 0,08 мм2"),0,R),
"fara_shtifty":("fara_shtifty","Штифты стекла фары","#2b2e35",TPU,0,"Мягкий штифт держит стекло в гнезде, ширину подобрать пробой"),
"zad_led":("zad_led","Красная лента COB","#ff5a4a",bought("silicone\" (density: 1200 kg/m3)#",""),0,"rough: толщина ленты 1,5 мм принята"),
"w_fara":("w_fara","Провод фары","#4f9dde",W("Четыре жилы 0,08 мм2: 5 В, минус, данные диодов, минус белой ленты"),0,R),
"w_zad_l":("w_zad_l","Провод красной полосы, левый","#d04a5a",W("Две жилы 0,08 мм2: 5 В и управляемый минус"),0,R),
"w_zad_p":("w_zad_p","Провод красной полосы, правый","#d04a5a",W("Две жилы 0,08 мм2: 5 В и управляемый минус"),0,R),
"butylka_1":("deka04m","Верх деки, часть 1","#3a3f4a",PLA,0,"Добавлены отверстия под винты струнных модулей, гнёзда магнитов крышки и отверстие провода подсветки"),
"butylka_2":("deka05n","Верх деки, часть 2","#3a3f4a",PLA,0,"Добавлены отверстия модулей и окно под провода струн"),
"butylka_3":("deka06m","Верх деки, часть 3","#3a3f4a",PLA,0,"Добавлены гнёзда магнитов крышки пружин и отверстие провода подсветки"),
"dno_1":("deka07","Дно деки, часть 1",WO,PLA,0,"Как в git"),
"dno_2":("deka08","Дно деки, часть 2",WO,PLA,0,"Как в git"),
"korob_1":("deka09f","Короб деки, часть 1","#8d93a0",PLA,0,"Добавлены отверстия под винты лотка и провода фар"),
"korob_2":("deka10v","Короб деки, часть 2","#8d93a0",PLA,0,"Добавлены отверстия под винты лотка, отверстия и крючки под провода питания и задних огней"),
"kryshka_kanala_1":("kr_kan1","Крышка канала, часть 1","#9aa0ab",PLA,0,"Закрывает провода в толкателе"),
"kryshka_kanala_2":("kr_kan2","Крышка канала, часть 2","#9aa0ab",PLA,0,"Закрывает провода в толкателе"),
"lotok":("lotok_f","Лоток платы","#9aa0ab",PLA,0,"Стоит на дне короба, толкатель проходит под ним; печатать стоя"),
"plata":("plata","Плата управления, условная","#2f7d4f",'material "FR4" (density: 1850 kg/m3)\n  bought\n  designation "Плата управления 60 x 140 мм: ещё не разработана"',0,"rough: новой платы ещё нет: размер 60,4 x 140 и расстановка - предложение"),
"plata_detali":("plata_detali","ESP32 и драйверы на плате","#23262d",bought("ABS",""),0,"rough: условные тела"),
"plata_kolodki":("plata_kolodki3","Колодки и предохранитель на плате","#e8e8ea",bought("ABS","Колодка шлейфа 40, мотор 4, струны 10, питание, предохранитель 5 А, огни 6 шт."),0,"rough: условные тела"),
"vinty_lotka":("vinty_lot_l","Винты лотка М3 × 8","#c8ccd4",bought(ST,"Винты М3 x 8, 2 шт."),0,"Изнутри в стенки короба"),
"vinty_lotka_p":("vinty_lot_p","Винты лотка М3 × 8","#c8ccd4",bought(ST,"Винты М3 x 8, 2 шт."),0,"Изнутри в стенки короба"),
"w_motory":("w_motory","Провода моторов у порожка","#d9534f",W("2 жгута по 6 проводов"),0,R),
"w_motory2":("w_motory2","Провода моторов у деки","#d9534f",W("2 жгута по 6 проводов"),0,R),
"w_knopki":("w_knopki","Провода кнопок","#3f7be0",W("4 сигнала и общий"),0,R),
"w_stvol":("w_stvol","Общий жгут вниз, 29 жил","#d9534f",W("29 проводов диаметром 1 мм"),0,R),
"w_perehod":("w_perehod","Платка: жгут на шлейф","#2f7d4f",'material "FR4" (density: 1850 kg/m3)\n  bought\n  designation "Своя платка-переходник: 29 проводов на два шлейфа, заказать"',0,"rough: условная платка-переходник"),
"w_shlejf":("w_shlejf","Два шлейфа по 20 жил","#e8c547",W("Плоский шлейф 20 жил шаг 1,27, 2 шт."),0,"Лежит в канале толкателя и ездит с ним"),
"w_petlya":("w_petlya","Петля шлейфа","#e8c547",W("Середина тех же шлейфов"),0,"rough: петля катится вдвое медленнее платформы; настоящий шлейф гнётся, здесь три жёстких куска внахлёст"),
"w_verh":("w_verh","Шлейф к плате","#e8c547",W("Конец тех же шлейфов"),0,"Приклеен под лотком, загнут на плату"),
"w_motor_grifa":("w_motor_grifa","Провода NEMA 14","#8e5bd0",W("4 провода"),0,R),
"w_struny":("w_struny","Провода струн","#3fa66b",W("10 жил"),0,"rough: от окна в крышке до платы; под модулями не разведены"),
"str_modul":("str_modul","Струнный модуль","#5d6472",PLA,0,"Готовый модуль из git, датчик 49E. rough: место на деке - примерка"),
"str_palka":("str_palka","Струна с пружинами","#f2f2f2",'material "PETG"\n  made by print(walls: 4, infill: 100)',0,"Готовая деталь из git"),
"str_skoba":("str_skoba","Держатель магнита","#9aa0ab",PLA,0,"Готовая деталь из git"),
})
D.update({
"kr_strun_1":("kr_strun_1","Крышка пружин у грифа","#15171b",PLA,0,"Форма из git, AMS/Graphite, уточнена по модулям. Снимается с магнитов рукой. Печатать верхом на стол, без поддержек"),
"kr_strun_2":("kr_strun_2","Крышка пружин у хвоста","#15171b",PLA,0,"Форма из git, AMS/Graphite, уточнена по модулям. Снимается с магнитов рукой. Печатать верхом на стол, без поддержек"),
"magnit_1":("magnit_1","Магниты крышки у грифа","#c8ccd4",bought(ST,"Магнит 5 x 2 мм, 4 шт."),0,"Две пары, полярность проверить до клея"),
"magnit_2":("magnit_2","Магниты крышки у хвоста","#c8ccd4",bought(ST,"Магнит 5 x 2 мм, 4 шт."),0,"Две пары, полярность проверить до клея"),
"zhelob_1":("zhelob_1","Вариант А: желоба ленты у грифа","#15171b",PLA,0,"Держит ленту под струнами и не пускает свет вбок. На двустороннем скотче"),
"zhelob_2":("zhelob_2","Вариант А: желоба ленты у хвоста","#15171b",PLA,0,"Держит ленту под струнами и не пускает свет вбок. На двустороннем скотче"),
"str_kob":("str_kob","Вариант А: лента под струной","#e8f4ff",bought("silicone\" (density: 1200 kg/m3)#",""),0,"rough: толщина ленты 1,5 мм принята"),
"w_str_a1":("w_str_a1","Вариант А: провода у грифа","#3fa6d0",W("Три жилы: 5 В, минус, данные"),0,R),
"w_str_a2":("w_str_a2","Вариант А: провода у хвоста","#3fa6d0",W("Три жилы: 5 В, минус, данные"),0,R),
"str_plata_b1":("str_plata_b1","Вариант Б: плата диодов у грифа","#2f7d4f",'material "FR4" (density: 1850 kg/m3)\n  bought\n  designation "Только для варианта Б: своя платка 68 x 3,8 мм под 6 диодов"',0,"rough: плату ещё надо сделать, 68 x 3,8 мм"),
"str_plata_b2":("str_plata_b2","Вариант Б: плата диодов у хвоста","#2f7d4f",'material "FR4" (density: 1850 kg/m3)\n  bought\n  designation "Только для варианта Б: своя платка 68 x 3,8 мм под 6 диодов"',0,"rough: плату ещё надо сделать, 68 x 3,8 мм"),
"str_led_b":("str_led_b","Вариант Б: диоды в торцы струны","#f4f8ff",bought("ABS",""),0,"Светят в торец струны из-под крышек"),
"w_str_b1":("w_str_b1","Вариант Б: провода у грифа","#d08a3f",W("Три жилы: 5 В, минус, данные"),0,R),
"w_str_b2":("w_str_b2","Вариант Б: провода у хвоста","#d08a3f",W("Три жилы: 5 В, минус, данные"),0,R),
})
EXTRA={"plita":'  frame hod = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])\n  frame val = place(origin: [13, %g, 0], z: [0, 0, -1], x: [1, 0, 0])\n'%(545-SH),
"w_petlya":"  frame hod = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])\n",
"shesternya":'  frame val = place(origin: [13, %g, 0], z: [0, 0, -1], x: [1, 0, 0])\n'%(545-SH)}
os.makedirs(P,exist_ok=True)
T={1:([0,0,0],1),2:([0,14,0],-1),3:([0,28,0],1),4:([0,42,0],-1)}
def fr(n,o,s): return "  frame %s = place(origin: [%s], z: [0, 0, 1], x: [%d, 0, 0])\n"%(n,", ".join("%g"%v for v in o),s)
e="  frame hod = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])\n"
for i,(o,s) in T.items():
    e+=fr("dor%d"%i,o,s); 
    e+="  frame os%d = place(origin: [0, %g, 17.75], z: [%d, 0, 0], x: [0, 0, 1])\n"%(i,o[1]-4.6,-1)
    e+="  frame put%d = place(origin: [0, %g, 0], z: [%d, 0, 0], x: [0, 0, 1])\n"%(i,o[1],-1)
    if s<0: e+=fr("lic%d"%i,o,1)
e+=fr("pol2",[0,42,0],-1)
e+=fr("mot_b1",[-40.4,0,0],1)+fr("mot_b2",[40.4,42,0],-1)
e+=fr("kr_a1",[20.2,0,0],1)+fr("kr_b1",[-20.2,0,0],1)+fr("kr_a2",[-20.2,42,0],-1)+fr("kr_b2",[20.2,42,0],-1)
e+=fr("ven_b1",[-40.4,14,0],1)+fr("ven_b2",[40.4,28,0],-1)
EXTRA["osnovanie"]=e
names=set()
for n,(st,t,c,m,sh,com) in D.items():
    shutil.copy(C+st+".step",S+"/st_"+n+".step")
    imp='import("%s.step"%s)'%(n+"_f", ", origin: [0, %g, 0]"%sh if sh else "")
    com2="// rough: "+com[7:] if com.startswith("rough: ") else "// "+com
    open(P+n+".part.txt","w",encoding="utf-8",newline="\n").write('partdown 2\npart "%s" {\n  %s\n  color "%s"\n  %s\n  body = %s\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])\n%s}\n'%(t,m,c,com2,imp,EXTRA.get(n,"")))
def w(n,t): open(P+n+".part.txt","w",encoding="utf-8",newline="\n").write(t)
w("vinty_kron",'''partdown 2
part "Винты кронштейна М2 × 5" {
  material "1018 steel"
  bought
  designation "Винты М2 x 5 с цилиндрической головкой, 2 шт."
  color "#c8ccd4"
  // Кончик не доходит до плиты грифа 0,5 мм
  sketch rod_plan on xy(0.5) { rods = repeat(circle(d: 2), at: [[-10.25, -45.95], [5.75, -45.95]]) }
  rods = extrude(rod_plan, 5.1)
  sketch head_plan on xy(5.5) { heads = repeat(circle(d: 3.8), at: [[-10.25, -45.95], [5.75, -45.95]]) }
  heads = extrude(head_plan, 1.3)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
w("vinty_kozhuha",'''partdown 2
part "Винты низа платформы М3 × 10" {
  material "1018 steel"
  bought
  designation "Винты М3 x 10, 4 шт."
  color "#c8ccd4"
  // Снизу сквозь низ платформы в приливы основания
  sketch rod_plan on xy(-6.3) { rods = repeat(circle(d: 3), at: [[-31.4, -25.2], [31.4, -25.2], [-31.4, -13.2], [31.4, -13.2]]) }
  rods = extrude(rod_plan, 10)
  sketch head_plan on xy(-9.3) { heads = repeat(circle(d: 5.5), at: [[-31.4, -25.2], [31.4, -25.2], [-31.4, -13.2], [31.4, -13.2]]) }
  heads = extrude(head_plan, 3)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
for n in ("telezhka_0","doska_0","cheka","lenta_b_kolco"):
    t=open(E8+n+".part.txt",encoding="utf-8").read().replace("Сейчас: тележка","Тележка").replace("Сейчас: доска","Доска-клавиша").replace("Б: ч","Ч").replace("Б: з","З").replace("Та же лента, что лежит плоской рядом","")
    w(n,t)
for n in ("telezhka_old","doska_old"): shutil.copy(E8+n+".step.txt",P)
# сборка
U=[];J=[]
for n,t,c,k in (("fara_steklo","Стекло фары","#4a525c","Дымчатый прозрачный PETG. Сетка из git: optika_deki/AMS, L_Smoke"),("fara_verh","Верхняя светящаяся полоска","#eef3f7","Молочный PETG, печатается вместе со стеклом"),("fara_niz","Нижняя светящаяся полоска","#eef3f7","Молочный PETG, печатается вместе со стеклом"),("zad_poloska","Красная полоса сзади","#c4202c","Красный прозрачный PETG. Сетка из git: optika_deki/itog/Rear, Edge")):
    w(n,'partdown 2\npart "%s" {\n  material "PETG"\n  made by print(walls: 5, infill: 100, layer: 0.16)\n  color "%s"\n  // %s\n  body = import("%s_f.stl")\n  frame base = place(origin: [0, 0, 0], z: [0, 0, 1])\n}\n'%(t,c,k,n))
def use(n,f,extra=""): U.append('  use %s = part("%s.part"%s)'%(n,f,extra))
def fix(n,a,b="base"): J.append('  joint j_%s = fixed(%s, %s.%s, same_way: true)'%(n,a,n,b))
def add(n,f,a): use(n,f); fix(n,a)
L=['partdown 2','assembly "Гитара: гриф целиком" {']
def sec(t): L.append("  // "+t)
def flush():
    while U:
        L.append(U.pop(0)); L.append(J.pop(0))
sec("Неподвижное: плита грифа, накладка, салазки и мотор в деке")
use("plita","plita"); J.append('  joint j_plita = fixed(world, plita.base, same_way: true)')
for n in ("nakonechnik","salazki_privoda","motor_grifa"): add(n,n,"plita.base")
flush()
sec("Платформа едет вдоль грифа: 0 - у деки, 174 - у порожка")
use("osn","osnovanie"); J.append('  joint hod_grif = prismatic(plita.hod, osn.hod, same_way: true, limit: 0..174, at: 40)')
use("shesternya","shesternya"); J.append('  joint j_shesternya = revolute(plita.val, shesternya.val, same_way: true, follows: hod_grif, per_turn: 37.699, at: 21.97 deg)')
for n in ("tolkatel_2","tolkatel_1","kozh_porozhek","kozh_deka","niz_porozhek"): add(n,n,"osn.base")
add("vinty_kozh1","vinty_kozhuha","osn.base"); add("vinty_kozh2","vinty_kozhuha","osn.pol2"); 
for c in "lpt": add("vint_k%s1"%c,"vint_kozh_"+c,"osn.base"); add("vint_k%s2"%c,"vint_kozh_"+c,"osn.pol2")
flush()
sec("Приводы: две одинаковые половины, вторая повёрнута на 180 градусов")
for h,b in ((1,"base"),(2,"pol2")):
    for n in ("disk_a","disk_b","val","vint_vala","vtulka"): add("%s%d"%(n,h),n,"osn."+b)
    add("motor_a%d"%h,"motor","osn."+b); add("motor_b%d"%h,"motor","osn.mot_b%d"%h)
    add("pereh_a%d"%h,"perehodnik","osn."+b); add("pereh_b%d"%h,"perehodnik","osn.mot_b%d"%h)
    add("vinty_ma%d"%h,"vinty_motora","osn."+b); add("vinty_mb%d"%h,"vinty_motora","osn.mot_b%d"%h); add("vinty_da%d"%h,"vinty_diska","osn."+b); add("vinty_db%d"%h,"vinty_diska","osn.mot_b%d"%h)
    add("venec_a%d"%h,"venec","osn."+b); add("venec_b%d"%h,"venec","osn.ven_b%d"%h)
    add("vint_va%d"%h,"vint_venca","osn."+b); add("vint_vb%d"%h,"vint_venca","osn.ven_b%d"%h)
    for k in "ab": add("kron_%s%d"%(k,h),"kronshtein","osn.kr_%s%d"%(k,h)); add("vinty_k%s%d"%(k,h),"vinty_kron","osn.kr_%s%d"%(k,h))
    add("vinty_bl%d"%h,"vinty_bok_l","osn."+b); add("vinty_bp%d"%h,"vinty_bok_p","osn."+b)
add("bokovina_1","bokovina_l","osn.base"); add("bokovina_2","bokovina_p","osn.base")
flush()
X0={1:-12.6,2:-4.2,3:4.2,4:12.6}
for i,(o,s) in T.items():
    sec("Дорожка %d: все доски качаются в одну сторону; доска качается и жмёт кнопку, тележка едет поперёк грифа с замком ленты"%i)
    add("stolbik%d"%i,"stolbik","osn.dor%d"%i); add("rolik%d"%i,"rolik","osn.dor%d"%i)
    kn={1:"dor1",2:"lic2",3:"dor3",4:"lic4"}[i]
    add("knopka%d"%i,"knopka","osn."+kn); add("shtok%d"%i,"shtok","osn."+kn); add("lenta%d"%i,"lenta","osn.dor%d"%i)
    use("doska%d"%i,"doska_0"); J.append("  joint nazhim%d = revolute(osn.os%d, doska%d.hinge, same_way: true, limit: 0..3.49 deg, at: 0 deg)"%(i,i,i))
    use("telezhka%d"%i,"telezhka_0"); J.append("  joint hod%d = prismatic(doska%d.rail, telezhka%d.rail, same_way: true, limit: -21.1..21.1, at: %g)"%(i,i,i,-X0[i]))
    use("zamok%d"%i,"lenta_b_kolco"); J.append("  joint j_zamok%d = prismatic(osn.put%d, zamok%d.rail, same_way: true, follows: hod%d, ratio: 1, at: %g)"%(i,i,i,i,-X0[i]))
    add("cheka%d"%i,"cheka","zamok%d.base"%i); flush()
sec("Дека: 11 печатных деталей вокруг короба")
for n in ("korob_1","korob_2","dno_1","dno_2","butylka_1","butylka_2","butylka_3"): add(n,n,"plita.base")
for n in ("bok_grif","bok_hvost"):
    add(n+"_l",n if n=="bok_grif" else "bok_hvost_vhod","plita.base"); use(n+"_p",n,", mirror: yz"); fix(n+"_p","plita.base")
flush()
sec("Плата и её провода стоят в коробе")
for n in ("lotok","vinty_lotka","vinty_lotka_p","plata","plata_detali","plata_kolodki","w_verh","w_motor_grifa","w_struny"): add(n,n,"plita.base")
flush()
sec("Вход питания на нижнем боку у хвоста")
for n in ("vhod_planka","vhod_modul","vhod_razem","vhod_dip","vhod_dip_r","vhod_klemma","vhod_vinty","w_pitanie"): add(n,n,"plita.base")
flush()
sec("Фары: спереди «Хищник», сзади две красные полосы; вторая сторона - отражение")
for n in ("fara_steklo","fara_verh","fara_niz","fara_plata","fara_led","fara_chashki","fara_linza_b","fara_linza_d","fara_kob","fara_shtifty","w_fara","w_fara_v","zad_poloska","zad_led"):
    add(n+"_l",n,"plita.base"); use(n+"_p",n,", mirror: yz"); fix(n+"_p","plita.base")
for n in ("w_zad_l","w_zad_p"): add(n,n,"plita.base")
flush()
sec("Провода платформы: жгуты под лентами, вниз сквозь паз, дальше шлейф в канале толкателя")
for n in ("kryshka_kanala_1","kryshka_kanala_2","w_motory","w_motory2","w_knopki","w_stvol","w_perehod","w_shlejf"): add(n,n,"osn.base")
flush()
sec("Петля шлейфа катится вдвое медленнее платформы")
use("w_petlya","w_petlya"); J.append('  joint j_petlya = prismatic(plita.hod, w_petlya.hod, same_way: true, follows: hod_grif, ratio: 0.5, at: 20)')
flush()
sec("Струны правой руки: шесть готовых модулей, место на деке - примерка")
for i,x in enumerate((-30,-18,-6,6,18,30),1):
    L.append("  frame struna%d = place(origin: [%d, 285, 23.85], z: [0, 0, 1], x: [1, 0, 0])"%(i,x))
    for n in ("modul","palka","skoba","kob","led_b"): use("%s%d"%(n,i),"str_"+n); J.append("  joint j_%s%d = fixed(struna%d, %s%d.base, same_way: true)"%(n,i,i,n,i))
    flush()
sec("Крышки пружин на магнитах и подсветка струн: оставить один вариант, А или Б")
for n in ("kr_strun_1","kr_strun_2","magnit_1","magnit_2","zhelob_1","zhelob_2","w_str_a1","w_str_a2","str_plata_b1","str_plata_b2","w_str_b1","w_str_b2"): add(n,n,"plita.base")
flush()
L.append("}")
open(P+"main.asm.txt","w",encoding="utf-8",newline="\n").write("\n".join(L)+"\n")
