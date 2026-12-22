import json; P="cad-ca75/project/"
# кнопка висит на цветном кружке в стороне от струны, чтобы подпись её не закрывала
def pluck(t,s,lm0,lm,col,pult,name,fl="#1c8cff"):
    r=[{"t":t,"for":.04,"change":pult,"scale":.8,"button":name,"hand":False},{"t":t,"for":.04,"light":s,"lm":lm,"color":col},{"t":t+.5,"for":.2,"change":pult,"scale":1,"hand":False}]
    for i,x in enumerate((3,-2.4,1.8,-1.2,.6,0)):
        for p in("struna","skoba"): r.append({"t":round(t+.02+.08*i,2),"for":.08,"change":p,"shift":[x,0,0],"hand":False})
    return r+[{"t":t+1.5,"for":1,"light":s,"lm":lm0,"color":fl}]
flex=["struna","struna_r","struna_ch","w_a1","w_a2","w_b1","w_b2","lenta_1","lenta_2","diod_1","diod_2"]
spare={"struna_r":"frosted","struna_ch":"frosted"}
D=lambda f:{"fixed":True,"flexible":flex,"finish":{**spare,"struna":f}}
base={"seconds":7,"room":{"size":[1600,1600,1400],"at":[0,0],"color":"#5a6270"},"floor":{"material":"walnut"},"camera":{"from":[58,42],"at":[28,-13,5],"span":255}}
PR={"plafon":{"at":[0,0,800],"shapes":[{"box":[600,600,10],"color":"#ffffff"}],"fixed":True},
 "pult_g":{"at":[45,-88,0],"shapes":[{"cylinder":[8,3],"color":"#35e0ff"}],"fixed":True},"pult_y":{"at":[100,-1,0],"shapes":[{"cylinder":[8,3],"color":"#ffc23a"}],"fixed":True}}
def sc(title,f,on,lm0,svet,extra={}):
    L={"s":{"on":on,"lm":lm0,"color":"#1c8cff"},"komnata":{"on":"plafon","lm":"svet","color":"#86acff","toward":[0,0,-1],"beam":120}}
    if on[0][0]=="d": L["s"].update(toward=[0,-1,0],beam=120)
    return {"title":title,**base,"design":D(f),"lights":L,"props":{**PR,**extra},"sliders":[{"name":"Свет в комнате","id":"svet","range":[0,4*svet],"value":svet,"step":svet/10,"unit":"lm"}],
      "steps":pluck(1,"s",lm0,lm0*10,"#35e0ff","pult_g","Щипнуть, голубой")+pluck(4,"s",lm0,lm0*10,"#ffc23a","pult_y","Щипнуть, жёлтый")}
