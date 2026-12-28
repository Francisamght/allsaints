"""The scenes, composed as SVG. paint.py turns them into brushwork."""
import math
P = dict(soot="#0d0a0c", ox="#4a0c12", crimson="#a3161f", ember="#e8502a", gold="#c79a45", bone="#e6d8bd", lapis="#1f3a7a", indigo="#161a3c")
GLASS = {"apostle": "#17347a", "martyr": "#7d101b", "bishop": "#1c5147", "monastic": "#4a2f22", "missionary": "#a83f16", "lay": "#33566e", "ruler": "#8a5a14", "mystic": "#571f50", "prophet": "#4e4a1a", "angel": "#4d5a94"}
ARCH = "M22 372V150Q24 62 130 14Q236 62 238 150V372Z"

def grad(i, *c, d="x1='0' y1='0' x2='.7' y2='1'"):
    n = len(c) - 1
    return f"<linearGradient id='{i}' {d}>" + "".join(f"<stop offset='{k/n:.2f}' stop-color='{x}'/>" for k, x in enumerate(c)) + "</linearGradient>"

DEFS = "<defs>" + grad("g", "#f8d98c", "#cf9836", "#8a5418", "#34190a") + grad("b", "#f6e8c8", "#cdb585", "#6e5433") + grad("c", "#e03a2a", "#9c0f1a", "#2e0408") + grad("s", "#eef0ea", "#9aa0a3", "#3b4047") + grad("l", "#6f8fd0", "#27458f", "#0e1838") + grad("w", "#a87443", "#65391a", "#2a1408") + grad("v", "#a9b56a", "#5a6a2c", "#232c10") + '''
<filter id="relief" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.1" result="h"/>
<feSpecularLighting in="h" surfaceScale="4" specularConstant=".5" specularExponent="26" lighting-color="#fff0c8" result="s"><feDistantLight azimuth="235" elevation="42"/></feSpecularLighting>
<feComposite in="s" in2="SourceAlpha" operator="in" result="s"/><feDiffuseLighting in="h" surfaceScale="3.4" diffuseConstant="1.16" lighting-color="#fff" result="d"><feDistantLight azimuth="235" elevation="50"/></feDiffuseLighting>
<feComposite in="d" in2="SourceGraphic" operator="arithmetic" k1="1" result="m"/><feComposite in="m" in2="SourceAlpha" operator="in" result="m"/>
<feMerge><feMergeNode in="m"/><feMergeNode in="s"/></feMerge></filter>
<filter id="leaf" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="4" result="n"/><feColorMatrix in="n" values="0 0 0 0 .22  0 0 0 0 .1  0 0 0 0 .03  2.6 0 0 0 -1.15"/><feComposite in2="SourceAlpha" operator="in" result="t"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="t"/></feMerge></filter>
<filter id="soft"><feGaussianBlur stdDeviation="9"/></filter><filter id="soft2"><feGaussianBlur stdDeviation="3"/></filter></defs>'''

def pol(r, a): return f"{r*math.sin(math.radians(a)):.1f} {-r*math.cos(math.radians(a)):.1f}"
def blade(a, r0, r1, w): return f"M{pol(r0,a-w)}L{pol(r1,a)}L{pol(r0,a+w)}Z"
def heart(x, y, k):
    """Flaming heart with a crown of thorns."""
    fl = "".join(f"<path d='M{-13+i*5.2:.1f} -17C{-20+i*7:.1f} -30 {-9+i*5:.1f} -34 {-15+i*6+(i%2)*3:.1f} {-46-(i%3)*7}C{-6+i*5:.1f} -37 {-2+i*4:.1f} -30 {-5+i*4.4:.1f} -17Z' fill='{'#f6b04a' if i%2 else '#e8502a'}'/>" for i in range(5))
    th = "".join(f"<path d='M{x0} {y0}l{dx} {dy}' stroke='#3c2a12' stroke-width='2.4'/>" for x0, y0, dx, dy in [(-22, 0, -4, -7), (-14, 5, -3, 8), (-6, 3, 2, -9), (3, 7, 3, 8), (10, 2, 4, -8), (18, 4, 5, 7), (24, -3, 6, -4)])
    return (f"<g transform='translate({x} {y}) scale({k})'><g filter='url(#relief)'>{fl}<path d='M-1.5 -58h4v9h7v4h-7v14h-4v-14h-7v-4h7Z' fill='url(#g)'/></g>"
            f"<path d='M0 34C-22 18 -31 5 -29 -8C-26 -24 -7 -25 0 -12C7 -25 26 -24 29 -8C31 5 22 18 0 34Z' fill='url(#c)' filter='url(#relief)'/>"
            f"<path d='M-29 -3Q-14 9 0 3T29 -4M-29 2Q-12 0 0 7T29 1' fill='none' stroke='#8d7238' stroke-width='3.4'/>{th}<path d='M-6 10l-1 9M9 11l1 8' stroke='#ffb7a0' stroke-width='1.6' opacity='.7'/></g>")

