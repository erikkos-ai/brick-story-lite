# the cast: brick figures built from parts. actor(name, preset, face_img, nf, torso_img) -> rig dict with posable legs
from parts import *
D = math.radians
# every character preset (free starter cast: 4): face print, torso print, hair/hat, colours. Any field can be overridden per story ("cast": {"tom": {"base": "boy", "top": "2E5FA8"}})
WHO = dict(
 dad=dict(face='dad', print='dad', hair='swoosh', hairc='2E1C14', skin='DDA076', top='8FA9CF', legs='5F7FB4', shoe='8A5A3C'),
 girl=dict(face='girl', print='girl', hair='pigtails', hairc='B4521A', skin='E8AC84', top='C8456E', legs='C8456E', shoe='F0E9DC', short=1),
 boy=dict(face='boy', print='hoodie', hair='swoosh', hairc='6B2E14', skin='E0A070', top='1F6F66', legs='33415C', shoe='E9DDC2'),
 chef=dict(face='man', print='chef', hair='chefhat', hairc='F2EEE6', skin='E3A57C', top='F2EEE6', legs='3A3C42', shoe='17181A'))
def mesh(name, bm, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), bev=0, ang=40):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me, ang); o = link(name, me, mat, parent, loc, rot); return bevel(o, bev, 4) if bev else o
def cubebm(c, d): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*d, 1))); return bm
def ball(r, loc, mat, parent, sc=(1, 1, 1)): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r, matrix=Matrix.Diagonal((*sc, 1))); return mesh('ball', bm, mat, parent, loc)
def fuse(obs, mat, vox=.014, it=8, name='moulded'):
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; o.name = name
    for t, kw in (('REMESH', dict(mode='VOXEL', voxel_size=vox)), ('SMOOTH', dict(factor=.5, iterations=it))):
        md = o.modifiers.new(t, t); [setattr(md, k, v) for k, v in kw.items()]; bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.clear(); o.data.materials.append(mat); return o
def cap(parent, grow=1.09, face=True, low=.28, high=None):
    me = lathe([(r*grow, z) for r, z in head_profile()], 2.6); o = link('cap', me, None, parent); bm = bmesh.new(); bm.from_mesh(me); P_ = lambda co, no: bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=Vector(no), clear_outer=True)
    if face: P_((0, -.10, .84), (0, -.66, -.75))
    P_((0, 0, low), (0, 0, -1)); high and P_((0, 0, high), (0, 0, 1)); high and P_((0, -.06, 0), (0, -1, 0))
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(me); bm.free(); return o
def girl_hair(hd, mat):
    m = mat; ob = [cap(hd, 1.10, True, .34)]
    ob.append(ball(.30, (0, .06, 1.06), None, hd, (1.35, 1.35, .62)))
    for i in range(8): u = i/7; x = -.44+.88*u; ob.append(tube('l', [(.05, -.10, 1.16, .10), (x*.75, -.42, 1.10, .11), (x, -.57+.10*abs(2*u-1), 1.00, .085), (x*1.06, -.56+.14*abs(2*u-1), .90-.09*abs(2*u-1), .03)], None, hd, 12))
    for s in (-1, 1):
        for i, y in enumerate((-.30, -.12, .06, .24, .40)): ob.append(tube('l', [(s*.15, y*.5, 1.14, .12), (s*.46, y, 1.02, .12), (s*.565, y, .72, .11), (s*.53, y+.02, .40, .05)], None, hd, 10))
        b = [tube('l', [(s*.50, .14, .84, .10), (s*.74, .16, .92, .17), (s*.94, .18, .72, .20), (s*.98, .18, .42, .15), (s*.90, .16, .18, .03)], None, hd, 14)]; ob += b
    for i in range(7): x = -.42+.14*i; ob.append(tube('l', [(x*.4, .2, 1.14, .12), (x, .52, .96, .12), (x*1.05, .59, .62, .10), (x, .54, .34, .04)], None, hd, 10))
    h = fuse(ob, m, .014, 8, 'girlhair'); r = plastic('band2', 'F0E2C0', .3)
    for s in (-1, 1): bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=.17, radius2=.17, depth=.09); mesh('tie', bm, r, hd, (s*.635, .15, .90), (0, s*D(70), 0), .03)
    return h
