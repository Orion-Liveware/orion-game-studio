"""Builds the lesson .sb3 files.

starter/<lesson>.<lang>.sb3: sprites, costumes, sounds and backdrops, no code. Kids add the code.
finished/<lesson>.en.sb3: the same project with the final code of every step, for play-testing
and thumbnails. The code here must match the last script of each sprite in lessons.py.
"""
import hashlib, io, itertools, json, os, zipfile

from lessons import NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, 'art')
POP = '/home/claude/scratch-editor/packages/scratch-gui/src/lib/default-project/83a9787d4cb6f3b7632b4ddfebf74367.wav'
MAZE = json.load(open(os.path.join(HERE, 'maze.json')))
_ids = itertools.count(1)


def uid(prefix='b'):
    return f'{prefix}{next(_ids):04d}'


# ---------- assets ----------
class Assets:
    def __init__(self):
        self.files = {}

    def svg(self, name, file, cx=None, cy=None):
        data = open(os.path.join(ART, file), 'rb').read()
        md5 = hashlib.md5(data).hexdigest()
        self.files[md5 + '.svg'] = data
        import re
        w, h = (float(v) for v in re.search(rb'width="([\d.]+)" height="([\d.]+)"', data).groups())
        return {'name': name, 'dataFormat': 'svg', 'assetId': md5, 'md5ext': md5 + '.svg',
                'rotationCenterX': cx if cx is not None else w / 2, 'rotationCenterY': cy if cy is not None else h / 2}

    def pop(self):
        data = open(POP, 'rb').read()
        md5 = hashlib.md5(data).hexdigest()
        self.files[md5 + '.wav'] = data
        return {'name': 'Pop', 'assetId': md5, 'dataFormat': 'wav', 'format': '', 'rate': 11025,
                'sampleCount': 258, 'md5ext': md5 + '.wav'}


# ---------- blocks ----------
class Code:
    """Collects one target's blocks. Statements are tuples: (opcode, {name: value}, {field: value}, [substack], [substack2])."""

    def __init__(self, variables):
        self.blocks = {}
        self.vars = variables  # name -> id

    def _shadow(self, opcode, field, value, parent):
        bid = uid('s')
        self.blocks[bid] = {'opcode': opcode, 'next': None, 'parent': parent, 'inputs': {},
                            'fields': {field: [value, None]}, 'shadow': True, 'topLevel': False}
        return bid

    def value(self, v, parent, kind='num'):
        """An input value: a number/text literal, a variable name ('$score'), or a reporter tuple."""
        lit = {'num': 4, 'text': 10, 'color': 9}[kind]
        if isinstance(v, tuple):
            rid = self.block(v, parent)
            return [3, rid, [lit, '0' if kind == 'num' else '']]
        if isinstance(v, str) and v.startswith('$'):
            name = v[1:]
            return [3, [12, name, self.vars[name]], [lit, '0' if kind == 'num' else '']]
        return [1, [lit, str(v)]]

    MENUS = {
        'sensing_touchingobject': ('TOUCHINGOBJECTMENU', 'sensing_touchingobjectmenu', 'TOUCHINGOBJECTMENU'),
        'sensing_keypressed': ('KEY_OPTION', 'sensing_keyoptions', 'KEY_OPTION'),
        'sound_play': ('SOUND_MENU', 'sound_sounds_menu', 'SOUND_MENU'),
        'looks_switchbackdropto': ('BACKDROP', 'looks_backdrops', 'BACKDROP'),
    }
    BOOL_INPUTS = {'CONDITION', 'OPERAND1', 'OPERAND2'}
    TEXT_INPUTS = {'MESSAGE'}

    def block(self, node, parent=None, top=None):
        opcode, args = node[0], (node[1] if len(node) > 1 else {})
        bid = uid()
        b = {'opcode': opcode, 'next': None, 'parent': parent, 'inputs': {}, 'fields': {},
             'shadow': False, 'topLevel': top is not None}
        if top is not None:
            b['x'], b['y'] = top
        self.blocks[bid] = b
        for name, v in args.items():
            if opcode in self.MENUS and name == self.MENUS[opcode][0]:
                b['inputs'][name] = [1, self._shadow(self.MENUS[opcode][1], self.MENUS[opcode][2], v, bid)]
            elif name == 'VARIABLE':
                b['fields']['VARIABLE'] = [v, self.vars[v]]
            elif name == 'STOP_OPTION':
                b['fields']['STOP_OPTION'] = [v, None]
                b['mutation'] = {'tagName': 'mutation', 'children': [], 'hasnext': 'false'}
            elif name in ('SUBSTACK', 'SUBSTACK2'):
                b['inputs'][name] = [2, self.stack(v, bid)]
            elif opcode.startswith('operator_') and opcode in ('operator_and', 'operator_or') or (name == 'CONDITION'):
                b['inputs'][name] = [2, self.block(v, bid)]
            elif opcode in ('operator_lt', 'operator_gt', 'operator_equals'):
                b['inputs'][name] = self.value(v, bid, 'text')
            elif name == 'COLOR':
                b['inputs'][name] = self.value(v, bid, 'color')
            elif name in self.TEXT_INPUTS:
                b['inputs'][name] = self.value(v, bid, 'text')
            else:
                b['inputs'][name] = self.value(v, bid)
        return bid

    def stack(self, nodes, parent, top=None):
        first = prev = None
        for i, n in enumerate(nodes):
            bid = self.block(n, prev if prev else parent, top if i == 0 else None)
            if prev:
                self.blocks[prev]['next'] = bid
            else:
                first = bid
            prev = bid
        return first

    def script(self, nodes, x=40, y=40):
        self.stack(nodes, None, (x, y))


