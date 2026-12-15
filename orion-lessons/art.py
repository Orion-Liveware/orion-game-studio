"""Original art for the Orion Game Studio lessons, plus the maze layout.

Writes SVG files to art/ and maze.json (start, goal, guard path, wall color) for the lesson text
and the starter projects.
"""
import json, math, os, random

OUT = os.path.join(os.path.dirname(__file__), 'art')
os.makedirs(OUT, exist_ok=True)
WALL = '#5b4bc4'


def save(name, body, w, h):
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')


def star_points(cx, cy, R, r, rot=-90):
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36)
        rad = R if i % 2 == 0 else r
        pts.append(f'{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}')
    return ' '.join(pts)


def sky_stars(rnd, n, w, h, ymax):
    out = ''
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, ymax)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([1, 1, 1.5, 2])}" fill="#f4f2ff" opacity="{rnd.uniform(0.4, 0.9):.2f}"/>'
    return out


# ---------- Lesson 1: Star Catcher ----------
rnd = random.Random(7)
night = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e0c2e"/>'
         '<stop offset="1" stop-color="#2d2675"/></linearGradient></defs>'
         '<rect width="480" height="360" fill="url(#g)"/>' + sky_stars(rnd, 70, 480, 360, 300)
         + '<circle cx="400" cy="70" r="30" fill="#f4f2ff"/><circle cx="388" cy="62" r="6" fill="#d8d4f0"/><circle cx="410" cy="80" r="4" fill="#d8d4f0"/>'
         + '<path d="M0 330 Q120 312 240 328 T480 322 V360 H0 Z" fill="#4a3f8f"/>'
         + '<path d="M0 345 Q140 332 260 344 T480 340 V360 H0 Z" fill="#3a3175"/>')
save('night-sky.svg', night, 480, 360)

basket = ('<path d="M6 14 H90 L80 52 Q78 56 72 56 H24 Q18 56 16 52 Z" fill="#c98a4b" stroke="#8a5a2b" stroke-width="3" stroke-linejoin="round"/>'
          + ''.join(f'<path d="M{10 + i * 12} 16 L{20 + i * 9} 54" stroke="#8a5a2b" stroke-width="2" opacity="0.6"/>' for i in range(7))
          + '<path d="M12 30 H84 M15 42 H81" stroke="#8a5a2b" stroke-width="2" opacity="0.6"/>'
          + '<rect x="2" y="8" width="92" height="10" rx="5" fill="#e0a868" stroke="#8a5a2b" stroke-width="3"/>')
save('basket.svg', basket, 96, 60)

# ---------- Lesson 2: Maze Escape ----------
COLS, ROWS, CELL, T = 8, 6, 60, 12


def make_maze(seed):
    r = random.Random(seed)
    # open[(c,r)] = set of neighbours reachable
    nbrs = {(c, y): set() for c in range(COLS) for y in range(ROWS)}
    stack, seen = [(0, 0)], {(0, 0)}
    while stack:
        c, y = stack[-1]
        opts = [(c + dc, y + dy) for dc, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= c + dc < COLS and 0 <= y + dy < ROWS and (c + dc, y + dy) not in seen]
        if not opts:
            stack.pop()
            continue
        n = r.choice(opts)
        nbrs[(c, y)].add(n); nbrs[n].add((c, y))
        seen.add(n); stack.append(n)
    # knock out a few extra walls so the maze has loops and crossroads
    for _ in range(7):
        c, y = r.randrange(COLS - 1), r.randrange(ROWS - 1)
        n = r.choice([(c + 1, y), (c, y + 1)])
        nbrs[(c, y)].add(n); nbrs[n].add((c, y))
    return nbrs


def solve(nbrs, a, b):
    prev, q = {a: None}, [a]
    while q:
        cur = q.pop(0)
        for n in nbrs[cur]:
            if n not in prev:
                prev[n] = cur; q.append(n)
    path, cur = [], b
    while cur:
        path.append(cur); cur = prev[cur]
    return path[::-1]


