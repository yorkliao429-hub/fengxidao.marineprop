#!/usr/bin/env python3
"""Chromium regression test: offline context, local HTTPS assets fulfilled from disk.
Not an Android runtime test. Install: pip install playwright; playwright install chromium.
Set CHROMIUM_EXECUTABLE to use a system Chromium executable.
"""
from pathlib import Path
from urllib.parse import urlparse, unquote
import json, mimetypes, os, base64, re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WWW=ROOT/'www'; OUT=ROOT/'reports'/'browser'; OUT.mkdir(parents=True,exist_ok=True)
SIZES=[(320,568),(360,640),(390,844),(430,932),(800,360),(768,1024)]
results=[]
INLINE=os.getenv('FX_TEST_INLINE')=='1'
if INLINE:
    # Restricted-browser fallback: inline the exact packaged source for interaction tests.
    # This does not validate original resource URL resolution or real WebView storage.
    html=(WWW/'index.html').read_text()
    html=html.replace('<link rel="stylesheet" href="./styles.css">','<style>'+ (WWW/'styles.css').read_text()+'</style>')
    data=(WWW/'chart-data.js').read_text().replace('./assets/chart.webp','data:image/webp;base64,'+base64.b64encode((WWW/'assets/chart.webp').read_bytes()).decode())
    html=html.replace('<script src="./chart-data.js"></script>','<script>'+data+'</script>')
    html=html.replace('<script src="./app.js"></script>','<script>'+(WWW/'app.js').read_text()+'</script>')
