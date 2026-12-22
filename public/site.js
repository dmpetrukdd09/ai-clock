(function(){
var SC=[
{id:"metaculus",name:"Metaculus crowd",date:"2031-01-01T00:00:00Z",note:"Metaculus community median for the first general AI system. Recent readings range from Sep 2030 to Nov 2031, so 1 Jan 2031 is an approximation."},
{id:"musk",name:"Musk",date:"2026-12-31T23:59:59Z",note:"Elon Musk said in January 2026 that AI smarter than any single human could arrive by the end of 2026. This deadline is days away."},
{id:"amodei",name:"Amodei",date:"2027-03-01T00:00:00Z",note:"Anthropic has said it expects powerful AI in late 2026 or early 2027. 1 Mar 2027 is an approximation, and 'powerful AI' is not identical to AGI."},
{id:"aschenbrenner",name:"Aschenbrenner",date:"2028-01-01T00:00:00Z",note:"Leopold Aschenbrenner's 2024 essay Situational Awareness points to AGI around 2027."},
{id:"kurzweil",name:"Kurzweil",date:"2029-12-31T23:59:59Z",note:"Ray Kurzweil has long predicted human-level AI by 2029."},
{id:"hassabis",name:"Hassabis",date:"2030-12-31T23:59:59Z",note:"Demis Hassabis gives roughly a 50% chance of AGI by 2030 and has said it may need one or two more breakthroughs."},
{id:"researchers",name:"AI researchers",date:"2047-12-31T23:59:59Z",note:"In a 2023 survey of 2,778 AI researchers the median chance of high-level machine intelligence reached 50% by 2047."}
];
function $(i){return document.getElementById(i)}
/* background */
var c=$("bg");
if(c&&c.getContext){
var x=c.getContext("2d"),mq=matchMedia("(prefers-reduced-motion: reduce)"),w,h,pts=[];
var size=function(){var d=devicePixelRatio||1;w=innerWidth;h=innerHeight;c.width=w*d;c.height=h*d;x.setTransform(d,0,0,d,0,0);
var n=Math.min(80,Math.floor(w*h/20000));pts=[];for(var i=0;i<n;i++)pts.push({x:Math.random()*w,y:Math.random()*h,vx:(Math.random()-.5)*.3,vy:(Math.random()-.5)*.3});draw()};
var draw=function(){x.clearRect(0,0,w,h);var col=getComputedStyle(document.documentElement).getPropertyValue("--acc").trim()||"#3b33d6";
x.strokeStyle=col;x.fillStyle=col;x.lineWidth=1;
for(var i=0;i<pts.length;i++){var a=pts[i];
for(var j=i+1;j<pts.length;j++){var b=pts[j],d=Math.hypot(a.x-b.x,a.y-b.y);
if(d<150){x.globalAlpha=(1-d/150)*.35;x.beginPath();x.moveTo(a.x,a.y);x.lineTo(b.x,b.y);x.stroke()}}
x.globalAlpha=.7;x.beginPath();x.arc(a.x,a.y,2,0,6.283);x.fill()}
if(!mq.matches)for(var k=0;k<pts.length;k++){var p=pts[k];p.x+=p.vx;p.y+=p.vy;if(p.x<0||p.x>w)p.vx*=-1;if(p.y<0||p.y>h)p.vy*=-1}};
var loop=function(){draw();if(!mq.matches)requestAnimationFrame(loop)};
addEventListener("resize",size);size();if(!mq.matches)loop();
}
/* today marker on the forecast plot */
var now=new Date(),y0=now.getUTCFullYear(),start=Date.UTC(y0,0,1),yf=y0+(now-start)/(Date.UTC(y0+1,0,1)-start);
document.querySelectorAll("[data-now]").forEach(function(el){el.style.left=((yf-2026)/22*100).toFixed(2)+"%"});
/* countdown with forecast chips */
if($("d")){
var box=$("chips"),cur=SC[0],end=new Date(cur.date);
var pick=function(id,fromUser){var s=SC.filter(function(v){return v.id===id})[0]||SC[0];cur=s;end=new Date(s.date);
$("scn").textContent=s.note;$("scn-name").textContent=s.name;
box.querySelectorAll("button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.id===s.id?"true":"false")});
if(fromUser&&history.replaceState){try{history.replaceState(null,"","#"+s.id)}catch(e){}}tick()};
SC.forEach(function(s){var b=document.createElement("button");b.type="button";b.textContent=s.name;b.dataset.id=s.id;b.onclick=function(){pick(s.id,true)};box.appendChild(b)});
var tick=function(){var t=Math.max(0,Math.floor((end-Date.now())/1000)),parts=[["d",86400],["h",3600],["m",60],["s",1]];
parts.forEach(function(p){$(p[0]).textContent=String(Math.floor(t/p[1])).padStart(p[0]==="d"?1:2,"0");t%=p[1]})};
setInterval(tick,1000);pick((location.hash||"").slice(1),false);
}
})();
