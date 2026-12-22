from zap import *
S["osn"]=st("osn8"); S["bokl"]=st("bok6l"); S["bokp"]=st("bok6p")
s1=st("shtorka_1"); s4=st("shtorka_4"); N={"sht%d"%i:(s1 if i<3 else s4).translate((0,14*i,0)) for i in range(4)}
D=union([mov().translate((0,14*i,0)) for i in range(4)])
if __name__=="__main__":
  for n,a in list(N.items())+[(k,S[k]) for k in("osn","bokl","bokp")]:
    for k,v in list(S.items())+[("движ",D)]:
        if k==n: continue
        w=a^v; 
        if w.volume()>.03: print(n,"x",k,round(w.volume(),2),[round(t,2) for t in w.bounding_box()])
        elif k in("движ","lenta","priv","provoda") : print("  зазор",n,k,round(a.min_gap(v,2),2))
