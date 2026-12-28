"""Makes src/art/glass.webp: a leaded rose window with sun coming through.  Run: python art/glass.py"""
import math, random, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import affine_transform, distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).parent))
from paint import OUT, render
from scenes import pol
S = 2000   # the window is drawn in a square, -1000 to 1000
R = random.Random(12)
shapes = []   # (path, fill, transform): every one becomes its own leaded pieces
def add(d, fill, tr=""): shapes.append((d, fill, tr))
def disc(x, y, r): return f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"

GR = {"cream": ("#e08a1c", "#f7d58c", "#fff6dd"), "blush": ("#8e1420", "#e0607a", "#ffd9d2"), "ruby": ("#ffb23c", "#c4182a", "#7a0a18"), "amber": ("#a8420c", "#f09a1e", "#ffd560")}
def flower(x, y, r, kind, tr="", n=6, turn=0):
    for back in (0, 1):   # back petals first
        for i in range(n // 2):
            a = turn + (i * 2 + (1 - back)) * 360 / n; k = 1 if back else .92
            for side in (-1, 1):   # each petal is split along its vein
                add(f"M0 0C{side*r*.34*k} {-r*.22} {side*r*.36*k} {-r*.66} 0 {-r*k}Z", f"url(#{kind})", f"{tr} translate({x} {y}) rotate({a}) scale({r/100*k})".replace(f"scale({r/100*k})", ""))
    add(disc(x, y, r * .13), "#ffcf4a", tr)
def leaf(x, y, l, a, c, tr):
    for s, k in ((-1, 1), (1, .8)): add(f"M0 0C{s*l*.36} {-l*.25} {s*l*.3} {-l*.72} 0 {-l}Z", c[0] if s < 0 else c[1], f"{tr} translate({x} {y}) rotate({a})")

LIGHT = "M-30-205L-126-560C-150-660-86-742 0-752C86-742 150-660 126-560L30-205Q0-190-30-205Z"
GREENS = [("#2f8f3e", "#0f5a34"), ("#7fae35", "#3c7a2a"), ("#1d7a58", "#0c4a44"), ("#b0b53a", "#5d8a2c")]
openings = []
def build():
    openings.append((disc(0, 0, 152), "")); add(disc(0, 0, 152), "#1a4fb0")
    for i in range(12): add(disc(*[float(v) for v in pol(126, i * 30 + 15).split()], 19), "#f0901c")
    flower(0, 0, 108, "cream", n=8)
    for i in range(12):
        tr = f"rotate({i*30})"; openings.append((LIGHT, tr)); w = R.uniform(-1, 1)
        for k, (c, y0, y1) in enumerate([(("#1560a8", "#0f7f86")[i % 2], -190, -400), (("#0f7f86", "#1c6fc0")[i % 2], -400, -590), (("#d99a34", "#2a62c4")[i % 2], -590, -760)]):
            add(f"M-160 {y0}Q0 {y0-30*w} 160 {y0}V{y1}Q0 {y1-30*w} -160 {y1}Z", c, tr)
        add("M-7-200C-30-330 34-420 -4-640L8-640C48-420 -14-330 7-200Z", "#4f8a2a", tr)
        for x, y, l, a in [(-6, -262, 92, -30), (4, -300, 96, 34), (-2, -372, 118, -48), (16, -400, 118, 46), (8, -505, 120, -62), (12, -520, 112, 58), (-60, -650, 78, -40), (62, -655, 78, 42)]: leaf(x, y, l, a + R.uniform(-7, 7), R.choice(GREENS), tr)
        flower(R.uniform(-8, 8), -618, 104, ("cream", "blush", "cream", "ruby")[i % 4], tr, turn=R.uniform(-14, 14))
        flower((-1, 1)[i % 2] * 30, -445, 66, ("blush", "cream", "ruby", "cream")[i % 4], tr, turn=R.uniform(0, 40))
        q = "M0-968C52-968 74-926 60-892C104-900 124-842 84-812C52-790 22-800 0-824C-22-800 -52-790 -84-812C-124-842 -104-900 -60-892C-74-926 -52-968 0-968Z"
        openings.append((q, tr)); add(q, ("#a5122a", "#1f4db4")[i % 2], tr); flower(0, -876, 74, ("cream", "amber")[i % 2], tr)
        x, y = [float(v) for v in pol(838, i * 30 + 15).split()]; openings.append((disc(x, y, 64), "")); add(disc(x, y, 64), ("#143f9c", "#0f6a5a")[i % 2]); flower(x, y, 54, "amber", turn=i * 30)
        for s in (-1, 1):
            x, y = [float(v) for v in pol(935, i * 30 + 15 + s * 3.2).split()]; openings.append((disc(x, y, 21), "")); add(disc(x, y, 21), ("#c4182a", "#f0901c")[(i + (s > 0)) % 2])

def doc(body, defs=""): return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-1000 -1000 2000 2000' width='{S}' height='{S}' style='display:block'><defs>{defs}</defs>{body}</svg>"
def scenes():
    grads = "".join(f"<radialGradient id='{k}' gradientUnits='userSpaceOnUse' cx='0' cy='0' r='100'><stop offset='.05' stop-color='{a}'/><stop offset='.4' stop-color='{b}'/><stop offset='.95' stop-color='{c}'/></radialGradient>" for k, (a, b, c) in GR.items())
    color = "".join(f"<path d='{d}' fill='{f}' transform='{t}'/>" for d, f, t in shapes)
    ids = "".join(f"<path d='{d}' fill='#{(i+1)*40503%0xFFFFFF:06x}' transform='{t}' shape-rendering='crispEdges'/>" for i, (d, f, t) in enumerate(shapes))
    hole = "".join(f"<path d='{d}' transform='{t}' fill='#000'/>" for d, t in openings)
    lips = "".join(f"<path d='{d}' transform='{t}' fill='none' stroke='#6b4a2c' stroke-width='13'/><path d='{d}' transform='{t}' fill='none' stroke='#c08a4c' stroke-width='3.5'/>" for d, t in openings)
    relief = "<filter id='rl' x='-5%' y='-5%' width='110%' height='110%'><feGaussianBlur in='SourceAlpha' stdDeviation='5' result='h'/><feDiffuseLighting in='h' surfaceScale='11' diffuseConstant='1.1' lighting-color='#ffd9a0' result='d'><feDistantLight azimuth='225' elevation='38'/></feDiffuseLighting><feComposite in='d' in2='SourceGraphic' operator='arithmetic' k1='1.1' result='m'/><feComposite in='m' in2='SourceAlpha' operator='in'/></filter><mask id='m'><rect x='-1000' y='-1000' width='2000' height='2000' fill='#fff'/>" + hole + "</mask>"
    rings = "".join(f"<circle r='{r}' fill='none' stroke='#5a3d25' stroke-width='{w}'/>" for r, w in ((172, 14), (770, 12), (985, 26)))
    stone = f"<g filter='url(#rl)'><g mask='url(#m)'><rect x='-1000' y='-1000' width='2000' height='2000' fill='#33241a'/>{rings}{lips}</g></g>"
    return {"color": doc(color, grads), "ids": doc(ids), "stone": doc(stone, relief), "hole": doc(hole.replace("#000", "#fff"))}

def main():
    build(); rng = np.random.default_rng(5)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp, ThreadPoolExecutor(4) as ex:
        im = dict(zip(sc := scenes(), ex.map(lambda k: np.asarray(render(sc[k], S, S, tmp, k)).astype(np.float32), sc)))
    region = (im["ids"][..., :3] @ [65536, 256, 1]).astype(np.int64)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    wob = lambda s: (lambda v: v / v.std())(gaussian_filter(rng.normal(size=(S, S)).astype(np.float32), s))
    pts = rng.uniform(0, S, (5200, 2)); _, cell = cKDTree(pts).query(np.stack([yy + wob(9) * 3, xx + wob(9) * 3], -1).reshape(-1, 2), workers=4); cell = cell.reshape(S, S)
    line = lambda a: (lambda e: distance_transform_edt(~e))(np.pad(a[1:] != a[:-1], ((0, 1), (0, 0))) | np.pad(a[:, 1:] != a[:, :-1], ((0, 0), (0, 1))))
    lead = np.clip(np.minimum((line(region) - 1.5) / 1.6, (line(cell) - .5) / 1.8 + .12), 0, 1)
    key = (region * 7919 + cell * 104729) % 65536; tone, hue = rng.normal(1, .3, 65536)[key], rng.normal(0, .055, (65536, 3))[key]
    glass = (im["color"][..., :3] / 255) ** 2.5; streak = 1 + .13 * wob(2.2) + .16 * wob(16)
    sun = .3 + 1.05 * np.exp(-(((xx - 620) ** 2 + (yy - 560) ** 2) / (2 * 640 ** 2)))   # the sun stands behind the upper left
    glass = np.clip(glass * (tone * streak * sun)[..., None] + hue * .35, 0, None)
    edge = np.clip(np.minimum(line(region), line(cell)) / 11, 0, 1); glass *= (.62 + .5 * edge)[..., None]   # glass glows most at the middle of a piece
    hole = im["hole"][..., 3:] / 255; glass = (glass * lead[..., None] + .012 * (1 - lead[..., None])) * hole
    stone = (im["stone"][..., :3] / 255) ** 2.0 * (im["stone"][..., 3:] / 255) * (.75 + .5 * sun[..., None] / 1.8) * (1 + .12 * wob(3))[..., None]
    pic = glass * .95 + stone * 1.5
    # wide page: window centered, wall around it
    W, H = 2200, 1400; page = np.zeros((H, W, 3), np.float32); wall = np.array([.012, .008, .008]); page[:] = wall * (1 + .25 * gaussian_filter(rng.normal(size=(H, W)), 5)[..., None] * 10)
    top, left = 700 - 1000, 1100 - 1000; r = np.hypot(xx - 1000, yy - 1000); m = np.clip((998 - r) / 3, 0, 1)[..., None]
    sy = slice(-top, -top + H); page[:, left:left + S] = page[:, left:left + S] * (1 - m[sy]) + pic[sy] * m[sy]
    only = np.zeros_like(page); only[:, left:left + S] = (glass * m)[sy]
    bloom = sum(np.stack([gaussian_filter(only[..., c], s) for c in range(3)], -1) * k for s, k in ((5, .22), (26, .13), (90, .1)))
    small = np.stack([gaussian_filter(only[..., c], 3)[::4, ::4] for c in range(3)], -1); src = np.array([-60., -40.]); rays = small ** 1.7   # sunbeams: smear away from the sun
    z = 1.007
    for _ in range(6):
        rays = (rays + np.stack([affine_transform(rays[..., c], [1 / z, 1 / z], offset=src * (1 - 1 / z), order=1, mode="constant") for c in range(3)], -1)) / 2 * 1.04; z = z ** 2
    up = np.stack([np.asarray(Image.fromarray(rays[..., c]).resize((W, H), Image.BICUBIC)) for c in range(3)], -1)
    out = page + bloom + up * .42; out = 1 - np.exp(-out * 1.5); out = np.clip(out, 0, 1) ** (1 / 2.0)
    Image.fromarray(np.uint8(out * 255)).resize((1900, round(1900 * H / W)), Image.LANCZOS).save(OUT / "glass.webp", quality=66, method=5)
    print("glass", (OUT / "glass.webp").stat().st_size // 1024, "K")
if __name__ == "__main__": main()
