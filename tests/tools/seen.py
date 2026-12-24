"""Lists every walking ring outdoors that is hidden behind something, by reading how far away the picture says things are."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/'); LAT = math.radians(65)
D = json.loads(subprocess.check_output(['node', '-e', "import('" + os.path.abspath(R) + "/src/game.js').then(G=>console.log(JSON.stringify(Object.entries(G.NODES).filter(([k,n])=>n.out).map(([k,n])=>[k,n.eye,n.spots.filter(p=>p.kind==='go').map(p=>[p.to,p.at,!!p.door])]))))"]))
bad = 0
for n, eye, sp in D:
    f = R + f'img/pano/{n}_day.d.webp'; f = f if os.path.exists(f) else R + f'img/pano/{n}_dusk.d.webp'
    if not os.path.exists(f): continue
    a = np.asarray(Image.open(f))[..., 1] / 255.; H, W = a.shape
    for to, at, door in sp:
        v = np.subtract(at, eye); d = np.linalg.norm(v); yaw, p = math.atan2(v[0], v[1]), math.asin(v[2] / d); x, y = int((.5 + yaw / math.tau) * W) % W, int((.5 - p / 2 / LAT) * H); c = a[max(0, y - 2):y + 3, max(0, x - 2):x + 3]; g = float(np.median(c)); s = 1e4 if g < .002 else 1.2 * math.exp((1 - g) * 6.3687)
        if abs(p) > .46: print(f'{n:11s} > {to:11s} is at pitch {p:.2f}: hard to notice')
        if s < d * .82 - .3: bad += 1; print(f'{n:11s} > {to:11s} ring at {d:5.1f} m, but something stands at {s:5.1f} m   yaw {yaw:.2f} pitch {p:.2f}')
print(bad, 'hidden')
