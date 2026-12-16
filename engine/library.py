# PROPS (things you can place or put in a hand) and SETS (places), by name. Free starter library. Add your own: one function + one line in the dict.
from world import *
def _t(f): return f
def table(p, c='8A4F28'): w = M('tb'+c, c); box(-1.8, 1.8, -1.1, 1.1, 1.75, 2.0, w, p, .06); [box(x-.14, x+.14, y-.14, y+.14, 0, 1.76, w, p) for x in (-1.55, 1.55) for y in (-.85, .85)]
def chair(p, c='8A4F28'): w = M('tb'+c, c); box(-.75, .75, -.75, .75, 1.05, 1.25, w, p, .06); [box(x-.1, x+.1, y-.1, y+.1, 0, 1.06, w, p) for x in (-.6, .6) for y in (-.6, .6)]; [box(x-.1, x+.1, .58, .74, 1.2, 2.9, w, p) for x in (-.6, .6)]; [box(-.6, .6, .60, .70, z, z+.22, w, p) for z in (1.75, 2.15, 2.55)]
def laptop(p): g = M('lapg', 'A9B0B8', .25); box(-.7, .7, -.48, .48, 0, .09, g, p, .03); [box(-.6+.15*i, -.6+.15*i+.12, -.1+.14*j, -.1+.14*j+.11, .09, .11, M('keys', '22252A'), p, .01) for i in range(8) for j in range(3)]; e = empty('lid', (0, .48, .06), p); e.rotation_euler = (D(-16), 0, 0); box(-.7, .7, -.04, .04, 0, .95, g, e, .03); box(-.62, .62, -.06, -.035, .08, .87, glow('lapS', '8CC8FF', 2), e, .005)
def pizza(p): box(-.75, .75, -.75, .75, 0, .22, M('pzb', 'EDE4D0', .5), p, .03); box(-.55, .55, -.55, .55, .21, .235, M('pzr', 'C0281E', .4), p, .01); rod(.36, .36, .02, M('pzy', 'F0C040'), (0, 0, .235), parent=p); [orb(.08, M('pzr', 'C0281E', .4), (.2*math.cos(a), .2*math.sin(a), .26), p, (1, 1, .3)) for a in (0, 1.6, 3.1, 4.7)]
def cake(p): rod(.85, .85, .5, M('ck', 'E88AA0', .3), (0, 0, .05), parent=p, n=48); rod(.6, .6, .4, M('ck2', 'F6EBDD', .3), (0, 0, .55), parent=p, n=48); rod(1.05, 1.05, .06, M('trim', 'F0E9DA'), (0, 0, 0), parent=p, n=48); [(rod(.04, .04, .3, M('cnd%d' % (i % 3), ('3A62B4', 'C0181A', 'E8B84A')[i % 3]), (.4*math.cos(i*1.05), .4*math.sin(i*1.05), .95), parent=p, n=12, bev=0), orb(.06, glow('flame', 'FFB030', 9), (.4*math.cos(i*1.05), .4*math.sin(i*1.05), 1.33), p, (1, 1, 1.6))) for i in range(6)]
def plant(p): rod(.4, .52, .8, M('pot', 'B5532E'), (0, 0, 0), parent=p); [tube('lf', [(0, 0, .7, .05), (.35*math.cos(a), .35*math.sin(a), 1.9, .16), (1.0*math.cos(a), 1.0*math.sin(a), 2.2+.2*math.sin(3*a), .02)], M('pine2', '386B40', .3), p, 8) for a in [k*.785 for k in range(8)]]
def palm(p):
    # trunk = stacked tapered pieces that follow one bending line: each piece starts where the last one ends (slight overlap),
    # so no gaps open on the bend; the leaf crown and coconuts sit on the top of the last piece.
    t = M('palmt', 'A0703C', .4); x = z = 0.; a = 0.; h = .74; st = .64
    for i in range(9):
        rod(.36-.02*i, .32-.02*i, h, t, (x, 0, z), (0, a, 0), p); x += st*math.sin(a); z += st*math.cos(a); a += D(3.2)
    X, Z = x+.1*math.sin(a), z+.1*math.cos(a); orb(.34, t, (X, 0, Z), p)
    [tube('pl', [(X, 0, Z+.1, .16), (X+1.2*math.cos(b), 1.2*math.sin(b), Z+.7, .26), (X+2.7*math.cos(b), 2.7*math.sin(b), Z-.4, .05)], M('palml', '3E8A3C', .3), p, 10) for b in [k*.9 for k in range(7)]]
    [orb(.26, M('coco', '5A3620'), (X+.3*math.cos(b), .3*math.sin(b), Z-.22), p) for b in (0, 2.1, 4.2)]
