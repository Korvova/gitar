# Вкладка "Подсветка струн": приглушённая комната, подписи кнопок в стороне от струн
import json,copy,sys
P='cad-00a4/project/try_it.tab.txt'; s=json.load(open(P,encoding='utf-8'))
room={"size":[2600,2600,2300],"at":[0,0],"color":"#5a6270"}; fl={"material":"walnut"}
G="#1c8cff";C="#35e0ff";Y="#ffc23a"
# три щипка: огней в сцене не больше пяти, один отдан комнате
KN={3:(115,100,"Струна 3",C),4:(167,197,"Струна 4",Y),2:(219,294,"Струна 2",C)}
def scena(t,part,idle,full,fin,LM,props=None):
    d=copy.deepcopy(s["design"]); d["finish"].update({"palka%d"%i:fin for i in range(1,7)})
    li={"fon":{"on":[part+"1",part+"5",part+"6"],"lm":3*idle,"color":G}}
    li.update({"s%d"%i:{"on":part+str(i),"lm":idle,"color":G} for i in(2,3,4)})
    li["komnata"]={"on":"plafon","lm":"svet","color":"#86acff","toward":[0,0,-1],"beam":120}
    p={"plafon":{"at":[0,285,900],"shapes":[{"box":[900,900,10],"color":"#ffffff"}],"fixed":True}}
    for i,(x,y,_,c) in KN.items():
        p["pult%d"%i]={"at":[x,y,0],"shapes":[{"cylinder":[14,4],"color":c}],"fixed":True}
    p.update(props or {})
    st=[]
    def ton(t0,i):
        _,_,b,c=KN[i]
        st.append({"t":t0,"for":.04,"change":"pult%d"%i,"scale":.8,"button":b,"hand":False})
        st.append({"t":t0,"for":.04,"light":"s%d"%i,"lm":full,"color":c})
        for k,x in enumerate((3,-2.4,1.8,-1.2,.6,0)):
            for q in("palka","skoba"): st.append({"t":round(t0+.02+.08*k,2),"for":.08,"change":q+str(i),"shift":[x,0,0],"hand":False})
        st.append({"t":t0+.5,"for":.2,"change":"pult%d"%i,"scale":1,"hand":False})
        st.append({"t":t0+1.3,"for":1.0,"light":"s%d"%i,"lm":idle,"color":G})
    ton(1,3); ton(4,4); ton(7,2)
    return {"title":t,"seconds":10,"room":room,"floor":fl,"design":d,"camera":{"from":[62,50],"at":[75,246,15],"span":380},"lights":li,
      "props":p,"steps":st,"sliders":[{"name":"Свет в комнате","id":"svet","range":[0,4*LM],"value":LM,"step":LM/10,"unit":"lm"}]}
o=[[-.05,-49],[.05,-49],[1,0],[.05,49],[-.05,49],[-1,0]]
mt={"mat%d"%i:{"on":"palka%d"%i,"at":[0,0,18.95],"turn":[-90,0,0],"shapes":[{"prism":o,"width":.4,"finish":"frosted","color":"#ffffff","ghost":True}]} for i in range(1,7)}
q=copy.deepcopy(s); q["title"]="Подсветка струн"; q["scenes"]=[scena("Струны А, снизу","kob",1,10,"frosted",40),scena("Струны Б, с торца","led_b",.4,4,"lens",20,mt)]
json.dump(q,open("cad-00a4/project/struny.tab.txt","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))

if len(sys.argv)>1:   # проверочная копия: кадр в момент щипка
    for f in q["scenes"]:
        f["seconds"]=4; f["steps"]=[dict(x,t=round(x["t"]-3.0,2)) for x in f["steps"] if 4<=x["t"]<7][:14]; f["steps"]=[x for x in f["steps"] if x["t"]<1.3]; f["sliders"][0]["range"]=[f["sliders"][0]["value"]*.99,f["sliders"][0]["value"]]
    q["title"]="t"; json.dump(q,open(sys.argv[1],"w",encoding="utf-8"),ensure_ascii=False)
