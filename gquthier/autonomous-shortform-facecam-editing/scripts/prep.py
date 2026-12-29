#!/usr/bin/env python3
"""prep.py — step 1 of autonomous-facecam-editing: pre-cut + face-centred crops + voice.

usage:
  prep.py <source.mp4> <project_dir> [options]

options:
  --square              band window is square (default; 1000x1000)
  --band WxH            band window size instead of square (e.g. 1080x840)
  --band-crop 0.65      band crop height as a fraction of the source height (tight = 0.6, loose = 0.8)
  --vert-crop 0.82      full-bleed 9:16 crop height as a fraction of the source height (1.0 = full height)
  --fy 0.45             where the face centre sits inside the crop (0 = top, 1 = bottom)
  --mirror              horizontal flip (selfie look)
  --face cx,cy          face centre as fractions of the frame (skip detection)
  --silence-db -32      silence threshold (dB) for jump cuts
  --silence-min 0.35    minimum silence length (s) to cut
  --cut a-b [--cut c-d] manual ranges to remove (source seconds), e.g. a restart
  --no-cut              keep the take untouched (no jump cuts)
  --fps 29.97           output frame rate
  --hwaccel videotoolbox|cuda|none   ffmpeg decode acceleration (default: videotoolbox on macOS, none elsewhere)
  --loudness -16        voice target (LUFS)

outputs (in <project_dir>/media):
  band.mp4   window video (square by default), H.264 CRF 18, keyframe every second (-g 30)
  vert.mp4   1080x1920 full-bleed tight crop, same encoding
  voice.mp3  cleaned voice (highpass 80 Hz, light denoise, loudnorm), voice.wav (16 kHz mono, for whisper)
  metadata.json  duration, keep segments, crop boxes, face, mirror, fps
"""
import json, subprocess, sys, pathlib, re, platform, statistics, tempfile

def arg(name, default=None, flag=False):
    if flag: return name in sys.argv
    if name in sys.argv: return sys.argv[sys.argv.index(name) + 1]
    return default
def args_all(name):
    return [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == name]

SRC = pathlib.Path(sys.argv[1]).resolve(); PROJ = pathlib.Path(sys.argv[2]).resolve(); M = PROJ / 'media'; M.mkdir(parents=True, exist_ok=True)
BAND = arg('--band'); SQUARE = BAND is None
BW, BH = (1000, 1000) if SQUARE else [int(x) for x in BAND.lower().split('x')]
BAND_CROP = float(arg('--band-crop', 0.65)); VERT_CROP = float(arg('--vert-crop', 0.82)); FY = float(arg('--fy', 0.45))
MIRROR = arg('--mirror', flag=True); NOCUT = arg('--no-cut', flag=True)
SIL_DB = float(arg('--silence-db', -32)); SIL_MIN = float(arg('--silence-min', 0.35)); FPS = arg('--fps', '30000/1001')
if FPS == '29.97': FPS = '30000/1001'
if FPS == '30': FPS = '30'
HW = arg('--hwaccel', 'videotoolbox' if platform.system() == 'Darwin' else 'none'); LUFS = float(arg('--loudness', -16))

def sh(cmd, **kw): return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)
def probe():
    d = json.loads(sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-show_entries', 'format=duration', '-of', 'json', str(SRC)]).stdout)
    s = d['streams'][0]; return s['width'], s['height'], float(d['format']['duration'])
W, H, DUR = probe()

# ── face detection (OpenCV Haar, optional) ────────────────────────────────
def detect_face():
    if arg('--face'):
        cx, cy = [float(x) for x in arg('--face').split(',')]; return cx, cy, 'given'
    try:
        import cv2
    except ImportError:
        return 0.5, 0.45, 'no-cv2 (pip install opencv-python)'
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    xs, ys = [], []
    with tempfile.TemporaryDirectory() as td:
        for k in range(10):
            t = DUR * (k + 0.5) / 10; f = f'{td}/f{k}.jpg'
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(SRC), '-frames:v', '1', '-vf', 'scale=640:-2', f], check=True)
            img = cv2.imread(f); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = casc.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
            if len(faces):
                x, y, w, h = max(faces, key=lambda r: r[2] * r[3]); xs.append((x + w / 2) / img.shape[1]); ys.append((y + h / 2) / img.shape[0])
    if not xs: return 0.5, 0.45, 'no-face-found'
    return statistics.median(xs), statistics.median(ys), f'cv2 ({len(xs)}/10 frames)'
cx, cy, how = detect_face()