def find_guard_run(nbrs, path):
    """A straight horizontal or vertical run of >= 3 open cells that the path crosses at one cell only."""
    onpath = set(path)
    best = None
    for horiz in (True, False):
        for line in range(ROWS if horiz else COLS):
            run = []
            cells = [(i, line) if horiz else (line, i) for i in range(COLS if horiz else ROWS)]
            for cell in cells + [None]:
                if run and cell and cell in nbrs[run[-1]]:
                    run.append(cell); continue
                if len(run) >= 3:
                    crossed = [x for x in run if x in onpath]
                    if len(crossed) == 1 and crossed[0] not in (run[0], run[-1]) and crossed[0] not in (path[0], path[-1]):
                        idx = path.index(crossed[0])
                        before, after = path[idx - 1], path[idx + 1]
                        if before not in run and after not in run and (best is None or len(run) > len(best)):
                            best = list(run)
                run = [cell] if cell else []
    return best


for seed in range(1, 500):
    nbrs = make_maze(seed)
    path = solve(nbrs, (0, 0), (COLS - 1, ROWS - 1))
    run = find_guard_run(nbrs, path)
    if run and len(path) >= 18:
        break
print('maze seed', seed, 'path', len(path), 'guard run', run)

walls = []
for c in range(COLS):
    for y in range(ROWS):
        x0, y0 = c * CELL, y * CELL
        if (c + 1, y) not in nbrs[(c, y)]:
            walls.append((x0 + CELL, y0, x0 + CELL, y0 + CELL))
        if (c, y + 1) not in nbrs[(c, y)]:
            walls.append((x0, y0 + CELL, x0 + CELL, y0 + CELL))
walls += [(0, 0, 480, 0), (0, 0, 0, 360)]
maze_svg = '<rect width="480" height="360" fill="#f4f2ff"/>'
maze_svg += ''.join(f'<circle cx="{30 + 60 * c}" cy="{30 + 60 * y}" r="2" fill="#d9d4f5"/>' for c in range(COLS) for y in range(ROWS))
maze_svg += ''.join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{WALL}" stroke-width="{T}" stroke-linecap="square"/>' for a, b, c, d in walls)
save('maze.svg', maze_svg, 480, 360)


def stage_xy(cell):
    c, y = cell
    return (30 + 60 * c - 240, 180 - (30 + 60 * y))


maze = {'wall': WALL, 'start': stage_xy((0, 0)), 'goal': stage_xy((COLS - 1, ROWS - 1)),
        'guardA': stage_xy(run[0]), 'guardB': stage_xy(run[-1]), 'path': [stage_xy(p) for p in path]}
json.dump(maze, open(os.path.join(os.path.dirname(__file__), 'maze.json'), 'w'), indent=1)

robi = ('<rect x="5" y="9" width="22" height="18" rx="6" fill="#2fa8a0" stroke="#1d6f6a" stroke-width="2"/>'
        '<line x1="16" y1="9" x2="16" y2="3" stroke="#1d6f6a" stroke-width="2"/><circle cx="16" cy="3" r="2.5" fill="#ff7a59"/>'
        '<circle cx="12" cy="17" r="3" fill="#fff"/><circle cx="20" cy="17" r="3" fill="#fff"/>'
        '<circle cx="12.5" cy="17.5" r="1.5" fill="#14123a"/><circle cx="20.5" cy="17.5" r="1.5" fill="#14123a"/>'
        '<path d="M12 22.5 Q16 25 20 22.5" stroke="#14123a" stroke-width="1.5" fill="none" stroke-linecap="round"/>'
        '<rect x="8" y="27" width="5" height="3" rx="1" fill="#1d6f6a"/><rect x="19" y="27" width="5" height="3" rx="1" fill="#1d6f6a"/>')
save('robi.svg', robi, 32, 32)

portal = ('<circle cx="22" cy="22" r="19" fill="#ffd34d" opacity="0.35"/>'
          '<circle cx="22" cy="22" r="14" fill="none" stroke="#ff9f1c" stroke-width="5"/>'
          '<circle cx="22" cy="22" r="7" fill="#fff3b0"/>'
          f'<polygon points="{star_points(22, 22, 5, 2.2)}" fill="#ff9f1c"/>')
