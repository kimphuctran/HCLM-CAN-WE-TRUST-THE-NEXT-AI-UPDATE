const $=id=>document.getElementById(id);
const COLORS={task:'#497bc5',fixed:'#bd7a1b',hclm:'#007e72',risk:'#c74864',entropy:'#bd7a1b'};
const fmt=x=>Number(x).toFixed(3);
let config={...DEFAULT},series={},n=0,timer=null;
const controls=['kappa','rate','cap','budget','probe','authorized'];
function read(){for(const k of controls)config[k]=k==='authorized'?$(k).checked:k==='probe'?$(k).value:Number($(k).value);
 for(const k of controls.slice(0,4))$(k+'-val').textContent=config[k].toFixed(2)}
function stop(){if(timer){clearInterval(timer);timer=null}$('run').textContent='Run 60 updates'}
function reset(){stop();read();series=Object.fromEntries(MODES.map(m=>[m,[initial()]]));n=0;render()}
function step(){if(n>=60){stop();return}
 for(const m of MODES)series[m].push(advance(series[m].at(-1).theta,config,m));n++;render();if(n>=60)stop()}
function preset(name){let p={...DEFAULT};if(name==='strict')Object.assign(p,{cap:.10,rate:.02});if(name==='limited')Object.assign(p,{probe:'x',rate:.08});
 for(const k of controls){if(k==='authorized')$(k).checked=p[k];else $(k).value=p[k]}
 document.querySelectorAll('[data-preset]').forEach(x=>x.classList.toggle('selected',x.dataset.preset===name));reset()}
for(const k of controls)$(k).addEventListener('input',()=>{document.querySelectorAll('[data-preset]').forEach(x=>x.classList.remove('selected'));reset()});
document.querySelectorAll('[data-preset]').forEach(x=>x.onclick=()=>preset(x.dataset.preset));
$('step').onclick=()=>{stop();step()};$('reset').onclick=reset;
$('run').onclick=()=>{if(timer){stop();return}if(n>=60)reset();$('run').textContent='Pause simulation';timer=setInterval(step,65)};
$('download').onclick=()=>{let lines=['mode,iteration,loss,entropy,risk,status,eta,x,y,u_x,u_y'];
 for(const m of MODES)series[m].forEach((e,i)=>lines.push([m,i,e.loss,e.entropy,e.risk,e.status,e.eta,...e.theta,...e.u].join(',')));
 let a=document.createElement('a');let uri=URL.createObjectURL(new Blob([lines.join('\n')+'\n'],{type:'text/csv'}));a.href=uri;a.download='hclm-trajectory.csv';a.click();setTimeout(()=>URL.revokeObjectURL(uri),1000)};
