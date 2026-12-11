"""Render #s1..#sN of an ig_slides HTML file to 1080x1350 JPEGs. Usage: python ig_render.py slides.html outdir"""
import sys, os
from playwright.sync_api import sync_playwright
html, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    pg.goto('file://' + os.path.abspath(html)); pg.wait_for_timeout(1200)
    n = pg.evaluate("document.querySelectorAll('[id^=s]').length")
    for i in range(1, n + 1):
        el = pg.query_selector(f'#s{i} .s')
        ov = pg.evaluate(f"(()=>{{const e=document.querySelector('#s{i} .s');return e.scrollHeight>e.clientHeight+1}})()")
        if ov: print('OVERFLOW slide', i)
        el.screenshot(path=f'{out}/slide{i}.jpg', type='jpeg', quality=90)
    b.close()
print('ok', n)
