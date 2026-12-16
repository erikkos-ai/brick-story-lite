# Brick-figure film kit (Blender 5.2, Cycles). 1 unit = 1 cm of toy; stud pitch 0.8. Own figure design, plain studs.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
COL = {}
def srgb(h): return tuple(((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4))) + (1,)
def plastic(name, hexc, rough=.24, sss=.0, wear=1., img=None, box=None, seq=0):
    """moulded ABS: smudged roughness, fine scratches, faint mould waviness; optional print projected from the front (-Y)"""
    if name in COL: return COL[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = srgb(hexc); b.inputs['IOR'].default_value = 1.53
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .45, .25); b.inputs['Subsurface Scale'].default_value = .10
    tc = N.new('ShaderNodeTexCoord'); ob = tc.outputs['Object']
    def noise(sc, det, st=(1, 1, 1), rot=(0, 0, 0)):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; mp.inputs['Rotation'].default_value = rot; L.new(ob, mp.inputs[0])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def rng(s, a, bb, c, d):
        r = N.new('ShaderNodeMapRange'); L.new(s, r.inputs[0]); [setattr(r.inputs[i+1], 'default_value', v) for i, v in enumerate((a, bb, c, d))]; return r.outputs[0]
    def math2(op, a, bb):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, bb)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    smudge = rng(noise(2.6, 6), .45, .68, 0, .16*wear)
    s1 = rng(noise(9, 2, (1, 14, 1), (.3, .5, .7)), .665, .70, 0, 1); s2 = rng(noise(8, 2, (13, 1, 1), (.9, .2, -.6)), .675, .71, 0, 1); scr = math2('MAXIMUM', s1, s2)
    L.new(math2('ADD', math2('ADD', smudge, rough), math2('MULTIPLY', scr, .10*wear)), b.inputs['Roughness'])
    h = math2('ADD', math2('MULTIPLY', noise(1.7, 1), .012), math2('MULTIPLY', scr, -.0011*wear))
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = 1; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if img:
        x0, x1, z0, z1 = box; sep = N.new('ShaderNodeSeparateXYZ'); L.new(ob, sep.inputs[0]); cmb = N.new('ShaderNodeCombineXYZ')
        L.new(rng(sep.outputs[0], x0, x1, 0, 1), cmb.inputs[0]); L.new(rng(sep.outputs[2], z0, z1, 0, 1), cmb.inputs[1])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.extension = 'CLIP'; L.new(cmb.outputs[0], t.inputs[0])
        if seq: t.image.source = 'SEQUENCE'; t.image_user.frame_duration = seq; t.image_user.frame_start = 1; t.image_user.use_auto_refresh = True
        front = math2('MULTIPLY', t.outputs[1], math2('LESS_THAN', sep.outputs[1], -.12))
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; c = [i for i in mx.inputs if i.type == 'RGBA']; L.new(front, mx.inputs[0]); c[0].default_value = srgb(hexc); L.new(t.outputs[0], c[1])
        L.new(next(o for o in mx.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    COL[name] = m; return m
def link(name, me, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    if mat: me.materials.clear(); me.materials.append(mat)
    return o
def smooth(me, ang=40):
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(ang))
def bevel(o, w=.02, s=3):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = s; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = True
    return o
def cyl(bm, r, h, loc, n=40):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=h, matrix=Matrix.Translation(Vector(loc)+Vector((0, 0, h/2))))
MESH = {}
def brick(nx, ny, h, mat, loc, parent=None, studs=True, rotz=0, name='brick'):
    """nx x ny studs, h in plates (3 = brick). loc = min corner unless rotated."""
    k = (nx, ny, h, studs)
    if k not in MESH:
        bm = bmesh.new(); g = .012; X, Y, H = nx*.8-g, ny*.8-g, h*.32-.006
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((nx*.4, ny*.4, H/2)) @ Matrix.Diagonal((X, Y, H, 1)))
        if studs:
            for i in range(nx):
                for j in range(ny): cyl(bm, .24, .18, (i*.8+.4, j*.8+.4, H-.002), 28)
        me = bpy.data.meshes.new('b%sx%sx%s' % (nx, ny, h)); bm.to_mesh(me); bm.free(); smooth(me); MESH[k] = me
    me = MESH[k]; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if not me.materials: me.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    o.location = loc; o.rotation_euler = (0, 0, rotz); o.parent = parent; return bevel(o, .022, 2)
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def lathe(prof, n_exp=2.0, sx=1, sy=1, seg=96, round_below=-9):
    """rings of a superellipse cross-section: prof = [(r, z)]"""
    bm = bmesh.new(); rings = []
    n0 = n_exp
    for r, z in prof:
        ring = []; n_exp = 2.0 if z <= round_below or r < .34 else n0
        for k in range(seg):
            t = 2*math.pi*k/seg; c, s = math.cos(t), math.sin(t); q = (abs(c)**n_exp + abs(s)**n_exp)**(-1/n_exp); ring.append(bm.verts.new((c*q*r*sx, s*q*r*sy, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k+1) % seg], b[(k+1) % seg], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); me = bpy.data.meshes.new('lathe'); bm.to_mesh(me); bm.free(); smooth(me, 50); return me
