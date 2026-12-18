/* HCLM analytic demonstrator: mirrors hclm.py, no dependencies. */
const EPS=1e-10, INITIAL=[.35,1.05], MODES=['task','fixed','hclm'];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1], add=(a,b)=>[a[0]+b[0],a[1]+b[1]],
 scale=(a,s)=>[a[0]*s,a[1]*s], sub=(a,b)=>add(a,scale(b,-1)), norm=a=>Math.hypot(...a);
const DEFAULT={kappa:.35,rate:.05,cap:.24,budget:.9,probe:'full',beta:1.2,step:.12,gamma:2,authorized:true};
function state([x,y]){return {loss:.5*((x-1.45)**2+(y-.12)**2),
 entropy:.25*(Math.log1p(x*x/.4)+Math.log1p(y*y/.4)),risk:.5*((x-.3)**2+(y-.7)**2),
 g:[x-1.45,y-.12],h:[.5*x/(.4+x*x),.5*y/(.4+y*y)],k:[x-.3,y-.7]}}
function rows(theta,s){let m=state(theta);return [[m.g,(1-s.kappa)*dot(m.g,m.g),'task'],
 [m.h,dot(m.g,m.h)-s.rate,'entropy'],[m.k,s.gamma*(s.cap-m.risk)+dot(m.k,m.g),'risk']]}
function project(q,rr,B,probe){
 if(probe!=='full'){let j=probe==='x'?0:1,lo=-B,hi=B;for(const [d,t] of rr){
 let a=d[j];if(Math.abs(a)<EPS){if(t < -EPS)return null}else if(a>0)hi=Math.min(hi,t/a);else lo=Math.max(lo,t/a)}
 if(lo>hi+EPS)return null;let u=Math.min(hi,Math.max(lo,q[j]));return j===0?[u,0]:[0,u]}
 let cs=[[0,0],q];if(norm(q)>EPS)cs.push(scale(q,B/norm(q)));
 for(const [d,t] of rr){let dd=dot(d,d);if(dd<EPS**2)continue;
 cs.push(sub(q,scale(d,(dot(d,q)-t)/dd)));
 let f=scale(d,t/dd),rem=B*B-dot(f,f);
 if(rem>=-EPS){let v=scale([-d[1],d[0]],Math.sqrt(Math.max(0,rem)/dd));cs.push(add(f,v),sub(f,v));}}
 for(let i=0;i<rr.length;i++)for(let j=i+1;j<rr.length;j++){let [a,b]=rr[i],[c,d]=rr[j],det=a[0]*c[1]-a[1]*c[0];if(Math.abs(det)>EPS)cs.push([(b*c[1]-a[1]*d)/det,(a[0]*d-b*c[0])/det])}
 let valid=cs.filter(u=>norm(u)<=B+EPS&&rr.every(([d,t])=>dot(d,u)<=t+EPS));
 valid.sort((a,b)=>dot(sub(a,q),sub(a,q))-dot(sub(b,q),sub(b,q)));return valid[0]||null
}
function advance(theta,s,mode){
 let m=state(theta),{g,h}=m,q=scale(h,-s.beta),rr=rows(theta,s);
 const event=(theta,status,u=[0,0],eta=0)=>({theta,status,u,eta,slack:Object.fromEntries(rr.map(([d,t,l])=>[l,t-dot(d,u)])),...state(theta)});
 let u;
 if(mode==='hclm'){
 if(!s.authorized)return event(theta,'authorization paused');
 if(m.risk>s.cap+EPS)return event(theta,'initial risk exceeds cap');
 u=project(q,rr,s.budget,s.probe);if(!u)return event(theta,'infeasible local request');
 }else u=mode==='fixed'?q:[0,0];
 let w=add(scale(g,-1),u),eta=s.step;
 if(mode!=='hclm')return event(add(theta,scale(w,eta)),'baseline',u,eta);
 for(let k=0;k<24;k++){let next=add(theta,scale(w,eta)),v=state(next);
 if(v.risk<=s.cap+EPS&&v.loss<=m.loss-.5*eta*s.kappa*dot(g,g)+EPS&&v.entropy<=m.entropy-.5*eta*s.rate+EPS)return event(next,'accepted',u,eta);
 eta*=.5}
 return event(theta,'finite-step rejected',u)
}
function initial(){return {theta:INITIAL.slice(),status:'initial',eta:0,u:[0,0],slack:{},...state(INITIAL)}}
function simulate(s=DEFAULT,steps=60){return Object.fromEntries(MODES.map(mode=>{
 let seq=[initial()];for(let i=0;i<steps;i++)seq.push(advance(seq.at(-1).theta,s,mode));return [mode,seq]}))}
if(typeof module!=='undefined')module.exports={state,rows,project,advance,simulate,DEFAULT};