def svg(vb, body): return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' width='100%' height='100%' style='display:block'>{DEFS}{body}</svg>"

def frame():
    """Gilded altarpiece frame with pinnacles, and a wax seal with prayer strips."""
    pin = lambda x: f"<path d='M{x-9} 372V120L{x} 62L{x+9} 120V372Z' fill='url(#g)'/><path d='M{x-12} 118h24v9h-24ZM{x-12} 236h24v7h-24Z' fill='url(#b)'/><path d='M{x-1.6} 66V46h3.2V66ZM{x-6} 51h12v3h-12Z' fill='url(#g)'/>"
    crock = "".join(f"<path d='M{x} {y}q{s*12} -13 {s*3} -19q{-s*1} 9 {-s*11} 11Z' fill='url(#g)'/>" for t in (.18, .42, .66, .86) for s in (-1, 1) for x, y in [((130 + s * (1 - t) ** .75 * 104), 14 + (1 - t) * 104)])
    return (f"<g filter='url(#relief)'>{crock}<path d='{ARCH}' fill='none' stroke='#3d2209' stroke-width='24'/><path d='{ARCH}' fill='none' stroke='url(#g)' stroke-width='19'/></g><path d='{ARCH}' fill='none' stroke='#2a1408' stroke-width='3'/>"
            f"<g filter='url(#relief)'><path d='M31 372V151Q33 70 130 25Q227 70 229 151V372' fill='none' stroke='#f3dc9c' stroke-width='3'/>{pin(12)}{pin(248)}<path d='M0 364H260V392H0Z' fill='url(#g)'/><path d='M0 364H260V370H0ZM0 385H260V392H0Z' fill='url(#b)'/>"
            f"<path d='M128 -6V16M119 2h20' stroke='#e6c27a' stroke-width='5'/></g>"
            f"<g transform='translate(204 366)'><g filter='url(#relief)'><path d='M-9 4L-15 48L-6 43L0 50L3 4Z' fill='url(#b)'/><path d='M0 4L6 41L12 36L19 40L10 2Z' fill='url(#b)'/></g><path d='M-9 17l9 1M-10 24l9 1M-11 31l10 1M6 16l7-1M7 23l7-1M9 29l6-1' stroke='#4a2a18' stroke-width='1.3'/><path d='M0-15Q9-17 12-8 18 0 11 8 5 17-5 13-16 12-14 0-15-12 0-15Z' fill='url(#c)' filter='url(#relief)'/><path d='M0-7V7M-5-2H5' stroke='#4a060b' stroke-width='2.4'/></g>")

