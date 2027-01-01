// Three more roads from above, and their heights along them, read from the same files anybody would read: roads/<name>/line.json, and heights.json
// beside it where the heights are a file of their own (the climb to Patios, the Circunvalar: the cameras helped to fill them, so they carry another licence).
// A road is read when it comes in sight, once. The houses are read only when they are asked for. Nothing comes from outside this folder.
const ROADS=[
  {name:'patios',es:'Subida a Patios',en:'The climb to Patios',step:1},
  {name:'circunvalar',es:'La Circunvalar',en:'The Circunvalar',step:1},
  {name:'tunja',es:'Bogotá - Tunja',en:'Bogotá - Tunja',step:2}]
const COLOUR=['#0b6e99','#c2410c','#4d7c0f','#7c3aed']
// The plane of the game, in metres: enough to draw by, and the same for the houses, which come in degrees.
// The km of a point: its own column on the road to Tunja, its station over a thousand elsewhere.
const KX=111320*Math.cos(4.57*Math.PI/180),KY=110574,x=lon=>(lon+74)*KX,z=lat=>-(lat-4.57)*KY
const get=async f=>(await fetch('roads/'+f)).json()
const make=(tag,parent,text,more={})=>{const e=Object.assign(document.createElement(tag),more);if(text!=null)e.textContent=text;parent.append(e);return e}
const both=(parent,es,en)=>{make('span',parent,es,{lang:'es'});make('span',parent,en,{lang:'en'})}
const span=a=>{let lo=Infinity,hi=-Infinity;for(const v of a){if(v<lo)lo=v;if(v>hi)hi=v}return[lo,hi]}

