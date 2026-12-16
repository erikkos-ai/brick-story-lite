#!/usr/bin/env python3
"""One command: story.json -> finished film + vertical Short (free starter version).
  uv run tools/make.py stories/<name>            full render (best overnight for long films)
  uv run tools/make.py stories/<name> --sheet    one picture per shot, 1-3 minutes (ALWAYS do this first)
  uv run tools/make.py stories/<name> --draft    quick small video to check timing and jokes
Stopped halfway? Run the same command again: it continues where it was."""
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["pillow", "numpy", "edge-tts>=7"]
# ///
import sys, json, pathlib, subprocess, shutil, os, asyncio, time, wave, hashlib, re, concurrent.futures as cf
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R/'engine')); import prints as C
SR = 48000; VOICE = dict(dad='en-US-BrianMultilingualNeural', boy='en-US-AndrewMultilingualNeural', girl='en-US-AnaNeural', chef='en-US-SteffanNeural')
TUNE = dict(girl=('+6%', '+0Hz'))
MOVES = set('walk_in_left walk_in_right walk_to jump shrug wave point hold_up hold_down nod shake look_left look_right look_up look_down look_camera turn sit'.split())
def die(m): print('\nPROBLEM:', m); sys.exit(1)
def blender():
    for p in (os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', *map(str, sorted(pathlib.Path('C:/Program Files/Blender Foundation').glob('*/blender.exe'), reverse=True))):
        if p and pathlib.Path(p).exists(): return p
    die('Blender not found. Install it free from blender.org (version 5 or newer), then run this again.')
def who_presets():
    s = (R/'engine/actors.py').read_text(encoding='utf8'); ns = {}; exec(s[s.index('WHO = dict('):s.index('def mesh(')], ns); return ns['WHO']
def names(d): s = (R/'engine/library.py').read_text(encoding='utf8'); s = s[s.index(d+' = dict('):]; return set(re.findall(r'(\w+)=(?:lambda|\(s_|\w+[,)])', s[:s.index('\n\n') if '\n\n' in s else None].split('\nHOLD')[0]))
def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768.
async def edge(text, voice, rate, pitch, p):
    import edge_tts; W = []
    with open(p, 'wb') as f:
        async for c in edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary').stream():
            if c['type'] == 'audio': f.write(c['data'])
            elif c['type'] == 'WordBoundary': W.append((c['offset']/1e7, (c['offset']+c['duration'])/1e7, c['text']))
    return W
def spread(x, text):                        # your own recording: share the words over the parts that are not silent
    e = np.sqrt(np.convolve(x**2, np.ones(1200)/1200, 'same')); v = np.where(e > .08*e.max())[0]; ws = text.split(); n = [len(w)+1 for w in ws]; cum = np.cumsum([0]+n)/sum(n); ix = [v[min(len(v)-1, int(c*len(v)))]/SR for c in cum]; return [(a, b, w) for a, b, w in zip(ix, ix[1:], ws)]
def say(D, i, j, l, base):
    k = hashlib.md5(json.dumps([l, base], sort_keys=True).encode()).hexdigest()[:10]; m = D/'voice'/f'{k}.json'; f = D/'voice'/f'{k}.mp3'; m.parent.mkdir(exist_ok=True)
    if l.get('audio'): x = pcm(D.parent/l['audio']); return x, spread(x, l['text'])
    if not m.exists():
        r, p = TUNE.get(base, ('+0%', '+0Hz'))
        for n in range(4):
            try: W = asyncio.run(edge(l['text'], l.get('voice') or VOICE.get(base, VOICE['boy']), l.get('rate', r), l.get('pitch', p), f)); break
            except Exception as e:
                if n == 3: die(f'the free voice did not answer ({e}). Check the internet connection and run again.')
                time.sleep(3)
        json.dump(W, open(m, 'w'))
    return pcm(f), json.load(open(m))
MOOD = dict(happy=dict(rest='smile', brow=.02), worried=dict(rest='worry', tilt=.9, brow=.03), angry=dict(rest='worry', tilt=-1.4, brow=-.03), shocked=dict(rest='o', brow=.07, wide=1.8, tilt=.4), sleepy=dict(rest='closed', half=.9, tilt=.3), proud=dict(rest='grin', brow=.04), neutral=dict(rest='closed'))
def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; sheet, draft = '--sheet' in sys.argv, '--draft' in sys.argv
    if not a: print(__doc__); return
    P = pathlib.Path(a[0]).resolve(); P = P/'story.json' if P.is_dir() else P
    try: st = json.load(open(P, encoding='utf8'))
    except Exception as e: die(f'cannot read {P}: {e}')
    if not shutil.which('ffmpeg'): die('ffmpeg is missing. Mac: brew install ffmpeg   Windows: winget install ffmpeg')
    B = blender(); D = P.parent/'work'; D.mkdir(exist_ok=True); WHO = who_presets(); sets, props = names('SETS'), names('PROPS'); looks = {}
    for n, c in {**{k: {'base': k} for k in WHO}, **st.get('cast', {})}.items():
        b = c.get('base', n)
        if b not in WHO: die(f'cast "{n}": unknown base "{b}". Use one of: {", ".join(WHO)}')
        looks[n] = ({**WHO[b], **{k: v for k, v in c.items() if k not in ('base', 'voice')}}, b, c.get('voice'))
    plan = []; t0 = 0; mixv = []; cues = []; caps = []
    for i, s in enumerate(st['shots']):
        if s['set'] not in sets: die(f'shot {i+1}: unknown set "{s["set"]}". Use one of: {", ".join(sorted(sets))}')
        for p in s.get('props', []):
            if p['name'] not in props: die(f'shot {i+1}: unknown prop "{p["name"]}". Use one of: {", ".join(sorted(props))}')
        t = s.get('start', .35); cast = {n: dict(look=looks[n][0] if n in looks else die(f'shot {i+1}: unknown person "{n}"'), at=c.get('at', [0]), turn=c.get('turn', 0), moves=[], talk=[], hold=c.get('hold')) for n, c in s.get('cast', {}).items()}; T = []; mouths = {n: [] for n in cast}
        for j, l in enumerate(s.get('lines', [])):
            b = looks.get(l['who'], (0, 'boss', None)); l2 = {**({'voice': b[2]} if b[2] else {}), **l}; x, W = say(D, i, j, l2, b[1]); e = np.where(abs(x) > .012)[0]; lead = e[0]/SR if len(e) else 0; x = x[e[0]:e[-1]+1] if len(e) else x; W = [(u-lead, v-lead, w) for u, v, w in W]; t += l.get('wait', 0); T.append(t); d = len(x)/SR; mixv.append((t0+t, x))
            if l['who'] in cast: cast[l['who']]['talk'].append((t, t+d)); mouths[l['who']] += C.lips(W, 1+t*24)
            ws = l['text'].split(); nm_ = [x if len(ws) == len(W) else W[q][2] for q, x in enumerate(ws if len(ws) == len(W) else W)]; caps += [(t0+t+u, t0+t+v, w) for (u, v, _), w in zip(W, nm_)]; t += d+l.get('pause', .25)
        n = max(12, round(24*max(s.get('seconds', 0), t+s.get('end', .35)))); when = lambda m: m if isinstance(m, (int, float)) else T[int(str(m).replace('line', ''))-1] if str(m).startswith('line') else die(f'shot {i+1}: "at" must be seconds or "line1"')
        for k, c in s.get('cast', {}).items():
            if c.get('hold') and c['hold'] not in props: die(f'shot {i+1}: unknown prop "{c["hold"]}" in a hand. Use one of: {", ".join(sorted(props))}')
            for m in c.get('do', []):
                m = {'move': m} if isinstance(m, str) else dict(m); m['move'] in MOVES or die(f'shot {i+1}: unknown move "{m["move"]}". Use one of: {", ".join(sorted(MOVES))}'); m['t'] = max(0, when(m.get('at', 0))+m.get('plus', 0)); cast[k]['moves'].append(m); 'walk' in m['move'] and cues.extend((t0+m['t']+q*.26, 'step') for q in range(int(m.get('for', 1)/.26)))
            mo = MOOD.get(c.get('mood', 'neutral')) or die(f'shot {i+1}: unknown mood. Use: {", ".join(MOOD)}'); m2 = MOOD.get(c.get('then', ''), mo); sw = when(c.get('then_at', 0))*24 if c.get('then') else 1e9; M = sorted(mouths[k]); fs = []; import random; r = random.Random(k+str(i)); bl = set(); q = r.randint(10, 50)
            while q < n and not sheet: bl |= {q, q+1, q+2}; q += r.randint(45, 95)
            for f in range(1, n+1): o = m2 if f >= sw else mo; m = ([v for g, v in M if g <= f] or ['closed'])[-1]; g = c.get('eyes', [0, 0]); fs.append(dict(mouth=o['rest'] if m == 'closed' and not any(x0*24 < f < x1*24 for x0, x1 in cast[k]['talk']) else m, gaze=g, brow=o.get('brow', 0), tilt=o.get('tilt', 0), wide=o.get('wide', 0), half=o.get('half', 0), lid=1. if f in bl or c.get('asleep') else 0.))
            cast[k]['faces'] = fs
        cues += [(t0+when(q.get('at', 0)), q['sound']) for q in s.get('sounds', [])]; plan.append(dict(set=s['set'], frames=n, cast=cast, props=s.get('props', []), camera=s.get('camera', 'medium'), on=s.get('on'), side=s.get('side', 0))); t0 += n/24
    print(f'{len(plan)} shots, {t0:.1f} seconds'); J = []; looksused = {}
    for i, s in enumerate(plan):
        for n, c in s['cast'].items(): looksused[n] = c['look']; q = D/f'faces/{i}_{n}'; q.mkdir(parents=True, exist_ok=True); J += [(f, str(q/f'f_{k:04d}.png'), c['look']['face']) for k, f in enumerate(c.pop('faces'), 1)]
    for n, l in looksused.items(): C.torso(D/f'torso_{n}.png', l['print'])
    with cf.ProcessPoolExecutor() as ex: list(ex.map(C.face, *zip(*J), chunksize=8)) if J else None
    json.dump(dict(shots=plan), open(D/'plan.json', 'w')); wd, sp, kind = (640, 12, 'sheet') if sheet else (480, 8, 'draft') if draft else (st.get('width', 1440), st.get('samples', 24), 'final'); FD = D/kind; FD.mkdir(exist_ok=True); eng = hashlib.md5(b''.join(q.read_bytes() for q in sorted((R/'engine').glob('*.py')))).hexdigest(); start = time.time(); done0 = 0; done = 0
    for i, s in enumerate(plan):                                     # a changed shot is rendered again, the rest is kept
        src = hashlib.md5(json.dumps([s, st['shots'][i], wd, sp, eng], sort_keys=True).encode()).hexdigest(); h = FD/f'{i:02d}.key'
        if not h.exists() or h.read_text() != src: [f.unlink() for f in FD.glob(f'{i:02d}_*.png')]; h.write_text(src)
        [f.unlink() for f in FD.glob(f'{i:02d}_*.png') if int(f.stem[3:]) > s['frames']]
        fr = [max(1, int(s['frames']*.55))] if sheet else list(range(1, s['frames']+1, 2 if draft else 1)); fr = [f for f in fr if not (FD/f'{i:02d}_{f:04d}.png').exists()]
        for k in range(0, len(fr), 12):                        # at most 12 frames per Blender run: long Blender runs leak memory
            c = fr[k:k+12]; r = subprocess.run([B, '-b', '-P', str(R/'engine/play.py'), '--', str(D/'plan.json'), str(i), str(wd), str(sp), ','.join(map(str, c)), str(FD)], capture_output=True, text=True, errors='replace'); done += len(c)
            if not (FD/f'{i:02d}_{c[-1]:04d}.png').exists(): print((r.stdout+r.stderr)[-1800:]); die(f'shot {i+1} did not render (the reason is above)')
            el = time.time()-start; left = (sum(q['frames']//(2 if draft else 1) for q in plan[i+1:]) if not sheet else len(plan)-i-1)+len(fr)-k-len(c); print(f'shot {i+1}/{len(plan)}  about {el/done*left/60:.0f} min left', flush=True)
    out = P.parent/'out'; out.mkdir(exist_ok=True)
    if sheet:
        im = [Image.open(FD/f'{i:02d}_{max(1, int(s["frames"]*.55)):04d}.png').convert('RGB') for i, s in enumerate(plan)]; cols = min(3, len(im)); rows = -(-len(im)//cols); S_ = Image.new('RGB', (640*cols, 360*rows)); [S_.paste(m, (640*(i % cols), 360*(i//cols))) for i, m in enumerate(im)]; S_.save(out/'sheet.jpg', quality=90); print('Look at', out/'sheet.jpg'); return
    N = int(t0*SR); vo, fx = np.zeros(N+SR), np.zeros(N+SR); g = np.random.default_rng(5)
    def band(x, lo, hi): F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1/SR); F *= np.exp(-(np.maximum(0, lo-q)/(lo*.3))**2-(np.maximum(0, q-hi)/(hi*.3))**2); return np.fft.irfft(F, len(x))
    def clack(p=1., d=.05): t = np.arange(int(SR*d*4))/SR; x = sum(a*np.sin(2*np.pi*f*p*t+k)*np.exp(-t/(d*r)) for k, (f, a, r) in enumerate(((620, .7, .5), (1430, .5, .32), (2750, .25, .2)))); return (x+band(g.normal(size=len(t)), 900, 4500)*np.exp(-t/.004)*.8)*np.minimum(1, t/.0008)
    def put(b, t, x, a): i = int(max(0, t)*SR); e = min(len(b), i+len(x)); b[i:e] += a*x[:max(0, e-i)]
    tn = lambda f, d, dec: np.sin(2*np.pi*f*np.arange(int(d*SR))/SR)*np.exp(-np.arange(int(d*SR))/SR/dec)*np.minimum(1, np.arange(int(d*SR))/240)
    for t, x in mixv: put(vo, t, x*(.14/np.sqrt((x[abs(x) > .02]**2).mean()+1e-9)), 1)
    put(fx, 0, band(g.normal(size=len(fx)), 80, 500), .010)
    for t, k in cues:
        if k == 'step': put(fx, t, clack(g.uniform(.7, .9), .025), .06)
        elif k in ('pop', 'click'): put(fx, t, clack(1.5, .03), .2)
        elif k == 'thud': put(fx, t, tn(62, .4, .09), .4); put(fx, t, clack(.5, .05), .12)
        elif k == 'crash': put(fx, t, tn(62, .4, .09), .4); [put(fx, t+q, clack(g.uniform(.6, 1.6), .04), .16*np.exp(-q*2)) for q in g.exponential(.25, 50) if q < 1.3]
        elif k == 'ding': put(fx, t, tn(1047, 1.2, .3), .10); put(fx, t, tn(2093, .8, .15), .04)
        elif k == 'doorbell': put(fx, t, tn(784, 1.2, .35), .12); put(fx, t+.35, tn(622, 1.4, .45), .12)
        else: die(f'unknown sound "{k}". Use: step, pop, click, thud, crash, ding, doorbell')
    env = np.sqrt(np.convolve(vo**2, np.ones(4800)/4800, 'same')); m = (vo+fx*(1-.5*np.clip(env/.05, 0, 1)))[:N]; m *= .8/max(.8, abs(m).max())
    with wave.open(str(D/'mix.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype(np.int16).tobytes())
    SQ = D/'seq.txt'; fl = [FD/f'{i:02d}_{f:04d}.png' for i, s in enumerate(plan) for f in ([(g-1)//2*2+1 for g in range(1, s['frames']+1)] if draft else range(1, s['frames']+1))]; SQ.write_text(''.join(f"file '{f.as_posix()}'\nduration {1/24}\n" for f in fl), encoding='utf8'); nm = P.parent.name+('_draft' if draft else ''); v = out/f'{nm}.mp4'; wo = 1920 if not draft else 640
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(SQ), '-i', str(D/'mix.wav'), '-filter_complex', f'[0]fps=24,format=gbrp,split[a][b];[b]colorlevels=rimin=.72:gimin=.72:bimin=.72,gblur=sigma={wd/90}[g];[a][g]blend=all_mode=screen:all_opacity=.30,vignette=PI/11,noise=alls=3:allf=t,scale={wo}:-2:flags=lanczos,format=yuv420p[v];[1:a]volume=4dB,alimiter=limit=.8:level=disabled[au]', '-map', '[v]', '-map', '[au]', '-t', f'{t0:.4f}', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(v)], check=True); short(v, caps, st.get('title', ''), out/f'{nm}_short.mp4', t0); print('DONE:', v, 'and', out/f'{nm}_short.mp4')
def short(v, caps, title, dst, dur):        # the vertical version: title on top, film in the middle, captions under it
    f = lambda s, n='Bold': ImageFont.truetype(str(R/f'engine/fonts/Inter-{n}.otf'), s); H = 608; Y = 620; g = []; cur = []
    for c in caps:
        if cur and (c[0]-cur[-1][1] > .35 or len(cur) >= 4 or cur[-1][2][-1:] in '.!?'): g.append(cur); cur = []
        cur.append(c)
    if cur: g.append(cur)
    base = Image.new('RGB', (1080, 1920)); d = ImageDraw.Draw(base); L = []; ln = ''
    for w in title.split():
        if d.textlength((ln+' '+w).strip(), font=f(76, 'Black')) > 960: L.append(ln); ln = w
        else: ln = (ln+' '+w).strip()
    L.append(ln); [d.text((540, Y-60-88*(len(L)-1-i)), t, font=f(76, 'Black'), fill='white', anchor='ms') for i, t in enumerate(L)]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', str(v), '-filter_complex', f'[1:v]scale=1080:{H}[m];[0][m]overlay=0:{Y}:shortest=1,format=yuv420p[o]', '-map', '[o]', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', str(dst)], stdin=subprocess.PIPE); last = (None, None)
    for k in range(round(dur*24)):
        t = k/24; c = next((' '.join(w for _, _, w in q) for q in g if q[0][0]-.04 <= t < q[-1][1]+.15), '')
        if last[0] != c: im = base.copy(); c and ImageDraw.Draw(im).text((540, Y+H+110), c, font=f(68), fill='white', anchor='mm'); last = (c, im.tobytes())
        try: p.stdin.write(last[1])
        except BrokenPipeError: break
    p.stdin.close(); p.wait()
if __name__ == '__main__': main()
