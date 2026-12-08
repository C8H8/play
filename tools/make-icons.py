# Draws the home-screen icons, one set per season and holiday, from the logo's cube (tools/icon-cube32.png, the tab icon's
# cube on a clear background). Each icon is pixel art on a 45x45 grid: a background colour, the cube (its six colours swapped
# for the theme's) in the middle, and the theme's decorations in the space around it. Saved scaled up with hard pixel edges:
#   icons/<theme>-180.png  iPhone / iPad home screen      icons/<theme>-192.png, -512.png  Android
#   icons/<theme>-mask-512.png  Android's round mask (with more room round the edge)   icons/<theme>.webmanifest  its install details
# The page picks the theme from today's date (see "home-screen icon" in index.html).
# Run:  python3 tools/make-icons.py   (needs Pillow)
import os, random, json
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'icons')
N = 45
CUBE = Image.open(os.path.join(HERE, 'icon-cube32.png')).convert('RGBA')
# the cube's own colours, back to front: back edges, diagonals, back atoms, front edges, atoms, glints
BASE = [(110, 31, 20), (143, 42, 26), (160, 58, 34), (194, 65, 45), (255, 154, 92), (255, 217, 168)]

def hx(s):
    s = s.lstrip('#'); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

def make(bg, pal=None, deco=None, seed=1):
    im = Image.new('RGBA', (N, N), hx(bg) + (255,))
    px = im.load()
    pal = [hx(c) for c in pal] if pal else BASE
    swap = dict(zip(BASE, pal))
    cp = CUBE.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = cp[x, y]
            if a > 128:
                px[x + 6, y + 6] = swap.get((r, g, b), (r, g, b)) + (255,)
    if deco:
        rnd = random.Random(seed)
        def put(x, y, c):
            if 0 <= x < N and 0 <= y < N: px[x, y] = hx(c) + (255,)
        def free(x, y):  # outside the cube's own pixels
            return not (6 <= x < 38 and 6 <= y < 38 and cp[x - 6, y - 6][3] > 128)
        def put_free(x, y, c):
            if 0 <= x < N and 0 <= y < N and free(x, y): put(x, y, c)
        deco(put, put_free, free, rnd)
    return im

# ---- decorations (x, y on the 45 grid; the cube fills about 8..36)
MARGIN = [(x, y) for y in range(N) for x in range(N) if x < 7 or x > 37 or y < 7 or y > 37]

def scatter(rnd, n, spacing=5):
    pts = []
    for _ in range(4000):
        if len(pts) >= n: break
        x, y = rnd.choice(MARGIN)
        if 1 <= x < N - 1 and 1 <= y < N - 1 and all(abs(x - a) + abs(y - b) >= spacing for a, b in pts): pts.append((x, y))
    return pts

def flake(put, x, y, c='#e8f2ff', c2='#9fc4e8'):
    put(x, y, c); put(x - 1, y, c2); put(x + 1, y, c2); put(x, y - 1, c2); put(x, y + 1, c2)

def snow(put, put_free, free, rnd, n=14, ground=True):
    for x, y in scatter(rnd, n): flake(put_free, x, y) if rnd.random() < .5 else put_free(x, y, '#dce9f7')
    if ground:
        for x in range(N):
            h = 2 + (1 if (x * 7) % 5 < 2 else 0) + (1 if 12 < x < 33 else 0)
            for y in range(N - h, N): put(x, y, '#e8f0fa' if y > N - h else '#ffffff')

def snowcaps(put, put_free):  # snow lying on the cube's top edges
    for x in list(range(17, 37)): put(x, 7, '#f4f8ff'); put(x, 6, '#ffffff') if x % 3 else None
    for x in list(range(8, 26)): put_free(x, 19, '#f4f8ff')

def blossom(put, x, y, petal='#f6a8c8', mid='#ffe27a'):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)): put(x + dx, y + dy, petal)
    put(x, y, mid)

def leaf(put, x, y, c, c2):
    put(x, y, c); put(x + 1, y, c); put(x, y + 1, c); put(x + 1, y + 1, c2); put(x - 1, y - 1, c2)

def stamp(put, x, y, rows, cols):  # a pixel pattern, top-left at x, y: each character picks a colour from cols ('.' clear)
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cols: put(x + dx, y + dy, cols[ch])

def heart(put, x, y, c='#ff4f7e', c2='#ffb3c8'):
    stamp(put, x - 3, y - 3, ['.hh.rr.', 'hrrrrrr', 'rrrrrrr', '.rrrrr.', '..rrr..', '...r...'], {'r': c, 'h': c2})

def clover(put, x, y, c='#3fbf5a', c2='#9ff0a8'):
    for cx, cy in ((0, -2), (-2, 0), (2, 0)):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): put(x + cx + dx - 0, y + cy + dy - 1, c)
    put(x, y - 2, c2); put(x + 1, y + 1, '#2a8a3e'); put(x + 1, y + 2, '#2a8a3e')

