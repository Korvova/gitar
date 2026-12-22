import json,os,sys
L=json.load(open('luch.json')); r=lambda v:[round(q,4) for q in v]; m=lambda v:[-v[0],v[1],v[2]]
P='cad-00a4/project/try_it.tab.txt'; s=json.load(open(P,encoding='utf-8'))
room={"size":[2600,2600,2300],"at":[0,0],"color":"#5a5f68"}; fl={"material":"walnut"}
i=[q["title"] for q in s["scenes"]].index("Фары")
lu=lambda k,q,lm:{"on":"fara_linza_%s_%s"%(k,q),"lm":lm,"kelvin":6500,"toward":r(L[k][1] if q=="l" else m(L[k][1])),"beam":30}
def st(t,d,n):
    o=[{"t":t,"for":.4,"light":a+q,"lm":v} for a,v in(("blizhnij",0 if d else 4),("dalnij",4 if d else 0)) for q in("_l","_p")]; o[0]["button"]=n; return o
f={"title":"Фары","seconds":14,"room":room,"floor":fl,"camera":{"from":[-48,30],"at":[-20,20,0],"span":470},
"lights":{"blizhnij_l":lu("b","l",4),"blizhnij_p":lu("b","p",4),"dalnij_l":lu("d","l",0),"dalnij_p":lu("d","p",0),"brovi":{"on":["fara_kob_l","fara_kob_p"],"lm":2.5,"kelvin":6500}},
"readouts":[{"name":"Бок грифа у деки","lux":["plita",-27.5,18,-3],"toward":[-1,0,0]},{"name":"Бок грифа у порожка","lux":["plita",-27.5,-150,0],"toward":[-1,0,0]}],
"steps":st(2.5,1,"Дальний свет")+[{"t":5.5,"for":2.2,"drive":"hod_grif","to":170,"hand":False,"button":"Платформа к порожку"}]+st(9,0,"Ближний свет")}
if len(sys.argv)>1: f["readouts"]=[{"name":n,"lux":["plita",x*27.5,y,-3],"toward":[x,0,0]} for n,x,y in(("LB",-1,18),("RB",1,18),("RD",1,-150))]
z={"title":"Огни сзади","seconds":7,"room":room,"floor":fl,"camera":{"from":[152,28],"at":[0,330,0],"span":560},
"lights":{"zad":{"on":["zad_led_l","zad_led_p"],"lm":4,"color":"#ff2010"},"brovi":{"on":["fara_kob_l","fara_kob_p"],"lm":2.5,"kelvin":6500}},
"steps":[{"t":2.5,"for":.4,"light":"zad","lm":1.6,"button":"Приглушить"},{"t":5,"for":.4,"light":"zad","lm":4,"button":"Ярко"}]}
s["scenes"][i:i+1]=[f,z]
d=s["design"]["finish"]
for q in("_l","_p"): d["fara_linza_b"+q]=d["fara_linza_d"+q]="glass"
json.dump(s,open(P,"w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
