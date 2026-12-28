"""Paints the scenes in scenes.py with layered brush strokes into src/art/.  Needs numpy, scipy, Pillow and Microsoft Edge.
Run: python art/paint.py [name ...]"""
import math, subprocess, sys, tempfile, zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, str(Path(__file__).parent))
import scenes
OUT = Path(__file__).parent.parent / "src" / "art"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def render(svg, w, h, tmp, name):
    p = Path(tmp) / f"{name}.html"; png = Path(tmp) / f"{name}.png"
    p.write_text(f"<!DOCTYPE html><meta charset=utf-8><style>*{{margin:0}}body{{width:{w}px;height:{h}px;overflow:hidden}}</style>{svg}", "utf8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--default-background-color=00000000", f"--user-data-dir={tmp}/prof-{name}", f"--window-size={w},{h+200}", f"--screenshot={png}", p.as_uri()], check=True, capture_output=True, timeout=90)
    return Image.open(png).convert("RGBA").crop((0, 0, w, h))

def paint(im, sizes, seed, impasto=.5, jitter=9, under=(13, 10, 12)):
    rng = np.random.default_rng(seed); a = np.asarray(im).astype(float); H, W = a.shape[:2]; al = a[..., 3:] / 255
    # carry color past the cut-out edge so strokes there stay clean
    k = gaussian_filter(al, (6, 6, 0)) + 1e-4; spread = gaussian_filter(a[..., :3] * al, (6, 6, 0)) / k
    ref = a[..., :3] * al + spread * (1 - al); ref = np.where(k < .002, under, ref)
    lum = gaussian_filter(ref @ [.3, .59, .11], 1.5); gy, gx = np.gradient(lum)
    s = 5; jxx, jyy, jxy = gaussian_filter(gx * gx, s), gaussian_filter(gy * gy, s), gaussian_filter(gx * gy, s)
    flow = .5 * np.arctan2(2 * jxy, jxx - jyy) + math.pi / 2; wild = gaussian_filter(rng.normal(size=(H, W)), 45); wild *= 1.4 / (wild.std() + 1e-9)
    calm = np.exp(-(jxx + jyy) / 3.0); flow = flow * (1 - calm) + wild * calm
    canvas = Image.fromarray(np.uint8(np.clip(gaussian_filter(ref, (sizes[0], sizes[0], 0)) * .8, 0, 255))); height = Image.new("L", (W, H), 128)
    for R in sizes:
        blur = gaussian_filter(ref, (R * .45, R * .45, 0)); step = max(1.6, R * .62)
        ys, xs = np.mgrid[0:H:step, 0:W:step]; x = (xs + rng.uniform(-step, step, xs.shape) / 1.5).ravel(); y = (ys + rng.uniform(-step, step, ys.shape) / 1.5).ravel()
        ix, iy = np.clip(x, 0, W - 1).astype(int), np.clip(y, 0, H - 1).astype(int)
        diff = np.abs(np.asarray(canvas).astype(float)[iy, ix] - blur[iy, ix]).sum(1); keep = (diff > (0 if R == sizes[0] else 20)) & (gaussian_filter(al[..., 0], 2)[iy, ix] > .02)
        x, y, ix, iy = x[keep], y[keep], ix[keep], iy[keep]; order = rng.permutation(len(x)); x, y, ix, iy = x[order], y[order], ix[order], iy[order]
        col = np.clip(blur[iy, ix] + rng.normal(0, jitter, (len(x), 1)) + rng.normal(0, jitter * .45, (len(x), 3)), 0, 255).astype(int)
        pts = [np.stack([x, y], 1)]; cx, cy = x.copy(), y.copy(); go = np.ones(len(x)); base = blur[iy, ix]
        for _ in range(5):
            jx, jy = np.clip(cx, 0, W - 1).astype(int), np.clip(cy, 0, H - 1).astype(int); go = go * (np.abs(blur[jy, jx] - base).sum(1) < 60); t = flow[jy, jx]
            cx = cx + np.cos(t) * R * .8 * go; cy = cy + np.sin(t) * R * .8 * go; pts.append(np.stack([cx, cy], 1))
        pts = np.stack(pts, 1); d, hd = ImageDraw.Draw(canvas), ImageDraw.Draw(height); w = max(1, round(R * .95)); n = max(2, min(4, int(R / 4)))
        tone = rng.integers(80, 180, (len(x), n)); nx, ny = -np.sin(flow[iy, ix]), np.cos(flow[iy, ix])
        for i in range(len(x)):
            L = [tuple(q) for q in pts[i]]; c = tuple(col[i]); d.line(L, fill=c, width=w, joint="curve")
            if R > 3:
                r = w / 2; d.ellipse((L[0][0] - r, L[0][1] - r, L[0][0] + r, L[0][1] + r), fill=c)
            for b in range(n if R >= 5 else 0):   # bristle marks, only from the bigger brushes
                o = ((b + .5) / n - .5) * w; hd.line([(u + nx[i] * o, v + ny[i] * o) for u, v in L], fill=int(tone[i, b]), width=max(1, round(w / n)))
    out = np.asarray(canvas).astype(float); h = gaussian_filter(np.asarray(height).astype(float), 1.1); hy, hx = np.gradient(h)
    light = np.clip((hx + hy) * -impasto / 22, -.22, .24)[..., None]; out = out * (1 + light) + np.clip(light, 0, 1) * 16
    lost = out.mean(2, keepdims=True); out = out + (ref - gaussian_filter(ref, (3, 3, 0))) * .55   # a glaze that brings drawing back
    edge = al[..., 0]; n = gaussian_filter(rng.normal(size=(H, W)), 1.6); n /= n.std(); soft = gaussian_filter(edge, .8); mask = np.clip(soft + n * .13 * (soft * (1 - soft) * 4), 0, 1) if edge.min() < 1 else edge
    return Image.fromarray(np.uint8(np.clip(np.dstack([out, mask * 255]), 0, 255)), "RGBA")

