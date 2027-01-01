"""Bound contrast for the caption-workspace hint over a variable vector backdrop."""
from playwright.sync_api import sync_playwright
from PIL import Image
from pathlib import Path
from io import BytesIO
from math import floor,ceil
def luminance(rgb):
    def linear(c):
        v=c/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return sum(linear(c)*w for c,w in zip(rgb,(.2126,.7152,.0722)))
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True)
    page=b.new_page(offline=True)
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    hint=page.locator('.start > p')
    ratios=[]
    for width in (320,360,390,640,768,844,860,861,1024,1280,1600,1920):
        page.set_viewport_size(dict(width=width,height=1080))
        hint.scroll_into_view_if_needed()
        fg,rects=hint.evaluate(r"""el=>{
            el.style.visibility='visible'
            const range=document.createRange()
            range.selectNodeContents(el)
            const data=[getComputedStyle(el).color.match(/\d+/g).map(Number),
              Array.from(range.getClientRects(),r=>[r.left,r.top,r.right,r.bottom])]
            el.style.visibility='hidden'
            return data
        }""")
        bg=Image.open(BytesIO(page.screenshot())).convert('RGB')
        assert rects
        for x,y,r,t in rects:
            assert 0<=x<r<=width and 0<=y<t<=1080
            pixels=bg.crop((floor(x),floor(y),ceil(r),ceil(t)))
            ratio=(luminance(fg)+.05)/(max(map(luminance,pixels.get_flattened_data()))+.05)
            ratios.append(ratio)
            print(width,round(ratio,2))
    page.set_input_files('#track','fixtures/witness.srt')
    page.click('#edit');page.click('button[value=ok]')
    page.get_by_text('Flag specific names or phrases',exact=True).click()
    field=page.locator('#watchTerms')
    field.fill('పేరు\nΕλένη\nأختي')
    for width in (320,860,1280):
        page.set_viewport_size(dict(width=width,height=900))
        fg,bg,inside=field.evaluate(r'''el=>{
            const s=getComputedStyle(el),r=el.getBoundingClientRect()
            return [s.color,s.backgroundColor,r.left>=0 && r.right<=innerWidth]
        }''')
        import re
        def lum(css):
            assert css.startswith('rgb('),css
            return luminance(list(map(int,re.findall(r'\d+',css))))
        x,y=sorted([lum(fg),lum(bg)])
        ratio=(y+.05)/(x+.05)
        print('phrase field',width,round(ratio,2),inside)
        assert ratio>=4.5 and inside
    b.close()
    assert min(ratios)>=4.5
    print('PASS entire text rectangle across 12 widths, minimum ratio',round(min(ratios),2))
