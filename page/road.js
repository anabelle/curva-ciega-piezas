// The road from above, and its heights along it, read from the same files anybody would read.
// Barriers, signs and poles only say a station and a side: their place on the map is worked out here, a few metres from the line.
const COLOUR={lidar:'#0b6e99','from satellite, not checked':'#d97706'},OLD='#a9b2ba'
const get=async f=>(await fetch('road/'+f)).json()
export async function road(box,profile,switches){
  const canvas=box.querySelector('canvas'),label=box.querySelector('output'),pen=canvas.getContext('2d')
  const [line,table]=await Promise.all([get('line.geojson'),get('line.json')]),rows=table.rows,layers={},on={}
  const E=3,N=4,min=k=>rows.reduce((a,r)=>Math.min(a,r[k]),Infinity),max=k=>rows.reduce((a,r)=>Math.max(a,r[k]),-Infinity)
  const view={x:(min(E)+max(E))/2,y:(min(N)+max(N))/2,k:1},wide=max(E)-min(E),tall=max(N)-min(N)
  let ratio=1,asked=false
  const X=e=>(e-view.x)*view.k+canvas.width/2,Y=n=>canvas.height/2-(n-view.y)*view.k
  const path=points=>{pen.beginPath();points.forEach(([e,n],i)=>i?pen.lineTo(X(e),Y(n)):pen.moveTo(X(e),Y(n)))}
  const beside=(s,side,off)=>{const i=Math.min(rows.length-2,Math.floor(s/2)),a=rows[i],b=rows[i+1],t=s/2-i,x=b[E]-a[E],y=b[N]-a[N],l=Math.hypot(x,y)||1;return [a[E]+x*t+side*off*y/l,a[N]+y*t-side*off*x/l]}
  const inside=(e,n)=>{const x=X(e),y=Y(n);return x>-50&&y>-50&&x<canvas.width+50&&y<canvas.height+50}
  function draw(){
    asked=false;pen.clearRect(0,0,canvas.width,canvas.height);const m=view.k/ratio      // pixels of the page to a metre
    if(on.vegetation&&layers.vegetation){const s=Math.max(1,4*view.k);for(const [,,e,n,h] of layers.vegetation.rows)if(inside(e,n)){pen.fillStyle=`hsl(110 32% ${74-h*1.3}%)`;pen.fillRect(X(e)-s/2,Y(n)-s/2,s,s)}}
    if(on.houses&&layers.houses){pen.fillStyle='#8a7f74';for(const f of layers.houses.features){const g=f.properties.grid;if(inside(...g[0])){path(g);pen.fill()}}}
    pen.lineJoin=pen.lineCap='round'
    for(const f of line.features){const {from,to,heights}=f.properties;pen.strokeStyle=COLOUR[heights];pen.lineWidth=Math.max(2.5*ratio,6.6*view.k);path(rows.filter(r=>r[0]>=from&&r[0]<=to).map(r=>[r[E],r[N]]));pen.stroke()}
    if(m>.08){
      if(on.barriers&&layers.barriers){pen.strokeStyle='#3a4a5a';pen.lineWidth=1.6*ratio;for(const p of layers.barriers.lines){path(p);pen.stroke()}}
      for(const [k,c,r] of [['poles','#444',2],['signs','#e0a800',3]])if(on[k]&&layers[k]){pen.fillStyle=c;for(const [e,n] of layers[k].points)if(inside(e,n)){pen.beginPath();pen.arc(X(e),Y(n),r*ratio,0,7);pen.fill()}}
    }
    pen.fillStyle='#1d2730';pen.font=13*ratio+'px system-ui';const each=m>.35?200:m>.1?1000:5000
    for(let s=0;s<rows.length;s+=each/2){const r=rows[s];if(inside(r[E],r[N])){pen.beginPath();pen.arc(X(r[E]),Y(r[N]),2.4*ratio,0,7);pen.fill();pen.fillText('km '+r[0]/1000,X(r[E])+7*ratio,Y(r[N])-6*ratio)}}
  }
  const ask=()=>{if(!asked){asked=true;requestAnimationFrame(draw)}}
  function fit(){ratio=devicePixelRatio||1;canvas.width=box.clientWidth*ratio;canvas.height=box.clientHeight*ratio;view.k=Math.min(canvas.width/wide,canvas.height/tall)*.86;ask();heights()}
  const zoom=(f,px,py)=>{const e=view.x+(px-canvas.width/2)/view.k,n=view.y-(py-canvas.height/2)/view.k;view.k=Math.max(.01,Math.min(40,view.k*f));view.x=e-(px-canvas.width/2)/view.k;view.y=n+(py-canvas.height/2)/view.k;ask()}
  const held=new Map(),at=e=>{const b=canvas.getBoundingClientRect();return [(e.clientX-b.left)*ratio,(e.clientY-b.top)*ratio]}
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0016),...at(e))},{passive:false})
  canvas.addEventListener('dblclick',e=>zoom(2.5,...at(e)))
  canvas.addEventListener('pointerdown',e=>{canvas.setPointerCapture(e.pointerId);held.set(e.pointerId,at(e))})
  for(const k of ['pointerup','pointercancel'])canvas.addEventListener(k,e=>held.delete(e.pointerId))
  canvas.addEventListener('pointermove',e=>{
    const now=at(e),was=held.get(e.pointerId)
    if(was){
      const other=[...held].find(([id])=>id!==e.pointerId)?.[1]
      if(other)zoom(Math.hypot(now[0]-other[0],now[1]-other[1])/Math.max(1,Math.hypot(was[0]-other[0],was[1]-other[1])),...other)
      else{view.x-=(now[0]-was[0])/view.k;view.y+=(now[1]-was[1])/view.k;ask()}
      held.set(e.pointerId,now)
    }
    const E0=view.x+(now[0]-canvas.width/2)/view.k,N0=view.y-(now[1]-canvas.height/2)/view.k;let best,d=Infinity
    for(let i=0;i<rows.length;i+=5){const q=(rows[i][E]-E0)**2+(rows[i][N]-N0)**2;if(q<d){d=q;best=rows[i]}}
    label.textContent=`km ${(best[0]/1000).toFixed(2)} · ${best[1].toFixed(5)}, ${best[2].toFixed(5)} · ${best[5].toFixed(0)} m`
  })
  function heights(){
    const w=profile.width=profile.clientWidth*ratio,h=profile.height=profile.clientHeight*ratio,p=profile.getContext('2d'),low=Math.min(min(5),min(6))-60,high=Math.max(max(5),max(6))+60,end=rows.at(-1)[0]
    const x=s=>s/end*w,y=v=>h-(v-low)/(high-low)*h
    p.font=12*ratio+'px system-ui';p.fillStyle='#5b6873';p.strokeStyle='#e4e8eb';p.lineWidth=ratio
    for(let v=2000;v<high;v+=500){p.beginPath();p.moveTo(0,y(v));p.lineTo(w,y(v));p.stroke();p.fillText(v+' m',4*ratio,y(v)-3*ratio)}
    for(let s=5000;s<end;s+=5000)p.fillText('km '+s/1000,x(s),h-5*ratio)
    const curve=(k,colour,from,to)=>{p.strokeStyle=colour;p.lineWidth=1.6*ratio;p.beginPath();for(let i=from/2;i<=to/2;i+=5)p.lineTo(x(rows[i][0]),y(rows[i][k]));p.stroke()}
    curve(6,OLD,0,end);for(const f of line.features)curve(5,COLOUR[f.properties.heights],f.properties.from,f.properties.to)
  }
  const FILE={houses:'houses.geojson',barriers:'barriers.json',signs:'signs.json',poles:'poles.json',vegetation:'vegetation.json'}
  const READY={barriers:o=>({lines:o.rows.map(([a,b,side])=>Array.from({length:Math.ceil((b-a)/2)+1},(_,i)=>beside(Math.min(a+i*2,b),side,3.8)))}),signs:o=>({points:o.rows.map(([s,side])=>beside(s,side,5))}),poles:o=>({points:o.rows.map(([s,side])=>beside(s,side,7))})}
  for(const s of switches){const k=s.dataset.layer,set=async()=>{on[k]=s.checked;if(on[k])layers[k]??=(READY[k]??(o=>o))(await get(FILE[k]));ask()};s.onchange=set;set()}
  new ResizeObserver(fit).observe(box);fit()
  // For the pictures of the README (tools/share/pictures.mjs).
  return window.roadView={look(station,metres){const r=rows[Math.round(station/2)];view.x=r[E];view.y=r[N];view.k=canvas.width/metres;ask()},fit}
}
