"""Play-tests the finished lesson games in a headless browser with a simple bot player."""
import asyncio, json, math, sys
from playwright.async_api import async_playwright

LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
N = {'en': {'Basket': 'Basket', 'Star': 'Star', 'score': 'score', 'Robi': 'Robi', 'Guard': 'Guard',
            'Jumper': 'Jumper', 'Rock': 'Rock', 'Sky': 'Sky', 'Game Over': 'Game Over'},
     'es': {'Basket': 'Cesta', 'Star': 'Estrella', 'score': 'puntos', 'Robi': 'Robi', 'Guard': 'Guardia',
            'Jumper': 'Saltarín', 'Rock': 'Roca', 'Sky': 'Cielo', 'Game Over': 'Fin'}}[LANG]
MAZE = json.load(open('/home/claude/lessons-tools/maze.json'))
results = []


def check(name, ok, detail=''):
    results.append((name, ok, detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f' ({detail})' if detail else ''), flush=True)


async def boot(pg, lesson):
    await pg.goto('http://localhost:8650/index.html')
    names = await pg.evaluate(f'boot("out/finished/{lesson}.{LANG}.sb3")')
    await pg.wait_for_timeout(500)
    await pg.evaluate('vm.greenFlag()')
    return names


async def star_catcher(pg):
    await boot(pg, 'star-catcher')
    # Bot follows the star with the mouse for 10 seconds
    for _ in range(200):
        s = await pg.evaluate(f'sprite("{N["Star"]}")')
        await pg.evaluate(f'mouse({s["x"]}, -140)')
        await pg.wait_for_timeout(50)
    score = await pg.evaluate(f'stageVar("{N["score"]}")')
    b = await pg.evaluate(f'sprite("{N["Basket"]}")')
    check('star-catcher: basket follows mouse and catches stars', score >= 3, f'score {score}, basket y {b["y"]}')
    # Game ends at 30 s
    await pg.wait_for_timeout(21500)
    check('star-catcher: game stops after 30 seconds', await pg.evaluate('running()') == 0)
    # Missing a star: it goes back to the top
    await pg.evaluate('vm.greenFlag()')
    await pg.evaluate('mouse(-235, -140)')
    ys = []
    for _ in range(80):
        ys.append((await pg.evaluate(f'sprite("{N["Star"]}")'))['y'])
        await pg.wait_for_timeout(60)
    check('star-catcher: missed star returns to the top', min(ys) > -180 and max(ys[10:]) >= 170, f'min {min(ys):.0f}')