VB = "-4 -10 268 430"
def panel(k):
    c = GLASS[k]
    rays = "".join(f"<path transform='translate(130 196)' d='{blade(i*10,60,(230,190)[i%2],1.7)}' fill='{('#f3c56a','#f0e0b4')[i%2]}' opacity='{(.42,.24)[i%2]}'/>" for i in range(36))
    punch = "".join(f"<circle cx='{130+float(pol(73,a).split()[0]):.1f}' cy='{196+float(pol(73,a).split()[1]):.1f}' r='2.2' fill='#5a3410'/>" for a in range(0, 360, 12))
    ground = f"<clipPath id='a'><path d='{ARCH}'/></clipPath><radialGradient id='bg' gradientUnits='userSpaceOnUse' cx='130' cy='196' r='215'><stop offset='.3' stop-color='#ff9a3c'/><stop offset='.52' stop-color='{c}'/><stop offset='.64' stop-color='{c}'/><stop offset='.98' stop-color='#0d0709'/></radialGradient><linearGradient id='dk' x1='0' y1='0' x2='0' y2='1'><stop offset='.62' stop-color='#0d0a0c' stop-opacity='0'/><stop offset='1' stop-color='#0d0a0c' stop-opacity='.85'/></linearGradient>"
    drape = "".join(f"<path d='M{x} 380Q{x+18} 320 {x-6} 268' stroke='{c}' stroke-width='9' opacity='.8' fill='none'/>" for x in range(20, 260, 26))
    return svg(VB, f"{ground}<g clip-path='url(#a)'><rect width='260' height='392' fill='url(#bg)'/>{rays}{drape}<rect width='260' height='392' fill='url(#dk)'/></g>"
               f"<circle cx='130' cy='196' r='84' fill='#1a0d08' opacity='.6' filter='url(#soft2)'/><circle cx='130' cy='196' r='80' fill='url(#g)' filter='url(#leaf)'/><circle cx='130' cy='196' r='66' fill='{c}'/><circle cx='130' cy='196' r='66' fill='#0d0a0c' opacity='.42'/>{punch}<circle cx='130' cy='196' r='80' fill='none' stroke='#f3dc9c' stroke-width='2.5'/><circle cx='130' cy='196' r='66' fill='none' stroke='#f3dc9c' stroke-width='2'/>{frame()}")
def frame_only(): return svg(VB, frame())