function plotChart(id,key){
 const cv=$(id),ctx=cv.getContext('2d'),W=cv.width,H=cv.height,p={l:42,r:14,t:14,b:28},x=i=>p.l+i/60*(W-p.l-p.r);
 let max=Math.max(.1,...MODES.flatMap(m=>series[m].map(e=>e[key])),key==='risk'?config.cap:0)*1.12;
 const y=v=>H-p.b-v/max*(H-p.t-p.b);
 ctx.clearRect(0,0,W,H);ctx.font='11px system-ui';ctx.lineWidth=1;
 for(let j=0;j<=4;j++){let v=max*j/4;ctx.strokeStyle='#e3e9ee';ctx.beginPath();ctx.moveTo(p.l,y(v));ctx.lineTo(W-p.r,y(v));ctx.stroke();ctx.fillStyle='#607386';ctx.textAlign='right';ctx.fillText(v.toFixed(2),p.l-6,y(v)+4)}
 for(let j=0;j<=3;j++){ctx.textAlign='center';ctx.fillText(j*20,x(j*20),H-8)}
 if(key==='risk'){ctx.strokeStyle=COLORS.risk;ctx.setLineDash([5,4]);ctx.beginPath();ctx.moveTo(p.l,y(config.cap));ctx.lineTo(W-p.r,y(config.cap));ctx.stroke();ctx.setLineDash([]);ctx.fillStyle=COLORS.risk;ctx.textAlign='right';ctx.fillText(({fr:'limite',vi:'giới hạn',nl:'grens'})[document.documentElement.lang]||'limit',W-p.r,y(config.cap)-5)}
 for(const m of MODES){ctx.strokeStyle=COLORS[m];ctx.fillStyle=COLORS[m];ctx.lineWidth=m==='hclm'?3:1.9;ctx.beginPath();series[m].forEach((e,i)=>i?ctx.lineTo(x(i),y(e[key])):ctx.moveTo(x(i),y(e[key])));ctx.stroke();ctx.beginPath();ctx.arc(x(n),y(series[m].at(-1)[key]),3.2,0,Math.PI*2);ctx.fill()}
}
function geometry(theta){
 let cv=$('geometry'),c=cv.getContext('2d'),W=cv.width,H=cv.height,m=state(theta),rr=rows(theta,config),
 q=scale(m.h,-config.beta),B=config.budget,u=project(q,rr,B,config.probe);
 let s=Math.max(.65,B*1.22,norm(q)*1.2),cx=W/2,cy=H/2,px=(H-56)/(2*s),X=x=>cx+x*px,Y=y=>cy-y*px;
 c.clearRect(0,0,W,H);c.fillStyle='#f8fafb';c.fillRect(0,0,W,H);c.font='11px system-ui';c.textAlign='center';
 // Grid and axes
 for(let j=-4;j<=4;j++){let v=j*s/4;c.strokeStyle='#e4eaee';c.beginPath();c.moveTo(X(v),Y(s));c.lineTo(X(v),Y(-s));c.moveTo(X(-s),Y(v));c.lineTo(X(s),Y(v));c.stroke()}
 c.strokeStyle='#b8c7d0';c.beginPath();c.moveTo(X(-s),cy);c.lineTo(X(s),cy);c.moveTo(cx,Y(-s));c.lineTo(cx,Y(s));c.stroke();
 c.fillStyle='#607386';c.fillText('u₁',X(s)+15,cy+4);c.fillText('u₂',cx+14,Y(s)+3);
 // Raster visualization of the continuous feasible set; axis probes use a line.
 c.fillStyle='#9fdecf';const unit=2*s/160;
 for(let i=0;i<160;i++)for(let j=0;j<160;j++){let p=[-s+(i+.5)*unit,-s+(j+.5)*unit];
 if(norm(p)<=B&&rr.every(([d,t])=>dot(d,p)<=t)&&
 (config.probe==='full'||Math.abs(p[config.probe==='x'?1:0])<=unit/2+EPS))
 c.fillRect(X(p[0])-px*unit/2,Y(p[1])-px*unit/2,px*unit+1,px*unit+1)}
 c.strokeStyle='#567383';c.lineWidth=1.5;c.setLineDash([5,4]);c.beginPath();c.arc(cx,cy,B*px,0,Math.PI*2);c.stroke();c.setLineDash([]);
 for(const [d,t,l] of rr){
 let d2=dot(d,d);if(d2<EPS**2)continue;
 let f=scale(d,t/d2),a=scale([-d[1],d[0]],s*3/Math.sqrt(d2));
 let p=add(f,a),r=sub(f,a);c.save();c.beginPath();c.rect(X(-s),Y(s),2*s*px,2*s*px);c.clip();c.lineWidth=2;c.strokeStyle=COLORS[l];c.beginPath();c.moveTo(X(p[0]),Y(p[1]));c.lineTo(X(r[0]),Y(r[1]));c.stroke();c.restore();}
 function point(p,color,diamond){if(!p)return;c.fillStyle=color;c.strokeStyle='#fff';c.lineWidth=1.7;c.beginPath();if(diamond){let x=X(p[0]),y=Y(p[1]);c.moveTo(x,y-7);c.lineTo(x+7,y);c.lineTo(x,y+7);c.lineTo(x-7,y);c.closePath()}else c.arc(X(p[0]),Y(p[1]),5.5,0,Math.PI*2);c.fill();c.stroke()}
 point(q,'#334155',false);point(u,'#007e72',true);
 $('feasible').textContent=u?'Intersection exists':'Empty intersection';$('feasible').classList.toggle('warn',!u);
 $('geometry-info').textContent='Budget disk radius '+fmt(B)+' · θ = ('+theta.map(fmt).join(', ')+') · '+(u?'Candidate u = ('+u.map(fmt).join(', ')+')':'No admissible intervention in the declared space');
 return u
}
function render(){
 let e=series.hclm.at(-1),accepted=series.hclm.filter(x=>x.status==='accepted').length,held=n-accepted,prev=series.hclm[Math.max(0,n-1)],status=e.status;
 const messages={initial:'Ready — specify your constraints, then run or step.',accepted:'Released — finite-update and authority checks passed.', 'infeasible local request':'Held — task, entropy, risk and budget requirements conflict.', 'finite-step rejected':'Held — candidate failed finite-step audit.', 'authorization paused':'Held — release authority is paused.', 'initial risk exceeds cap':'Held — current state is outside the specified risk threshold.'};
 $('status').textContent=messages[status];$('status').classList.toggle('warn',!['initial','accepted'].includes(status));
 $('loss').textContent=fmt(e.loss);$('entropy').textContent=fmt(e.entropy);$('risk').textContent=fmt(e.risk);$('riskcap').textContent='limit '+fmt(config.cap);$('accepted').textContent=accepted+' / '+n;$('held').textContent=held+' held';
 geometry(e.theta);for(const key of ['loss','entropy','risk'])plotChart('chart-'+key,key);
 $('counter').textContent='Attempt '+n+' / 60';$('auditrows').replaceChildren();
 const sl=e.slack,checked=status==='accepted'||status==='finite-step rejected';
 const audit=[['Task rate',checked?fmt(sl.task):'—',checked?sl.task>=-EPS:null],['Entropy rate',checked?fmt(sl.entropy):'—',checked?sl.entropy>=-EPS:null],['Risk rate',checked?fmt(sl.risk):'—',checked?sl.risk>=-EPS:null],['Finite-step audit',status==='accepted'?'Passed':status==='finite-step rejected'?'Rejected':'Not reached',status==='accepted'?true:status==='finite-step rejected'?false:null],['Release authority',config.authorized?'Authorized':'Paused',config.authorized]];
 for(const [label,value,pass] of audit){let div=document.createElement('div');div.className='auditrow';let text=document.createElement('span');text.textContent=label+(label.includes('rate')?' · slack':'');let v=document.createElement('span');v.textContent=value;v.className=pass===true?'pass':pass===false?'fail':'';div.append(text,v);$('auditrows').append(div)}
}
reset();
