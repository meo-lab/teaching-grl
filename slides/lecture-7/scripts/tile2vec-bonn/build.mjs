// Build the Tile2Vec/SimCLR demo scene: brightened Sentinel-2 crop of Bonn + landmark pixel positions.
import { createRequire } from 'module'
import fs from 'fs'
const sharp = createRequire('/tmp/seco-tools/')('sharp')
const [,, src, outImg, outTs] = process.argv
function toUtm(lat, lon, zone=32){const a=6378137,f=1/298.257223563,k0=0.9996,e2=f*(2-f),ep2=e2/(1-e2);const φ=lat*Math.PI/180,λ=lon*Math.PI/180,λ0=((zone-1)*6-180+3)*Math.PI/180;const N=a/Math.sqrt(1-e2*Math.sin(φ)**2),T=Math.tan(φ)**2,C=ep2*Math.cos(φ)**2,A=Math.cos(φ)*(λ-λ0);const M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*φ-(3*e2/8+3*e2**2/32+45*e2**3/1024)*Math.sin(2*φ)+(15*e2**2/256+45*e2**3/1024)*Math.sin(4*φ)-(35*e2**3/3072)*Math.sin(6*φ));const x=k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep2)*A**5/120)+500000;const y=k0*(M+N*Math.tan(φ)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep2)*A**6/720));return [x,y]}
const ORIGIN = [300000, 5700000], WIN = [6233, 7616], RES = 10
const px = (lat, lon) => { const [x, y] = toUtm(lat, lon); return [Math.round((x - ORIGIN[0]) / RES - WIN[0]), Math.round((ORIGIN[1] - y) / RES - WIN[1])] }
const LM = [
  ['Poppelsdorf Palace', 50.7273, 7.0917],
  ['Bonn Minster', 50.7336, 7.0997],
  ['Kennedy Bridge', 50.7383, 7.1085],
  ['Rhine', 50.7230, 7.1290],
  ['Beuel', 50.7400, 7.1260],
  ["Venusberg forest", 50.7135, 7.0975],
  ['University Hospital', 50.6990, 7.1030],
  ['Meßdorfer Feld', 50.7290, 7.0560],
]
await sharp(src).linear(1.45, 6).gamma(1.15).jpeg({ quality: 90 }).toFile(outImg)
const lms = LM.map(([name, lat, lon]) => ({ name, lat, lon, px: px(lat, lon) }))
fs.writeFileSync(outTs, `// Sentinel-2 L2A true colour (S2A_32ULB_20250811), 640×640 px at 10 m centred on 50.722° N, 7.095° E (Bonn).
// Contains modified Copernicus Sentinel data 2025. Landmark positions in pixels of bonn-s2.jpg.
export const SCENE = { id: 'S2A_32ULB_20250811_1_L2A', size: 640, res: 10, date: '2025-08-11' }
export const LANDMARKS = ${JSON.stringify(lms.map(({ name, px }) => ({ name, x: px[0], y: px[1] })), null, 2)}
`)
console.log(lms.map(l => l.name + ' ' + l.px).join('\n'))
