// node render.js OUTDIR [t1,t2,...]
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const out=process.argv[2],ts=process.argv[3]?process.argv[3].split(',').map(Number):null,N=ts?ts.length:675;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});let nx=0;
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log(String(e)));await p.goto('file://'+__dirname+'/ishon.html');await p.evaluate(()=>ready);while(nx<N){const i=nx++;const d=await p.evaluate(t=>{draw(t);return c.toDataURL('image/jpeg',.95)},ts?ts[i]:i/30);fs.writeFileSync(`${out}/${String(i).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}}));await b.close()})()
