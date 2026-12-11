const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/s/714859776558/scratchpad/lamilla/',O='/home/user/gimpadel-estrategia/web/assets/img';
const jobs=[['exterior','cubierta-obra-exterior',[480,800,1200,1600]],['aerea','cubierta-obra-aerea',[480,800,1200],{l:.02,t:0,w:.75,h:1}],
['interior','cubierta-obra-interior',[480,747],{l:0,t:.06,w:1,h:.62}],['montaje','cubierta-obra-montaje',[480,800,1200,1600]],['estructura','cubierta-obra-estructura',[480,800,1200]]];
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));
for(const [src,slug,ws,c] of jobs){let b=sharp(I+src+'.jpg').rotate();const m=await b.metadata();
 if(c)b=b.extract({left:Math.round(m.width*c.l),top:Math.round(m.height*c.t),width:Math.round(m.width*c.w),height:Math.round(m.height*c.h)});
 const buf=await b.png().toBuffer();const mm=await sharp(buf).metadata();const ok=ws.filter(w=>w<=mm.width);
 for(const w of ok){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:52,effort:6}).toFile(O+'/'+slug+'-'+w+'.avif');await r.clone().webp({quality:76,effort:6}).toFile(O+'/'+slug+'-'+w+'.webp');}
 await sharp(buf).resize({width:Math.min(1200,mm.width)}).jpeg({quality:80,mozjpeg:true}).toFile(O+'/'+slug+'-og.jpg');
 const e=[slug,mm.width,mm.height,ok];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);console.log(e.join(' '));}
fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));})();
const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/s/714859776558/scratchpad/lamilla2/',O='/home/user/gimpadel-estrategia/web/assets/img';
const jobs=[['11','cubierta-la-milla-panoramica',[480,800,1200,1600]],['16','proyecto-la-milla-del-rio',[480,800,1200,1600]]];
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));
for(const [src,slug,ws,c] of jobs){let b=sharp(I+src+'.jpg').rotate();const buf=await b.png().toBuffer();const mm=await sharp(buf).metadata();const ok=ws.filter(w=>w<=mm.width);
 for(const w of ok){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:52,effort:6}).toFile(O+'/'+slug+'-'+w+'.avif');await r.clone().webp({quality:76,effort:6}).toFile(O+'/'+slug+'-'+w+'.webp');}
 await sharp(buf).resize({width:Math.min(1200,mm.width)}).jpeg({quality:80,mozjpeg:true}).toFile(O+'/'+slug+'-og.jpg');
 const e=[slug,mm.width,mm.height,ok];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);console.log(e.join(' '));}
fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));})();
