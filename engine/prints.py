# printed faces for the cast + torso prints + lip sync.   face(state, path, who)   who = boy | dad | girl | man
import math, json, pathlib, sys
from PIL import Image, ImageDraw
import faces as F
from faces import P, bez, stroke, ell, S, OUT, INK
W = (247, 243, 235, 255)
def lines(d, L, w, c): [stroke(d, bez(*a), w, c) for a in L]
def face(st, path, who):
    im = Image.new('RGBA', (S, S), (150, 80, 50, 0)); d = ImageDraw.Draw(im); gx, gz = st.get('gaze', (0, 0)); lid = st.get('lid', 0); wide = st.get('wide', 0); half = st.get('half', 0)
    cx, cz = -.03, .31
    if who == 'dad':
        import random; r = random.Random(3)
        for _ in range(230):
            x, z = r.uniform(-.36, .36), r.uniform(.12, .44)
            if z < .20+.9*abs(x)**1.6+.12 and abs(x-cx)**2/.028+(z-cz)**2/.010 > 1: ell(d, x, z, .006, .006, (92, 60, 44, 190))
        for s in (-1, 1): lines(d, (((s*.10, .485), (s*.165, .458), (s*.225, .488)),), .013, (168, 98, 72, 255))
    if who == 'girl':
        for x, z in ((.28, .43), (.325, .40), (.26, .385), (-.30, .43), (-.345, .40), (-.28, .385)): ell(d, x, z, .0085, .0085, (170, 88, 50, 220))
        for s in (-1, 1): ell(d, s*.30, .40, .06, .04, (230, 120, 100, 90))
    bc, bw = {'girl': ((126, 52, 18, 255), .022), 'dad': ((44, 28, 20, 255), .034)}.get(who, (INK, .027))
    if who == 'boy': [ell(d, x, z, .0085, .0085, (158, 84, 48, 210)) for x, z in ((.30, .43), (.345, .395), (.275, .375), (-.335, .43), (-.375, .395), (-.31, .378))]
    for s in (-1, 1):
        x, z = s*.165+gx, .565+gz
        if lid > .8: stroke(d, bez((s*.165-.065, .555), (s*.165, .515), (s*.165+.065, .555)), .024)
        else:
            ell(d, x, z, .054+.004*wide, .058+.006*wide, INK); ell(d, x+.006, z+.021, .0215, .0235, (255, 252, 246, 255))
            if who == 'girl': lines(d, (((x+s*.030, z+.048), (x+s*.062, z+.052), (x+s*.088, z+.074)),), .018, INK)
            if half: d.rectangle((*P(x-.09, z+.12), *P(x+.09, z+.06-.075*half)), fill=(0, 0, 0, 0)); stroke(d, [(x-.066+.132*k/20, z+.06-.075*half) for k in range(21)], .022)
        bl, t = st.get('brow', 0), st.get('tilt', 0); zb = .715+bl if who != 'girl' else .690+bl*.45
        stroke(d, bez((s*.10, zb+.004+t*.05), (s*.165, zb+.055), (s*.24, zb-.010-t*.045)), bw, bc)
    F.mouth(im, st.get('mouth', 'closed'), cx, cz)
    im.resize((OUT, OUT), Image.LANCZOS).save(path)
