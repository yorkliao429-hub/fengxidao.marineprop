import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
export const root = fileURLToPath(new URL('../', import.meta.url));
export const www = path.join(root, 'www');
const config = JSON.parse(fs.readFileSync(path.join(root,'capacitor.config.json'),'utf8'));
const pkg = JSON.parse(fs.readFileSync(path.join(root,'package.json'),'utf8'));
assert.equal(config.webDir,'www'); assert(!config.server.url, 'Remote server.url is forbidden');
assert.equal(config.server.hostname,'localhost'); assert.equal(config.server.androidScheme,'https');
assert.equal(config.server.cleartext,false); assert.equal(config.android.allowMixedContent,false);
assert(!config.server.allowNavigation?.length,'External navigation must not be allowed');
for (const dep of ['@capacitor/android','@capacitor/core','@capacitor/cli']) assert.equal(pkg.dependencies[dep] || pkg.devDependencies[dep], '7.4.4');
function walk(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(dir,e.name)):[path.join(dir,e.name)]);}
const files = walk(www);
for(const f of files){
  const ext=path.extname(f); if(!['.js','.html','.css'].includes(ext))continue;
  const content=fs.readFileSync(f,'utf8');
  if(ext==='.js')execFileSync(process.execPath,['--check',f],{stdio:'inherit'});
  const noNamespaces=content.replaceAll('http://www.w3.org/2000/svg','');
  assert(!/https?:\/\/[^\s"'<>]+/i.test(noNamespaces),`External URL in ${f}`);
  assert(!/\b(?:src|href)\s*=\s*["']\s*\/\//i.test(content),`Protocol-relative URL in ${f}`);
  assert(!/\b(?:fetch\s*\(|XMLHttpRequest\b|WebSocket\b|EventSource\b|navigator\.geolocation\b)/.test(content),`Unexpected network/location API in ${f}`);
  if(ext==='.html')for(const m of content.matchAll(/\b(?:src|href)\s*=\s*["']([^"']+)["']/g)){
    const ref=m[1]; if(ref.startsWith('#')||ref.startsWith('data:'))continue;
    const local=path.resolve(path.dirname(f),ref.split(/[?#]/)[0]);
    assert(local.startsWith(www+path.sep)&&fs.existsSync(local),`Missing or unsafe resource: ${ref} in ${f}`);
  }
  if(ext==='.css')assert(!/@import\b|url\s*\(/i.test(content),'Unexpected stylesheet resource; review before enabling');
}
const html=fs.readFileSync(path.join(www,'index.html'),'utf8');
assert(html.includes('<head>')&&html.includes("connect-src 'none'"));
assert(html.indexOf('chart-data.js')<html.indexOf('app.js'),'Chart data must load before app');
const raw=fs.readFileSync(path.join(www,'chart-data.js'),'utf8');
const d=JSON.parse(raw.slice(raw.indexOf('const D = ')+10).trim().replace(/;$/,''));
assert.equal(d.image,'./assets/chart.webp'); const img=fs.readFileSync(path.join(www,'assets/chart.webp'));
assert.equal(img.toString('ascii',0,4),'RIFF');assert.equal(img.toString('ascii',8,12),'WEBP');
assert(d.world.every(x=>Number.isFinite(x)&&x>0));assert.equal(d.bounds[2]-d.bounds[0],d.world[0]);assert.equal(d.bounds[3]-d.bounds[1],d.world[1]);
assert(d.route.every(([x,y])=>x>=d.bounds[0]&&x<=d.bounds[2]&&y>=d.bounds[1]&&y<=d.bounds[3]));
const routeNM=d.route.slice(1).reduce((sum,[x,y],i)=>sum+Math.hypot(x-d.route[i][0],y-d.route[i][1])/d.unitsPerNM,0);
assert.equal(routeNM.toFixed(1),'13.3');assert.equal(Math.round(routeNM/6*60),133);
assert(html.includes('02:13')&&html.includes('13.3')&&html.includes('6.0'));
console.log(`PASS: ${files.length} local assets; JS syntax, references, CSP, config, route ${routeNM.toFixed(1)} NM / 133 min, ${d.soundings.length} soundings, chart SHA-256 ${crypto.createHash('sha256').update(img).digest('hex')}`);
