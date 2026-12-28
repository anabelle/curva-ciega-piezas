// One light, one floor and one camera for every model: the page and the pictures use the same.
import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
const loader=new GLTFLoader()
export const load=async url=>(await loader.loadAsync(url)).scene
export function makeScene(renderer){
  renderer.toneMapping=THREE.ACESFilmicToneMapping
  const scene=new THREE.Scene(),room=new THREE.PMREMGenerator(renderer)
  scene.environment=room.fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.75
  const sun=new THREE.DirectionalLight(0xfff2dd,2.2);sun.position.set(3,6,4);scene.add(sun)
  return scene
}
export const camera=()=>new THREE.PerspectiveCamera(28,1,.01,500)
// Stands the camera so that the whole model fits. yaw: degrees round it, 0 looks at its front; pitch: degrees up.
export function frame(cam,object,yaw=35,pitch=14,room=1.04){
  const box=new THREE.Box3().setFromObject(object,true),mid=box.getCenter(new THREE.Vector3()),a=yaw*Math.PI/180,b=pitch*Math.PI/180
  const dir=new THREE.Vector3(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b))
  cam.position.copy(mid).add(dir);cam.up.set(0,1,0);cam.lookAt(mid);cam.updateMatrixWorld()
  const v=new THREE.Vector3(),right=new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld,0),up=new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld,1)
  const t=Math.tan(cam.fov*Math.PI/360);let far=0
  for(let i=0;i<8;i++){v.set(i&1?box.max.x:box.min.x,i&2?box.max.y:box.min.y,i&4?box.max.z:box.min.z).sub(mid);far=Math.max(far,v.dot(dir)+Math.max(Math.abs(v.dot(right))/(t*cam.aspect),Math.abs(v.dot(up))/t))}
  cam.position.copy(mid).addScaledVector(dir,far*room);cam.near=far/50;cam.far=far*6;cam.updateProjectionMatrix();cam.updateMatrixWorld()
  return mid
}
