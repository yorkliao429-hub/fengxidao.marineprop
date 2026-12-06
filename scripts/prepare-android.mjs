import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const root=fileURLToPath(new URL('../',import.meta.url));
const android=path.join(root,'android');
const cliDir=path.join(root,'node_modules','@capacitor','cli');
const pkg=JSON.parse(fs.readFileSync(path.join(root,'package.json'),'utf8'));
const cfg=JSON.parse(fs.readFileSync(path.join(root,'capacitor.config.json'),'utf8'));
function run(file,args){execFileSync(file,args,{cwd:root,stdio:'inherit'});}
run(process.execPath,[path.join(root,'scripts','check-web.mjs')]);
if(!fs.existsSync(path.join(cliDir,'package.json')))throw new Error('Run npm install (or npm ci) first.');
const cli=JSON.parse(fs.readFileSync(path.join(cliDir,'package.json'),'utf8'));
assert.equal(cli.version,pkg.devDependencies['@capacitor/cli']);
const cliBin=path.resolve(cliDir,typeof cli.bin==='string'?cli.bin:(cli.bin.cap||cli.bin.capacitor));
for(const dep of ['android','core'])assert.equal(JSON.parse(fs.readFileSync(path.join(root,'node_modules','@capacitor',dep,'package.json'),'utf8')).version,pkg.dependencies['@capacitor/'+dep]);
function cap(...args){run(process.execPath,[cliBin,...args]);}
if(!fs.existsSync(android)){cap('add','android');}
for(const f of ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar','app/build.gradle','variables.gradle'])assert(fs.existsSync(path.join(android,f)),`Incomplete generated Android platform: ${f}. Back up custom changes, remove android/, regenerate.`);
cap('sync','android');
// Native overlay is the source of truth. Never edit generated android/ for persistent changes.
fs.cpSync(path.join(root,'native','android'),android,{recursive:true,force:true});
const gradle=path.join(android,'app','build.gradle');let g=fs.readFileSync(gradle,'utf8');
assert(g.includes(cfg.appId),'Generated Android package ID differs from capacitor.config.json');
assert(/\bversionCode\s+\d+/.test(g)&&/\bversionName\s+["'][^"']+["']/.test(g),'Template version format changed');
const [major,minor,patch]=pkg.version.split('.').map(Number);const code=major*10000+minor*100+patch;
g=g.replace(/\bversionCode\s+\d+/,`versionCode ${code}`).replace(/\bversionName\s+["'][^"']+["']/,`versionName "${pkg.version}"`);fs.writeFileSync(gradle,g);
const vars=fs.readFileSync(path.join(android,'variables.gradle'),'utf8');assert(/minSdkVersion\s*=\s*23\b/.test(vars)&&/compileSdkVersion\s*=\s*35\b/.test(vars)&&/targetSdkVersion\s*=\s*35\b/.test(vars),'Unexpected SDK levels in generated Capacitor template');
const manifest=fs.readFileSync(path.join(android,'app/src/main/AndroidManifest.xml'),'utf8');assert(manifest.includes('tools:node="remove"')&&manifest.includes('android.intent.category.LAUNCHER'));
const publicDir=path.join(android,'app/src/main/assets/public');
function walk(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(dir,e.name)):[path.join(dir,e.name)]);}
for(const f of walk(path.join(root,'www'))){const rel=path.relative(path.join(root,'www'),f);assert(fs.readFileSync(f).equals(fs.readFileSync(path.join(publicDir,rel))),`Native asset differs: ${rel}`);}
const nativeCfg=JSON.parse(fs.readFileSync(path.join(android,'app/src/main/assets/capacitor.config.json'),'utf8'));assert.equal(nativeCfg.appId,cfg.appId);assert(!nativeCfg.server?.url,'Remote server URL copied to Android');
if(process.platform!=='win32')fs.chmodSync(path.join(android,'gradlew'),0o755);
console.log(`PASS: Android platform prepared, native overlay applied, all www assets copied byte-for-byte; version ${pkg.version} (${code})`);
