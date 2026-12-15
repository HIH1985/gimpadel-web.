const sharp=require('sharp'),fs=require('fs');const I='/tmp/claude-0/-home-user/edb3f475-f48b-5a3a-b6d4-fec0c9c11cd2/images/40.jpg',O='/home/user/gimpadel-estrategia/web/assets/img';
(async()=>{const mf=JSON.parse(fs.readFileSync(O+'/manifest.json'));const slug='proyecto-arosa-amanecer';
const buf=await sharp(I).extract({left:0,top:690,width:1414,height:760}).png().toBuffer();const ws=[480,800,1200,1414];
for(const w of ws){const r=sharp(buf).resize({width:w});await r.clone().avif({quality:55,effort:6}).toFile(`${O}/${slug}-${w}.avif`);await r.clone().webp({quality:80,effort:6}).toFile(`${O}/${slug}-${w}.webp`);}
await sharp(buf).resize({width:1200}).jpeg({quality:82,mozjpeg:true}).toFile(`${O}/${slug}-og.jpg`);
const e=[slug,1414,760,ws];const i=mf.findIndex(x=>x[0]==slug);if(i>=0)mf[i]=e;else mf.push(e);fs.writeFileSync(O+'/manifest.json',JSON.stringify(mf));console.log(e)})();