# ── silences → keep segments ──────────────────────────────────────────────
removed = []
if not NOCUT:
    log = subprocess.run(['ffmpeg', '-nostdin', '-v', 'info', '-vn', '-i', str(SRC), '-af', f'silencedetect=noise={SIL_DB}dB:d={SIL_MIN}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', log)]; ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
    sil = list(zip(starts, ends))
    if len(starts) > len(ends): sil.append((starts[-1], DUR))
    for s, e in sil:
        if s <= 0.01: removed.append((0.0, max(0.0, e - 0.15)))            # head: keep 0.15 s of air before the first word
        elif e >= DUR - 0.1: removed.append((s + 0.5, DUR))                 # tail: keep 0.5 s after the last word
        elif (e - 0.12) - (s + 0.2) >= 0.12: removed.append((s + 0.2, e - 0.12))  # inside: pad 0.2 s before / 0.12 s after speech
for c in args_all('--cut'):
    a, b = [float(x) for x in c.split('-')]; removed.append((a, b))
removed = sorted(r for r in removed if r[1] - r[0] > 0.02)
keep, t = [], 0.0
for s, e in removed:
    if s > t + 0.05: keep.append([t, s])
    t = max(t, e)
if DUR > t + 0.05: keep.append([t, DUR])
merged = []
for a, b in keep:
    if merged and a - merged[-1][1] < 0.03: merged[-1][1] = b
    else: merged.append([a, b])
keep = merged or [[0.0, DUR]]

# ── crop boxes ────────────────────────────────────────────────────────────
def box(w, h):
    x = int(round(cx * W - w / 2)); y = int(round(cy * H - FY * h))
    x = max(0, min(W - w, x)); y = max(0, min(H - h, y)); return x - x % 2, y - y % 2
bh = int(round(BAND_CROP * H)); bw = int(round(bh * BW / BH)); bw -= bw % 2; bh -= bh % 2
if bw > W: bw = W - W % 2; bh = int(round(bw * BH / BW)); bh -= bh % 2
vh = int(round(VERT_CROP * H)); vw = int(round(vh * 9 / 16)); vw -= vw % 2; vh -= vh % 2
bx, by = box(bw, bh); vx, vy = box(vw, vh)
flip = ',hflip' if MIRROR else ''

# ── ffmpeg: one decode, two crops + voice ─────────────────────────────────
n = len(keep); parts = []
for k, (a, b) in enumerate(keep):
    parts.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS,fps={FPS},split=2[s{k}a][s{k}b]")
    parts.append(f"[s{k}a]crop={bw}:{bh}:{bx}:{by}{flip},scale={BW}:{BH}:flags=lanczos[b{k}]")
    parts.append(f"[s{k}b]crop={vw}:{vh}:{vx}:{vy}{flip},scale=1080:1920:flags=lanczos[v{k}]")
    parts.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[a{k}]")
parts.append(''.join(f"[b{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[band]")
parts.append(''.join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[vert]")
parts.append(''.join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,highpass=f=80,afftdn=nr=10:nf=-42,loudnorm=I={LUFS}:TP=-1.5:LRA=11,aresample=48000,asplit=2[voice][voice16]")
enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-g', '30', '-keyint_min', '30', '-sc_threshold', '0', '-an', '-movflags', '+faststart']
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y'] + (['-hwaccel', HW] if HW != 'none' else []) + ['-i', str(SRC), '-filter_complex', ';'.join(parts),
       '-map', '[band]', *enc, str(M / 'band.mp4'), '-map', '[vert]', *enc, str(M / 'vert.mp4'),
       '-map', '[voice]', '-c:a', 'libmp3lame', '-b:a', '192k', str(M / 'voice.mp3'),
       '-map', '[voice16]', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(M / 'voice.wav')]
subprocess.run(cmd, check=True)
d = float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(M / 'band.mp4')]).stdout)
meta = {'source': str(SRC), 'source_size': [W, H], 'source_duration': DUR, 'duration': d, 'fps': FPS, 'keep': keep, 'removed': removed,
        'face': {'cx': round(cx, 3), 'cy': round(cy, 3), 'how': how}, 'band': {'w': BW, 'h': BH, 'crop': [bx, by, bw, bh]}, 'vert': {'w': 1080, 'h': 1920, 'crop': [vx, vy, vw, vh]}, 'mirror': MIRROR, 'fy': FY}
json.dump(meta, open(M / 'metadata.json', 'w'), indent=1)
print(f"[prep] {SRC.name} {W}x{H} {DUR:.1f}s → {d:.2f}s · {n} segment(s) · face {how} cx={cx:.2f} cy={cy:.2f} · band {BW}x{BH} crop {bw}x{bh}@{bx},{by} · vert crop {vw}x{vh}@{vx},{vy}{' · mirror' if MIRROR else ''}")