def torso(path, who):
    if who == 'hoodie': return F.torso(path)
    w, h = 2550, 2040; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = lambda x, z: ((x+.85)/1.7*w, (1.36-z)/1.36*h)
    def ln(pts, t, c): d.line([q(*p) for p in pts], fill=c, width=int(t/1.7*w), joint='curve'); [d.ellipse((q(*p)[0]-t/3.4*w, q(*p)[1]-t/3.4*w, q(*p)[0]+t/3.4*w, q(*p)[1]+t/3.4*w), fill=c) for p in (pts[0], pts[-1])]
    def box(x0, x1, z0, z1, c, r=0): d.rounded_rectangle((*q(x0, z1), *q(x1, z0)), r, fill=c)
    def dot(x, z, r, c, o=None): d.ellipse((*q(x-r, z+r), *q(x+r, z-r)), fill=c, outline=o, width=9)
    if who == 'dad':
        c = (226, 232, 238, 255); k = (22, 34, 66, 255)
        for x in [i*.14 for i in range(-6, 7)]: ln([(x, 0), (x*.80, 1.36)], .016, (150, 172, 206, 255))
        ln([(0, 0), (0, .98)], .012, k); [dot(.05, z, .030, c, k) for z in (.18, .46, .74)]
        for s in (-1, 1): d.polygon([q(*p) for p in ((0, .96), (s*.10, 1.36), (s*.36, 1.36), (s*.30, .98))], fill=(70, 98, 150, 255)); ln([(0, .96), (s*.30, .98), (s*.36, 1.36)], .014, k)
        d.polygon([q(*p) for p in ((0, .97), (-.11, 1.36), (.11, 1.36))], fill=(224, 160, 116, 255)); box(.22, .50, .50, .80, (70, 98, 150, 255), 20); ln([(.22, .74), (.50, .74)], .012, k)
    if who == 'girl':
        c = (250, 246, 236, 255); k = (150, 40, 70, 255)
        for i in range(5):
            for j in range(5):
                x, z = -.6+i*.3+(j % 2)*.15, .12+j*.27
                if abs(x) > .06 and z < 1.2:
                    for a in range(3): t = a*math.pi/3; ln([(x-.05*math.cos(t), z-.05*math.sin(t)), (x+.05*math.cos(t), z+.05*math.sin(t))], .012, c)
        ln([(0, 0), (0, 1.12)], .014, k); [dot(0, z, .036, c, k) for z in (.2, .48, .76, 1.02)]; ln(bez((-.34, 1.36), (0, .98), (.34, 1.36)), .05, c)
    c, k = (246, 240, 228, 255), (20, 20, 24, 255)
    if who == 'plain': pass
    if who == 'chef': ln([(-.18, 0), (-.18, 1.2)], .010, (150, 150, 150, 255)); [dot(x, z, .035, k) for x in (-.10, .12) for z in (.25, .55, .85)]; d.polygon([q(*p) for p in ((-.34, 1.36), (.34, 1.36), (0, 1.02))], fill=(190, 30, 30, 255))
    im.resize((1275, 1020), Image.LANCZOS).save(path)
hoodie = F.torso
VIS = [('oo', 'u'), ('ou', 'o'), ('ee', 'e'), ('th', 'f'), ('a', 'a'), ('e', 'e'), ('i', 'e'), ('o', 'o'), ('u', 'u'), ('m', 'closed'), ('b', 'closed'), ('p', 'closed'), ('f', 'f'), ('v', 'f'), ('w', 'u'), ('s', 'f'), ('c', 'f'), ('t', 'f'), ('d', 'f'), ('n', 'f'), ('r', 'u'), ('l', 'e')]
def lips(words, f0, cut=None):
    """[(frame, mouth)] for words [(t0, t1, word)] starting at frame f0; each shape holds at least 2 frames"""
    K = []; end = 0
    for a, b, w in words:
        if cut and a > cut[0]: a -= cut[1]; b -= cut[1]
        if a-end > .16 and K: K.append((f0+end*24, 'closed'))
        s = ''.join(c for c in w.lower() if c.isalpha()); v = []
        while s:
            for g, m in VIS:
                if s.startswith(g): v.append(m); s = s[len(g):]; break
            else: s = s[1:]
        v = [m for i, m in enumerate(v) if not i or m != v[i-1]]; n = max(1, min(len(v), int((b-a)*24/2)))
        if n < len(v): vow = [m for m in v if m in 'aeou']; v = (vow or v)[:n]
        K += [(f0+(a+(b-a)*i/len(v))*24, m) for i, m in enumerate(v)]; end = b
    K.append((f0+end*24, 'closed')); return [(round(f), m) for f, m in K]
