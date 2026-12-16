# Blender side: plays one shot of work/plan.json.  blender -b -P engine/play.py -- <plan.json> <shot#> <width> <samples> <f,f,f> <outdir>
import bpy, sys, pathlib, json, time
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/'engine')); bpy.ops.wm.read_factory_settings(use_empty=True)
from library import *
A = sys.argv[sys.argv.index('--')+1:]; PL = json.load(open(A[0])); SH = PL['shots'][int(A[1])]; WK = pathlib.Path(A[0]).parent; NF = SH['frames']; F = lambda t: 1+t*24
build, GY, GZ = SETS[SH['set']]; build(NF)
REST = dict(root=(0, 0, 0), body=(0, 0, 0), head=(0, 0, 0), armR=(-6, 0, 0), armL=(-6, 0, 0), legR=(0, 0, 0), legL=(0, 0, 0))
class Who:
    def __init__(s, n, c):
        s.n, s.c, s.r = n, c, actor(n, c['look'], str(WK/f"faces/{A[1]}_{n}/f_0001.png"), NF, str(WK/f"torso_{n}.png")); s.p = Vector((c['at'][0], c['at'][1] if len(c['at']) > 1 else GY, c['at'][2] if len(c['at']) > 2 else GZ)); s.short = c['look'].get('short'); s.v = {k: list(v) for k, v in REST.items()}; s.v['root'][2] = c.get('turn', 0); s.home = s.v['root'][2]
        for k in s.v: s.key(k, 0, s.v[k])
        s.mv(0, s.p); s.prop = None
    def key(s, k, t, v):
        s.v[k] = list(v)
        if k == 'head' and not getattr(s, 'headoff', False): v = (v[0]*.3, v[1]*.3, v[2])     # brick heads turn on the neck stud; nods and tilts stay small so the neck underside never shows
        s.r[k].rotation_euler = [D(a) for a in v]; s.r[k].keyframe_insert('rotation_euler', frame=F(t))
    def to(s, k, t, d, v): v = [s.v[k][i] if a is None else a for i, a in enumerate(v)]; s.key(k, t, s.v[k]); s.key(k, t+d, v)
    def mv(s, t, p): s.r['root'].location = p; s.r['root'].keyframe_insert('location', frame=F(t))
    def walk(s, t, d, a, b, fast=False):
        a, b = Vector(a), Vector(b); n = max(2, round((b-a).length/(1.0 if not fast else 1.3))); s.mv(t, a); h = math.degrees(math.atan2(b.x-a.x, -(b.y-a.y))); s.key('root', t, (0, 0, h*.82)); am = 26 if not fast else 38
        for i in range(n+1):
            q = t+d*i/n; g = 0 if i in (0, n) else am*(1 if i % 2 else -1); s.mv(q, a.lerp(b, i/n)); s.key('legR', q, (g, 0, 0)); s.key('legL', q, (-g, 0, 0)); s.key('armR', q, (-12-g, 0, 0)); s.key('armL', q, (-12+g, 0, 0))
            if i < n: s.mv(q+d/n/2, a.lerp(b, (i+.5)/n)+Vector((0, 0, .10 if not fast else .24)))
        s.p = b; s.to('root', t+d, .3, (0, 0, s.home)); s.to('armR', t+d, .2, (-6, 0, 0)); s.to('armL', t+d, .2, (-6, 0, 0))
    def do(s, m):
        n, t, a = m['move'], m['t'], m.get('arg'); d = m.get('for', 1.)
        L = dict(look_left=(0, 0, -42), look_right=(0, 0, 42), look_up=(-18, 0, 0), look_down=(20, 0, 0), look_camera=(0, 0, 0))
        if n in L: s.to('head', t, .22, L[n])
        elif n == 'turn': s.home = a; s.to('root', t, .3, (0, 0, a))
        elif n in ('walk_in_left', 'walk_in_right'): q = Vector((-7 if 'left' in n else 7, 0, 0)); s.walk(t, d, s.p+q, s.p)
        elif n == 'walk_to': s.walk(t, d, s.p, Vector((a[0], a[1] if len(a) > 1 else s.p.y, s.p.z)))
        elif n == 'jump': [s.mv(t+q, s.p+Vector((0, 0, z))) for q, z in ((0, 0), (.12, .6), (.28, 0))]; s.to('body', t, .12, (-9, 0, 0)); s.to('body', t+.2, .25, (0, 0, 0)); [s.to(k, t, .12, (-70, 0, q)) for k, q in (('armR', -22), ('armL', 22))]; [s.to(k, t+.35, .35, (-10, 0, 0)) for k in ('armR', 'armL')]
        elif n == 'shrug': [s.to(k, t, .25, (-60, 0, q)) for k, q in (('armR', -26), ('armL', 26))]; s.to('head', t, .25, (-3, 9, None)); [s.to(k, t+d, .3, (-6, 0, 0)) for k in ('armR', 'armL')]
        elif n == 'wave': s.to('armL', t, .2, (-165, 22, 0)); [s.to('armL', t+.2+.18*i, .16, (-165, 48 if i % 2 == 0 else 20, 0)) for i in range(max(2, int(d/.2)))]; s.to('armL', t+.3+d, .25, (-6, 0, 0))
        elif n == 'point': s.to('armL', t, .18, (-76, 0, 34)); s.to('armL', t+d, .3, (-6, 0, 0))
        elif n == 'hold_up': s.to('armR', t, .3, (-72, 0, -22))
        elif n == 'hold_down': s.to('armR', t, .3, (-35, 0, 0))
        elif n == 'nod': [s.to('head', t+.16*i, .15, (14 if i % 2 == 0 else -3, None, None)) for i in range(4)]
        elif n == 'shake': [s.to('head', t+.14*i, .13, (None, None, 20 if i % 2 == 0 else -20)) for i in range(5)]; s.to('head', t+.75, .13, (0, 0, 0))
        elif n == 'sit': s.mv(t, s.p); s.mv(t+.3, s.p+Vector((0, 0, a if a is not None else -1.12))); [s.to(k, t, .3, (-88, 0, 0)) for k in ('legR', 'legL')]
        else: raise SystemExit('unknown move: '+n+'. Free starter moves: walk_in_left walk_in_right walk_to jump shrug wave point hold_up hold_down nod shake look_left look_right look_up look_down look_camera turn sit')
    def talk(s, t0, t1):                                  # small head + hand life while speaking
        h = list(s.v['head']); t = t0; i = 0
        while t < t1-.3: s.to('head', t, .28, (h[0]+(-6 if i % 2 == 0 else 4), h[1]+(5 if i % 3 else -5), h[2])); t += .36; i += 1
        s.to('head', t, .25, h)
        if not s.prop and not s.c.get('moves') and t1-t0 > .7: s.to('armL', t0+.1, .25, (-42, 0, 8)); s.to('armL', t1-.1, .3, (-6, 0, 0))
