const {chromium}=require('playwright'),fs=require('fs');(async()=>{const ts=process.argv[2]?process.argv[2].split(',').map(Number):null;
const b=await chromium.launch();const N=300;const work=async(w,W)=>{const p=await b.newPage();p.on('pageerror',e=>console.log(e));await p.goto('file://'+__dirname+'/ad.html');await p.evaluate(()=>ready);
for(let i=w;i<(ts?ts.length:N);i+=W){const t=ts?ts[i]:i/30;const d=await p.evaluate(t=>{draw(t);return c.toDataURL('image/jpeg',.96)},t);fs.writeFileSync(`${__dirname}/${ts?'out/s':'f/'}${String(i).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}};
await Promise.all([0,1,2,3].map(w=>work(w,4)));await b.close()})()
