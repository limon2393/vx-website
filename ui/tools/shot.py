from pathlib import Path
ROOT = Path(__file__).resolve().parent
import sys
from playwright.sync_api import sync_playwright
POSE={'camera':(-.9,-.5),'reader':(.15,-.45),'turnstile':(.45,-.95),'fire':(.2,-.35),'detector':(.3,-.6),'scanner':(.45,-.55),'light':(.1,-.2),'vrf':(.35,-.55),'generator':(.4,-.55),'kitchen':(.6,-.55)}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']); pg=b.new_page(device_scale_factor=1.3,viewport={"width":1100,"height":860}); pg.on('console',lambda m:print(m.text[:200]) if m.type in('error','warning') and 'GPU' not in m.text and 'GL Driver' not in m.text else None); pg.on('pageerror',lambda e:print('PE',e))
    for m,(x,y) in POSE.items():
        if len(sys.argv)>1 and m not in sys.argv[1:]: continue
        pg.goto(f'file://{ROOT}/shot.html?s=product&m={m}'); pg.evaluate(f'window.__pose&&__pose({x},{y})'); pg.wait_for_timeout(1200); pg.screenshot(path=f'/tmp/p_{m}.png',omit_background=True)
    if len(sys.argv)<2 or 'building' in sys.argv:
        pg.set_viewport_size({'width':1100,'height':680})
        for k in (('access','cctv','fire','lighting','air','power','kitchen') if 'all' in sys.argv else ('access',)):
            pg.goto(f'file://{ROOT}/shot.html?s=building&k={k}'); pg.wait_for_timeout(2500); pg.screenshot(path=f'/tmp/b_{k}.png',omit_background=True)
    b.close()
