import fs from 'node:fs'; import {feature} from 'topojson-client';
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const land=feature(topo,topo.objects.countries);
// equirectangular, px per degree K, origin lon0/lat0 top-left
const K=24, lon0=-100, lat0=62;
const P=([lo,la])=>[ +((lo-lon0)*K).toFixed(1), +((lat0-la)*K).toFixed(1) ];
let d='';
for(const f of land.features){const g=f.geometry; if(!g) continue; const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;
 for(const poly of polys){ for(const ring of poly){ if(ring.some((p,i)=>i&&Math.abs(p[0]-ring[i-1][0])>170)) continue; const pts=ring.map(P); const xs=pts.map(p=>p[0]); if(Math.max(...xs)<-50||Math.min(...xs)>(75-lon0)*K+50) continue;
   d+='M'+pts.map(p=>p.join(' ')).join('L')+'Z'; } } }
const route=[[-74.0,40.4],[-62,38.5],[-40,37],[-20,36.3],[-6.5,35.9],[4,37.6],[14,36],[24,34],[32.3,31.6],[32.55,29.8],[34.6,27.2],[38.3,20.6],[42.4,14.3],[43.5,12.6],[48,12.6],[53.5,14.6],[57.6,18],[59.9,22.4],[58.8,23.75],[56.85,24.45]].map(P);
const usa=P([-80,39]), oman=P([57,22]);
const oman_ids=['512'], usa_ids=['840'];
const pick=ids=>{let s='';for(const f of land.features){if(!ids.includes(String(f.id)))continue;const g=f.geometry;const polys=g.type==='Polygon'?[g.coordinates]:g.coordinates;for(const poly of polys)for(const ring of poly){const pts=ring.map(P);if(Math.max(...pts.map(p=>p[0]))<0)continue;s+='M'+pts.map(p=>p.join(' ')).join('L')+'Z';}}return s;};
fs.writeFileSync(process.argv[2], 'window.MAPDATA='+JSON.stringify({K,lon0,lat0,W:(75-lon0)*K,H:(lat0-(-5))*K,land:d,usa:pick(usa_ids),oman:pick(oman_ids),route,usaPt:usa,omanPt:oman})+';');
console.log('ok', d.length);
