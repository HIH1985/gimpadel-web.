import sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
F=sys.argv[1]
V=np.load('V.npy')
fa=[];fm=[];cur=-1
for line in open(F,'r',errors='ignore'):
    c=line[:2]
    if c=='us': cur=int(line.strip().rsplit('Material',1)[1])
    elif c=='f ':
        p=line.split();fa.append((int(p[1].split('/')[0]),int(p[2].split('/')[0]),int(p[3].split('/')[0])));fm.append(cur)
Fc=np.array(fa,np.int64)-1;Fm=np.array(fm,np.int16)
n=len(V)
r=np.concatenate([Fc[:,0],Fc[:,1]]);c=np.concatenate([Fc[:,1],Fc[:,2]])
g=coo_matrix((np.ones(len(r),np.int8),(r,c)),shape=(n,n))
nc,lab=connected_components(g,directed=False)
fl=lab[Fc[:,0]]
mn=np.full((nc,3),1e18);mx=np.full((nc,3),-1e18)
np.minimum.at(mn,lab,V);np.maximum.at(mx,lab,V)
np.save('F.npy',Fc);np.save('Fm.npy',Fm);np.save('fl.npy',fl);np.save('cmin.npy',mn);np.save('cmax.npy',mx)
cnt=np.bincount(fl,minlength=nc)
d=np.sort(mx-mn,axis=1)
wire=(d[:,0]<9)&(d[:,1]<9)&(d[:,2]>250)
print('components',nc,'wire comps',wire.sum(),'wire faces',cnt[wire].sum(),'of',len(Fc))
print('wire diam sample',np.unique(np.round(d[wire][:,0],1))[:10])