save('portal.svg', portal, 44, 44)

guard = ('<line x1="17" y1="7" x2="17" y2="2" stroke="#9b1c24" stroke-width="2"/><rect x="8" y="0" width="18" height="3" rx="1.5" fill="#9b1c24"/>'
         '<circle cx="17" cy="19" r="12" fill="#e5484d" stroke="#9b1c24" stroke-width="2"/>'
         '<circle cx="17" cy="18" r="6" fill="#fff"/><circle cx="17" cy="18" r="3" fill="#14123a"/>'
         '<path d="M10 11 L16 14 M24 11 L18 14" stroke="#9b1c24" stroke-width="2" stroke-linecap="round"/>'
         '<path d="M7 27 L4 32 M27 27 L30 32" stroke="#9b1c24" stroke-width="2" stroke-linecap="round"/>')
save('guard.svg', guard, 34, 34)

# ---------- Lesson 3: Sky Jumper ----------
rnd = random.Random(11)
dusk = ('<defs><linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d1a52"/>'
        '<stop offset="0.7" stop-color="#6b4fb8"/><stop offset="1" stop-color="#ff9f8a"/></linearGradient></defs>'
        '<rect width="480" height="360" fill="url(#d)"/>' + sky_stars(rnd, 45, 480, 360, 180)
        + '<circle cx="90" cy="80" r="40" fill="#ffb199" opacity="0.8"/><ellipse cx="90" cy="80" rx="70" ry="10" fill="none" stroke="#ffd2c4" stroke-width="4" opacity="0.7" transform="rotate(-15 90 80)"/>'
        + '<path d="M0 270 L60 240 L120 262 L190 225 L260 258 L330 230 L400 255 L480 236 V310 H0 Z" fill="#3a2f6b" opacity="0.7"/>'
        + '<rect y="310" width="480" height="50" fill="#2a2152"/>'
        + '<rect y="306" width="480" height="8" fill="#43d17a"/>'
        + ''.join(f'<circle cx="{x}" cy="{rnd.randint(325, 350)}" r="{rnd.randint(3, 6)}" fill="#3a2f6b"/>' for x in range(15, 480, 40)))
save('sky.svg', dusk, 480, 360)
game_over = dusk.replace('id="d"', 'id="d2"').replace('url(#d)', 'url(#d2)') + (
    '<rect width="480" height="360" fill="#b3122b" opacity="0.45"/>'
    '<g opacity="0.85" stroke="#fff" stroke-width="22" stroke-linecap="round"><line x1="190" y1="110" x2="290" y2="210"/><line x1="290" y1="110" x2="190" y2="210"/></g>')
save('game-over.svg', game_over, 480, 360)

jumper = ('<ellipse cx="30" cy="34" rx="24" ry="22" fill="#43d17a" stroke="#1f8a4a" stroke-width="3"/>'
          '<path d="M18 14 L14 4 M42 14 L46 4" stroke="#1f8a4a" stroke-width="3" stroke-linecap="round"/>'
          '<circle cx="14" cy="4" r="3.5" fill="#ff7a59"/><circle cx="46" cy="4" r="3.5" fill="#ff7a59"/>'
          '<circle cx="22" cy="30" r="6" fill="#fff"/><circle cx="38" cy="30" r="6" fill="#fff"/>'
          '<circle cx="23.5" cy="31" r="3" fill="#14123a"/><circle cx="39.5" cy="31" r="3" fill="#14123a"/>'
          '<path d="M22 42 Q30 48 38 42" stroke="#14123a" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
save('jumper.svg', jumper, 60, 60)

rock = ('<path d="M6 36 L3 22 L12 8 L28 3 L44 9 L50 24 L45 37 Z" fill="#8a80b8" stroke="#4d4580" stroke-width="3" stroke-linejoin="round"/>'
        '<circle cx="20" cy="18" r="4" fill="#6c63a0"/><circle cx="35" cy="26" r="5" fill="#6c63a0"/><circle cx="16" cy="30" r="2.5" fill="#6c63a0"/>')
save('rock.svg', rock, 52, 40)
print('art written')