async def maze_escape(pg):
    await boot(pg, 'maze-escape')
    await pg.wait_for_timeout(2200)  # the hello message
    keys = {(1, 0): 'ArrowRight', (-1, 0): 'ArrowLeft', (0, 1): 'ArrowUp', (0, -1): 'ArrowDown'}
    ax, ay = MAZE['guardA']; bx, by = MAZE['guardB']
    path = MAZE['path']
    i, resets, waited = 1, 0, False
    import time
    deadline = time.time() + 90
    while i < len(path) and time.time() < deadline:
        tx, ty = path[i]
        # Wait for the guard to be far away before stepping into its corridor
        if ay == by and ty == ay and min(ax, bx) <= tx <= max(ax, bx):
            for _ in range(200):
                g1 = await pg.evaluate(f'sprite("{N["Guard"]}")')
                await pg.wait_for_timeout(50)
                g = await pg.evaluate(f'sprite("{N["Guard"]}")')
                moving_away = abs(g['x'] - tx) > abs(g1['x'] - tx)
                if moving_away and abs(g['x'] - tx) > 45:
                    break
                waited = True
        r = await pg.evaluate(f'sprite("{N["Robi"]}")')
        if i > 2 and (round(r['x']), round(r['y'])) == tuple(MAZE['start']):
            resets += 1
            i = 1
            if resets > 3:
                break
            continue
        dx, dy = tx - r['x'], ty - r['y']
        d = (int(math.copysign(1, dx)) if abs(dx) > 1.5 else 0, int(math.copysign(1, dy)) if abs(dy) > 1.5 else 0)
        if d == (0, 0):
            i += 1
            continue
        k = keys[(d[0], 0)] if d[0] else keys[(0, d[1])]
        print('  step', i, 'robi', round(r['x']), round(r['y']), '->', tx, ty, k, flush=True)
        await pg.evaluate(f'key("{k}", true)')
        start = None
        for _ in range(100):
            await pg.wait_for_timeout(20)
            r = await pg.evaluate(f'sprite("{N["Robi"]}")')
            if (d[0] and abs(tx - r['x']) <= 1.5) or (d[1] and abs(ty - r['y']) <= 1.5):
                break
            if abs(r['x'] - MAZE['start'][0]) < 1 and abs(r['y'] - MAZE['start'][1]) < 1 and i > 2:
                start = True
                break
        await pg.evaluate(f'key("{k}", false)')
        if start:
            resets += 1
            i = 1
            if resets > 3:
                break
        if not await pg.evaluate('running()'):
            break
    await pg.wait_for_timeout(300)
    r = await pg.evaluate(f'sprite("{N["Robi"]}")')
    gx, gy = MAZE['goal']
    check('maze-escape: robot follows the path to the portal and wins',
          abs(r['x'] - gx) < 40 and abs(r['y'] - gy) < 40, f'robi at {r["x"]:.0f},{r["y"]:.0f}, said {r["say"]!r}, guard waits {waited}, resets {resets}')
    await pg.wait_for_timeout(2300)
    check('maze-escape: game stops after winning', await pg.evaluate('running()') == 0)
    # Walls: from the start, hold each arrow 1.5 s and check Robi stays in open corridors
    await pg.evaluate('vm.greenFlag()')
    await pg.wait_for_timeout(2200)
    ok = True
    for k in ('ArrowUp', 'ArrowLeft', 'ArrowRight', 'ArrowDown'):
        await pg.evaluate(f'key("{k}", true)')
        await pg.wait_for_timeout(1500)
        await pg.evaluate(f'key("{k}", false)')
        r = await pg.evaluate(f'sprite("{N["Robi"]}")')
        touching = await pg.evaluate(f'vm.runtime.getSpriteTargetByName("{N["Robi"]}").isTouchingColor([0x5b,0x4b,0xc4])')
        ok = ok and not touching and -240 < r['x'] < 240 and -180 < r['y'] < 180
    check('maze-escape: walls stop the robot', ok)
    # Guard: put Robi in the guard's path
    await pg.evaluate(f'vm.runtime.getSpriteTargetByName("{N["Robi"]}").setXY({ax}, {ay})')
    await pg.wait_for_timeout(4500)
    r = await pg.evaluate(f'sprite("{N["Robi"]}")')
    check('maze-escape: guard sends the robot back to start', (round(r['x']), round(r['y'])) == tuple(MAZE['start']), f'{r}')


async def sky_jumper(pg):
    await boot(pg, 'sky-jumper')
    await pg.evaluate("""(n) => { window.jumps = 0; window.bot = setInterval(() => {
        const j = sprite(n.J), r = sprite(n.R);
        if (r.x - j.x > 0 && r.x - j.x < 95 && j.y === -100) { key(' ', true); setTimeout(() => key(' ', false), 40); jumps++; }
      }, 10); }""", {'J': N['Jumper'], 'R': N['Rock']})
    await pg.wait_for_timeout(20000)
    await pg.evaluate('clearInterval(bot)')
    jumps = await pg.evaluate('jumps'); peak = 0
    score = await pg.evaluate(f'stageVar("{N["score"]}")')
    check('sky-jumper: jumping bot clears rocks and scores', score >= 10,
          f'score {score}, jumps {jumps}, peak y {peak}, backdrop {await pg.evaluate("backdrop()")}')
    # No jumping: game over
    await pg.evaluate('vm.greenFlag()')
    await pg.wait_for_timeout(6000)
    check('sky-jumper: hitting a rock ends the game',
          await pg.evaluate('backdrop()') == N['Game Over'] and await pg.evaluate('running()') == 0,
          f'backdrop {await pg.evaluate("backdrop()")}')
    await pg.evaluate('vm.greenFlag()')
    await pg.wait_for_timeout(400)
    bd, sc = await pg.evaluate('backdrop()'), await pg.evaluate(f'stageVar("{N["score"]}")')
    check('sky-jumper: new game resets backdrop and score', bd == N['Sky'] and str(sc) == '0', f'{bd} {sc} {await pg.evaluate("running()")}')


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        only = sys.argv[2:] or ['star_catcher', 'maze_escape', 'sky_jumper']
        for fn in [globals()[n] for n in only]:
            pg = await b.new_page(viewport={'width': 480, 'height': 360})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            try:
                await fn(pg)
            except Exception as e:
                check(fn.__name__ + ' crashed', False, repr(e))
            if errs:
                print('page errors:', errs[:3])
            await pg.close()
        await b.close()
    print(f'{sum(ok for _, ok, _ in results)}/{len(results)} passed')

asyncio.run(main())
