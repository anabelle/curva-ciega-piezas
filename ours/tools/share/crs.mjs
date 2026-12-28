// EPSG:9377, MAGNA-SIRGAS 2018 / Origen-Nacional, the one plane grid of Colombia: transverse Mercator on GRS80, metres.
// Longitude and latitude (EPSG:4326) there and back; the two agree with PROJ to under a millimetre (tests/share.test.js).
const A=6378137,F=1/298.257222101,N0=F/(2-F),K0=.9992,LAT0=4*Math.PI/180,LON0=-73*Math.PI/180,FE=5e6,FN=2e6
const n2=N0*N0,n3=n2*N0,n4=n3*N0,E2=F*(2-F),E1=Math.sqrt(E2),AR=A/(1+N0)*(1+n2/4+n4/64)
const a=[N0/2-2*n2/3+5*n3/16,13*n2/48-3*n3/5,61*n3/240],b=[N0/2-2*n2/3+37*n3/96,n2/48+n3/15,17*n3/480]
const conformal=lat=>{const s=Math.sin(lat);return Math.sinh(Math.atanh(s)-E1*Math.atanh(E1*s))}
const meridian=lat=>{const x=Math.atan(conformal(lat));return x+a.reduce((t,v,i)=>t+v*Math.sin(2*(i+1)*x),0)}
const M0=meridian(LAT0)
export function toGrid(lon,lat){
  const t=conformal(lat*Math.PI/180),l=lon*Math.PI/180-LON0,xi=Math.atan2(t,Math.cos(l)),eta=Math.asinh(Math.sin(l)/Math.hypot(t,Math.cos(l)))
  let x=xi,e=eta
  a.forEach((v,i)=>{const k=2*(i+1);x+=v*Math.sin(k*xi)*Math.cosh(k*eta);e+=v*Math.cos(k*xi)*Math.sinh(k*eta)})
  return [FE+K0*AR*e,FN+K0*AR*(x-M0)]
}
export function toDegrees(E,N){
  const xi=(N-FN)/(K0*AR)+M0,eta=(E-FE)/(K0*AR);let x=xi,e=eta
  b.forEach((v,i)=>{const k=2*(i+1);x-=v*Math.sin(k*xi)*Math.cosh(k*eta);e-=v*Math.cos(k*xi)*Math.sinh(k*eta)})
  const chi=Math.asin(Math.sin(x)/Math.cosh(e)),target=Math.tan(chi);let lat=chi
  for(let i=0;i<8;i++)lat-=(conformal(lat)-target)/((conformal(lat+1e-6)-conformal(lat-1e-6))/2e-6)
  return [(LON0+Math.atan2(Math.sinh(e),Math.cos(x)))*180/Math.PI,lat*180/Math.PI]
}