def mug(p): rod(.27, .30, .85, M('mug', 'C0181A', .15), (0, 0, 0), parent=p); rod(.24, .24, .02, M('cof', '3A1E10', .1), (0, 0, .845), parent=p)
def phone_(p): box(-.42, .42, -.10, .10, 0, 1.44, M('ph', '17181C', .2), p, .06); box(-.36, .36, -.125, -.095, .08, 1.36, glow('phs', '9CC8FF', 2.4), p, .01)
def rock(p): r = random.Random(2); [bk(n, n, 2, M('rk%d' % (k % 2), ('7C8288', '8C9298')[k % 2], .4), (-n*.4+r.uniform(-.2, .2), -n*.4, k*.64), p, rz=r.uniform(-.2, .2)) for k, n in enumerate((4, 3, 2))]
def bush(p): r = random.Random(6); [bk(n, n, 2, M('bsh%d' % (k % 2), ('3E7A3C', '4C8A46')[k % 2], .3), (-n*.4, -n*.4, k*.64), p) for k, n in enumerate((3, 4, 3, 2))]
def tree(p): rod(.4, .34, 2.4, M('trunk', '5A3620'), (0, 0, 0), parent=p); [bk(n, n, 2, M('bsh%d' % (k % 2), ('3E7A3C', '4C8A46')[k % 2], .3), (-n*.4, -n*.4, 2.0+k*.64), p) for k, n in enumerate((4, 6, 7, 7, 6, 4, 2))]
PROPS = dict(table=table, chair=chair, plant=plant, laptop=laptop, phone=phone_, mug=mug, pizza=pizza, cake=cake, rock=rock, bush=bush, tree=tree, palm=palm)
HOLD = {'mug': (0, 0, -.42), 'phone': (0, 0, -.2)}
def world_(col, e): w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = e
def put(name, x, y, z=0, turn=0, sc=1.): e = empty(name, (x, y, z)); e.rotation_euler = (0, 0, D(turn)); e.scale = (sc,)*3; PROPS[name](e); return e
def floor(c1='A8683A', c2='96582E', x=13, d=14):
    a, b = M('fl'+c1, c1, .3), M('fl'+c2, c2, .3)
    for i in range(d):
        q = -x-(i % 3)*1.1
        while q < x: box(q, q+3.18, -d*.95+i*.95, -d*.95+(i+1)*.95-.02, -.3, 0, a if rr.random() < .6 else b, None, .02); q += 3.2
def room(c, c2, win=((3.2, 7.2),), curtain='A83A32', x=12):
    wall(-x, x, 0, 10, 0, M('rw'+c, c), [(a, b, 1.8, 6.5) for a, b in win], alt=M('rw'+c2, c2)); [window(a, b, 1.74, 6.5, -.1, None, 0, curtain, False) for a, b in win]; t = M('trim', 'F0E9DA'); box(-x, x, -.14, 0, 0, .55, t); box(-x, x, -.12, 0, 8.6, 8.9, t)
def daylight_in(): world_((.75, .85, 1), .45); backdrop('4F90DC', 'E6E0DC', 1.0); light('SUN', (16, 18, 15), 2.6, (1, .82, .60), .02, (0, -4, 0)); light('AREA', (6, 1.5, 4.6), 800, (.85, .93, 1), 5, (3, -6, 2)); light('AREA', (-5, -13, 9), 1300, (1, .88, .74), 6, (0, -3, 2))
def sunny(): world_((.50, .70, 1), .42); backdrop('3F86DC', 'CFE2F0', .8); light('SUN', (-22, -20, 17), 2.8, (1, .90, .74), .02, (0, 0, 0))
def lawn(x0, x1, y0, y1, c='6A9A48', z=-.50): [bk(8, 8, 1, M('lw'+c, c, .3), (x0+i*6.4, y0+j*6.4, z)) for i in range(int((x1-x0)/6.4)) for j in range(int((y1-y0)/6.4))]
def s_kitchen(n):
    daylight_in(); floor('E4DDCE', '3E4A54', 13, 14); room('8FB0AC', '86A8A4', ((-1.8, 2.2),), 'E0B050'); lawn(-25.6, 25.6, 4, 42); put('tree', 2, 24, 0, 0, 1.5); w, t, g = M('cab', 'E9E1CE'), M('ctop', '6A4A30', .2), M('steel', 'B4BAC0', .18)
    for X in (-10.4, -8.2, -6.0, -3.8, -1.6, .6, 5.0, 7.2): box(X, X+2.15, -2.0, -.15, .2, 2.3, w, None, .05); [box(X+.12+k*.98, X+1.05+k*.98, -2.07, -1.98, .4, 2.1, M('cab2', 'F2EBDC'), None, .04) for k in (0, 1)]; [orb(.06, M('brass', 'D8A63A', .18), (X+1.08+s*.18, -2.12, 1.7)) for s in (-1, 1)]
    box(-10.5, 2.8, -2.15, -.1, 2.3, 2.5, t); box(4.9, 9.4, -2.15, -.1, 2.3, 2.5, t); box(2.85, 4.9, -2.1, -.15, .1, 2.5, g, None, .05); box(3.1, 4.65, -2.16, -2.06, .5, 1.7, M('glass', '141C26', .05)); [rod(.35, .35, .04, M('dark', '20242A'), (x, y, 2.5)) for x in (3.4, 4.35) for y in (-1.6, -.7)]; [rod(.09, .09, .1, M('dark', '20242A'), (3.2+.45*k, -2.12, 2.1), (D(90), 0, 0)) for k in range(4)]; box(9.5, 11.8, -2.3, -.1, 0, 6.4, g, None, .12); box(9.6, 9.7, -2.5, -2.4, 3.4, 5.6, M('dark', '20242A')); box(9.5, 11.8, -2.33, -2.28, 2.8, 2.86, M('dark', '20242A'))
    for X in (-10.4, -8.2, -6.0, 5.0, 7.2): box(X, X+2.15, -1.3, -.1, 5.3, 7.5, w, None, .05); [box(X+.12+k*.98, X+1.05+k*.98, -1.37, -1.28, 5.45, 7.35, M('cab2', 'F2EBDC'), None, .04) for k in (0, 1)]
    rod(.45, .5, .8, M('pan', 'C0281E', .15), (3.4, -.9, 2.54)); put('plant', -9.6, -1.1, 2.5, 0, .55); put('mug', -5, -1.4, 2.5); put('table', 0, -6.2); [put('chair', x, -6.2, 0, r) for x, r in ((-2.9, 90), (2.9, -90))]