def target(name, costumes, *, stage=False, sounds=(), blocks=None, variables=None, x=0, y=0, size=100, layer=1):
    t = {'isStage': stage, 'name': name, 'variables': {vid: [n, 0] for n, vid in (variables or {}).items()},
         'lists': {}, 'broadcasts': {}, 'blocks': blocks or {}, 'comments': {}, 'currentCostume': 0,
         'costumes': costumes, 'sounds': list(sounds), 'volume': 100, 'layerOrder': 0 if stage else layer}
    if stage:
        t.update({'tempo': 60, 'videoTransparency': 50, 'videoState': 'on', 'textToSpeechLanguage': None})
    else:
        t.update({'visible': True, 'x': x, 'y': y, 'size': size, 'direction': 90, 'draggable': False,
                  'rotationStyle': 'all around'})
    return t


def write_sb3(path, targets, assets, monitors=()):
    project = {'targets': targets, 'monitors': list(monitors), 'extensions': [],
               'meta': {'semver': '3.0.0', 'vm': '0.2.0', 'agent': 'Orion Game Studio lessons'}}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('project.json', json.dumps(project))
        for name, data in assets.files.items():
            z.writestr(name, data)


def var_monitor(name, vid, x, y):
    return {'id': vid, 'mode': 'default', 'opcode': 'data_variable', 'params': {'VARIABLE': name},
            'spriteName': None, 'value': 0, 'width': 0, 'height': 0, 'x': x, 'y': y, 'visible': True,
            'sliderMin': 0, 'sliderMax': 100, 'isDiscrete': True}


def tr(lesson, lang, name):
    return NAMES[lesson].get(name, name) if lang == 'es' else name


def rand_top():
    return ('motion_gotoxy', {'X': ('operator_random', {'FROM': -220, 'TO': 220}), 'Y': 180})


