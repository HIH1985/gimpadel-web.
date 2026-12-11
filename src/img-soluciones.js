const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/s/714859776558/scratchpad/velar/im/',O='/home/user/gimpadel-estrategia/web/assets/img';
const jobs=[['b-004-016','cubierta-line-club',[480,551]],['b-005-023','cubierta-line-competition',[480,551]],['b-006-030','cubierta-arena-competition',[480,551]],
['b-007-035','cubierta-arena-premier',[480,551]],['b-004-017','cubierta-interior',[480,551]],['b-007-034','cubierta-arena-interior',[480,551]],
['b-002-003','cubierta-montaje',[480,800,1200],{l:0,t:0,w:1,h:.74}],['b-002-006','cubierta-montaje-estructura',[480,800,1200]],
['p-003-014','plataforma-nave',[480,735]],['p-003-015','plataforma-detalle-marco',[326]],['p-003-016','plataforma-detalle-paneles',[377]],['p-003-017','plataforma-detalle-anclaje',[308]]];
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));
for(const [src,slug,ws,c] of jobs){let b=sharp(I+src+'.png').flatten({background:'#ffffff'});const m=await b.metadata();
 if(c)b=b.extract({left:Math.round(m.width*c.l),top:Math.round(m.height*c.t),width:Math.round(m.width*c.w),height:Math.round(m.height*c.h)});
 const buf=await b.png().toBuffer();const mm=await sharp(buf).metadata();const ok=ws.filter(w=>w<=mm.width);
 for(const w of ok){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:52,effort:6}).toFile(`${O}/${slug}-${w}.avif`);await r.clone().webp({quality:76,effort:6}).toFile(`${O}/${slug}-${w}.webp`);}
 await sharp(buf).resize({width:Math.min(1200,mm.width)}).jpeg({quality:80,mozjpeg:true}).toFile(`${O}/${slug}-og.jpg`);
 const e=[slug,mm.width,mm.height,ok];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);console.log(e.join(' '));}
fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));})();
