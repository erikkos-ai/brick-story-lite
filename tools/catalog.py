# pictures of the props / one place: blender -b -P tools/catalog.py -- props | <place name>   (writes catalog/props.png or catalog/tmp/set_<place>.png)
import bpy, sys, pathlib; R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/'engine')); bpy.ops.wm.read_factory_settings(use_empty=True)
from library import *
m = sys.argv[-1]; V = {'beach': ((-4, -24, 7), (0, 0, 2.2), 36), 'park': ((0, -20, 5), (0, 2, 2.6), 32), 'studio': ((0, -15, 4), (0, 0, 2), 35)}
def go(a, b, lens, out, w, h):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = a; o.rotation_euler = (Vector(b)-Vector(a)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 400; S.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    for k in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = k; p.get_devices()
        except TypeError: continue
        if any(d.type == k for d in p.devices): [setattr(d, 'use', d.type == k) for d in p.devices]; S.cycles.device = 'GPU'; break
    S.cycles.samples = 24; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 3; S.view_settings.look = 'AgX - High Contrast'; S.render.resolution_x, S.render.resolution_y = w, h; S.render.filepath = str(out); bpy.ops.render.render(write_still=True)
if m == 'props':
    s_studio(1); N = list(PROPS); SC = dict(palm=.45, tree=.36, bush=.6, rock=.6, table=.75)
    for i, n in enumerate(N): put(n, -9.75+3.9*(i % 6), 2.3-4.6*(i//6), 0, 20 if n not in ('laptop',) else 160, SC.get(n, 1.15))
    go((0, -22, 17), (.3, -.4, 1.2), 34, R/'catalog/props.png', 1600, 800); print('NAMES', N)
else: SETS[m][0](24); a = V.get(m, ((0, -15.5, 4.2), (0, -2, 3.2), 28)); (R/'catalog/tmp').mkdir(parents=True, exist_ok=True); go(*a, R/f'catalog/tmp/set_{m}.png', 800, 450)
