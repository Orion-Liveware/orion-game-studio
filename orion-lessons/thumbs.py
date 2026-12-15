"""Thumbnails: the finished games mid-play, captured from the test harness."""
import asyncio, json, os
from playwright.async_api import async_playwright

OUT = '/home/claude/lessons-tools/out/images'
os.makedirs(OUT, exist_ok=True)
MAZE = json.load(open('/home/claude/lessons-tools/maze.json'))


async def shot(pg, lesson, setup):
    await pg.goto('http://localhost:8650/index.html')
    await pg.evaluate(f'boot("out/finished/{lesson}.en.sb3")')
    await pg.wait_for_timeout(400)
    await pg.evaluate('vm.greenFlag()')
    await setup(pg)
    await pg.evaluate('vm.stopAll()')
    await pg.wait_for_timeout(100)
    await pg.locator('#c').screenshot(path=f'{OUT}/{lesson}-thumb.png')


async def stars(pg):
    await pg.evaluate('mouse(-40, -140)')
    await pg.wait_for_timeout(1500)
    await pg.evaluate('vm.runtime.getTargetForStage().variables["var-score"].value = 7')
    await pg.evaluate('vm.runtime.getSpriteTargetByName("Star").setXY(-30, 10)')
    await pg.wait_for_timeout(60)


async def maze(pg):
    await pg.wait_for_timeout(2300)
    x, y = MAZE['path'][9]
    await pg.evaluate(f'vm.runtime.getSpriteTargetByName("Robi").setXY({x}, {y})')
    await pg.wait_for_timeout(1000)


async def jumper(pg):
    await pg.wait_for_timeout(500)
    await pg.evaluate('vm.runtime.getTargetForStage().variables["var-score"].value = 5')
    await pg.evaluate('vm.runtime.getSpriteTargetByName("Rock").setXY(-60, -110)')
    await pg.evaluate('vm.runtime.getSpriteTargetByName("Jumper").setXY(-110, 10)')
    await pg.wait_for_timeout(30)


async def flag_image(pg):
    """The 'try it' picture: the green flag and the stop sign as they look in the editor."""
    gui = '/home/claude/scratch-editor/packages/scratch-gui/src/components'
    flag = open(f'{gui}/green-flag/icon--green-flag.svg').read()
    stop = open(f'{gui}/stop-all/icon--stop-all.svg').read()
    html = f'''<div id="t" style="display:inline-flex;gap:70px;align-items:center;padding:28px 60px;background:#fff;font-family:sans-serif">
      <div style="width:90px;height:90px;border-radius:18px;background:#e6f0ff;display:flex;align-items:center;justify-content:center"><div style="width:58px">{flag}</div></div>
      <div style="font-size:48px;color:#8a88a8">&#8594;</div>
      <div style="width:90px;height:90px;border-radius:18px;background:#fdecec;display:flex;align-items:center;justify-content:center"><div style="width:58px">{stop}</div></div>
    </div>'''
    await pg.set_content(html)
    await pg.evaluate("document.querySelectorAll('svg').forEach(s => { s.setAttribute('width','58'); s.setAttribute('height','58'); })")
    await pg.locator('#t').screenshot(path=f'{OUT}/try-it.png')


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': 480, 'height': 360})
        await shot(pg, 'star-catcher', stars)
        await shot(pg, 'maze-escape', maze)
        await shot(pg, 'sky-jumper', jumper)
        pg2 = await b.new_page(device_scale_factor=2)
        await flag_image(pg2)
        await b.close()

asyncio.run(main())