def ring_hair(hd, m): return fuse([cap(hd, 1.10, False, .26, .74)] + [tube('b', [(s*.50, .02+y, .70, .08), (s*.58, .05+y, .55, .10), (s*.55, .06+y, .32, .05)], None, hd, 10) for s in (-1, 1) for y in (0, .16, .32)], m, .015, 8)
def hat_base(hd, prof, m, sy=1.): return link('hat', lathe(prof, 2.2, 1, sy), m, hd)
def chefhat(hd, m): ring_hair(hd, plastic('dkhair', '241812', .24, .05, .7)); hat_base(hd, [(.50, .76), (.59, .77), (.58, 1.20), (.55, 1.22)], m); fuse([ball(.34, (.36*math.cos(a), .36*math.sin(a), 1.40), None, hd) for a in [k*math.pi/3 for k in range(6)]]+[ball(.46, (0, 0, 1.50), None, hd)], m, .02, 6)
HAIR = dict(swoosh=lambda h, m: hair(m, h), pigtails=girl_hair, ring=ring_hair, chefhat=chefhat, bald=lambda h, m: None)
def actor(who, W_, face_img, nf, torso_img):
    """who = unique name, W_ = preset dict"""
    sk = plastic(who+'skin', W_['skin'], .27, .25); tp = plastic(who+'top', W_['top'], .25, .06); lg = plastic(who+'legs', W_['legs'], .27); sh = plastic(who+'shoe', W_['shoe'], .25); rig = {}; legl = .62 if W_.get('short') else 1.; fur = W_.get('fur'); st = tp
    rig['root'] = root = empty(who); hz = 1.24*legl
    for s, k in ((-1, 'R'), (1, 'L')):
        g = empty('leg'+k, (s*.40, 0, hz), root); rig['leg'+k] = g; top = hz+.01
        mesh('thigh', cubebm((0, .02, -hz+.28+(top-.28)/2), (.74, .72, top-.28)), lg, g, bev=.06); mesh('shoe', cubebm((0, -.10, -hz+.16), (.75, 1.0, .31)), sh, g, bev=.06)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=.355, radius2=.355, depth=.74, matrix=Matrix.Rotation(math.pi/2, 4, 'Y')); mesh('hipr', bm, lg, g, (0, .02, 0), bev=.04)
    mesh('hip', cubebm((0, 0, hz+.12), (1.56, .78, .26)), lg, root, bev=.04)
    rig['body'] = body = empty('body', (0, 0, hz+.26), root); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: t = v.co.z > 0; v.co = Vector((math.copysign(.60 if t else .79, v.co.x), math.copysign(.37 if t else .41, v.co.y), 1.34 if t else 0))
    torso = mesh('torso', bm, plastic(who+'torso', W_['top'], .25, .06, 1, torso_img, (-.85, .85, 0, 1.36)), body, bev=.10)
    bm = bmesh.new(); cyl(bm, .225, .27, (0, 0, 1.30), 64); mesh('neck', bm, tp, body, bev=.025)
    rig['head'] = hd = empty('head', (0, 0, 1.47), body)
    link('headmesh', lathe([(.232, .12), (.232, -.105), (.245, -.118), (.318, -.118), (.332, -.105), (.332, .0)] + head_profile()[1:], 2.5), plastic(who+'face', W_['skin'], .27, .25, .8, face_img, (-.6, .6, 0, 1.2), nf), hd)
    HAIR[W_['hair']](hd, plastic(who+'hair', W_['hairc'], .23, .05, .7))
    for s, k in ((-1, 'R'), (1, 'L')):
        a = empty('arm'+k, (s*.655, 0, 1.06), body); rig['arm'+k] = a; parts = []
        parts.append(tube('sleeve', [(s*.09, 0, .0, .262), (s*.13, 0, -.14, .262), (s*.20, 0, -.40, .250), (s*.29, -.06, -.62, .236), (s*.32, -.42, -.80, .225), (s*.32, -.50, -.845, .222)], st, a)); parts.append(ball(.268, (0, 0, 0), st, a)); me = parts[1].data; me.transform(Matrix.Translation((s*.085, 0, 0)))
        for q in parts:
            for v in q.data.vertices: v.co.x = s*max(s*v.co.x, .004 + .142*max(0, -v.co.z))
            smooth(q.data, 45)
        tube('cuff', [(s*.32, -.40, -.79, .236 if not fur else .285), (s*.32, -.52, -.856, .236 if not fur else .285)], plastic('fur', 'F4EFE4', .55, .1, 0) if fur else st, a, 4)
        rig['hand'+k] = hand(plastic(who+'glove', W_['glove'], .28) if W_.get('glove') else sk, a, (s*.32, -.90, -1.07), (D(-60.5), 0, 0))
    return rig
def act(rig, K):
    for k, ks in K.items():
        for f, v in ks:
            if k.endswith('@'): rig[k[:-1]].location = v; rig[k[:-1]].keyframe_insert('location', frame=f)
            else: rig[k].rotation_euler = [D(a) for a in v]; rig[k].keyframe_insert('rotation_euler', frame=f)
