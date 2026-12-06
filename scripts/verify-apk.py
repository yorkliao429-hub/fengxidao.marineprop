#!/usr/bin/env python3
"""Validate built APK contents, package/SDK metadata, permissions and debug signature."""
import hashlib,json,os,re,subprocess,sys,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
apk=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'dist/fengxidao-debug.apk'
sdk=os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT')
if not sdk: raise SystemExit('Set ANDROID_HOME (or ANDROID_SDK_ROOT).')
bt=Path(sdk)/'build-tools'/'35.0.0'
aapt=bt/('aapt.exe' if os.name=='nt' else 'aapt')
signer=bt/('apksigner.bat' if os.name=='nt' else 'apksigner')
def cmd(*args):
    return subprocess.check_output([str(x) for x in args],text=True,encoding='utf-8',errors='replace')
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None,'APK zip integrity failed'
    for file in (root/'www').rglob('*'):
        if file.is_file():
            name='assets/public/'+file.relative_to(root/'www').as_posix()
            assert z.read(name)==file.read_bytes(),f'Asset differs: {name}'
    cfg=json.loads(z.read('assets/capacitor.config.json'))
    assert cfg['appId']=='com.fengxidao.marineprop' and not cfg.get('server',{}).get('url')
    assert cfg['server']['hostname']=='localhost' and cfg['server']['androidScheme']=='https'
    assert any(n.startswith('classes') and n.endswith('.dex') for n in z.namelist()),'Missing Android code'
badging=cmd(aapt,'dump','badging',apk);permissions=cmd(aapt,'dump','permissions',apk)
assert "package: name='com.fengxidao.marineprop'" in badging
assert "sdkVersion:'23'" in badging and "targetSdkVersion:'35'" in badging
assert 'launchable-activity:' in badging,'Launcher activity absent'
assert 'application-debuggable' in badging,'Not a Debug APK'
for permission in ['INTERNET','ACCESS_NETWORK_STATE','ACCESS_FINE_LOCATION','ACCESS_COARSE_LOCATION','ACCESS_BACKGROUND_LOCATION','CAMERA','RECORD_AUDIO','READ_EXTERNAL_STORAGE','WRITE_EXTERNAL_STORAGE','MANAGE_EXTERNAL_STORAGE','READ_MEDIA_IMAGES','READ_MEDIA_VIDEO','READ_MEDIA_AUDIO']:
    assert not re.search(r"android\.permission\."+permission+r"\b",permissions),f'Unexpected permission: {permission}'
if os.name=='nt':
    sig=subprocess.check_output(['cmd.exe','/d','/s','/c',str(signer),'verify','--verbose','--print-certs',str(apk)],text=True,encoding='utf-8',errors='replace')
else: sig=cmd(signer,'verify','--verbose','--print-certs',apk)
sha=hashlib.sha256(apk.read_bytes()).hexdigest();print('PASS: APK assets, config, package, SDK, launcher, permissions, debug signature\n'+badging+'\n'+permissions+'\n'+sig+'\nSHA-256: '+sha)
(root/'dist').mkdir(exist_ok=True)
(root/'dist'/'apk-verification.txt').write_text(badging+'\n'+permissions+'\n'+sig+'\nSHA-256: '+sha+'\n',encoding='utf-8')
(root/'dist'/'SHA256SUMS.txt').write_text(f'{sha}  {apk.name}\n',encoding='utf-8')
