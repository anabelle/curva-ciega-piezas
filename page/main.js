// The page: every model turning, and the road from above. Nothing comes from outside this folder.
import * as THREE from 'three'
import {camera,frame,load,makeScene} from './scene.js'
import {road} from './road.js'
import {roads} from './roads.js'

const root=document.documentElement,button=document.querySelector('#language')
const speak=l=>{root.lang=l;button.textContent=l==='es'?'English':'Español';document.title=l==='es'?'Curva Ciega: piezas para compartir':'Curva Ciega: parts to share'}
button.onclick=()=>speak(root.lang==='es'?'en':'es')
speak(root.lang)      // index.html chose it from the browser, before anything was drawn

const list=await(await fetch('page/list.json')).json(),cards=new Map()
const make=(tag,parent,text,more={})=>{const e=Object.assign(document.createElement(tag),more);if(text!=null)e.textContent=text;parent.append(e);return e}
const both=(parent,es,en)=>{make('span',parent,es,{lang:'es'});make('span',parent,en,{lang:'en'})}
for(const m of list){
  const a=make('article',document.querySelector('#'+m.kind+' .grid')),view=make('div',a,null,{className:'view'});a.dataset.id=m.id
  make('img',view,null,{src:'pictures/'+m.id+'.jpg',alt:m.name,loading:'lazy'})
  both(make('h3',a),m.es,m.name)
  const by=make('p',a);if(m.url){make('a',by,m.title,{href:m.url});by.append(' · ',m.author,' · ')}by.append(m.licence);if(m.kind==='ours')both(by,' · De los autores de Curva Ciega',' · By the authors of Curva Ciega')
  const p=make('p',a);m.files.forEach((f,i)=>{if(i)p.append(' · ');make('a',p,f.split('/').pop(),{href:f,download:''})})
  cards.set(view,m)
}
// One renderer for all: each card in sight is drawn in turn and copied to its own canvas. What goes out of sight is let go.
const size=[480,360],renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});renderer.setSize(...size,false)
const scene=makeScene(renderer),live=new Map(),calm=matchMedia('(prefers-reduced-motion: reduce)').matches
const drop=o=>o.traverse(m=>{m.geometry?.dispose();for(const t of [m.material].flat())if(t){for(const v of Object.values(t))v?.isTexture&&v.dispose();t.dispose()}})
const watch=new IntersectionObserver(all=>{for(const {target,isIntersecting:seen} of all){
  if(seen&&!live.has(target)){
    const m=cards.get(target),it={turn:m.eye?null:35};live.set(target,it)
    load(m.files[0]).then(o=>{
      if(live.get(target)!==it){drop(o);return}
      it.model=o;it.camera=m.eye?new THREE.PerspectiveCamera(62,4/3,.02,60):camera();it.camera.aspect=4/3;it.eye=m.eye
      it.canvas=make('canvas',target,null,{width:size[0],height:size[1]});it.pen=it.canvas.getContext('2d')
    }).catch(e=>console.error(m.id,e))
  }else if(!seen&&live.has(target)){const it=live.get(target);live.delete(target);if(it.model)drop(it.model);it.canvas?.remove()}
}},{rootMargin:'80px'})
for(const v of cards.keys())watch.observe(v)
let last=0
function draw(now){
  requestAnimationFrame(draw)
  const dt=Math.min(.1,(now-last)/1000);last=now
  for(const it of live.values()){
    if(!it.model||calm&&it.done)continue
    scene.add(it.model)
    // A cabin is seen from its seat: the head turns, not the car.
    if(it.eye){const [x,y,z]=it.eye,a=calm?-.1:Math.sin(now/3200)*.7;it.camera.position.set(x,y,z);it.camera.lookAt(x+Math.sin(a),y-.28,z+Math.cos(a));it.camera.updateProjectionMatrix()}
    else frame(it.camera,it.model,it.turn=calm?35:it.turn+dt*26,12,1.02)
    renderer.render(scene,it.camera);scene.remove(it.model)
    it.pen.fillStyle='#dfe4e6';it.pen.fillRect(0,0,...size);it.pen.drawImage(renderer.domElement,0,0);it.done=true
  }
}
requestAnimationFrame(draw)
await road(document.querySelector('#map'),document.querySelector('#profile'),document.querySelectorAll('[data-layer]'))
await roads(document.querySelector('#more-roads'),document.querySelector('#more-houses'))