def burst(put, x, y, c, c2):
    put(x, y, '#ffffff')
    for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)): put(x + dx, y + dy, c); put(x + dx // 2, y + dy // 2, c2)
    for dx, dy in ((2, 2), (-2, 2), (2, -2), (-2, -2)): put(x + dx, y + dy, c2)
    for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)): put(x + dx, y + dy, c)

def bat(put, x, y, c='#05020a', e='#ff3b3b'):
    stamp(put, x - 5, y - 2, ['x...x.x...x', 'xx..xxx..xx', 'xxxxxexexxx', '.xxxxxxxxx.', '..x.x.x.x..'], {'x': c, 'e': e})

def egg(put, x, y, c, band):
    for dy in range(-2, 3):
        w = 1 if abs(dy) == 2 else 2
        for dx in range(-w + (1 if dy == -2 else 0), w): put(x + dx, y + dy, band if dy == 0 else c)

def santa_hat(put, x, y):  # on the back top-left atom, its tip flopping over to the right with a bobble
    stamp(put, x - 1, y - 8, ['..........ww', '.......rrrww', '.....rrrrd..', '....rrrrrd..', '...rrrrrrd..', '..rrrrrrrd..',
                              '.rrrrrrrrrd.', 'wwwwwwwwwwww', 'wwwwwwwwwwww'], {'r': '#d8242c', 'd': '#8e1218', 'w': '#f4f4f4'})

def pumpkin(put, x, y):
    for dy in range(-2, 3):
        w = 3 if abs(dy) < 2 else 2
        for dx in range(-w, w + 1): put(x + dx, y + dy, '#e8761c' if dx % 2 else '#c95f12')
    put(x, y - 3, '#3d6b25'); put(x + 1, y - 4, '#3d6b25')

def sun(put, x, y):
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10: put(x + dx, y + dy, '#ffd23f' if dx * dx + dy * dy > 4 else '#fff2a8')
    for dx, dy in ((5, 0), (-5, 0), (0, 5), (0, -5), (4, 4), (-4, 4), (4, -4), (-4, -4)): put(x + dx, y + dy, '#ffb627')

def moon(put, x, y):
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10 and (dx - 2) ** 2 + (dy + 1) ** 2 > 7: put(x + dx, y + dy, '#f2e7b8')

def grass_tufts(put, c='#4c9a3a', c2='#7cc95a'):
    for x in range(N):
        h = 1 + ((x * 5) % 3)
        for y in range(N - h, N): put(x, y, c2 if y == N - h else c)

# ---- the themes. Seasons follow the game's own (March-May spring, June-August summer, September-November fall, December-
# February winter); holidays win over the season on their days
def winter(put, put_free, free, rnd): snowcaps(put, put_free); snow(put, put_free, free, rnd)
def spring(put, put_free, free, rnd):
    grass_tufts(put)
    for i, (x, y) in enumerate(scatter(rnd, 9, 7)):
        if y < N - 5: blossom(put_free, x, y, ['#f6a8c8', '#ffffff', '#c9a8f6'][i % 3])
def summer(put, put_free, free, rnd):
    sun(put, 38, 6)
    grass_tufts(put, '#3f8a2e', '#6dbb46')