def cloth(c, var, size=900, seed=3):
    """A seamless painted ground."""
    rng = np.random.default_rng(seed); g = lambda s: (lambda v: v / v.std())(gaussian_filter(rng.normal(size=(size, size)), s, mode="wrap"))
    v = g((60, 45)) * .55 + g((9, 3)) * .22 + g((2.5, 14)) * .3 + g(.8) * .1
    a = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) * (1 + v[..., None] * var); return Image.fromarray(np.uint8(np.clip(a, 0, 255)), "RGB")

def jobs():
    J = {"frame": (scenes.frame_only, 804, 1290, (10, 5, 3), 536)}
    J |= {f"panel-{k}": ((scenes.panel, k), 804, 1290, (18, 9, 5, 3), 536) for k in scenes.GLASS}
    return J | {f"e-{k}": ((scenes.emblem, k), 640, 640, (11, 6, 3.4, 2), 300) for k in scenes.EMB}

def one(name, tmp):
    fn, w, h, sizes, final = jobs()[name]; src = fn[0](fn[1]) if isinstance(fn, tuple) else fn()
    im = render(src, w, h, tmp, name); im = paint(im, sizes, zlib.crc32(name.encode()))
    if final != w: im = im.resize((final, round(h * final / w)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", quality=78, method=5); return f"{name} {(OUT / f'{name}.webp').stat().st_size // 1024}K"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); names = sys.argv[1:] or list(jobs())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ProcessPoolExecutor(5) as ex:
        for r in ex.map(one, [n for n in names if n not in ("oxblood", "parchment")], [tmp] * 99): print(r, flush=True)
    if not sys.argv[1:] or "oxblood" in names: cloth("#2a090d", .2).save(OUT / "oxblood.webp", quality=72)
    if not sys.argv[1:] or "goldleaf" in names: cloth("#d3a04a", .2, 700, 5).save(OUT / "goldleaf.webp", quality=72)
    if not sys.argv[1:] or "parchment" in names: cloth("#e4d7bb", .035, seed=8).save(OUT / "parchment.webp", quality=72)
