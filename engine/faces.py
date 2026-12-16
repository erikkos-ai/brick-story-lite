# Printed faces + torso print. uv run --with pillow python engine/faces.py   (writes out/faces/f_####.png, out/torso.png)
# Face canvas covers head-local x -0.6..0.6, z 0..1.2. One image per frame, so eyes, brows and mouth can all move.
import json, math, pathlib, sys
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parents[1]; S = 2048; OUT = 1024
INK = (17, 14, 14, 255)      # v2: round dot eyes, big top highlight, thin black brows, thick-outlined simple mouths
def P(x, z): return ((x + .6) / 1.2 * S, (1.2 - z) / 1.2 * S)
def bez(a, b, c, n=40): return [tuple((1-t)**2*a[i] + 2*t*(1-t)*b[i] + t*t*c[i] for i in (0, 1)) for t in [k/n for k in range(n+1)]]
def stroke(d, pts, w, col=INK):
    for i, p in enumerate(pts):
        t = i/(len(pts)-1); r = w*(.55+.45*math.sin(math.pi*t)) / 1.2 * S / 2; x, y = P(*p); d.ellipse((x-r, y-r, x+r, y+r), fill=col)
    
def ell(d, x, z, rx, rz, col): a = P(x-rx, z+rz); b = P(x+rx, z-rz); d.ellipse((*a, *b), fill=col)
def mouth(im, kind, cx=-.03, cz=.31):
    d = ImageDraw.Draw(im)
    if kind == 'closed': stroke(d, bez((cx-.085, cz+.004), (cx, cz-.022), (cx+.085, cz+.010)), .026); stroke(d, bez((cx+.072, cz+.026), (cx+.092, cz+.012), (cx+.094, cz-.008)), .018); return
    if kind == 'worry': stroke(d, bez((cx-.10, cz-.02), (cx, cz+.045), (cx+.11, cz-.028)), .026); return
    if kind == 'smile': stroke(d, bez((cx-.13, cz+.040), (cx, cz-.065), (cx+.14, cz+.050)), .028); stroke(d, bez((cx+.118, cz+.070), (cx+.146, cz+.056), (cx+.154, cz+.030)), .018); return
    w, h, up = {'a': (.105, .088, .0), 'e': (.120, .058, .0), 'o': (.062, .075, 0), 'u': (.045, .048, 0), 'grin': (.17, .10, 1), 'f': (.105, .035, 0)}[kind]
    m = Image.new('L', (S, S), 0); md = ImageDraw.Draw(m)
    if up: poly = bez((cx-w, cz+.06), (cx, cz+.035), (cx+w, cz+.065)) + bez((cx+w, cz+.065), (cx+.02, cz-.21), (cx-w, cz+.06))
    else:
        n = 2.0 if kind in 'ou' else 2.7
        poly = [(cx+w*math.copysign(abs(math.cos(t))**(2/n), math.cos(t)), cz+h*math.copysign(abs(math.sin(t))**(2/n), math.sin(t))) for t in [k/120*2*math.pi for k in range(120)]]
    md.polygon([P(*p) for p in poly], fill=255)
    inner = Image.new('RGBA', (S, S), (30, 12, 13, 255)); i = ImageDraw.Draw(inner)
    if kind in ('a', 'e', 'grin', 'f'): 
        top = cz + (.07 if up else h); i.rectangle((*P(cx-.3, top+.02), *P(cx+.3, top-(.045 if kind != 'e' else .055))), fill=(250, 246, 236, 255))
    if kind in ('a', 'grin', 'o'): ell(i, cx+.01, cz-h*(.95 if not up else .72), w*.62, h*.55, (205, 38, 34, 255))
    if kind == 'e': i.rectangle((*P(cx-.3, cz-h*.45), *P(cx+.3, cz-h-.02)), fill=(250, 246, 236, 255))
    im.paste(inner, (0, 0), m); d = ImageDraw.Draw(im)
    pts = [P(*p) for p in poly]; d.line(pts + pts[:2], fill=INK, width=int(.027/1.2*S), joint='curve')