with sync_playwright() as pw:
    args={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    if os.getenv('CHROMIUM_EXECUTABLE'): args['executable_path']=os.environ['CHROMIUM_EXECUTABLE']
    browser=pw.chromium.launch(**args)
    print('Chromium:',browser.version,flush=True)
    for w,h in SIZES:
        context=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=True,has_touch=True,offline=True,service_workers='block',reduced_motion='reduce')
        remote=[]; missing=[]; errors=[]; console_errors=[]; requested=set()
        def route(r):
            u=urlparse(r.request.url)
            if u.scheme!='https' or u.netloc!='localhost':
                remote.append(r.request.url);r.abort();return
            f=(WWW/unquote(u.path).lstrip('/')).resolve()
            if f==WWW: f=WWW/'index.html'
            if WWW not in f.parents or not f.is_file():
                missing.append(r.request.url);r.fulfill(status=404,body='Not found');return
            requested.add(f.relative_to(WWW).as_posix())
            mime=mimetypes.guess_type(f)[0] or 'application/octet-stream'
            if f.suffix=='.js': mime='application/javascript'
            r.fulfill(status=200,content_type=mime,body=f.read_bytes())
        context.route('**/*',route)
        page=context.new_page();page.set_default_timeout(5000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:console_errors.append(m.text) if m.type=='error' else None)
        if INLINE: page.set_content(html,wait_until='load')
        else: page.goto('https://localhost/',wait_until='load')
        page.wait_for_function('img.complete && img.naturalWidth === 4000 && img.naturalHeight === 4400 && width > 0 && height > 0')
        page.wait_for_timeout(80)
        assert page.evaluate('!navigator.onLine'), 'Test context not offline'
        assert '02:13' in page.locator('#summary').inner_text()
        def check_bounds():
            result=page.evaluate('''() => ({left:cx-width/(2*scale),right:cx+width/(2*scale),top:cy-height/(2*scale),bottom:cy+height/(2*scale),b:BOUNDS,scale,chart:[width,height],screen:[innerWidth,innerHeight]})''')
            l,t,r,b=result['b']; assert result['left']>=l-0.01 and result['right']<=r+0.01 and result['top']>=t-0.01 and result['bottom']<=b+0.01,result
            assert min(result['chart'])>90,result
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1 && document.documentElement.scrollHeight <= innerHeight+1')
        def settle(): page.wait_for_timeout(35)
        def tap(id): page.locator('#'+id).tap();settle()
        check_bounds()
        for id in ('back','save','startPoint','endPoint','layers','overview','harbor','zoomIn','zoomOut','navigate','details','menu'):
            box=page.locator('#'+id).bounding_box()
            assert box and box['x']>=-1 and box['y']>=-1 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(id,box,w,h)
        if (w,h)==(390,844): page.screenshot(path=str(OUT/'overview-390x844.png'))
        for _ in range(8):tap('zoomOut')
        check_bounds();session=context.new_cdp_session(page)
        def touch(kind,pts):
            session.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i,'radiusX':3,'radiusY':3} for i,x,y in pts]})
        b=page.locator('#map').bounding_box(); mx=b['x']+b['width']/2;my=b['y']+b['height']/2
        for sx,sy in ((1,1),(-1,-1),(1,-1),(-1,1)):
            for _ in range(2):
                touch('touchStart',[(0,mx,my)])
                for j in range(1,4):touch('touchMove',[(0,mx+sx*b['width']*.43*j/3,my+sy*b['height']*.43*j/3)])
                touch('touchEnd',[]);settle();check_bounds()
        tap('overview');old=page.evaluate('scale');delta=min(24,b['width']*.09,b['height']*.09)
        touch('touchStart',[(0,mx-delta,my),(1,mx+delta,my)])
        for factor in (1.25,1.5,1.8,2.2):touch('touchMove',[(0,mx-delta*factor,my),(1,mx+delta*factor,my)])
        touch('touchEnd',[]);settle();assert page.evaluate('scale')>old*1.35,'Pinch zoom failed';check_bounds()
        tap('endPoint');check_bounds()
        if (w,h)==(390,844): page.screenshot(path=str(OUT/'harbor-390x844.png'))
        tap('startPoint');check_bounds();tap('overview')
        tap('layers');tap('depthToggle');assert page.evaluate('!showDepth');tap('depthToggle');assert page.evaluate('showDepth');page.locator('.sheet-title button').tap()
        tap('details');assert '2 小时 13 分' in page.locator('#sheet').inner_text();page.locator('.sheet-title button').tap()
        tap('back');assert page.locator('#msgApp').is_visible();tap('openRoute');assert page.locator('#mapApp').is_visible();settle();check_bounds()
        tap('navigate');tap('confirmNav');assert page.locator('#navBanner').is_visible();tap('navigate');assert not page.locator('#navBanner').is_visible()
        tap('save');assert page.locator('#save').inner_text()=='已保存'
        if not INLINE:
            assert page.evaluate("JSON.parse(localStorage.getItem('fx_route_saved')).eta")=='02:13'
            page.reload(wait_until='load');page.wait_for_function('img.complete && img.naturalWidth===4000 && width>0');assert page.locator('#save').inner_text()=='已保存';check_bounds()
        assert page.evaluate('window.fxHandleBack()');assert page.locator('#msgApp').is_visible();assert not page.evaluate('window.fxHandleBack()');tap('msgBack');settle();check_bounds()
        assert not remote,remote;assert not missing,missing;assert not errors,errors;assert not console_errors,console_errors
        if not INLINE: assert {'index.html','styles.css','chart-data.js','app.js','assets/chart.webp'}<=requested,requested
        results.append({'viewport':f'{w}x{h}','status':'PASS','offline':True,'external_requests':len(remote),'page_errors':len(errors),'tested':('inline source loading, bounds, touch drag, two-touch pinch, harbor and anchor, layers, messages, details, simulated navigation, save UI, back handler' if INLINE else 'cold launch, local assets, bounds, touch drag, two-touch pinch, harbor and anchor, layers, messages, details, simulated navigation, save/reload, back handler')})
        print(f'PASS {w}x{h}: offline cold launch, interaction and bounds',flush=True);context.close()
    version=browser.version;browser.close()
report={'scope':('Desktop Chromium emulating mobile touch, offline context, exact packaged JS/CSS and image inlined for test; no original URL loading or storage persistence test; not Android runtime or APK' if INLINE else 'Desktop Chromium emulating mobile touch; local HTTPS resources fulfilled from disk; offline context; not Android runtime or APK'),'chromium':version,'results':results}
(OUT/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
