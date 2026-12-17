from thin import *
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,2,figsize=(11,5.1),facecolor='#eef3f7')
for ax,a,title,length in zip(axes,(old,thin),('Исходная линза','Полая линза'),(10.13,1.3)):
 ax.set_aspect('equal');ax.set_xlim(-14,14);ax.set_ylim(-20,4);ax.axis('off')
 ax.set_title(title,loc='center',fontweight='bold',fontsize=16,color='#233347')
 for part,fc,ec in [(a,'#8ed7ea','#146078'),(board,'#385567','#233347'),(chips,'#ffc35b','#ac6423'),(cup,'#7b899e','#374552')]:
  for p in part.rotate((0,-90,0)).slice(-4).to_polygons():
   x,y=np.array(p).T
   ax.fill(y,-x,fc,ec=ec,lw=1.2)
 top=-.27
 ax.annotate('',(-.35,top),(-.35,top-length),arrowprops=dict(arrowstyle='<->',color='#a0351a',lw=1.6,shrinkA=0,shrinkB=0,mutation_scale=8))
 ax.text(1,-1.4-length*.28,('10,1 мм' if length>2 else '1,3 мм'),color='#982d16',fontsize=13,fontweight='bold',bbox=dict(boxstyle='round,pad=.19',facecolor='white',edgecolor='none'))
fig.text(.5,.045,'Разрез по оси первого RGB   /   голубой — пластик линзы, серый — отражатель, жёлтый — светодиод',ha='center',fontsize=11,color='#233347')
fig.subplots_adjust(left=.02,right=.98,bottom=.09,top=.89,wspace=.055)
fig.savefig('section.png',dpi=110)