mat={"mat":{"on":"struna","at":[0,0,18.95],"turn":[-90,0,0],"shapes":[{"prism":[[-.05,-49],[.05,-49],[1,0],[.05,49],[-.05,49],[-1,0]],"width":.4,"finish":"frosted","color":"#ffffff","ghost":True}]}}
json.dump({"title":"Проба света","about":"Одна струна в полутёмной комнате: снизу и с торцов. Включите Show light","show":"world","format":"2.118","physics":6,"result":"illustrated","scenes":[
 sc("А, снизу","frosted",["lenta_1","lenta_2"],1,20),sc("Б, прозрачная","lens",["diod_1","diod_2"],.3,8,mat),sc("Б, обычный PETG","frosted",["diod_1","diod_2"],.3,8)]},open(P+"try_it.tab.txt","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
st=lambda t,n,**k:{"title":t,"note":n,**k}
mv=lambda *m:{"moves":list(m)}
json.dump({"title":"Сборка","about":"Купить, напечатать, собрать пробу А, потом пробу Б","show":"build","format":"2.118",
"buy":[{"name":"ESP32 DevKit и кабель USB","note":"Любой ваш","count":1},
{"name":"Адресная RGB COB 2,7 мм, 5 В","note":"Waveshare RGB-27-5V-160D-1M (34160). Нужно 100 мм. До реза пройти счёт адресов","count":1},
{"name":"SK6812 RGB 3535","note":"Кандидат из git: Ozon 2893873162, пачка 5. Нужны два. Те же, что для фар","count":1},
{"name":"74AHCT125","note":"Поднимает сигнал ESP32 с 3,3 до 5 В","count":1},
{"name":"Резистор 330 Ом","note":"По одному на каждый конец струны","count":2},
{"name":"Конденсатор 1000 мкФ, от 10 В","note":"Между 5 В и минусом","count":1},
{"name":"Конденсатор 0,1 мкФ","note":"По одному у каждого SK6812 и один у 74AHCT125","count":3},
{"name":"Провод AWG 30","note":"Три цвета, около 1 м каждого"},
{"name":"PETG прозрачный и чёрный","note":"Прозрачного около 10 г, чёрного около 70 г"},
{"name":"Проволока или пруток 1,5 мм","note":"Штифт держателя магнита, 5 мм длиной","count":1}],
"tools":["Паяльник с тонким жалом","Мультиметр с прозвонкой","Штангенциркуль","Острый нож","Пинцет","Клей и чёрная изолента"],
"before":[st("Счёт адресов до реза ленты","Прошить svet_proba.ino. Целую ленту подключить к её штатному концу. Послать «n» и смотреть: один адрес зажигает 12,5 мм или 83 мм. У Waveshare написано и то, и другое. Если 83 мм, отрезок 50 мм может не заработать: ленту не резать."),
 st("Измерить два диода","Лента принята 1,5 мм толщиной, SK6812 принят 3,5 x 3,5 x 1,9 мм.")],
"steps":[st("Лента А в желоба","Два отрезка по 50 мм. Стрелка на ленте с обеих сторон смотрит к середине: каждый отрезок питается со своего наружного конца.",**mv({"on":"osnova","up":"+z"},{"add":["lenta_1","lenta_2"],"on":"osnova","from":"+z"})),
 st("Провода ленты А наружу","На каждый конец три провода: 5 В, минус, данные. Прижать к планке, под пружиной не должно торчать.",**mv({"add":["w_a1","w_a2"],"on":"osnova","from":"+z"})),
 st("Держатель магнита на струну","Закрепить штифтом 1,5 мм. Магнит и датчик для света не нужны, но держатель даёт настоящую тень.",**mv({"add":"struna","on":"osnova","from":"+z"},{"add":"skoba","on":"struna","from":"+x"})),
 st("Крышки сверху","Просто надеть, они стоят внутри на бортиках. Струна не должна задевать щель, если её отклонить на 3 мм.",**mv({"add":["kryshka_1","kryshka_2"],"on":"osnova","from":"+z"})),
 st("Схема на макетке","ESP32 GPIO4 на вход 74AHCT125, выход через два резистора 330 Ом на два конца. Питание AHCT и света с вывода 5V платы. Все минусы вместе. OE у AHCT на минус. 1000 мкФ между 5 В и минусом.",show=["w_a1","w_a2"]),
 st("Прозвонить до включения","Без питания: между 5 В и минусом нет писка, данные не звонятся ни с 5 В, ни с минусом. Схему пусть посмотрит понимающий человек. Греется или пахнет: сразу выдернуть USB.",show=["w_a1","w_a2"]),
 st("Проба А, снизу","В темноте. Кнопка BOOT: щипок. Снять с одной выдержкой: фон, щипок, вид сбоку. Записать, видны ли точки диодов и насколько темно над датчиком.",show=["lenta_1","lenta_2","struna"]),
 st("Диоды Б в крышки","Снять крышки, отключить ленту А. SK6812 приклеить на площадку: посередине и вровень с нижним краем, светит на торец струны. Провода прижать к потолку крышки, 0,1 мкФ рядом с диодом.",**mv({"add":"diod_1","on":"kryshka_1","from":"-z"},{"add":"diod_2","on":"kryshka_2","from":"-z"},{"add":["w_b1","w_b2"],"on":"osnova","from":"+z"})),
 st("Проба Б, с торцов","Снова прозвонить, послать «b», надеть крышки. Три струны по очереди: гладкая, редкая насечка, частая. Снимать с той же выдержкой, что и А. Смотреть середину струны.",**mv({"add":["struna_r","skoba_r","struna_ch","skoba_ch"],"on":"osnova","from":"+z"}))],
"flexible":["w_a1","w_a2","w_b1","w_b2","struna","struna_r","struna_ch","diod_1","diod_2"]},open(P+"build_it.tab.txt","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
open(P+"printer.txt","w").write('{"name": "Bambu Lab P2S", "bed": [256, 256, 256]}')
open(P+"change.json","w",encoding="utf-8").write(json.dumps({"v":1,"summary":"Стенд на одну струну: свет снизу и с торцов"},ensure_ascii=False)) if False else None
