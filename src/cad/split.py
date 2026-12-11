# Clasifica las piezas del OBJ de CAD y genera OBJs por material en metros, ejes de la escena (X largo, Y arriba, Z ancho)
import sys,re,json
F,OUT=sys.argv[1],sys.argv[2]
CX,CY=-5112.5,6074.0
def tr(x,y,z): return ((y-CY)/1000.0,z/1000.0,(x-CX)/1000.0)
DROP=re.compile(r'tornillo|tuerca|arandela|calzo|cono_aislante|tapon',re.I)
MESH=re.compile(r'^(M_E|M__E|Malla)',re.I)
def cat(g):
    if DROP.search(g): return 'drop'
    if MESH.search(g): return 'mesh'
    if 'Vidrio' in g: return 'glass'
    if re.search(r'ilu_escuadra|Brazo_iluminacion|baculo',g,re.I): return 'light'
    if re.search(r'logo|GIMPADEL',g,re.I) and re.search(r'^Ch',g,re.I): return 'logo'
    return 'steel'
vs=[];faces={'steel':[],'glass':[],'logo':[],'light':[]};panels={};cur='drop';curg=None
for line in open(F,'r',errors='ignore'):
    c=line[:2]
    if c=='v ':
        p=line.split();vs.append(tr(float(p[1]),float(p[2]),float(p[3])))
    elif c=='g ':
        curg=line[2:].strip().split()[-1];cur=cat(curg)
    elif c=='f ':
        if cur=='drop': continue
        idx=[int(t.split('/')[0])-1 for t in line.split()[1:]]
        if cur=='mesh':
            b=panels.setdefault(curg,[[1e9]*3,[-1e9]*3])
            for i in idx:
                v=vs[i]
                for k in range(3):
                    if v[k]<b[0][k]:b[0][k]=v[k]
                    if v[k]>b[1][k]:b[1][k]=v[k]
        else:
            for j in range(1,len(idx)-1): faces[cur].append((idx[0],idx[j],idx[j+1]))
for k,fs in faces.items():
    used=sorted({i for f in fs for i in f});m={o:n+1 for n,o in enumerate(used)}
    with open(f'{OUT}/{k}.obj','w') as o:
        o.write(f'mtllib {k}.mtl\no {k}\nusemtl {k}\n')
        o.write(''.join('v %.4f %.4f %.4f\n'%vs[i] for i in used))
        o.write(''.join(f'f {m[a]} {m[b]} {m[c]}\n' for a,b,c in fs))
    open(f'{OUT}/{k}.mtl','w').write(f'newmtl {k}\nKd 0.5 0.5 0.5\n')
    print(k,len(fs),'tris',len(used),'verts')
P=[]
for g,(a,b) in panels.items():
    P.append({'n':g,'min':[round(x,4) for x in a],'max':[round(x,4) for x in b]})
json.dump(P,open(f'{OUT}/panels.json','w'))
print('panels',len(P))
for p in P: print(' ',p['n'][:60],[round(b-a,3) for a,b in zip(p['min'],p['max'])])
