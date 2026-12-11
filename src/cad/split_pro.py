# Berilio Pro (OBJ exportado desde FBX, sin nombres de pieza): clasifica por componentes conexos y geometría
import json,numpy as np
V=np.load('V.npy');Fc=np.load('F.npy');Fm=np.load('Fm.npy');fl=np.load('fl.npy');mn=np.load('cmin.npy');mx=np.load('cmax.npy')
CX,CY=-10016.5,-4971.0
nc=len(mn);d=np.sort(mx-mn,axis=1)
cm=np.zeros(nc,int);cm[fl]=Fm
cat=np.full(nc,'steel',dtype=object)
cat[d[:,2]<80]='drop'                              # tornillería, grapas y pinzas
cat[(d[:,0]<9)&(d[:,1]<9)&(d[:,2]>250)]='mesh'     # alambres de 4 mm de la malla
cat[cm==3]='glass'
fc=cat[fl]
# báculos: caras por encima de 4,1 m junto a los 4 postes de luz, fuera del recinto
cen=V[Fc].mean(axis=1)
POLES=[(-16011,99),(-16011,-10041),(-4022,99),(-4022,-10041)]
lt=np.zeros(len(Fc),bool)
for px,py in POLES: lt|=((np.abs(cen[:,0]-px)<450)&(np.abs(cen[:,1]-py)<120)&(cen[:,2]>5900))|((np.abs(cen[:,0]-px)<=27)&(np.abs(cen[:,1]-py)<=52)&(cen[:,2]>3010))  # brazo + mástil desde 3 m
fc[lt&(fc=='steel')]='light'
# paneles de malla: agrupar alambres que se tocan
w=np.where(cat=='mesh')[0];par=list(range(len(w)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
a=mn[w]-6;b=mx[w]+6
for i in range(len(w)):
    o=np.where(np.all(a[i]<=b,axis=1)&np.all(b[i]>=a,axis=1))[0]
    for j in o: par[f(j)]=f(i)
groups={}
for i in range(len(w)): groups.setdefault(f(i),[]).append(w[i])
def tr(p): return [(p[0]-CX)/1000,p[2]/1000,-(p[1]-CY)/1000]
P=[]
for g in groups.values():
    lo=mn[g].min(0);hi=mx[g].max(0);A=tr(lo);B=tr(hi)
    P.append({'n':'malla','min':[round(min(A[k],B[k]),4) for k in range(3)],'max':[round(max(A[k],B[k]),4) for k in range(3)]})
json.dump(P,open('panels.json','w'))
print('panels',len(P))
for p in sorted(P,key=lambda p:(p['min'][0],p['min'][2])): print(' ',p['min'],[round(p['max'][k]-p['min'][k],3) for k in range(3)])
T=np.stack([(V[:,0]-CX)/1000,V[:,2]/1000,-(V[:,1]-CY)/1000],1)
for k in ['steel','glass','light']:
    fs=Fc[fc==k];used=np.unique(fs);m=np.full(len(V),-1);m[used]=np.arange(len(used))+1
    with open(f'{k}.obj','w') as o:
        o.write(f'mtllib {k}.mtl\no {k}\nusemtl {k}\n')
        np.savetxt(o,T[used],fmt='v %.4f %.4f %.4f');np.savetxt(o,m[fs],fmt='f %d %d %d')
    open(f'{k}.mtl','w').write(f'newmtl {k}\nKd 0.5 0.5 0.5\n')
    print(k,len(fs),'tris')
print('drop',(fc=='drop').sum(),'mesh',(fc=='mesh').sum())
