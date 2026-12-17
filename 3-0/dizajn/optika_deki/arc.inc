  # Trace the sketched silhouette in the reference camera and project onto the actual shell.
  D=unit(np.array([-.27,-1.,1.08]));X=unit(np.cross([0,0,1],D));Y=np.cross(D,X)
  P=np.array([X,-Y])*1050/284@np.diag([-1.,1.,1.])
  A=P@T[:,:3];b=[525,320]+P@(pos-[0,533,0])
  tri=uv[np.array(list(d.values())[2][1])]
  xy=tri@A.T+b
  M2=(xy[:,1:]-xy[:,:1]).transpose(0,2,1)
  good=(abs(np.linalg.det(M2))>1e-8)&(xy[:,:,0].min(1)<404)&(xy[:,:,1].min(1)<420)&(xy[:,:,1].max(1)>235)
  inv=np.linalg.inv(M2[good]);origins=xy[good,0];tri=tri[good]
  def map2(path):
   ret=[]
   for p in path:
    c=np.einsum('ijk,ik->ij',inv,p-origins)
    j=np.where((c.min(1)>-1e-6)&(c.sum(1)<1.000001))[0]
    r=tri[j,0]+np.einsum('ij,ijk->ik',c[j],tri[j,1:]-tri[j,:1])
    ret.append(r[r[:,2].argmax(),:2])
   return np.array(ret)
  def bez(a,b,c,d,n):
   t=np.linspace(0,1,n)[:,None]
   return (1-t)**3*np.array(a)+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d
  lower=np.vstack((bez([399,380.65],[327,420],[192,395],[178,330],121)[:-1],bez([178,330],[173,306.786],[166,267],[161.3,243.9],65)))
  outline=map2(lower[2:-2]).tolist()+list(reversed(ridge))
  tang=np.gradient(lower,axis=0);normal=np.c_[-tang[:,1],tang[:,0]]/np.linalg.norm(tang,axis=1)[:,None]
  s=np.cumsum(np.linalg.norm(tang,axis=1));s/=s[-1]
  width=3+10*(1-np.exp(-s*7))+3*np.exp(-((s-.82)/.17)**2)
  def offset(k):return lower+normal*k[:,None]
  outer=offset(np.full(len(s),4.0))
  inner=offset(width+4)
  band=map2(np.vstack([outer[6:-9],inner[-15:9:-1]])).tolist()
  upper=map2(np.vstack([bez([352,363],[318,366],[243,332],[206,285],65),bez([206,285],[249,323],[310,356],[352,363],65)[1:-1]])).tolist()
