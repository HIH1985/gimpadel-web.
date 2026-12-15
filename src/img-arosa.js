const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/-home-user/edb3f475-f48b-5a3a-b6d4-fec0c9c11cd2/images/',O='/home/user/gimpadel-estrategia/web/assets/img';
const jobs=[['37','proyecto-arosa-lago-flotante',[480,800,1200,1600]],['40','flotante-arosa-amanecer',[480,800,1200]],['38','flotante-arosa-juego',[480,800,1200]],
['39','flotante-arosa-bosque',[480,800,1200]],['41','flotante-arosa-montaje',[480,800,1200]]];
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));
for(const [src,slug,ws] of jobs){const buf=await sharp(I+src+'.jpg').rotate().png().toBuffer();const mm=await sharp(buf).metadata();const ok=ws.filter(w=>w<=mm.width);
 for(const w of ok){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:52,effort:6}).toFile(`${O}/${slug}-${w}.avif`);await r.clone().webp({quality:76,effort:6}).toFile(`${O}/${slug}-${w}.webp`);}
 await sharp(buf).resize({width:Math.min(1200,mm.width)}).jpeg({quality:80,mozjpeg:true}).toFile(`${O}/${slug}-og.jpg`);
 const e=[slug,mm.width,mm.height,ok];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);console.log(e.join(' '));}
fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));})();