def face(st, path):
    im = Image.new('RGBA', (S, S), (150, 80, 50, 0)); d = ImageDraw.Draw(im)
    gx, gz = st.get('gaze', (0, 0)); lid = st.get('lid', 0); wide = st.get('wide', 0)
    for s in (-1, 1):
        x, z = s*.165 + gx, .565 + gz
        if lid > .8: stroke(d, bez((s*.165-.065, .555), (s*.165, .515), (s*.165+.065, .555)), .024)
        else:
            rx, rz = .054+.004*wide, .058+.006*wide
            ell(d, x, z, rx, rz, INK); ell(d, x+.006, z+.021, .0215, .0235, (255, 252, 246, 255))
            if lid > .3:
                a = P(x-.09, z+.12); b = P(x+.09, z+.012); d.rectangle((*a, *b), fill=(0, 0, 0, 0)); stroke(d, [(x-.065+.13*k/20, z+.012) for k in range(21)], .022)
        bl, br = st.get('brow', (0, 0)), st.get('tilt', (0, 0)); k = 0 if s < 0 else 1
        zb = .715 + bl[k]; t = br[k]    # tilt>0: inner end up (worried)
        stroke(d, bez((s*.105, zb+.004+t*.05), (s*.165, zb+.055), (s*.235, zb-.010-t*.045)), .025)
    for x, z in ((.30, .43), (.345, .395), (.275, .375), (-.335, .43), (-.375, .395), (-.31, .378)): ell(d, x, z, .0085, .0085, (158, 84, 48, 210))
    mouth(im, st.get('mouth', 'closed')); im.resize((OUT, OUT), Image.LANCZOS).save(path)
def torso(path):   # covers torso-local x -0.85..0.85, z 0..1.36 (hoodie over a striped tee)
    W, H = 2550, 2040; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    q = lambda x, z: ((x+.85)/1.7*W, (1.36-z)/1.36*H); line = lambda pts, w, c: (d.line([q(*p) for p in pts], fill=c, width=int(w/1.7*W), joint='curve'), [d.ellipse((q(*p)[0]-w/3.4*W, q(*p)[1]-w/3.4*W, q(*p)[0]+w/3.4*W, q(*p)[1]+w/3.4*W), fill=c) for p in (pts[0], pts[-1])])
    dk = (12, 44, 40, 255); cream = (240, 226, 196, 255)
    L = bez((-.30, 1.36), (-.30, .95), (-.035, .60)); Rr = bez((.30, 1.36), (.30, .95), (.035, .60))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([q(*p) for p in L + Rr[::-1]], fill=255)
    tee = Image.new('RGBA', (W, H), cream); t = ImageDraw.Draw(tee)
    for z in (1.02, .86, .70): t.rectangle((*q(-.5, z+.032), *q(.5, z-.032)), fill=(196, 62, 40, 255))
    t.ellipse((*q(-.22, 1.50), *q(.22, 1.16)), fill=(226, 158, 116, 255), outline=dk, width=22); im.paste(tee, (0, 0), m); d = ImageDraw.Draw(im)
    line(L, .022, dk); line(Rr, .022, dk)
    line(bez((-.46, 1.36), (-.50, .92), (-.10, .56)), .016, dk); line(bez((.46, 1.36), (.50, .92), (.10, .56)), .016, dk)  # hood edge
    line([(0, .60), (0, 0)], .034, (196, 190, 176, 255)); 
    for k in range(26): z = .585 - k*.023; line([(-.013 if k % 2 else .003, z), (-.003 if k % 2 else .013, z)], .007, (70, 66, 60, 255))
    line([(-.026, .60), (-.026, 0)], .010, dk); line([(.026, .60), (.026, 0)], .010, dk)
    d.rounded_rectangle((*q(-.028, .62), *q(.028, .52)), 20, fill=(226, 220, 204, 255), outline=dk, width=10)
    for s in (-1, 1):
        line(bez((s*.27, .84), (s*.31, .70), (s*.265, .50)), .026, cream); line([(s*.265, .51), (s*.262, .455)], .036, (196, 62, 40, 255))
        line(bez((s*.20, .36), (s*.34, .30), (s*.50, .10)), .016, dk); line([(s*.20, .36), (s*.19, .0)], .012, dk)
        line(bez((s*.60, .62), (s*.54, .58), (s*.50, .60)), .012, dk)
    im.resize((1275, 1020), Image.LANCZOS).save(path)
if __name__ == '__main__':
    (R/'out/faces').mkdir(parents=True, exist_ok=True); torso(R/'out/torso.png')
    if len(sys.argv) > 1:
        for i, st in enumerate(json.load(open(sys.argv[1])), 1): face(st, R/f'out/faces/f_{i:04d}.png')
    else: face({'mouth': 'a', 'brow': (.03, .045), 'tilt': (.6, .4), 'gaze': (-.03, 0), 'wide': .5}, R/'out/faces/f_0001.png')
