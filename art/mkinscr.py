"""Single source for every inscription. Writes public/src/inscriptions.json (spoilers: only what is visible in the world)."""
import json
from glyph import digits
L = 'line'
def arc(cx, cy, r, a0, a1): return ['arc', cx, cy, r, a0, a1]
def poly(*p): return [[L, *a, *b] for a, b in zip(p, p[1:])]
P = {
 'person': [arc(0, .82, .14, 0, 360), [L, 0, .68, 0, .3], [L, -.28, .55, 0, .62], [L, 0, .62, .28, .55], [L, 0, .3, -.18, 0], [L, 0, .3, .18, 0]],
 'lying': [arc(-.75, -.3, .14, 0, 360), [L, -.6, -.3, .1, -.3], [L, .1, -.3, .7, -.18], [L, .1, -.3, .7, -.42], [L, -.4, -.3, -.1, -.52]],
 'boat': poly((-.9, .25), (-.6, -.12), (.6, -.12), (.9, .25), (-.9, .25)) + [[L, 0, .25, 0, 1.0], [L, 0, 1.0, .5, .38], [L, .5, .38, 0, .38]],
 'boatman': poly((-.95, .25), (-.65, -.12), (.65, -.12), (.95, .25), (-.95, .25)) + [arc(0, .98, .13, 0, 360), [L, 0, .85, 0, .3], [L, 0, .7, .4, .5], [L, .15, .65, .75, -.3]],
 'house': poly((-.5, 0), (-.5, .6), (0, 1.0), (.5, .6), (.5, 0)) + poly((-.12, 0), (-.12, .4), (.12, .4), (.12, 0)),
 'sunup': [arc(0, .75, .24, 0, 360)] + [[L, .36 * c, .75 + .36 * s, .52 * c, .75 + .52 * s] for c, s in ((1, 0), (.7, .7), (0, 1), (-.7, .7), (-1, 0), (-.7, -.7), (.7, -.7))],
 'sundown': [arc(0, -.55, .24, 0, 360)],
 'sunmid': [arc(0, 0, .34, 0, 360)] + [[L, .48 * c, .48 * s, .72 * c, .72 * s] for c, s in ((.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5))],
 'pebble': [arc(0, -.1, .34, 0, 360)],
 'jar': poly((-.3, -.6), (-.42, 0), (-.18, .35), (-.24, .55), (.24, .55), (.18, .35), (.42, 0), (.3, -.6), (-.3, -.6)),
 'sack': poly((-.45, -.6), (-.55, -.1), (-.14, .38), (-.34, .66), (.34, .66), (.14, .38), (.55, -.1), (.45, -.6), (-.45, -.6)),
 'crate': poly((-.62, -.55), (-.62, .55), (.62, .55), (.62, -.55), (-.62, -.55)) + [[L, -.62, .18, .62, .18], [L, -.62, -.18, .62, -.18]],
 'fish': [arc(.0, -.55, .75, 40, 140), arc(0, .4, .75, 220, 320), [L, .56, -.08, .85, .2], [L, .56, -.08, .85, -.34], [L, .85, .2, .85, -.34], arc(-.32, 0, .05, 0, 360)],
 'anchor': [[L, 0, -.75, 0, .6], arc(0, .75, .14, 0, 360), [L, -.35, .4, .35, .4], arc(0, -.05, .7, 200, 340), [L, -.66, -.29, -.75, -.02], [L, .66, -.29, .75, -.02]],
 'bell': [arc(0, .3, .42, 0, 180), [L, -.42, .3, -.6, -.45], [L, .42, .3, .6, -.45], [L, -.72, -.45, .72, -.45], arc(0, -.55, .1, 180, 360), [L, 0, .72, 0, .9]],
 'copper': poly((-.6, -.25), (-.42, .25), (.42, .25), (.6, -.25), (-.6, -.25)) + [[L, -.3, 0, .3, 0]],
 'tin': poly((-.6, -.25), (-.42, .25), (.42, .25), (.6, -.25), (-.6, -.25)) + [arc(0, 0, .1, 0, 360)],
 'lamp': [arc(0, .15, .34, 0, 360), [L, -.25, -.4, .25, -.4], [L, 0, -.19, 0, -.4], [L, 0, .5, 0, .8], [L, -.15, .8, .15, .8]],
 'moored': [[L, -1.1, -.3, 1.0, -.3], [L, 1.0, -.9, 1.0, .7], [L, 1.0, .7, 1.3, .7]] + poly((-.85, .08), (-.6, -.42), (.35, -.42), (.6, .08), (-.85, .08)) + [[L, .6, .08, 1.0, .45], arc(1.0, .45, .09, 0, 360)],
 'ajar': poly((-.6, -.9), (-.6, .9), (.6, .9), (.6, -.9)) + poly((-.6, .9), (-.1, .65), (-.1, -1.1), (-.6, -.9)) + [arc(.25, .22, .11, 0, 360), [L, .25, .1, .25, -.35], [L, .25, -.35, .12, -.9], [L, .25, -.35, .38, -.9], [L, -.9, -.9, .9, -.9]],
 'setting': [arc(0, -.05, .45, 0, 180), arc(0, -.05, .45, 180, 360), [L, -1.1, -.05, 1.1, -.05]] + [[L, .6 * c, .6 * s - .05, .88 * c, .88 * s - .05] for c, s in ((.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5))] + [[L, -.8, -.35, -.4, -.35], [L, .4, -.35, .8, -.35], [L, -.2, -.65, .2, -.65]],
}
g = lambda r, p, x, y, k=1: ['g', r, p, x, y, k]
h = lambda x, y, r=.62: ['h', x, y, r]
n = lambda v, x, y, ln=3, k=.5: ['n', digits(v, max(ln, len(digits(v)))), x, y, k]
p = lambda nm, x, y, k=1: ['p', nm, x, y, k]
LED = [('boat', 11, 3), ('lamp', 24, 18), ('copper', 44, 7), ('tin', 19, 0)]
wrap = lambda v: (v + 13) % 27 - 13
fl = lambda d: wrap(-4 + 2 * (d - 1)); eb = lambda d: wrap(fl(d) + 7)
I = {
 'creed': dict(w=8, h=8.4, items=[g('water', 'up', 1.4, 6.8, .9), g('hand', 'up', 4, 6.8, .9), g('person', 'up', 6.6, 6.8, .9),
     g('water', 'down', 1.4, 4.9, .9), g('hand', 'down', 4, 4.9, .9), g('person', 'down', 6.6, 4.9, .9), h(1.4, 2.0, .68), h(4, 2.0, .74), h(6.6, 2.0, .72)]),
 'staff': dict(w=3, h=10, items=[g('water', 'up', 1.5, 8.2), h(1.5, 5, .72), g('water', 'down', 1.5, 1.8)] + [['l', .35, y, .8, y] for y in (.9, 1.8, 2.6, 3.4, 4.2, 5, 5.8, 6.6, 7.4, 8.2, 9.0)]),
 'skyring': dict(w=7, h=7, items=[['c', 3.5, 3.5, 2.1], ['l', .5, 3.5, 6.5, 3.5], g('light', 'up', 3.5, 5.9, .7), g('light', 'down', 3.5, 1.1, .7), g('light', 'mid', .9, 3.5, .7), g('light', 'mid', 6.1, 3.5, .7)]),
 'ledger': dict(w=16, h=10.6, items=[g('hand', 'up', 5.2, 9.0, .75), g('hand', 'down', 9.2, 9.6, .75), g('hand', 'mid', 13.4, 9.2, .75), ['l', .5, 8.1, 15.5, 8.1]] +
     [x for i, (ic, a, b) in enumerate(LED) for x in (p(ic, 1.4, 6.9 - i * 1.9, .75), n(a, 5.2, 6.9 - i * 1.9, 3, .55), n(b, 9.2, 6.9 - i * 1.9, 3, .55), n(a - b, 13.4, 6.9 - i * 1.9, 3, .55) if i < 2 else ['b', 13.4, 6.9 - i * 1.9, 2.6, .95])]),
 'boatdoor': dict(w=6, h=2.6, items=[g('boat', 'up', 1.6, 1.0), g('boat', 'down', 4.4, 1.6)]),
 'ledgemark': dict(w=6.4, h=2.6, items=[g('boat', 'up', 1.5, .9), n(7, 4.5, 1.2, 3, .6)]),
 'bottommark': dict(w=3, h=2.4, items=[g('boat', 'down', 1.5, 1.6)]),
 'capA': dict(w=3.6, h=1.8, items=[n(13, 1.8, .9, 3, .6)]), 'capB': dict(w=3.6, h=1.8, items=[n(8, 1.8, .9, 3, .6)]), 'capC': dict(w=3.6, h=1.8, items=[n(5, 1.8, .9, 3, .6)]),
 'mural': dict(w=16, h=7, items=[['l', .4, 4, 15.6, 4], p('house', 1.4, 4, 1.5), p('person', 2.7, 4, 1.1), p('person', 3.6, 4, .8), p('lying', 7.4, 3.8, 1.2), p('lying', 8.6, 2.9, 1.0), p('boatman', 13.2, 4.05, 1.3), ['a', 13.2, 4, 2.3, 0, 180],
     g('person', 'up', 2.3, 1.2, .85), g('person', 'down', 7.9, 1.6, .85), g('person', 'mid', 13.2, 1.2, .85)]),
 'open': dict(w=3, h=1.9, items=[g('door', 'up', 1.5, .6)]), 'shut': dict(w=3, h=1.9, items=[g('door', 'down', 1.5, 1.4)]),
 'primer': dict(w=11, h=11, items=[x for i, (r, pic) in enumerate((('light', ('sunup', 'sunmid', 'sundown')), ('person', None), ('hand', None), ('water', None))) for x in
     ([g(r, 'up', 2, 9.4 - i * 2.4, .8), g(r, 'down', 9, 9.4 - i * 2.4, .8), (h(5.5, 9.4 - i * 2.4, .66) if r == 'water' else g(r, 'mid', 5.5, 9.4 - i * 2.4, .8))])]),
 'reading': dict(w=11, h=3.6, items=[p('moored', 1.9, 1.8, 1.1), p('ajar', 5.5, 1.75, 1.15), p('setting', 9.0, 1.8, 1.15)]),
 'almanac': dict(w=12, h=14.4, items=[p('sunup', 2, 12.2, .9), g('water', 'up', 6, 12.7, .8), g('water', 'down', 10, 13.2, .8), ['l', .5, 11.9, 11.5, 11.9]] +
     [x for d in range(1, 8) for x in (n(d, 2, 12.4 - d * 1.62, 3, .5), n(fl(d), 6, 12.4 - d * 1.62, 3, .5), n(eb(d), 10, 12.4 - d * 1.62, 3, .5))]),
 'foundrydoor': dict(w=9, h=2.6, items=[p('copper', 1.4, 1.2, 1.1), p('tin', 3.9, 1.2, 1.1), ['l', 5.2, 1.0, 5.9, 1.0], ['l', 5.2, 1.4, 5.9, 1.4], p('bell', 7.5, 1.25, 1.1)]),
 'wardendoor': dict(w=8, h=2.8, items=[g('person', 'mid', 1.6, 1.4, .95), p('sunup', 4.0, .75, .85), n(11, 6.4, 1.3, 3, .55)]),
 'mouthcreed': dict(w=8, h=4.6, items=[g('water', 'up', 1.4, 3.1, .9), g('hand', 'up', 4, 3.1, .9), g('person', 'up', 6.6, 3.1, .9), g('water', 'down', 1.4, 1.4, .9), g('hand', 'down', 4, 1.4, .9), g('person', 'down', 6.6, 1.4, .9)]),
 'greatword': dict(w=13, h=4, items=[g('water', 'up', 2.2, 1.6, 1.35), h(6.5, 2, 1.05), g('water', 'down', 10.8, 2.4, 1.35)]),
 'count': dict(w=20, h=5.4, items=[['l', .4, 2.7, 19.6, 2.7]] + [['l', 1.35 + k * 1.235, .5, 1.35 + k * 1.235, .8] for k in range(15)] + [n(-1, 10, 2.7, 15, .62)]),
 'count0': dict(w=20, h=5.4, items=[['l', .4, 2.7, 19.6, 2.7]] + [['l', 1.35 + k * 1.235, .5, 1.35 + k * 1.235, .8] for k in range(15)] + [n(0, 10, 2.7, 15, .62)]),
 'tags': dict(w=14.4, h=4.4, items=[p('pebble', 1.8, 3.1, .8), p('jar', 5.0, 3.1, .9), p('sack', 8.3, 3.1, .9), p('crate', 12.0, 3.1, .95), n(1, 1.8, 1.0, 3, .55), n(2, 5.0, 1.0, 3, .55), n(5, 8.3, 1.0, 3, .55), n(14, 12.0, 1.0, 4, .55)]),
 'tag_pebble': dict(w=2.6, h=1.6, items=[n(1, 1.3, .8, 3, .5)]), 'tag_jar': dict(w=2.6, h=1.6, items=[n(2, 1.3, .8, 3, .5)]), 'tag_sack': dict(w=2.6, h=1.6, items=[n(5, 1.3, .8, 3, .5)]), 'tag_crate': dict(w=3.4, h=1.6, items=[n(14, 1.7, .8, 4, .5)]),
}
SONG = dict(stone=[1, 0, -1, 0, 1], bronze=[1, -1, -1, 1, 1, 0, -1, 0], water=[0, 0, 1, 0, -1, 0, -1, 0])   # L.COPIES: each spoiled at different beats
I['seamark'] = dict(w=6, h=3.4, items=[g('water', 'up', 1.6, 1.4, .95), g('water', 'down', 4.4, 2.0, .95)])
I['songstone'] = dict(w=9.8, h=3, items=[g('door', 'up', 1.5, 1.1, .85), ['n', SONG['stone'], 6.1, 1.5, .76]] + [['l', *a, *b] for a, b in zip([(9.05, 2.95), (8.75, 2.3), (9.2, 1.75), (8.85, 1.2), (9.15, .65)], [(8.75, 2.3), (9.2, 1.75), (8.85, 1.2), (9.15, .65), (8.8, .05)])])
bx = lambda i: 3.7 + i * 1.22
I['songbronze'] = dict(w=13.4, h=3, items=[g('door', 'up', 1.5, 1.1, .85)] + [['l', bx(i) - .61, .35, bx(i) - .61, 2.65] for i in range(9)] + [x for i, v in enumerate(SONG['bronze']) for x in ([['c', bx(i), y, .10] for q, y in ((1, 2.05), (-1, .95)) if q != v] + ([['c', bx(i), 1.5 + .55 * v, .30], ['c', bx(i), 1.5 + .55 * v, .15]] if v else []))])
I['songwater'] = dict(w=13.4, h=3, items=[g('door', 'up', 1.5, 1.1, .85), ['l', 2.9, 1.5, 13.0, 1.5]] + [x for i, v in enumerate(SONG['water']) for x in (['l', bx(i) - .42, .3, bx(i) - .42, 2.7], ['l', bx(i) + .42, .3, bx(i) + .42, 2.7], *[['l', bx(i) - .42, 1.5 + .75 * v + d, bx(i) + .42, 1.5 + .75 * v + d] for d in (-.16, 0, .16)])])
import os
# Strake
GAUGE = [-38, -14, 3, 12, 17, 20, 21, 21]   # the still level, one line for every forty Wardens. The ninth line was never cut
I['strakemark'] = dict(w=6, h=3, items=[g('hand', 'mid', 1.7, 1.5, .95), h(4.4, 1.5, .72)])
I['campstone'] = dict(w=11, h=6.6, items=[g('person', 'mid', 5.5, 5.3, .95), ['l', .6, 4.0, 10.4, 4.0]] + [x for i, q in enumerate((20, 17, 24)) for x in (p('boatman', 2 + i * 3.5, 2.6, .95), n(q, 2 + i * 3.5, .95, 4, .42))])
I['gaugedoor'] = dict(w=9, h=2.8, items=[g('hand', 'mid', 1.4, 1.4, .8), g('water', 'up', 3.9, 1.1, .8), h(5.9, 1.4, .60), g('water', 'down', 7.9, 1.7, .8)])
I['gaugetable'] = dict(w=10.5, h=15.2, items=[g('person', 'up', 2.2, 13.4, .8), h(7.0, 13.7, .66), ['l', .5, 12.7, 10, 12.7]] + [x for i, v in enumerate(GAUGE + [None]) for x in ([n(i + 1, 2.2, 11.9 - i * 1.32, 3, .5)] + ([n(v, 7.0, 11.9 - i * 1.32, 4, .5)] if v is not None else [['l', 4.6, 11.9 - i * 1.32 - .45, 9.4, 11.9 - i * 1.32 - .45]]))])
I['rule'] = dict(w=10, h=33, items=[x for v in range(31) for x in ([['l', 1.5, 1.5 + v, 1.5 + (3.0 if v % 9 == 0 else 2.0 if v % 3 == 0 else 1.1), 1.5 + v]] + ([n(v, 7.2, 1.5 + v, 4, .80)] if v % 9 == 0 else []))])
json.dump(dict(pics=P, items=I), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/src/inscriptions.json'), 'w'), separators=(',', ':'))
if __name__ == '__main__':
    from glyph import from_inscr
    from PIL import Image; import numpy as np
    os.makedirs('/tmp/w/ins', exist_ok=True); ims = []
    for k in I:
        m, hh = from_inscr(k, 36).arrays(); ims.append(Image.fromarray(((1 - np.clip(m + hh * .5, 0, 1)) * 255).astype('uint8')))
    W = 1500; o = Image.new('L', (W, 1500), 200); x = y = rh = 0
    for im in ims:
        if x + im.width > W: x = 0; y += rh + 6; rh = 0
        o.paste(im, (x, y)); x += im.width + 6; rh = max(rh, im.height)
    o.crop((0, 0, W, min(1500, y + rh))).save('/tmp/w/ins/all.png')
