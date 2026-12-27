import fs from 'fs';import {Track,Race,RACERS} from '../public/js/sim.js';const T=new Track(JSON.parse(fs.readFileSync('public/assets/track.json')));
const go=(name,f)=>{const R=new Race(T,[RACERS[0]],{solo:true});const c=R.cars[0];while(R.time<2){c.gas=true;R.step(1/120)}const h0=c.h;const o=[];for(let i=0;i<=108;i++){f(c,i/120);if(i%27==0)o.push('t'+(i/120).toFixed(2)+' turn '+c.om.toFixed(2)+' ten '+c.ten.toFixed(2)+' lat '+c.loc.lat.toFixed(1));R.step(1/120)}console.log(name,'\n  '+o.join('\n  '))};
go('wind, no steer (should go straight)',(c)=>{c.wind=true;c.steer=0});
go('wind left, then centre at .45',(c,t)=>{c.wind=true;c.steer=t<.45?1:0});
go('wind left, then right at .45',(c,t)=>{c.wind=true;c.steer=t<.45?1:-1});
go('weave',(c,t)=>{c.wind=true;c.steer=Math.sin(t*14)>0?1:-1});