# ---------- Lesson 1 ----------
def star_catcher(lang, finished):
    L = 'star-catcher'
    n = lambda s: tr(L, lang, s)
    a = Assets()
    score = n('score')
    gvars = {score: 'var-score'} if finished else {}
    stage_code, basket_code, star_code = Code(gvars), Code(gvars), Code(gvars)
    if finished:
        basket_code.script([('event_whenflagclicked',), ('motion_gotoxy', {'X': 0, 'Y': -140}),
                            ('control_forever', {'SUBSTACK': [('motion_setx', {'X': ('sensing_mousex',)})]})])
        star_code.script([('event_whenflagclicked',), rand_top(),
                          ('control_forever', {'SUBSTACK': [
                              ('motion_changeyby', {'DY': ('operator_subtract', {'NUM1': -4, 'NUM2': ('operator_divide', {'NUM1': '$' + score, 'NUM2': 5})})}),
                              ('control_if', {'CONDITION': ('operator_lt', {'OPERAND1': ('motion_yposition',), 'OPERAND2': -170}),
                                              'SUBSTACK': [rand_top()]}),
                              ('control_if', {'CONDITION': ('sensing_touchingobject', {'TOUCHINGOBJECTMENU': n('Basket')}),
                                              'SUBSTACK': [('data_changevariableby', {'VARIABLE': score, 'VALUE': 1}),
                                                           ('sound_play', {'SOUND_MENU': 'Pop'}), rand_top()]})]})])
        stage_code.script([('event_whenflagclicked',), ('data_setvariableto', {'VARIABLE': score, 'VALUE': 0}),
                           ('sensing_resettimer',),
                           ('control_wait_until', {'CONDITION': ('operator_gt', {'OPERAND1': ('sensing_timer',), 'OPERAND2': 30})}),
                           ('control_stop', {'STOP_OPTION': 'all'})])
    targets = [
        target('Stage', [a.svg(n('Night Sky') if False else ('Cielo nocturno' if lang == 'es' else 'Night Sky'), 'night-sky.svg', 240, 180)],
               stage=True, blocks=stage_code.blocks, variables=gvars),
        target(n('Basket'), [a.svg(n('Basket'), 'basket.svg')], blocks=basket_code.blocks, x=0, y=-140, layer=1),
        target(n('Star'), [a.svg(n('Star'), '../art/star.svg')], sounds=[a.pop()], blocks=star_code.blocks,
               x=0, y=150, size=55, layer=2),
    ]
    mons = [var_monitor(score, 'var-score', 5, 5)] if finished else []
    return targets, a, mons


# ---------- Lesson 2 ----------
def maze_escape(lang, finished):
    L = 'maze-escape'
    n = lambda s: tr(L, lang, s)
    a = Assets()
    sx, sy = MAZE['start']
    gx, gy = MAZE['goal']
    ax, ay = MAZE['guardA']
    bx, by = MAZE['guardB']
    robi, guard = Code({}), Code({})
    if finished:
        def arrow(key, attr, d):
            change = 'motion_changexby' if attr == 'x' else 'motion_changeyby'
            arg = 'DX' if attr == 'x' else 'DY'
            return ('control_if', {'CONDITION': ('sensing_keypressed', {'KEY_OPTION': key}), 'SUBSTACK': [
                (change, {arg: d}),
                ('control_if', {'CONDITION': ('sensing_touchingcolor', {'COLOR': MAZE['wall']}), 'SUBSTACK': [(change, {arg: -d})]})]})
        say1 = '¡Ayúdame a encontrar el portal!' if lang == 'es' else 'Help me find the portal!'
        say2 = '¡Escapé!' if lang == 'es' else 'I escaped!'
        robi.script([('event_whenflagclicked',), ('motion_gotoxy', {'X': sx, 'Y': sy}),
                      ('looks_sayforsecs', {'MESSAGE': say1, 'SECS': 2}),
                      ('control_forever', {'SUBSTACK': [
                          arrow('right arrow', 'x', 3), arrow('left arrow', 'x', -3), arrow('up arrow', 'y', 3), arrow('down arrow', 'y', -3),
                          ('control_if', {'CONDITION': ('sensing_touchingobject', {'TOUCHINGOBJECTMENU': n('Portal')}), 'SUBSTACK': [
                              ('looks_sayforsecs', {'MESSAGE': say2, 'SECS': 2}), ('control_stop', {'STOP_OPTION': 'all'})]}),
                          ('control_if', {'CONDITION': ('sensing_touchingobject', {'TOUCHINGOBJECTMENU': n('Guard')}), 'SUBSTACK': [
                              ('motion_gotoxy', {'X': sx, 'Y': sy})]})]})])
        guard.script([('event_whenflagclicked',), ('motion_gotoxy', {'X': ax, 'Y': ay}),
                      ('control_forever', {'SUBSTACK': [('motion_glidesecstoxy', {'SECS': 2, 'X': bx, 'Y': by}),
                                                        ('motion_glidesecstoxy', {'SECS': 2, 'X': ax, 'Y': ay})]})])
    targets = [
        target('Stage', [a.svg('Laberinto' if lang == 'es' else 'Maze', 'maze.svg', 240, 180)], stage=True),
        target(n('Robi'), [a.svg(n('Robi'), 'robi.svg')], blocks=robi.blocks, x=sx, y=sy, layer=3),
        target(n('Portal'), [a.svg(n('Portal'), 'portal.svg')], x=gx, y=gy, layer=1),
        target(n('Guard'), [a.svg(n('Guard'), 'guard.svg')], blocks=guard.blocks, x=ax, y=ay, layer=2),
    ]
    return targets, a, []


