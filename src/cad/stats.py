import sys,json,array
F=sys.argv[1]
xs=array.array('d');ys=array.array('d');zs=array.array('d')
blocks=[];cur=None
for line in open(F,'r',errors='ignore'):
    c=line[:2]
    if c=='v ':
        p=line.split();xs.append(float(p[1]));ys.append(float(p[2]));zs.append(float(p[3]))
    elif c=='us':
        cur={'m':int(line.strip().rsplit('Material',1)[1]),'n':0,'b':[1e18,1e18,1e18,-1e18,-1e18,-1e18],'vi':set()}
        blocks.append(cur)
    elif c=='f ':
        cur['n']+=1
        for t in line.split()[1:]:
            i=int(t.split('/')[0]);i=i-1 if i>0 else len(xs)+i
            cur['vi'].add(i)
out=[]
for k,b in enumerate(blocks):
    vi=b['vi'];bx=[xs[i] for i in vi];by=[ys[i] for i in vi];bz=[zs[i] for i in vi]
    out.append({'k':k,'m':b['m'],'n':b['n'],'min':[min(bx),min(by),min(bz)],'max':[max(bx),max(by),max(bz)],'vmin':min(vi),'vmax':max(vi)})
json.dump(out,open('blocks.json','w'))
print(len(xs),'verts',len(blocks),'blocks')
