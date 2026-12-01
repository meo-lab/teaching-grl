// Fetch a cloud-free Sentinel-2 L2A true-colour (TCI) crop centred on a lat/lon.
import { fromUrl } from '/tmp/seco-tools/node_modules/geotiff/dist-node/geotiff.js'
import { createRequire } from 'module'
const sharp = createRequire('/tmp/seco-tools/')('sharp')
const [,, lat, lon, dt, sizePx, out] = process.argv
function toUtm(lat, lon, zone){const a=6378137,f=1/298.257223563,k0=0.9996,e2=f*(2-f),ep2=e2/(1-e2);const φ=lat*Math.PI/180,λ=lon*Math.PI/180,λ0=((zone-1)*6-180+3)*Math.PI/180;const N=a/Math.sqrt(1-e2*Math.sin(φ)**2),T=Math.tan(φ)**2,C=ep2*Math.cos(φ)**2,A=Math.cos(φ)*(λ-λ0);const M=a*((1-e2/4-3*e2**2/64-5*e2**3/256)*φ-(3*e2/8+3*e2**2/32+45*e2**3/1024)*Math.sin(2*φ)+(15*e2**2/256+45*e2**3/1024)*Math.sin(4*φ)-(35*e2**3/3072)*Math.sin(6*φ));const x=k0*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep2)*A**5/120)+500000;const y=k0*(M+N*Math.tan(φ)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep2)*A**6/720));return [x,y]}
const zone = 32
const res = await fetch('https://earth-search.aws.element84.com/v1/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({collections:['sentinel-2-l2a'],intersects:{type:'Point',coordinates:[+lon,+lat]},datetime:dt,query:{'eo:cloud_cover':{lt:2}},sortby:[{field:'properties.eo:cloud_cover',direction:'asc'}],limit:20})}).then(r=>r.json())
if (!res.features) { console.log(JSON.stringify(res).slice(0, 400)); process.exit(1) }
const s = +sizePx
for (const f of res.features) {
  if ((f.properties['s2:nodata_pixel_percentage']||0) > 20) continue
  const tif = await fromUrl(f.assets.visual.href); const img = await tif.getImage()
  const [ox, oy] = img.getOrigin(); const [rx] = img.getResolution()
  const [x, y] = toUtm(+lat, +lon, zone)
  const c = Math.round((x-ox)/rx - s/2), r = Math.round((oy-y)/rx - s/2)
  const data = await img.readRasters({ window: [c, r, c+s, r+s], interleave: true })
  await sharp(Buffer.from(data), { raw: { width: s, height: s, channels: 3 } }).png().toFile(out)
  console.log('ok', out, f.id, f.properties['eo:cloud_cover'], 'window', c, r, 'origin', ox, oy)
  process.exit(0)
}
console.log('none')