def fall(put, put_free, free, rnd):
    cols = [('#e8761c', '#a84b10'), ('#d8a020', '#8a6410'), ('#c0392b', '#7a1f16')]
    for i, (x, y) in enumerate(scatter(rnd, 13, 6)): leaf(put_free, x, y, *cols[i % 3])
    for x in range(N):
        for y in range(N - 2, N): put(x, y, cols[(x // 2) % 3][0] if (x + y) % 3 else cols[(x // 3) % 3][1])
def christmas(put, put_free, free, rnd):
    snow(put, put_free, free, rnd, 10)
    santa_hat(put, 14, 9)
    for i, x in enumerate(range(3, N - 2, 5)): put(x, 41 if i % 2 else 42, ['#ff3b3b', '#3bd16f', '#ffd23f', '#4fa8ff'][i % 4])
def newyear(put, put_free, free, rnd):
    for x, y, c, c2 in ((6, 5, '#ffd23f', '#ff8a3b'), (39, 7, '#5ee0ff', '#b48cff'), (5, 39, '#ff5ea8', '#ffd23f'), (39, 39, '#7dff8a', '#5ee0ff')): burst(put, x, y, c, c2)
    for x, y in scatter(rnd, 10, 4): put_free(x, y, '#ffe9a0')
def valentines(put, put_free, free, rnd):
    for x, y in ((5, 6), (39, 5), (5, 39), (40, 39), (22, 3), (3, 22), (41, 22)): heart(put, x, y)
def stpatricks(put, put_free, free, rnd):
    grass_tufts(put, '#2f7a32', '#58b84a')
    for x, y in ((6, 6), (39, 6), (4, 24), (41, 24)): clover(put, x, y)
def easter(put, put_free, free, rnd):
    grass_tufts(put, '#5aa84a', '#8fd46a')
    for x, c, b in ((5, '#f6a8c8', '#ffffff'), (14, '#a8d8f6', '#ffd23f'), (31, '#c9f6a8', '#c9a8f6'), (40, '#ffe27a', '#f6a8c8')): egg(put, x, 40, c, b)
    for i, (x, y) in enumerate(scatter(rnd, 5, 9)):
        if y < 34: blossom(put_free, x, y, ['#f6a8c8', '#c9a8f6'][i % 2])
def halloween(put, put_free, free, rnd):
    moon(put, 38, 6)
    for x, y in ((8, 4), (7, 20), (39, 19)): bat(put_free, x, y)
    pumpkin(put, 6, 40); pumpkin(put, 39, 40)
def july4(put, put_free, free, rnd):
    for x, y, c, c2 in ((6, 6, '#ff3b3b', '#ffffff'), (39, 6, '#4f7dff', '#ffffff'), (6, 39, '#ffffff', '#4f7dff'), (39, 39, '#ff3b3b', '#4f7dff')): burst(put, x, y, c, c2)
def thanksgiving(put, put_free, free, rnd):
    fall(put, put_free, free, rnd); pumpkin(put, 6, 40); pumpkin(put, 39, 40)

THEMES = {
    # name: background, cube colours (back edges, diagonals, back atoms, front edges, atoms, glints) or None for its own, decorations
    'winter':       ('#121a26', ['#3e5a7a', '#56789c', '#6a8cb0', '#8fb4d8', '#e8f4ff', '#ffffff'], winter),
    'spring':       ('#142014', None, spring),
    'summer':       ('#10202e', None, summer),
    'fall':         ('#1e120a', None, fall),
    'christmas':    ('#0c1c12', None, christmas),
    'newyear':      ('#0a0e22', ['#5a4a14', '#7a6418', '#8c741e', '#c8a42c', '#ffe27a', '#fffbe0'], newyear),
    'valentines':   ('#220a16', ['#6e1434', '#8f1c44', '#a02450', '#d23a6c', '#ff9ac0', '#ffe0ec'], valentines),
    'stpatricks':   ('#0c1a0e', ['#1c4a22', '#24602c', '#2c7034', '#3a9a44', '#8fe89a', '#e0ffe4'], stpatricks),
    'easter':       ('#1c1626', ['#5a3e7a', '#6e4c96', '#7c58a8', '#a07ad0', '#f6d0ff', '#ffffff'], easter),
    'halloween':    ('#170b22', ['#5a2a08', '#7a3a0c', '#8c4410', '#e8761c', '#ffd23f', '#fff2b0'], halloween),
    'july4':        ('#0a1028', ['#1c2a6e', '#24358c', '#2c40a0', '#d8242c', '#ffffff', '#ffffff'], july4),
    'thanksgiving': ('#1e120a', ['#5e3414', '#7a4418', '#8a4e1c', '#b8642a', '#ffb45c', '#ffe0b0'], thanksgiving),
}

def save(name, im):
    def up(img, size):
        return img.resize((size, size), Image.NEAREST)
    up(im, 180).convert('RGB').save(os.path.join(OUT, f'{name}-180.png'))
    up(im, 192).convert('RGB').save(os.path.join(OUT, f'{name}-192.png'))
    up(im, 512).convert('RGB').save(os.path.join(OUT, f'{name}-512.png'))
    m = Image.new('RGB', (512, 512), im.getpixel((0, 0))[:3]); m.paste(up(im, 405).convert('RGB'), (54, 54))
    m.save(os.path.join(OUT, f'{name}-mask-512.png'))

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for i, (name, (bg, pal, deco)) in enumerate(THEMES.items()):
        save(name, make(bg, pal, deco, seed=i + 7))
        # its install manifest (paths from icons/, where it lives; the same id for every theme, so it's one app whose icon changes)
        with open(os.path.join(OUT, f'{name}.webmanifest'), 'w') as f:
            f.write(json.dumps({'name': 'C8H8', 'short_name': 'C8H8', 'id': '../', 'start_url': '../', 'scope': '../', 'display': 'browser',
                'background_color': bg, 'theme_color': bg, 'icons': [
                    {'src': f'{name}-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
                    {'src': f'{name}-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
                    {'src': f'{name}-mask-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, indent=1))
    print('drew', len(THEMES), 'themes into', os.path.normpath(OUT))