def s_beach(n):
    sunny(); sea = M('sea', '1E8AB0', .06, 0, .2); [bk(8, 8, 1, sea, (-64+6.4*i, -32+6.4*j, -1.0), None, True) for i in range(20) for j in range(16)]; r = random.Random(4)
    for k, (R_, z) in enumerate(((11.5, -.82), (9.5, -.50))):
        y = -R_*.75
        while y < R_*.75:
            h = R_*math.sqrt(max(0, 1-(y/(R_*.75))**2)); m = int(2*h/.8); x = -m*.4
            while m > 0: q = min(m, r.choice((2, 3, 4))); bk(q, 1, 1, M('sand%d' % (r.random() < .25), ('E2C88C', 'D6BA7C')[0], .4), (x, y, z)); x += q*.8; m -= q
            y += .8
    put('palm', 4.6, 2.4, -.1); put('palm', -6.6, 3.0, -.1, 150, .8); put('rock', -7.4, -1.4); put('bush', 7.0, .5, -.1, 0, .7)
def s_park(n): sunny(); lawn(-44.8, 44.8, -25.6, 44.8); [put('tree', x, y, 0, x*7, s) for x, y, s in ((-9, 4, 1), (8, 6, 1.2), (-16, 12, 1.4), (17, 11, 1.3), (1, 18, 1.5), (-5, 24, 1.6), (12, 25, 1.4), (25, 20, 1.6), (-27, 20, 1.5))]; [put('bush', x, y, 0, 0, s) for x, y, s in ((-4.6, 3.4, .7), (4.8, 3, .8), (12, 3, .9), (-13, 2.6, .8))]; [box(-40+i*1.6, -40+(i+1)*1.6-.03, -4.4, -1.2, -.2, .02, M('pth%d' % (i % 3 == 0), ('B8A888', 'A89878')[i % 3 == 0], .4), None, .04) for i in range(50)]; box(-1.8, 1.8, 1.1, 1.9, 1.1, 1.3, M('tb8A4F28', '8A4F28')); box(-1.8, 1.8, 1.9, 2.05, 1.5, 2.5, M('tb8A4F28', '8A4F28')); [box(x-.1, x+.1, 1.1, 2.1, 0, 1.6, M('iron', '1D2226', .35)) for x in (-1.5, 1.5)]
def s_studio(n): world_((.6, .65, .7), .5); bm = bmesh.new(); bmesh.ops.create_grid(bm, size=80); mesh('fl', bm, M('stf', 'C4CCD2', .5), None, (0, 0, -.01)); light('AREA', (-9, -14, 14), 4200, (1, .93, .85), 6, (0, 0, 2)); light('AREA', (12, 8, 10), 2200, (.75, .85, 1), 5, (0, 0, 2))
# name: (build, where people stand: ground y, floor z)
SETS = dict(kitchen=(s_kitchen, -4.2, 0), beach=(s_beach, -3, 0), park=(s_park, -2.8, .02), studio=(s_studio, 0, 0))
