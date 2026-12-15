"""Renders each lesson step's blocks to PNG in English and Spanish with scratchblocks."""
import asyncio, json, os, re
from playwright.async_api import async_playwright
from lessons import LESSONS, NAMES, NEW

OUT = '/home/claude/lessons-tools/out/images'
SB = open('/home/claude/lessons-tools/node_modules/scratchblocks/build/scratchblocks.min.js').read()
TR = open('/home/claude/lessons-tools/node_modules/scratchblocks/build/translations-all.js').read()
MAZE = json.load(open('/home/claude/lessons-tools/maze.json'))
MENUS_ES = {'(right arrow v)': '(flecha derecha v)', '(left arrow v)': '(flecha izquierda v)',
            '(up arrow v)': '(flecha arriba v)', '(down arrow v)': '(flecha abajo v)', '(space v)': '(espacio v)',
            '[all v]': '[todos v]'}
SAYS_ES = {'Help me find the portal!': '¡Ayúdame a encontrar el portal!', 'I escaped!': '¡Escapé!'}


def prepare(lesson, code, lang):
    code = (code.replace('START_X', str(MAZE['start'][0])).replace('START_Y', str(MAZE['start'][1]))
            .replace('GUARD_AX', str(MAZE['guardA'][0])).replace('GUARD_AY', str(MAZE['guardA'][1]))
            .replace('GUARD_BX', str(MAZE['guardB'][0])).replace('GUARD_BY', str(MAZE['guardB'][1]))
            .replace('[WALL]', '[' + MAZE['wall'] + ']'))
    # One "new" note per run of new lines
    lines, prev_new = [], False
    for line in code.split('\n'):
        is_new = line.rstrip().endswith('// new')
        base = line[:line.rfind('// new')].rstrip() if is_new else line
        lines.append(base + (f' // {NEW[lang]}' if is_new and not prev_new else ''))
        prev_new = is_new
    code = '\n'.join(lines)
    if lang == 'es':
        for en, es in NAMES[lesson].items():
            for a, b in (('(', ' v)'), ('[', ' v]'), ('(', ')')):
                code = code.replace(a + en + b, a + es + b)
        for en, es in list(SAYS_ES.items()) + list(MENUS_ES.items()):
            code = code.replace(en, es)
    return code


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(device_scale_factor=2)
        await pg.set_content('<html><body style="margin:0;background:#fff"><div id="o" style="display:inline-block;padding:10px;background:#fff"></div></body></html>')
        await pg.add_script_tag(content=SB)
        await pg.add_script_tag(content=TR)
        count = 0
        for L in LESSONS:
            for i, step in enumerate(L['steps']):
                if 'code' not in step:
                    continue
                for lang in ('en', 'es'):
                    code = prepare(L['id'], step['code'], lang)
                    stringified = await pg.evaluate('''([code, lang]) => {
                        const sb = window.scratchblocks;
                        const doc = sb.parse(code, {languages: ['en']});
                        if (lang !== 'en') doc.translate(sb.allLanguages[lang]);
                        const o = document.getElementById('o');
                        o.innerHTML = '';
                        o.appendChild(sb.render(doc, {style: 'scratch3', scale: 0.85}));
                        return doc.stringify();
                    }''', [code, lang])
                    if 'obsolete' in stringified or '::' in stringified and lang == 'en':
                        print('check', L['id'], i, lang, stringified)
                    await pg.locator('#o').screenshot(path=f'{OUT}/{L["id"]}-{i:02d}.{lang}.png')
                    count += 1
        await b.close()
    print('rendered', count)

asyncio.run(main())