f = lambda d, c: f"<path d='{d}' fill='url(#{c})'/>"
l = lambda d, c="#2a1408", w=1.4: f"<path d='{d}' fill='none' stroke='{c}' stroke-width='{w}' stroke-linecap='round'/>"
o = lambda x, y, r, c: f"<circle cx='{x}' cy='{y}' r='{r}' fill='url(#{c})'/>"
sk = lambda d, c, w: f"<path d='{d}' fill='none' stroke='url(#{c})' stroke-width='{w}' stroke-linecap='round' stroke-linejoin='round'/>"
key = lambda c: sk("M32-9a8 8 0 1 0 .1 0Z", c, 5) + f("M29 9h6v38h11v-6h-4v-4h4v-6H35v16h-6Z", c) + f("M26 11h12v4H26Z", c)
rosef = lambda x, y, r: o(x, y, r, "c") + l(f"M{x-r*.5} {y}a{r*.5} {r*.5} 0 1 1 {r*.6} {r*.45}", "#4a060b", 1.2)
EMB = {
 "keys": f"<g transform='rotate(38 32 32) translate(0 14)'>{key('g')}</g><g transform='rotate(-38 32 32) translate(0 14)'>{key('s')}</g>",
 "jar": f("M25 8h14v5l-3 3v4c9 4 13 10 13 18 0 11-7 19-17 19S15 49 15 38c0-8 4-14 13-18v-4l-3-3Z", "b") + f("M16 33h32v5H16Z", "g") + f("M30 41h4v4h4v3h-4v5h-4v-5h-4v-3h4Z", "c") + f("M23 5h18v4H23Z", "g"),
 "shield": f("M10 8q22 6 44 0v24c0 14-9 22-22 28C19 54 10 46 10 32Z", "s") + f("M15 14q17 4 34 0v18c0 11-7 17-17 22-10-5-17-11-17-22Z", "b") + f("M28 15h8v12h13v8H36v18l-4 2-4-2V35H15v-8h13Z", "c"),
 "wheel": sk("M32 13a19 19 0 1 0 .1 0Z", "w", 7) + sk("M32 14v36M14 32h36M19 19l26 26M45 19 19 45", "w", 4) + "".join(f"<path transform='rotate({a} 32 32)' d='M29 10 32 1 35 10Z' fill='url(#s)'/>" for a in range(0, 360, 45)) + o(32, 32, 5.5, "g"),
 "gold": o(32, 19, 12, "g") + o(18, 43, 12, "g") + o(46, 43, 12, "g") + l("M32 13v12M26 19h12M18 37v12M12 43h12M46 37v12M40 43h12", "#6b4412", 2),
 "basket": sk("M14 30C14 4 50 4 50 30", "w", 4) + rosef(22, 25, 7) + rosef(41, 25, 7) + rosef(32, 21, 8) + f("M8 29h48l-7 27H15Z", "w") + l("M11 38h42M13 47h38M20 30l4 26M32 30v26M44 30l-4 26", "#e0b070", 1.6),
 "vine": f("M29 5h6v13h15v6H35v34h-6V24H14v-6h15Z", "w") + sk("M32 60C16 50 48 42 32 32S46 14 32 8", "v", 3) + f("M30 40c-9-2-14 3-13 11 9 1 13-3 13-11ZM35 30c9-2 14 3 13 11-9 1-13-3-13-11Z", "v") + "".join(o(x, y, 3.3, "c") for x, y in ((44, 46), (49, 48), (46, 52), (51, 54), (47, 58))),
 "tau": f("M8 8q24 5 48 0v13q-10-3-17-2l2 38H23l2-38q-7-1-17 2Z", "w") + l("M14 13q18 4 36 1M30 22v30", "#d9a868", 1.4),
 "sword": f("M28 44V13l4-12 4 12v31Z", "s") + l("M32 6v36", "#30343a", 1.4) + f("M14 42q18-6 36 0v6q-18-5-36 0Z", "g") + f("M29.500 47h5v11h-5Z", "c") + o(32, 60, 4, "g"),
 "rope": "".join(o(32 + 18 * math.sin(a * math.pi / 9), 23 - 18 * math.cos(a * math.pi / 9), 3.5, "w" if a % 6 else "g") for a in range(18)) + f("M29.500 41h5v6h7v5h-7v11h-5V52h-7v-5h7Z", "g"),
 "palm": sk("M18 61C24 42 32 22 48 5", "v", 3.4) + "".join(f"<path transform='translate({18+t*30:.0f} {58-t*50:.0f}) rotate({30+t*8:.0f})' d='M0 0C-6-9-14-10-20-7-14 1-7 3 0 0ZM0 0C5-10 13-13 20-11 15-2 8 2 0 0Z' fill='url(#v)'/>" for t in (.18, .34, .5, .66, .82, .97)),
 "crozier": sk("M28 62V22C28-2 56 2 50 21 47 31 33 27 38 18", "g", 5) + f("M22 27h12v7H22Z", "b") + o(41, 17, 4, "c") + f("M26 50h4v12h-4Z", "s"),
 "book": f("M32 15C25 8 14 8 5 12v42c9-4 20-4 27 3 7-7 18-7 27-3V12c-9-4-20-4-27 3Z", "c") + f("M32 17C26 11 16 11 9 14v36c8-3 17-2 23 3 6-5 15-6 23-3V14c-7-3-17-3-23 3Z", "b") + l("M32 17v36M14 22q8-2 13 1M14 28q8-2 13 1M14 34q8-2 13 1M14 40q8-2 13 1M37 29q6-3 13-1M37 35q6-3 13-1M37 41q6-3 13-1", "#5a3a20", 1.5) + f("M37 17h9v8h-9Z", "c"),
 "crown": f("M9 50 4 18l14 12L32 6l14 24 14-12-5 32Z", "g") + f("M8 48h48v9H8Z", "g") + o(32, 5, 4, "c") + o(4, 17, 3.4, "l") + o(60, 17, 3.4, "l") + o(20, 52.500, 3, "c") + o(32, 52.500, 3.4, "l") + o(44, 52.500, 3, "c"),
 "cross": f("M27 3h10l-1.500 17L53 18.500v10L35.500 27 37 61H27l1.500-34L11 28.500v-10L28.500 20Z", "g") + o(32, 23.500, 4.500, "c"),
 "lily": sk("M32 62L32.500 32", "v", 3.4) + f("M32 52c-11 1-16-4-17-13 10 0 16 4 17 13ZM33 46c10 0 15-5 15-13-9 0-14 5-15 13Z", "v") + f("M32 34C17 32 12 20 15 7c8 3 13 8 17 15 4-7 9-12 17-15 3 13-2 25-17 27Z", "b") + f("M32 34C25 24 26 12 32 3c6 9 7 21 0 31Z", "b") + l("M32 30V14M29 28 25 17M35 28l4-11", "#d08a20", 1.8),
 "heart": heart(32, 38, .82).replace("filter='url(#relief)'", ""),
 "quill": f("M12 60 27 38C22 20 38 5 58 3 58 24 47 40 30 40L15 61Z", "b") + l("M14 58C26 38 40 20 56 5M31 30l3-10M37 24l3-9M35 35l12-3M42 27l10-4", "#6b5232", 1.4) + f("M6 48h16l2 14H4Z", "l") + f("M8 45h12v5H8Z", "g"),
 "church": f("M24 60V24L32 4l8 20v36Z", "b") + f("M9 60V38l7-10 8 10v22ZM40 60V38l8-10 7 10v22Z", "b") + f("M27 60V47q5-9 10 0v13Z", "w") + o(32, 32, 4.500, "l") + f("M31 0h2v7h-2ZM28.500 2h7v2h-7Z", "g") + f("M14 50v-7q2-4 4 0v7ZM46 50v-7q2-4 4 0v7Z", "l"),
 "ship": sk("M32 44L32.500 4", "w", 3) + f("M34 7c14 4 18 16 17 28H34Z", "b") + f("M30 13C20 17 15 25 13 35h17Z", "b") + f("M41 14h4v5h5v4h-5v7h-4v-7h-4v-4h4Z", "c") + f("M5 41h54c-3 13-11 18-19 18H22C13 59 7 52 5 41Z", "w") + l("M9 47h46M12 53h39", "#d9a868", 1.4) + l("M4 62q7-4 14 0t14 0 14 0 14 0", "#7fa2ea", 2),
 "wings": "".join(f"<g transform='translate(32 0) scale({s} 1)'>{f('M3 24C8 8 22 2 31 5c0 10-2 15-6 19 3 0 4 0 5-1-1 9-5 13-10 15 2 1 3 1 5 0-4 9-13 12-22 6Z','b')}{l('M6 27C12 17 20 11 28 9M7 33C14 27 20 24 26 23M7 39c6-3 10-4 15-4','#7a6240',1.400)}</g>" for s in (1, -1)) + f("M27 21q5-3 10 0l7 41q-12-5-24 0Z", "l") + f("M30 24h4l1 34h-6Z", "g") + sk("M32 0a8.500 4 0 1 0 .1 0Z", "g", 2.4) + o(32, 14, 5.500, "b"),
 "monstrance": "".join(f"<path transform='translate(32 24)' d='{blade(i*22.5,9,(24,18)[i%2],6)}' fill='url(#g)'/>" for i in range(16)) + o(32, 24, 11, "g") + o(32, 24, 8, "b") + l("M32 19v10M27 24h10", "#a3161f", 2) + f("M30 40h4v12c6 1 9 4 10 9H20c1-5 4-8 10-9Z", "g"),
}
def emblem(k): return svg("-8 -8 80 80", f"<g filter='url(#soft2)' opacity='.75' transform='translate(1.500 2.500)' style='filter:brightness(0) blur(3px)'>{EMB[k]}</g><g filter='url(#relief)'>{EMB[k]}</g>")