# ---------- Lesson 3 ----------
def sky_jumper(lang, finished):
    L = 'sky-jumper'
    n = lambda s: tr(L, lang, s)
    a = Assets()
    ys, score = n('y speed'), n('score')
    gvars = {ys: 'var-yspeed', score: 'var-score'} if finished else {}
    stage, jumper, rock = Code(gvars), Code(gvars), Code(gvars)
    if finished:
        jumper.script([('event_whenflagclicked',), ('motion_gotoxy', {'X': -150, 'Y': -100}),
                       ('data_setvariableto', {'VARIABLE': ys, 'VALUE': 0}),
                       ('control_forever', {'SUBSTACK': [
                           ('motion_changeyby', {'DY': '$' + ys}),
                           ('control_if_else', {'CONDITION': ('operator_gt', {'OPERAND1': ('motion_yposition',), 'OPERAND2': -100}),
                                                'SUBSTACK': [('data_changevariableby', {'VARIABLE': ys, 'VALUE': -1})],
                                                'SUBSTACK2': [('data_setvariableto', {'VARIABLE': ys, 'VALUE': 0}),
                                                              ('motion_sety', {'Y': -100})]}),
                           ('control_if', {'CONDITION': ('operator_and', {
                               'OPERAND1': ('sensing_keypressed', {'KEY_OPTION': 'space'}),
                               'OPERAND2': ('operator_equals', {'OPERAND1': ('motion_yposition',), 'OPERAND2': -100})}),
                               'SUBSTACK': [('data_setvariableto', {'VARIABLE': ys, 'VALUE': 18})]})]})])
        rock.script([('event_whenflagclicked',),
                     ('control_forever', {'SUBSTACK': [
                         ('motion_gotoxy', {'X': 250, 'Y': -110}),
                         ('control_repeat_until', {'CONDITION': ('operator_lt', {'OPERAND1': ('motion_xposition',), 'OPERAND2': -240}),
                                                   'SUBSTACK': [
                                                       ('motion_changexby', {'DX': ('operator_subtract', {'NUM1': -8, 'NUM2': ('operator_divide', {'NUM1': '$' + score, 'NUM2': 4})})}),
                                                       ('control_if', {'CONDITION': ('sensing_touchingobject', {'TOUCHINGOBJECTMENU': n('Jumper')}),
                                                                       'SUBSTACK': [('looks_switchbackdropto', {'BACKDROP': n('Game Over')}),
                                                                                    ('control_stop', {'STOP_OPTION': 'all'})]})]}),
                         ('data_changevariableby', {'VARIABLE': score, 'VALUE': 1})]})])
        stage.script([('event_whenflagclicked',), ('looks_switchbackdropto', {'BACKDROP': n('Sky')}),
                      ('data_setvariableto', {'VARIABLE': score, 'VALUE': 0})])
    targets = [
        target('Stage', [a.svg(n('Sky'), 'sky.svg', 240, 180), a.svg(n('Game Over'), 'game-over.svg', 240, 180)],
               stage=True, blocks=stage.blocks, variables=gvars),
        target(n('Jumper'), [a.svg(n('Jumper'), 'jumper.svg')], blocks=jumper.blocks, x=-150, y=-100, layer=2),
        target(n('Rock'), [a.svg(n('Rock'), 'rock.svg')], blocks=rock.blocks, x=250, y=-110, layer=1),
    ]
    mons = [var_monitor(score, 'var-score', 5, 5)] if finished else []
    return targets, a, mons


BUILDERS = {'star-catcher': star_catcher, 'maze-escape': maze_escape, 'sky-jumper': sky_jumper}

if __name__ == '__main__':
    import shutil
    shutil.copy('/home/claude/orion-assets/sprite-1.svg', os.path.join(ART, 'star.svg'))
    for lesson, build in BUILDERS.items():
        for lang in ('en', 'es'):
            t, a, m = build(lang, False)
            write_sb3(os.path.join(HERE, 'out', 'starter', f'{lesson}.{lang}.sb3'), t, a, m)
            t, a, m = build(lang, True)
            write_sb3(os.path.join(HERE, 'out', 'finished', f'{lesson}.{lang}.sb3'), t, a, m)
    print('projects written')
