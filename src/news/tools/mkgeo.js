const fs=require('fs'),G=process.argv[2],S=process.argv[3],tj=require(G+'/topojson-client-3.1.0/package/dist/topojson-client.js');
const w=JSON.parse(fs.readFileSync(G+'/world-atlas-2.0.2/package/countries-10m.json'));const mesh=tj.mesh(w,w.objects.countries).coordinates;
const clip=(ls,[a,b,c,d],tol)=>{const o=[];for(const l of ls){let g=[];const f=()=>{if(g.length>3)o.push(g);g=[]};for(const [x,y] of l){if(y<a||y>c||x<b||x>d){f();continue}const p=g[g.length-1];if(!p||Math.hypot(p[0]-x,p[1]-y)>tol)g.push([+x.toFixed(3),+y.toFixed(3)])}f()}return o};
const poly=id=>{const f=tj.feature(w,w.objects.countries).features.find(f=>f.id===id).geometry;return f.type==='Polygon'?[f.coordinates[0]]:f.coordinates.map(p=>p[0])};
const st=JSON.parse(fs.readFileSync(S+'/bundeslaender.json'));console.log(Object.keys(st).slice(0,5),JSON.stringify(st).slice(0,200));
const th=(ps,t)=>ps.map(l=>{const g=[];for(const[x,y]of l){const p=g[g.length-1];if(!p||Math.hypot(p[0]-x,p[1]-y)>t)g.push([+x.toFixed(3),+y.toFixed(3)])}return g}).filter(g=>g.length>4);
fs.writeFileSync(process.argv[4],'window.GEO='+JSON.stringify({de:clip(mesh,[46,-6,57,18],.02),kuba:clip(mesh,[15,-92,33,-68],.02),DEU:th(poly('276'),.02),CUB:th(poly('192'),.02),NLD:th(poly('528'),.01)}));console.log(fs.statSync(process.argv[4]).size)
