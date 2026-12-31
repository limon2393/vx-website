from pathlib import Path
ROOT = Path(__file__).resolve().parent
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']); pg=b.new_page(device_scale_factor=float(sys.argv[2]) if len(sys.argv)>2 else 1,viewport={"width":1100,"height":760}); pg.on('pageerror',lambda e:print('PE',e)); pg.on('console',lambda m:print(m.text[:300]) if m.type in('error','warning') and 'GL Driver' not in m.text else None)
    pg.goto(f'file://{ROOT}/shot.html?s=building'); pg.wait_for_timeout(4000)
    for k in sys.argv[1].split(','):
        if k in('back','top','side'): pg.evaluate("__go('all')"); pg.evaluate({'back':'__turn(3.5,.2,1)','top':'__turn(.6,.8,1)','side':'__turn(1.7,.16,1)'}[k])
        else: pg.evaluate(f"__go('{k}')")
        pg.wait_for_timeout(2500); pg.screenshot(path=f'/tmp/g_{k}.png',omit_background=True); print(k,pg.evaluate('__info()'))
    b.close()
