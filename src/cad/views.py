import sys,numpy as np
from PIL import Image,ImageDraw
F=sys.argv[1]
V=[];vm={};cur=-1
for line in open(F,'r',errors='ignore'):
    c=line[:2]
    if c=='v ':
        p=line.split();V.append((float(p[1]),float(p[2]),float(p[3])))
    elif c=='us': cur=int(line.strip().rsplit('Material',1)[1])
    elif c=='f ':
        for t in line.split()[1:]:
            vm[int(t.split('/')[0])-1]=cur
V=np.array(V,dtype=np.float32);M=np.full(len(V),-1,np.int16)
idx=np.fromiter(vm.keys(),np.int64);M[idx]=np.fromiter(vm.values(),np.int16)
np.save('V.npy',V);np.save('M.npy',M)
S=0.03 # px per mm
x0,x1=-20400,400;y0,y1=-10400,400;z0,z1=-100,6100
W=int((x1-x0)*S);Hy=int((y1-y0)*S);Hz=int((z1-z0)*S)
rows=[]
for m in range(16):
    s=V[M==m]
    a=np.zeros((Hz,W),np.uint8);b=np.zeros((Hy,W),np.uint8);c=np.zeros((Hz,Hy),np.uint8)
    xi=((s[:,0]-x0)*S).astype(int);yi=((s[:,1]-y0)*S).astype(int);zi=(Hz-1-(s[:,2]-z0)*S).astype(int)
    a[zi,xi]=255;b[Hy-1-yi,xi]=255;c[zi,yi]=255
    row=Image.new('L',(W+Hy+30,Hz+Hy+30),40)
    row.paste(Image.fromarray(a),(0,20));row.paste(Image.fromarray(b),(0,Hz+25));row.paste(Image.fromarray(c),(W+20,20))
    ImageDraw.Draw(row).text((4,2),f'M{m} n={len(s)}',fill=255)
    rows.append(row)
for k in range(0,16,4):
    im=Image.new('L',(rows[0].width*2,rows[0].height*2))
    for j,r in enumerate(rows[k:k+4]): im.paste(r,((j%2)*r.width,(j//2)*r.height))
    im.save(f'mat{k//4}.png')