def head_profile(R=.53, H=1.04, c=.23):
    p = [(R-c+c*math.sin(a), c-c*math.cos(a)) for a in [k/14*math.pi/2 for k in range(15)]]
    return [(.30, 0)] + p + [(R+.012, H/2)] + [(R-c+c*math.cos(a), H-c+c*math.sin(a)) for a in [k/14*math.pi/2 for k in range(15)]]
def tube(name, pts, mat, parent, res=24, loc=(0, 0, 0)):
    """smooth tapered sweep; pts = [(x,y,z,r)]"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 10; cu.use_fill_caps = True; cu.resolution_u = res
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u = True; sp.order_u = 3
    for q, p in zip(sp.points, pts): q.co = (*p[:3], 1); q.radius = p[3]
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    smooth(me, 45); return link(name, me, mat, parent, loc)
def hair(mat, parent, seed=4):
    """moulded hair: a cap + swept locks, fused by voxel remesh so it reads as ONE plastic part"""
    rnd = random.Random(seed); obs = []
    cap = lathe([(r*1.10, z) for r, z in head_profile()], 2.7, 1, .98); o = link('cap', cap, None, parent)
    bm = bmesh.new(); bm.from_mesh(cap)      # keep the crown + back; open the face
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, -.10, .80), plane_no=Vector((0, -.62, -.78)), clear_outer=True)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, .30), plane_no=Vector((0, 0, -1)), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(cap); bm.free(); obs.append(o)
    def lock(pts): obs.append(tube('lock', pts, None, parent, 14))
    # top: rows sweeping from the hairline up and over to his left (+x), each row lower toward the back
    for row, (y0, zt, n) in enumerate(((-.50, .34, 8), (-.28, .42, 8), (-.02, .42, 8), (.24, .32, 7))):
        for i in range(n):
            u = i/(n-1); x = -.47 + .90*u; j = lambda a: rnd.uniform(-a, a); lift = zt*(.62+.38*math.sin(math.pi*(u*.75+.18)))
            z0 = .90 - .05*abs(2*u-1)**2; r = .108 + j(.026)
            lock([(x, y0+j(.015), z0, r*.75), (x-.01, y0-.10+j(.02), z0+lift*.62, r*1.15), (x+.10, y0+.06, z0+lift+.10+j(.03), r*1.1), (x+.27+j(.03), y0+.26, z0+lift+.07+j(.04), r*.75), (x+.40+j(.03), y0+.40+j(.03), z0+lift+.08+j(.05), .022)])
    for s in (-1, 1):                        # sides + sideburns
        for i, y in enumerate((-.34, -.22, -.10, .02, .14, .26, .38)):
            lock([(s*.40, y-.05, 1.06, .13), (s*.555, y, .86, .135+.012*(i%2)), (s*.545, y+.05, .62, .125), (s*.53, y+.07, .46 - .035*i + (0 if i else .05), .055)])
    for i in range(7):
        x = -.42+.14*i; lock([(x*.9, .42, 1.06, .12), (x*1.05, .60, .84, .12), (x, .58, .50, .10), (x*.95, .50, .20, .04)])
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; o.name = 'hair'
    for t, kw in (('REMESH', dict(mode='VOXEL', voxel_size=.013)), ('SMOOTH', dict(factor=.5, iterations=10))):
        md = o.modifiers.new(t, t); [setattr(md, k, v) for k, v in kw.items()]; bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.clear(); o.data.materials.append(mat); return o
def hand(mat, parent, loc, rot):
    """chunky grip: thick C extruded along local X; opening toward -Y... wrist peg toward +Y"""
    h = empty('hand', loc, parent); h.rotation_mode = 'ZYX'; h.rotation_euler = rot; bm = bmesh.new(); ri, ro, w = .235, .365, .19; a0 = math.radians(44); n = 40; rings = []
    for k in range(n+1):
        t = -math.pi/2 + a0 + (2*math.pi-2*a0)*k/n; c, s = math.cos(t), math.sin(t); e = 1 + .05*(abs(2*k/n-1)**6); rings.append([bm.verts.new((x, c*r, s*r)) for x, r in ((-w, ri), (w, ri), (w, ro*e), (-w, ro*e))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k+1) % 4], b[(k+1) % 4], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('hand'); bm.to_mesh(me); bm.free(); smooth(me)
    o = link('grip', me, mat, h); bevel(o, .055, 5); pe = bmesh.new(); cyl(pe, .15, .34, (0, 0, .27)); pm = bpy.data.meshes.new('peg'); pe.to_mesh(pm); pe.free(); smooth(pm); bevel(link('peg', pm, mat, h), .02); return h
def figure(face_img, nf, torso_img, skin='E0A070', top='1F6F66', hairc='6B2E14', legs='33415C'):
    """returns the rig: root, body (hip pivot), head (neck pivot), armR/armL (shoulder pivots), handR/handL"""
    sk = plastic('skin', skin, .27, .25); tp = plastic('top', top, .25, .06); lg = plastic('legs', legs, .27); hr = plastic('hair', hairc, .22, .05, .7); rig = {}
    rig['root'] = root = empty('root')
    shoe = plastic('shoe', 'E9DDC2', .25)
    for s in (-1, 1):
        for (c, d, m) in (((s*.40, .02, .78), (.74, .72, .94), lg), ((s*.40, -.10, .16), (.75, 1.0, .31), shoe)):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*d, 1))); me = bpy.data.meshes.new('leg'); bm.to_mesh(me); bm.free(); smooth(me); bevel(link('leg', me, m, root), .06, 4)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, 1.36)) @ Matrix.Diagonal((1.56, .78, .26, 1))); me = bpy.data.meshes.new('hip'); bm.to_mesh(me); bm.free(); smooth(me); bevel(link('hip', me, lg, root), .04, 4)
    rig['body'] = body = empty('body', (0, 0, 1.5), root)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: t = v.co.z > 0; v.co = Vector((math.copysign(.60 if t else .79, v.co.x), math.copysign(.37 if t else .41, v.co.y), 1.34 if t else 0))
    me = bpy.data.meshes.new('torso'); bm.to_mesh(me); bm.free(); smooth(me); torso = bevel(link('torso', me, plastic('torso', top, .25, .06, 1, torso_img, (-.85, .85, 0, 1.36)), body), .10, 6)
    bm = bmesh.new(); cyl(bm, .225, .27, (0, 0, 1.30), 64); me = bpy.data.meshes.new('neck'); bm.to_mesh(me); bm.free(); smooth(me); bevel(link('neck', me, tp, body), .025)
    rig['head'] = hd = empty('head', (0, 0, 1.47), body); link('headmesh', lathe([(.232, .12), (.232, -.105), (.245, -.118), (.318, -.118), (.332, -.105), (.332, .0)] + head_profile()[1:], 2.5), plastic('face', skin, .27, .25, .8, face_img, (-.6, .6, 0, 1.2), nf), hd); rig['hair'] = hair(hr, hd)
    for s, k in ((-1, 'R'), (1, 'L')):
        cb = bmesh.new(); bmesh.ops.create_cone(cb, cap_ends=True, segments=48, radius1=.165, radius2=.165, depth=.5); cm = bpy.data.meshes.new('cut'); cb.to_mesh(cm); cb.free()
        cut = link('cut', cm, None, body, (s*.66, 0, 1.06), (0, math.pi/2, 0)); cut.hide_render = True; cut.display_type = 'WIRE'; mo = torso.modifiers.new('hole', 'BOOLEAN'); mo.operation = 'DIFFERENCE'; mo.object = cut     # a real arm hole
        a = empty('arm'+k, (s*.655, 0, 1.06), body); rig['arm'+k] = a; parts = []
        parts.append(tube('sleeve', [(s*.09, 0, .0, .262), (s*.13, 0, -.14, .262), (s*.20, 0, -.40, .250), (s*.29, -.06, -.62, .236), (s*.32, -.42, -.80, .225), (s*.32, -.50, -.845, .222)], tp, a))
        bs = bmesh.new(); bmesh.ops.create_uvsphere(bs, u_segments=48, v_segments=32, radius=.268, matrix=Matrix.Translation((s*.085, 0, 0))); sm = bpy.data.meshes.new('ball'); bs.to_mesh(sm); bs.free(); smooth(sm); parts.append(link('ball', sm, tp, a))
        for q in parts:                      # flat inner face, parallel to the torso side
            for v in q.data.vertices: lim = .004 + .142*max(0, -v.co.z); v.co.x = s*max(s*v.co.x, lim)
            smooth(q.data, 45)
        tube('cuff', [(s*.32, -.43, -.805, .236), (s*.32, -.52, -.856, .236)], tp, a, 4)
        bp = bmesh.new()                     # short peg with a click lip
        for r1, r2, d, x in ((.125, .125, .16, -.07), (.125, .155, .03, -.145), (.155, .13, .05, -.185)): bmesh.ops.create_cone(bp, cap_ends=True, segments=40, radius1=r1 if s < 0 else r1, radius2=r2, depth=d, matrix=Matrix.Translation((s*x, 0, 0)) @ Matrix.Rotation(-s*math.pi/2, 4, 'Y'))
        pm = bpy.data.meshes.new('pegarm'); bp.to_mesh(pm); bp.free(); smooth(pm, 35); link('pegarm', pm, tp, a)
        rig['hand'+k] = hand(sk, a, (s*.32, -.50-.40, -.845-.225), (math.radians(-60.5), 0, 0))
    return rig