CAST = {n: Who(n, c) for n, c in SH['cast'].items()}
for n, c in SH['cast'].items():
    w = CAST[n]
    if c.get('hold'):
        h = w.r['handR']; h.rotation_euler[2] = D(90 if c['hold'] != 'phone' else 180); e = empty('hp', (0, 0, -.05), h); w.prop = c['hold']
        if c['hold'] == 'phone': e.location = (0, 0, .1); e.rotation_euler = (D(180), 0, 0)
        elif c['hold'] == 'mug': e.location = (-.40, 0, -.05); e.rotation_euler = (0, D(90), 0)
        else: e.rotation_euler = (0, D(90), 0); e.scale = (.55,)*3; e.location = (-.1, 0, -.25); q = e.constraints.new('COPY_ROTATION'); q.target = w.r['body']
        if c['hold'] in ('pizza', 'cash'): e = empty('tilt', (0, 0, 0), e); e.rotation_euler = (D(38), 0, 0)
        PROPS[c['hold']](e); w.key('armR', 0, (-38, 0, 0) if c['hold'] != 'phone' else (-66, 0, -14))
    for m in sorted(c.get('moves', []), key=lambda q: q['t']): w.do(m)
    for a, b in c.get('talk', []): w.talk(a, b)
for p in SH.get('props', []):
    a = p['at']; e = put(p['name'], a[0], a[1], a[2] if len(a) > 2 else GZ, p.get('turn', 0), p.get('size', 1))
    if p.get('to'): e.location = a if len(a) > 2 else (*a, GZ); e.keyframe_insert('location', frame=F(p.get('t', 0))); q = p['to']; e.location = q if len(q) > 2 else (*q, GZ); e.keyframe_insert('location', frame=F(p.get('t', 0)+p.get('for', 1)))
