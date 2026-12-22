import json,copy
P='cad-00a4/project/try_it.tab.txt'; s=json.load(open(P,encoding='utf-8'))
room={"size":[2600,2600,2300],"at":[0,0],"color":"#4a4f58"}; fl={"material":"walnut"}
G="#1c8cff";C="#35e0ff";Y="#ffc23a"
def scena(t,part,idle,full,fin,props=None):
    d=copy.deepcopy(s["design"]); d["finish"].update({"palka%d"%i:fin for i in range(1,7)})
    li={"fon":{"on":[part+"1",part+"6"],"lm":2*idle,"color":G}}; li.update({"s%d"%i:{"on":part+str(i),"lm":idle,"color":G} for i in(2,3,4,5)})
    st=[]
    def ton(t0,i,c,b):
        st.append({"t":t0,"for":.04,"light":"s%d"%i,"lm":full,"color":c,"button":b})
        for k,x in enumerate((3,-2.4,1.8,-1.2,.6,0)):
            for q in("palka","skoba"): st.append({"t":round(t0+.02+.08*k,2),"for":.08,"change":q+str(i),"shift":[x,0,0],"hand":False})
        st.append({"t":t0+1.3,"for":1.0,"light":"s%d"%i,"lm":idle,"color":G})
    ton(1,3,C,"Струна 3"); ton(4,4,Y,"Струна 4"); ton(7,2,C,"Струна 2"); ton(10,5,Y,"Струна 5")
    f={"title":t,"seconds":13,"room":room,"floor":fl,"design":d,"camera":{"from":[62,50],"at":[0,285,38],"span":250},"lights":li,"steps":st}
    if props: f["props"]=props
    return f
o=[[-.05,-49],[.05,-49],[1,0],[.05,49],[-.05,49],[-1,0]]
mt={"mat%d"%i:{"on":"palka%d"%i,"at":[0,0,18.95],"turn":[-90,0,0],"shapes":[{"prism":o,"width":.4,"finish":"frosted","color":"#ffffff","ghost":True}]} for i in range(1,7)}
q=copy.deepcopy(s); q["title"]="Подсветка струн"; q["scenes"]= [scena("Струны А, снизу","kob",1,10,"frosted"),scena("Струны Б, с торца","led_b",.4,4,"lens",mt)]
json.dump(q,open("cad-00a4/project/struny.tab.txt","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
