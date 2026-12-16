# brick world vocabulary: bricks, plates, rods, walls, windows, lights, sky. Bevels are baked into shared meshes, so thousands of bricks stay cheap (instances).
from actors import *
import pathlib
S = bpy.context.scene; rr = random.Random(12); BK = {}
def M(n, h, r=.26, sss=0, wear=1.): return plastic(n, h, r, sss, wear)
def glow(name, col, e):
    if name in COL: return COL[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb(col); em.inputs[1].default_value = e; o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(em.outputs[0], o.inputs[0]); COL[name] = m; return m
def inst(key, build, mat, loc, rot=(0, 0, 0), parent=None, sc=1., bev=.022):
    k = (key, mat.name)
    if k not in BK:
        bm = build(); me = bpy.data.meshes.new(str(key)); bm.to_mesh(me); bm.free(); smooth(me); me.materials.append(mat)
        if bev:
            o = bpy.data.objects.new('t', me); S.collection.objects.link(o); bevel(o, bev, 2); e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me = e
        BK[k] = me
    o = bpy.data.objects.new('i', BK[k]); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent; o.scale = (sc,)*3 if isinstance(sc, (int, float)) else sc; return o
def bk(nx, ny, h, mat, loc, parent=None, studs=True, rz=0):      # brick: nx x ny studs, h plates, min corner
    def b():
        bm = bmesh.new(); X, Y, H = nx*.8-.014, ny*.8-.014, h*.32-.008; bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((nx*.4, ny*.4, H/2)) @ Matrix.Diagonal((X, Y, H, 1)))
        if studs: [cyl(bm, .24, .18, (i*.8+.4, j*.8+.4, H-.002), 20) for i in range(nx) for j in range(ny)]
        return bm
    return inst(('b', nx, ny, h, studs), b, mat, loc, (0, 0, rz), parent)
def box(x0, x1, y0, y1, z0, z1, mat, parent=None, bev=.03, rot=(0, 0, 0)):
    d = tuple(round(v, 3) for v in (x1-x0, y1-y0, z1-z0)); return inst(('x', d, bev), lambda: cubebm((0, 0, 0), d), mat, ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), rot, parent, bev=min(bev, min(d)*.45))
def rod(r1, r2, h, mat, loc, rot=(0, 0, 0), parent=None, n=32, bev=.02):
    def b(): bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h, matrix=Matrix.Translation((0, 0, h/2))); return bm
    return inst(('r', r1, r2, h, n), b, mat, loc, rot, parent, bev=bev)
def orb(r, mat, loc, parent=None, sc=1.): 
    def b(): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r); return bm
    return inst(('o', r), b, mat, loc, (0, 0, 0), parent, sc, 0)
def light(kind, loc, e, col, size=.3, to=None):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = loc
    if kind == 'AREA': l.size = size; o.visible_camera = False
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if to is not None: o.rotation_euler = (Vector(to)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def wall(x0, x1, z0, nz, y, mat, holes=(), parent=None, d=1, alt=None):     # running bond; holes = (x0, x1, z0, z1)
    for r in range(nz):
        z = z0+r*.96; cuts = [x0, x1]; seg = [(x0, x1)]
        for a, b, c, e in holes:
            if c-.02 < z+.48 < e+.02: seg = [p for s in seg for p in ((s[0], min(s[1], a)), (max(s[0], b), s[1])) if p[1]-p[0] > .3]
        for a, b in seg:
            x = a; first = r % 2
            while x < b-.1: n = min(round((b-x)/.8), 2 if first else rr.choice((3, 4, 4))); first = 0; n = max(1, n); bk(n, d, 3, alt if alt and rr.random() < .12 else mat, (x, y, z), parent, r == nz-1); x += n*.8
SN = lambda: M('snow', 'EEF3F8', .42, .25, .15)
def cushion(x0, x1, y0, y1, z, t=.16, parent=None): return box(x0, x1, y0, y1, z, z+t, SN(), parent, .075)
def window(x0, x1, z0, z1, y, parent=None, lit=2.2, curtain='9A2E2A', snow=True, seed=0):
    w = M('trim', 'F0E9DA'); t = .22
    box(x0, x1, y-.10, y+.5, z0, z0+t, w, parent); box(x0, x1, y-.10, y+.5, z1-t, z1, w, parent); box(x0+.005, x0+t, y-.08, y+.48, z0+t-.02, z1-t+.02, w, parent); box(x1-t, x1-.005, y-.08, y+.48, z0+t-.02, z1-t+.02, w, parent)
    m = (x0+x1)/2; box(m-.07, m+.07, y+.02, y+.3, z0+.1, z1-.1, w, parent); zm = (z0+z1)/2; box(x0+.1, x1-.1, y+.04, y+.28, zm-.07, zm+.07, w, parent); box(x0-.25, x1+.25, y-.5, y+.1, z0-.22, z0+.02, w, parent)
    if snow: cushion(x0-.2, x1+.2, y-.48, y-.08, z0, .15, parent)
    if lit:
        box(x0-.6, x1+.6, y+2.2, y+2.3, z0-.6, z1+.4, glow('warm%.1f' % lit, 'F08A34', lit*.62), parent, .001); g = random.Random(int(x0*13+z0*7)); dk = M('inroom', '6A3A1E', .5); k = g.randrange(3)
        box(x0, x1, y+1.3, y+1.9, z0-.1, z0+.35, dk, parent); a = g.uniform(x0+1, m-.2) if k else m+.7
        if k == 0: rod(.7, .02, 2.2, M('pine', '2C5A38', .3), (a, y+1.5, z0+.3), parent=parent); [orb(.08, glow('winb', 'FFB020', 2), (a+g.uniform(-.4, .4)*(1-q/4), y+1.05, z0+.6+q*.4), parent) for q in range(4)]
        elif k == 1: rod(.08, .08, .8, dk, (a, y+1.5, z0+.3), parent=parent); rod(.5, .3, .6, glow('shade', 'FFC070', 3.2), (a, y+1.5, z0+1.0), parent=parent)
        else: rod(.25, .32, .5, M('pot', 'B5532E'), (a, y+1.5, z0+.3), parent=parent); [orb(.25, M('pine2', '386B40', .3), (a+dx, y+1.5, z0+dz), parent) for dx, dz in ((0, 1.1), (-.25, .95), (.25, 1.0))]
        box(m+.35, x1-.5, y+2.05, y+2.15, z1-1.25, z1-.55, dk, parent)
    if curtain:
        c = M('cur'+curtain, curtain, .4)
        for s, a in ((1, x0+t), (-1, x1-t)): [box(min(a+s*k*.16, a+s*(k+1)*.16), max(a+s*k*.16, a+s*(k+1)*.16), y+.55+.06*(k % 2), y+.68+.06*(k % 2), z0+.1, z1-.1, c, parent, .05) for k in range(4)]
def backdrop(top, bot, e, y=70, z=20):
    m = bpy.data.materials.new('sky'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); rp = N.new('ShaderNodeValToRGB'); L.new(sp.outputs[2], rp.inputs[0]); rp.color_ramp.elements[0].color = srgb(bot); rp.color_ramp.elements[1].color = srgb(top); rp.color_ramp.elements[0].position = .30; rp.color_ramp.elements[1].position = .75
    em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = e; L.new(rp.outputs[0], em.inputs[0]); o = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], o.inputs[0]); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=64, radius1=95, radius2=95, depth=110, matrix=Matrix.Translation((0, 0, 30))); ob = mesh('sky', bm, m, None); ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False

