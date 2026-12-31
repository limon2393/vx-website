from pathlib import Path
ROOT = Path(__file__).resolve().parent
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']); pg=b.new_page(device_scale_factor=(.72 if False else 1),viewport={"width":1100,"height":860}); pg.on('pageerror',lambda e:print('PE',e)); pg.on('console',lambda m:print(m.text[:200]) if m.type in('error','warning') and 'GL Driver' not in m.text else None)
    for k in ('design','build'):
        pg.goto(f'file://{ROOT}/shot.html?s=building&p={k}'); pg.wait_for_timeout(3500); pg.screenshot(path=f'/tmp/ph_{k}.png',omit_background=True)
    b.close()
