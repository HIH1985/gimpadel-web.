// Iluminación LED perimetral: recortes sin el logo de terceros del cerramiento
const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/s/714859776558/scratchpad/led/',O='/home/user/gimpadel-estrategia/web/assets/img';
const jobs=[['18','led-perimetral-pistas',[480,800,1125],{left:0,top:790,width:1125,height:560}],['19','led-perimetral-detalle',[480,800,1125],{left:0,top:0,width:1125,height:1180}]];
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));
for(const [src,slug,ws,c] of jobs){const buf=await sharp(I+src+'.jpg').rotate().extract(c).modulate({saturation:1.08}).png().toBuffer();const mm=await sharp(buf).metadata();
 for(const w of ws){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:52,effort:6}).toFile(O+'/'+slug+'-'+w+'.avif');await r.clone().webp({quality:76,effort:6}).toFile(O+'/'+slug+'-'+w+'.webp');}
 await sharp(buf).jpeg({quality:80,mozjpeg:true}).toFile(O+'/'+slug+'-og.jpg');
 const e=[slug,mm.width,mm.height,ws];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);console.log(e.join(' '));}
fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));})();