export async function roads(box,houses){
  const views=ROADS.map(r=>{
    const figure=make('figure',box),title=make('figcaption',figure),map=make('div',figure,null,{className:'map'}),canvas=make('canvas',map),label=make('output',map),profile=make('canvas',figure,null,{className:'profile'})
    both(title,r.es,r.en)
    return {...r,figure,title,canvas,label,profile,lines:null,homes:null}
  })
  let ratio=1,wantHouses=houses.checked
  // The plane on the canvas: everything in sight, the same scale along both axes.
  const frame=v=>{const w=v.canvas.width,h=v.canvas.height,all=v.lines.flatMap(l=>l.points),[x0,x1]=span(all.map(p=>p[0])),[z0,z1]=span(all.map(p=>p[1])),k=Math.min(w/((x1-x0)*1.05||1),h/((z1-z0)*1.05||1))
    return {w,h,k,X:a=>(a-(x0+x1)/2)*k+w/2,Y:b=>(b-(z0+z1)/2)*k+h/2}}
  async function homes(v){if(v.homes||!wantHouses)return;v.homes=(await get(v.name+'/houses.geojson')).features.map(f=>f.geometry.coordinates[0].map(([a,b])=>[x(a),z(b)]))}
  async function read(v){
    const o=await get(v.name+'/line.json'),c=Object.fromEntries(o.columns.map((k,i)=>[k,i])),multi='line'in c,byName=new Map(),km='km'in c?r=>r[c.km]:r=>r[c.station]/1000
    // The height of a row: in the line file itself, or in heights.json, which has the same rows by line and station and no place of its own.
    const key=r=>(multi?r[c.line]+'|':'')+r[c.station]
    let height=r=>r[c.height]
    if(!('height'in c)){
      const h=await get(v.name+'/heights.json'),d=Object.fromEntries(h.columns.map((k,i)=>[k,i])),at=new Map(h.rows.map(r=>[((('line'in d)?r[d.line]+'|':'')+r[d.station]),r[d.height]]))
      if(at.size!==o.rows.length||o.rows.some(r=>!at.has(key(r))))console.error(v.name,'heights.json does not match line.json row for row')
      height=r=>at.get(key(r))
    }
    for(const r of o.rows){const name=multi?r[c.line]:'';if(!byName.has(name))byName.set(name,[]);byName.get(name).push([x(r[c.longitude]),z(r[c.latitude]),height(r),km(r)])}
    v.lines=[...byName].map(([name,points])=>({name,points}))
    // What there is of it, in numbers only: they read the same in both languages.
    for(const [i,l] of v.lines.entries()){
      const metres=typeof o.length==='object'?o.length[l.name]:o.length
      make('i',v.title,null,{className:'chip',style:'--c:'+COLOUR[i%4]})
      v.title.append((multi?l.name+': ':'')+(metres/1000).toFixed(2)+' km ')
    }
    const all=span(v.lines.flatMap(l=>l.points.map(p=>p[2])))
    v.title.append('· '+all[0].toFixed(0)+' - '+all[1].toFixed(0)+' m')
    await homes(v)
    draw(v)
  }
  function draw(v){
    if(!v.lines)return
    ratio=devicePixelRatio||1
    v.canvas.width=v.canvas.clientWidth*ratio;v.canvas.height=v.canvas.clientHeight*ratio
    const {w,h,k,X,Y}=frame(v),pen=v.canvas.getContext('2d')
    const path=points=>{pen.beginPath();points.forEach(([a,b],i)=>i?pen.lineTo(X(a),Y(b)):pen.moveTo(X(a),Y(b)))}
    const seen=(a,b)=>a>-60&&b>-60&&a<w+60&&b<h+60
    pen.clearRect(0,0,w,h)
    if(wantHouses&&v.homes){pen.fillStyle='#8a7f74';pen.strokeStyle='#b9b0a5';pen.lineWidth=ratio;for(const ring of v.homes)if(seen(X((ring[0][0]+ring[2][0])/2),Y((ring[0][1]+ring[2][1])/2))){path(ring);pen.fill();pen.stroke()}}
    pen.lineJoin=pen.lineCap='round'
    for(const [i,l] of v.lines.entries()){pen.strokeStyle=COLOUR[i%4];pen.lineWidth=Math.min(9*ratio,Math.max(2.5*ratio,80*k));path(l.points);pen.stroke()}
    // Every so many km a mark with its number; a number that would fall over another is left out.
    pen.fillStyle='#1d2730';pen.font=12*ratio+'px system-ui';const put=[]
    for(const l of v.lines){
      const ends=[l.points[0][3],l.points.at(-1)[3]],d=Math.sign(ends[1]-ends[0])||1
      let next=Math.ceil(Math.min(...ends)/v.step)*v.step
      for(const p of l.points)while((p[3]-next)*d>=0){
        const a=X(p[0]),b=Y(p[1]);pen.beginPath();pen.arc(a,b,3*ratio,0,7);pen.fill()
        if(a<w-34*ratio&&put.every(q=>Math.abs(q[0]-a)>34*ratio||Math.abs(q[1]-b)>16*ratio)){put.push([a,b]);pen.fillText(String(Math.round(next)),a+6*ratio,b-6*ratio)}
        next+=d*v.step
      }
    }
    // A bar of whole kilometres, the north, and the lines when there is more than one.
    const bar=[5,2,1].find(km=>km*1000*k<=w/4)??1
    pen.fillStyle='#1d2730';pen.fillRect(14*ratio,h-18*ratio,bar*1000*k,2.5*ratio);pen.fillText(bar+' km',14*ratio,h-24*ratio)
    pen.fillText('N',w-24*ratio,28*ratio);pen.beginPath();pen.moveTo(w-18*ratio,8*ratio);pen.lineTo(w-24*ratio,17*ratio);pen.lineTo(w-12*ratio,17*ratio);pen.fill()
    if(v.lines.length>1)for(const [i,l] of v.lines.entries()){pen.fillStyle=COLOUR[i%4];pen.fillRect(w-100*ratio,36*ratio+i*22*ratio,10*ratio,10*ratio);pen.fillStyle='#1d2730';pen.fillText(l.name,w-84*ratio,45*ratio+i*22*ratio)}
    // The heights along the km, one line for each carriageway.
    const p=v.profile,q=p.getContext('2d'),pw=p.width=p.clientWidth*ratio,ph=p.height=p.clientHeight*ratio,all=v.lines.flatMap(l=>l.points)
    const [k0,k1]=span(all.map(t=>t[3])),[h0,h1]=span(all.map(t=>t[2])),lo=Math.floor((h0-8)/50)*50,hi=Math.ceil((h1+8)/50)*50,each=hi-lo>400?100:50
    const PX=t=>(t-k0)/((k1-k0)||1)*pw,PY=t=>ph-(t-lo)/(hi-lo)*ph
    q.clearRect(0,0,pw,ph);q.font=11*ratio+'px system-ui';q.fillStyle='#5b6873';q.strokeStyle='#e4e8eb';q.lineWidth=ratio
    for(let t=lo+each;t<hi;t+=each){q.beginPath();q.moveTo(0,PY(t));q.lineTo(pw,PY(t));q.stroke();q.fillText(t+' m',4*ratio,PY(t)-3*ratio)}
    for(let t=Math.ceil(k0/v.step)*v.step;t<=k1+1e-9;t+=v.step)q.fillText(String(Math.round(t)),PX(t)-3*ratio,ph-4*ratio)
    q.fillText('km',pw-22*ratio,ph-16*ratio)
    for(const [i,l] of v.lines.entries()){q.strokeStyle=COLOUR[i%4];q.lineWidth=1.6*ratio;q.beginPath();for(let j=0;j<l.points.length;j+=5)q.lineTo(PX(l.points[j][3]),PY(l.points[j][2]));q.stroke()}
  }
  // What the pointer is over: its km, its place and its height.
  for(const v of views){
    v.canvas.onpointermove=ev=>{
      if(!v.lines)return
      const {X,Y}=frame(v),b=v.canvas.getBoundingClientRect(),a=(ev.clientX-b.left)*ratio,c=(ev.clientY-b.top)*ratio
      let best,d=Infinity
      for(const l of v.lines)for(let i=0;i<l.points.length;i+=2){const p=l.points[i],q=(a-X(p[0]))**2+(c-Y(p[1]))**2;if(q<d){d=q;best=p}}
      v.label.textContent=best&&d<(26*ratio)**2?`km ${best[3].toFixed(2)} · ${(4.57-best[1]/KY).toFixed(5)}, ${(best[0]/KX-74).toFixed(5)} · ${best[2].toFixed(0)} m`:''
    }
    v.canvas.onpointerleave=()=>{v.label.textContent=''}
  }
  const watch=new IntersectionObserver(all=>{for(const {target,isIntersecting:seen} of all)if(seen){const v=views.find(v=>v.figure===target);if(v&&!v.lines)read(v).catch(e=>console.error(v.name,e))}},{rootMargin:'400px'})
  for(const v of views)watch.observe(v.figure)
  houses.onchange=async()=>{wantHouses=houses.checked
    if(wantHouses)await Promise.all(views.filter(v=>v.lines).map(v=>homes(v).catch(e=>console.error(v.name,e))))
    for(const v of views)draw(v)}
  new ResizeObserver(()=>{for(const v of views)draw(v)}).observe(box)
}
