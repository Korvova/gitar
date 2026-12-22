import json,os
P=os.path.dirname(os.path.abspath(__file__))+"/cad-00a4/project/"
fl=[n+str(i) for i in (1,2,3,4) for n in ("lenta","telezhka","zamok","cheka","shtok","rolik")]+["w_motory","w_motory2","w_knopki","w_stvol","w_shlejf","w_petlya","w_verh"]
def dr(t,f,j,to,b=None):
    d={"t":t,"for":f,"drive":j,"to":to,"hand":False}
    if b: d["button"]=b
    return d
hide=[{"t":0,"for":0.05,"change":n,"opacity":0,"hand":False} for n in ("kozh_porozhek","kozh_deka")]
hv=[{"t":0,"for":0.05,"change":n,"opacity":0,"hand":False} for n in ["butylka_1","butylka_2","butylka_3","kozh_deka","kozh_porozhek","bok_grif_p","bok_hvost_p","korob_1","korob_2","kryshka_kanala_1","kryshka_kanala_2","w_struny"]+[p+str(i) for p in ("modul","palka","skoba") for i in range(1,7)]]
def akk(t,pos,b): return [dr(t,1.2,"hod%d"%(i+1),-p,b if i==0 else None) for i,p in enumerate(pos)]
def zhat(t,to,b): return [dr(t,.3,"nazhim%d"%i,to,b if i==1 else None) for i in (1,2,3,4)]
J={"hod_grif":{"friction":"2 N","damping":"0.05 N·s/mm","sound":"motor"}}
for i in (1,2,3,4):
    J["hod%d"%i]={"friction":"0.3 N","damping":"0.02 N·s/mm"}; J["nazhim%d"%i]={"spring":"2 N·mm/deg","damping":"0.2 N·mm·s/deg"}
s={"title":"Try it","show":"world","format":"2.118","physics":6,"result":"illustrated","place":"workbench","design":{"fixed":True,"flexible":fl},"joints":J,
"camera":{"from":[58,36],"at":[0,100,0],"span":900},
"scenes":[
 {"title":"Смена лада","seconds":9,"readouts":[{"name":"Платформа от деки","joint":"hod_grif"}],"steps":[dr(.8,2.2,"hod_grif",170,"К порожку"),dr(3.8,1.2,"hod_grif",90,"На середину"),dr(6,1.4,"hod_grif",2,"К деке")]},
 {"title":"Провода","seconds":9,"camera":{"from":[62,42],"at":[0,250,0],"span":560},"steps":hv+[dr(.8,2.6,"hod_grif",170,"К порожку"),dr(4.6,2.6,"hod_grif",2,"К деке")]},
 {"title":"Аккорд","seconds":9,"camera":{"from":[55,42],"at":["osn",0,21,14],"span":190},"steps":hide+akk(.8,(-4.2,12.6,4.2,-12.6),"Первый аккорд")+zhat(2.6,2.6,"Нажать доски")+zhat(3.4,0,"Отпустить")+akk(4.6,(12.6,-12.6,-4.2,4.2),"Второй аккорд")+zhat(6.6,2.6,"Нажать снова")+zhat(7.4,0,"Отпустить ещё раз")}]}
s["scenes"].insert(2,{"title":"Фары","seconds":9,"camera":{"from":[-28,24],"at":[0,250,0],"span":620},
"lights":{"pered":{"on":["fara_led_l","fara_led_p"],"lm":500,"kelvin":6500},"zad":{"on":["zad_led_l","zad_led_p"],"lm":120,"color":"#ff2010"}},
"steps":[{"t":2.5,"light":"pered","lm":120,"button":"Приглушить"},{"t":2.5,"light":"zad","lm":30},{"t":5.5,"light":"pered","lm":500,"button":"Ярко"},{"t":5.5,"light":"zad","lm":120}]})
s["design"]["finish"]={"fara_steklo_l":"glass","fara_steklo_p":"glass",**{n+q:"frosted" for n in("fara_verh","fara_niz","zad_poloska") for q in("_l","_p")}}
json.dump(s,open(P+"try_it.tab.txt","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