# camera: a preset aimed at people, or {"from": [x,y,z], "look": [x,y,z], "lens": 45}
C = SH['camera']; on = [CAST[n] for n in (SH.get('on') or list(CAST)) if n in CAST]; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; c.clip_end = 400; o.rotation_mode = 'QUATERNION'
if isinstance(C, dict): a, b, lens, fs = Vector(C['from']), Vector(C['look']), C.get('lens', 45), C.get('blur', .4); a2 = Vector(C['to']) if C.get('to') else a.lerp(b, .05)
else:
    P_ = [w.p for w in on] or [Vector((0, GY, GZ))]; m = sum(P_, Vector())/len(P_); sp = max((p-m).length for p in P_); hh = sum(2.55 if w.short else 3.1 for w in on)/max(1, len(on)) if on else 2
    k = {'wide': (15, -.7, 32, .6, .6), 'medium': (10.2, -.25, 50, .28, .3), 'close': (8.2, -.02, 72, .22, .1), 'two': (10.5, -.4, 44, .32, .3), 'low': (7.2, .1, 38, .4, -1.9)}[C]; b = m+Vector((0, 0, hh+k[1])); d = k[0]+sp*(1.5 if len(on) > 1 else 0); sd = SH.get('side', 0); a = b+Vector((d*math.sin(D(sd)), -d*math.cos(D(sd)), k[4])); lens, fs = k[2], k[3]; a2 = a.lerp(b, .06)
fp = min(on, key=lambda w: w.p.y).p+Vector((0, -.5, 3)) if on else b; c.lens = lens; c.dof.use_dof = True; c.dof.aperture_fstop = fs
for f, q in ((1, a), (NF, a2)): o.location = q; o.rotation_quaternion = (b-q).to_track_quat('-Z', 'Y'); c.dof.focus_distance = (fp-q).length if on else (b-q).length; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); c.dof.keyframe_insert('focus_distance', frame=f)
for m_ in bpy.data.materials:                             # glowing parts glow, but are not light sources: 2x faster, same look
    if m_.use_nodes and any(n.type == 'EMISSION' for n in m_.node_tree.nodes): m_.cycles.emission_sampling = 'NONE'
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
for k in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try: pr.compute_device_type = k; pr.get_devices()
    except TypeError: continue
    g = [d for d in pr.devices if d.type == k]
    if g: [setattr(d, 'use', d.type == k) for d in pr.devices]; S.cycles.device = 'GPU'; break
W = int(A[2]); y = S.cycles; y.samples = int(A[3]); y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.max_bounces = 5; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 12; y.caustics_reflective = y.caustics_refractive = False
S.render.resolution_x = W; S.render.resolution_y = W*9//16; S.render.fps = 24; S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .4; S.frame_start, S.frame_end = 1, NF; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - High Contrast'; S.render.image_settings.file_format = 'PNG'; out = pathlib.Path(A[5]); out.mkdir(parents=True, exist_ok=True)
for f in map(int, A[4].split(',')):
    q = out/f'{int(A[1]):02d}_{f:04d}.png'
    if not q.exists(): S.frame_set(f); S.render.filepath = str(q); bpy.ops.render.render(write_still=True); print('FRAME', A[1], f, flush=True)
