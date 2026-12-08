// Rendert de meezing-speler offline naar WAV: node tools/klankvoorbeeld.js <pad/naar/psalm.html> <klank> <seconden> <uit.wav>
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{ const [,,html,instr,secs,out]=process.argv;
 const b=await chromium.launch(); const pg=await b.newPage();
 pg.on('pageerror',e=>console.error('PAGEERR',e.message));
 await pg.addInitScript(({instr,secs})=>{ localStorage.setItem('bg_instr',instr); localStorage.setItem('bg_tempo','4'); localStorage.setItem('bg_pitch','-2');
   OfflineAudioContext.prototype.resume=function(){return Promise.resolve();}; window.__bgAhead=1e6; window.__bgAC=new OfflineAudioContext(2,44100*(+secs),44100); },{instr,secs});
 await pg.goto('file://'+require('path').resolve(html)); await pg.click('#singBtn');
 const data=await pg.evaluate(async()=>{ const buf=await window.__bgAC.startRendering();
   const L=buf.getChannelData(0),R=buf.getChannelData(1),n=L.length; const dv=new DataView(new ArrayBuffer(44+n*4));
   const w=(o,s)=>{for(let i=0;i<s.length;i++)dv.setUint8(o+i,s.charCodeAt(i));};
   w(0,'RIFF');dv.setUint32(4,36+n*4,true);w(8,'WAVEfmt ');dv.setUint32(16,16,true);dv.setUint16(20,1,true);dv.setUint16(22,2,true);
   dv.setUint32(24,44100,true);dv.setUint32(28,44100*4,true);dv.setUint16(32,4,true);dv.setUint16(34,16,true);w(36,'data');dv.setUint32(40,n*4,true);
   let pk=0,ss=0; for(let i=0;i<n;i++){ const a=Math.abs(L[i]); if(a>pk)pk=a; ss+=L[i]*L[i];
     dv.setInt16(44+i*4,Math.max(-1,Math.min(1,L[i]))*32767,true); dv.setInt16(46+i*4,Math.max(-1,Math.min(1,R[i]))*32767,true); }
   let s=''; const u=new Uint8Array(dv.buffer); for(let i=0;i<u.length;i+=32768) s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));
   return {b64:btoa(s),pk,rms:Math.sqrt(ss/n)}; });
 fs.writeFileSync(out,Buffer.from(data.b64,'base64')); console.log(instr,'peak',data.pk.toFixed(3),'rms',data.rms.toFixed(4));
 await b.close(); })();
