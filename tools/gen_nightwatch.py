"""Generate assets/nightwatch.svg: an illustrated, animated night scene.

A person in headphones works through the night in front of three monitors,
with the Jakarta skyline and Monas outside the window and a cat on the desk.
The left screen sweeps a radar, the middle one triages signals (noise is
struck out, one finding turns gold as PROVEN), the right one charts signals.

Pure SVG + CSS animation (no script, no external files), so it renders as an
image in a GitHub README. Output is deterministic (seeded).
Run: python tools/gen_nightwatch.py
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 420
HORIZON = 300
DESK = 330
GOLD = "#e3b766"
CYAN = "#5cc8ff"
INK = "#04060d"
CYCLE = 12

rng = random.Random(7)


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- sky
def stars():
    out = []
    for i in range(80):
        x, y = rng.uniform(10, W - 10), rng.uniform(8, 190)
        r = rng.choice([0.5, 0.7, 0.9, 1.2])
        d = rng.uniform(0, 6)
        dur = rng.uniform(3, 7)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" class="star" '
                   f'style="animation-duration:{dur:.1f}s;animation-delay:-{d:.1f}s"/>')
    return "\n".join(out)


def clouds():
    out = []
    for i, (cx, cy, rx, ry, dur) in enumerate([(260, 120, 220, 14, 70), (760, 70, 260, 10, 90),
                                                (1050, 150, 200, 12, 80)]):
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" class="cloud" '
                   f'style="animation-duration:{dur}s;animation-delay:-{i * 17}s"/>')
    return "\n".join(out)


# ---------------------------------------------------------------- skyline
def windows(x, top, w, h, lit_p, blink_p):
    out = []
    for wy in range(int(top) + 8, HORIZON - 8, 9):
        for wx in range(int(x) + 4, int(x + w) - 5, 7):
            if rng.random() > lit_p:
                continue
            col = rng.choices(["#ffcf7a", "#ffe2a8", "#ffb35c", "#9fdcff"], [5, 3, 2, 1])[0]
            cls = "win blink" if rng.random() < blink_p else "win"
            style = ""
            if cls != "win":
                style = (f' style="animation-duration:{rng.uniform(5, 11):.1f}s;'
                         f'animation-delay:-{rng.uniform(0, 10):.1f}s"')
            out.append(f'<rect x="{wx}" y="{wy}" width="3" height="4" fill="{col}" '
                       f'class="{cls}" opacity="{rng.uniform(.45, .95):.2f}"{style}/>')
    return out


def skyline(layer, xs, hmin, hmax, wmin, wmax, fill, lit_p, blink_p, skip=()):
    shapes, lights = [], []
    x = xs[0]
    while x < xs[1]:
        w = rng.uniform(wmin, wmax)
        if any(a <= x <= b for a, b in skip):
            x += w
            continue
        h = rng.uniform(hmin, hmax)
        top = HORIZON - h
        shapes.append(f'<rect x="{f(x)}" y="{f(top)}" width="{f(w)}" height="{f(h + 2)}" fill="{fill}"/>')
        if rng.random() < 0.25:  # antenna
            ax = x + w / 2
            shapes.append(f'<line x1="{f(ax)}" y1="{f(top)}" x2="{f(ax)}" y2="{f(top - 14)}" '
                          f'stroke="{fill}" stroke-width="2"/>')
        if lit_p:
            lights += windows(x, top, w, h, lit_p, blink_p)
        x += w + rng.uniform(0, 6)
    return shapes, lights


def towers():
    """Near towers at the edges, with red aviation lights."""
    shapes, lights, beacons = [], [], []
    for x, w, h in [(18, 64, 236), (86, 46, 190), (138, 58, 252), (1110, 72, 226)]:
        top = HORIZON - h
        shapes.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h + 2}" fill="#070b1c"/>')
        shapes.append(f'<rect x="{x}" y="{top}" width="2" height="{h}" fill="#1a2350" opacity=".6"/>')
        lights += windows(x, top, w, h, 0.22, 0.12)
        beacons.append(f'<circle cx="{x + w / 2}" cy="{top - 3}" r="2.4" class="beacon" '
                       f'style="animation-delay:-{rng.uniform(0, 2):.1f}s"/>')
    return shapes, lights, beacons


def monas(cx=1010):
    base = HORIZON
    return f'''
<g class="monas">
  <path d="M{cx - 64} {base} L{cx - 50} {base - 14} L{cx + 50} {base - 14} L{cx + 64} {base} Z" fill="#0c1230"/>
  <path d="M{cx - 9} {base - 14} L{cx - 6} {base - 178} L{cx + 6} {base - 178} L{cx + 9} {base - 14} Z" fill="#0c1230"/>
  <path d="M{cx - 9} {base - 14} L{cx - 6} {base - 178} L{cx - 3} {base - 178} L{cx - 4} {base - 14} Z" fill="#26306a" opacity=".7"/>
  <path d="M{cx - 15} {base - 178} L{cx + 15} {base - 178} L{cx + 10} {base - 186} L{cx - 10} {base - 186} Z" fill="#0c1230"/>
  <circle cx="{cx}" cy="{base - 198}" r="22" fill="url(#flameGlow)" class="flameglow"/>
  <path d="M{cx} {base - 187} C{cx - 9} {base - 196} {cx - 2} {base - 204} {cx} {base - 214} C{cx + 8} {base - 202} {cx + 9} {base - 195} {cx} {base - 187} Z"
        fill="url(#flame)" class="flame"/>
</g>'''


def beams(cx=1010):
    out = []
    for i, (deg, dur) in enumerate([(-18, 9), (16, 11)]):
        out.append(f'<path d="M{cx - 2} {HORIZON - 4} L{cx - 60} 0 L{cx + 60} 0 L{cx + 2} {HORIZON - 4} Z" '
                   f'fill="url(#beam)" class="beam" style="animation-duration:{dur}s;animation-delay:-{i * 4}s;'
                   f'transform-origin:{cx}px {HORIZON - 4}px"/>')
    return "\n".join(out)


def traffic():
    return f'''
<rect x="0" y="{HORIZON}" width="{W}" height="{DESK - HORIZON}" fill="#060914"/>
<line x1="0" y1="{HORIZON + 7}" x2="{W}" y2="{HORIZON + 7}" class="trail warm"/>
<line x1="0" y1="{HORIZON + 13}" x2="{W}" y2="{HORIZON + 13}" class="trail red"/>
<line x1="0" y1="{HORIZON + 19}" x2="{W}" y2="{HORIZON + 19}" class="trail warm slow"/>'''


# ---------------------------------------------------------------- screens
def radar(x0=292, y0=172, w=176, h=124):
    cx, cy, R = x0 + w / 2, y0 + h / 2 + 6, 50
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" class="ring"/>' for r in (17, 34, 50))
    blips = []
    pts = [(40, 30, False), (130, 42, False), (215, 22, True), (300, 38, False)]
    for ang, rad, proven in pts:
        a = math.radians(ang)
        bx, by = cx + rad * math.cos(a), cy + rad * math.sin(a)
        delay = ang / 360 * 4
        cls = "blip gold" if proven else "blip"
        blips.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="{3 if proven else 2.2}" class="{cls}" '
                     f'style="animation-delay:{delay:.2f}s"/>')
    wedge = (f'M{cx} {cy} L{f(cx + R)} {cy} A{R} {R} 0 0 0 '
             f'{f(cx + R * math.cos(math.radians(-38)))} {f(cy + R * math.sin(math.radians(-38)))} Z')
    return f'''
<g>
  <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="4" fill="url(#screen)"/>
  <text x="{x0 + 10}" y="{y0 + 15}" class="mono tiny">SCAN &#183; 412 hosts</text>
  {rings}
  <line x1="{cx - R}" y1="{cy}" x2="{cx + R}" y2="{cy}" class="ring"/>
  <line x1="{cx}" y1="{cy - R}" x2="{cx}" y2="{cy + R}" class="ring"/>
  <path d="{wedge}" fill="url(#sweep)" class="sweep" style="transform-origin:{cx}px {cy}px"/>
  {"".join(blips)}
</g>'''


ROWS = [("0412", "ssh ", "weak kex offered", False),
        ("0413", "http", "missing header", False),
        ("0414", "tls ", "self-signed cert", False),
        ("0415", "wp  ", "users exposed", True),
        ("0416", "dns ", "wildcard record", False)]


def triage(x0=482, y0=150, w=236, h=150):
    rows = []
    for i, (sid, proto, desc, proven) in enumerate(ROWS):
        y = y0 + 36 + i * 12
        d = i * 0.9
        txt = f"sig {sid}  {proto}  {desc}"
        tl = 5.4 * len(txt)
        if proven:
            rows.append(f'''<g class="row" style="animation-delay:{d}s">
  <rect x="{x0 + 6}" y="{y - 9}" width="{w - 12}" height="12" rx="2" class="hl" style="animation-delay:{d}s"/>
  <text x="{x0 + 10}" y="{y}" textLength="{tl:.0f}" lengthAdjust="spacing" class="mono rowtxt prov" style="animation-delay:{d}s">{txt}</text>
  <text x="{x0 + w - 10}" y="{y}" text-anchor="end" class="mono tag" style="animation-delay:{d}s">PROVEN</text>
</g>''')
        else:
            rows.append(f'''<g class="row" style="animation-delay:{d}s">
  <text x="{x0 + 10}" y="{y}" textLength="{tl:.0f}" lengthAdjust="spacing" class="mono rowtxt noise" style="animation-delay:{d}s">{txt}</text>
  <line x1="{x0 + 8}" y1="{y - 3.5}" x2="{x0 + 12 + tl:.0f}" y2="{y - 3.5}" class="strike" style="animation-delay:{d}s"/>
</g>''')
    return f'''
<g>
  <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="4" fill="url(#screen)"/>
  <text x="{x0 + 10}" y="{y0 + 16}" class="mono tiny">triage &#183; 03:12 WIB</text>
  <text x="{x0 + w - 10}" y="{y0 + 16}" text-anchor="end" class="mono tiny goldt">noise in &#183; proof out</text>
  <line x1="{x0 + 8}" y1="{y0 + 23}" x2="{x0 + w - 8}" y2="{y0 + 23}" stroke="{CYAN}" stroke-opacity=".25"/>
  {"".join(rows)}
</g>'''


def chart(x0=732, y0=172, w=176, h=124):
    bars = []
    vals = [.35, .55, .4, .8, .6, .95, .5, .7, .45, .65, .3, .85]
    bw = (w - 24) / len(vals)
    for i, v in enumerate(vals):
        bh = v * (h - 46)
        bx = x0 + 12 + i * bw
        bars.append(f'<rect x="{f(bx)}" y="{f(y0 + h - 12 - bh)}" width="{f(bw - 3)}" height="{f(bh)}" '
                    f'class="bar" style="animation-delay:-{i * 0.37:.2f}s"/>')
    return f'''
<g>
  <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="4" fill="url(#screen)"/>
  <text x="{x0 + 10}" y="{y0 + 15}" class="mono tiny">signals / hr</text>
  <text x="{x0 + w - 10}" y="{y0 + 15}" text-anchor="end" class="mono tiny goldt">proven 1</text>
  {"".join(bars)}
  <line x1="{x0 + 10}" y1="{y0 + h - 12}" x2="{x0 + w - 10}" y2="{y0 + h - 12}" stroke="{CYAN}" stroke-opacity=".3"/>
</g>'''


def monitor_frames():
    out = []
    for x, y, w, h in [(286, 166, 188, 136), (476, 144, 248, 162), (726, 166, 188, 136)]:
        out.append(f'<rect x="{x - 8}" y="{y - 8}" width="{w + 16}" height="{h + 16}" rx="10" '
                   f'fill="{CYAN}" opacity=".22" filter="url(#bloom)" class="glow"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#0a0f1f" stroke="#1d2542"/>')
        sx = x + w / 2
        out.append(f'<path d="M{sx - 6} {y + h} L{sx - 9} {DESK} L{sx + 9} {DESK} L{sx + 6} {y + h} Z" fill="#0a0f1f"/>')
    return "\n".join(out)


# ---------------------------------------------------------------- foreground
def person(cx=600):
    return f'''
<g transform="translate(0 14)"><g class="breathe">
  <path d="M{cx - 112} {H} C{cx - 110} {H - 64} {cx - 82} {H - 104} {cx - 30} {H - 114}
           L{cx + 30} {H - 114} C{cx + 82} {H - 104} {cx + 110} {H - 64} {cx + 112} {H} Z" fill="{INK}"/>
  <path d="M{cx - 112} {H} C{cx - 110} {H - 64} {cx - 82} {H - 104} {cx - 30} {H - 114}
           L{cx + 30} {H - 114} C{cx + 82} {H - 104} {cx + 110} {H - 64} {cx + 112} {H}" fill="none" stroke="url(#rim)" stroke-width="2"/>
  <path d="M{cx - 40} {H - 112} C{cx - 30} {H - 86} {cx + 30} {H - 86} {cx + 40} {H - 112}" fill="none" stroke="#141a30" stroke-width="3"/>
  <rect x="{cx - 14}" y="{H - 128}" width="28" height="20" fill="{INK}"/>
  <ellipse cx="{cx}" cy="{H - 152}" rx="31" ry="35" fill="{INK}"/>
  <ellipse cx="{cx}" cy="{H - 152}" rx="31" ry="35" fill="none" stroke="url(#rim)" stroke-width="2"/>
  <path d="M{cx - 34} {H - 150} C{cx - 36} {H - 206} {cx + 36} {H - 206} {cx + 34} {H - 150}" fill="none" stroke="#1a2140" stroke-width="7" stroke-linecap="round"/>
  <path d="M{cx - 34} {H - 150} C{cx - 36} {H - 206} {cx + 36} {H - 206} {cx + 34} {H - 150}" fill="none" stroke="url(#rim)" stroke-width="1.5"/>
  <rect x="{cx - 44}" y="{H - 168}" width="15" height="30" rx="6" fill="#121833"/>
  <rect x="{cx + 29}" y="{H - 168}" width="15" height="30" rx="6" fill="#121833"/>
  <circle cx="{cx + 36}" cy="{H - 146}" r="1.8" class="led"/>
</g></g>'''


def cat(x=1004):
    y = DESK
    return f'''
<g>
  <path class="tail" style="transform-origin:{x + 14}px {y - 4}px" d="M{x + 14} {y - 4} C{x + 40} {y - 4} {x + 46} {y - 22} {x + 38} {y - 40}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
  <path d="M{x - 22} {y} C{x - 26} {y - 30} {x - 14} {y - 48} {x} {y - 50} C{x + 14} {y - 48} {x + 24} {y - 30} {x + 20} {y} Z" fill="{INK}"/>
  <circle cx="{x}" cy="{y - 58}" r="13" fill="{INK}"/>
  <path d="M{x - 12} {y - 62} L{x - 10} {y - 78} L{x - 2} {y - 68} Z" fill="{INK}"/>
  <path d="M{x + 12} {y - 62} L{x + 10} {y - 78} L{x + 2} {y - 68} Z" fill="{INK}"/>
  <path d="M{x - 22} {y} C{x - 26} {y - 30} {x - 14} {y - 48} {x} {y - 50} C{x + 14} {y - 48} {x + 24} {y - 30} {x + 20} {y}" fill="none" stroke="url(#rimWarm)" stroke-width="1.5" opacity=".6"/>
  <circle cx="{x}" cy="{y - 58}" r="13" fill="none" stroke="url(#rimWarm)" stroke-width="1.5"/>
</g>'''


def props():
    mx = 880
    return f'''
<g>
  <path d="M{mx} {DESK - 22} L{mx + 2} {DESK} L{mx + 22} {DESK} L{mx + 24} {DESK - 22} Z" fill="#0b1022" stroke="#232b4d"/>
  <path d="M{mx + 24} {DESK - 17} C{mx + 34} {DESK - 17} {mx + 34} {DESK - 6} {mx + 23} {DESK - 6}" fill="none" stroke="#232b4d" stroke-width="2"/>
  <path d="M{mx + 7} {DESK - 28} C{mx + 2} {DESK - 36} {mx + 12} {DESK - 42} {mx + 7} {DESK - 52}" class="steam"/>
  <path d="M{mx + 16} {DESK - 28} C{mx + 11} {DESK - 36} {mx + 21} {DESK - 42} {mx + 16} {DESK - 52}" class="steam s2"/>
  <path d="M232 {DESK} L236 {DESK - 22} L262 {DESK - 22} L266 {DESK} Z" fill="#0b1022"/>
  <path d="M249 {DESK - 22} C236 {DESK - 40} 226 {DESK - 46} 214 {DESK - 48} C228 {DESK - 40} 240 {DESK - 32} 249 {DESK - 22}" fill="#0d1a1a" class="leaf"/>
  <path d="M249 {DESK - 22} C254 {DESK - 46} 262 {DESK - 58} 274 {DESK - 64} C266 {DESK - 50} 258 {DESK - 38} 249 {DESK - 22}" fill="#0d1a1a" class="leaf l2"/>
  <path d="M249 {DESK - 22} C246 {DESK - 44} 248 {DESK - 62} 252 {DESK - 74} C256 {DESK - 60} 254 {DESK - 42} 249 {DESK - 22}" fill="#0d1a1a" class="leaf"/>
</g>'''


def dust():
    out = []
    for i in range(26):
        x = rng.uniform(300, 900)
        y = rng.uniform(150, 320)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{rng.choice([.8, 1, 1.3])}" class="dust" '
                   f'style="animation-duration:{rng.uniform(7, 13):.1f}s;animation-delay:-{rng.uniform(0, 12):.1f}s"/>')
    return "\n".join(out)


# ---------------------------------------------------------------- assemble
def build():
    far, _ = skyline("far", (0, W), 50, 110, 22, 60, "#141b3d", 0, 0)
    mid, mid_l = skyline("mid", (190, 1110), 70, 160, 20, 46, "#0d1330", .32, .18, skip=((950, 1072),))
    tw, tw_l, beacons = towers()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">Night watch</title>
<desc id="d">Illustrated night scene: a person in headphones works at three glowing monitors with a cat on the desk, in front of the Jakarta skyline and Monas. One screen sweeps a radar, one triages signals where the noise is struck out and one finding turns gold as proven, one charts signals per hour.</desc>
<defs>
  <mask id="crescent"><rect width="{W}" height="{H}" fill="#fff"/><circle cx="341" cy="71" r="20" fill="#000"/></mask>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#04061a"/><stop offset=".45" stop-color="#0d1538"/>
    <stop offset=".78" stop-color="#2a1f4a"/><stop offset="1" stop-color="#5a3044"/>
  </linearGradient>
  <radialGradient id="cityglow" cx=".55" cy="1" r=".7">
    <stop offset="0" stop-color="#ff9e57" stop-opacity=".38"/><stop offset="1" stop-color="#ff9e57" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="moonGlow"><stop offset="0" stop-color="#f6e7c1" stop-opacity=".45"/><stop offset="1" stop-color="#f6e7c1" stop-opacity="0"/></radialGradient>
  <radialGradient id="flameGlow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".9"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
  <linearGradient id="flame" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff8a2a"/><stop offset=".6" stop-color="{GOLD}"/><stop offset="1" stop-color="#fff3c4"/></linearGradient>
  <linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff2cf" stop-opacity=".22"/><stop offset="1" stop-color="#fff2cf" stop-opacity="0"/></linearGradient>
  <linearGradient id="screen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b2140"/><stop offset="1" stop-color="#06122a"/></linearGradient>
  <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity=".05"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".55"/></linearGradient>
  <linearGradient id="rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fdcff" stop-opacity=".85"/><stop offset=".5" stop-color="#9fdcff" stop-opacity=".15"/><stop offset="1" stop-color="#9fdcff" stop-opacity="0"/></linearGradient>
  <linearGradient id="rimWarm" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity=".8"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
  <linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121830"/><stop offset=".08" stop-color="#0a0e1d"/><stop offset="1" stop-color="#04060c"/></linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".035"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="vignette" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
  <radialGradient id="pool" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="{CYAN}" stop-opacity=".22"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <filter id="bloom" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="soft" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="glow2" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2"/></filter>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .5 0"/></filter>
</defs>
<style>
  .mono{{font:600 9.5px 'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace;white-space:pre}}
  .tiny{{font-size:8.5px;fill:#6f8fb8;letter-spacing:.5px}}
  .goldt{{fill:{GOLD}}}
  .eyebrow{{font:600 11px 'Inter','Segoe UI',Helvetica,Arial,sans-serif;letter-spacing:5px;fill:{GOLD};opacity:.85}}
  .clock{{font:500 11px 'SFMono-Regular',Consolas,monospace;letter-spacing:2px;fill:#8ea3c8;opacity:.8}}
  .star{{fill:#dfe8ff;animation:tw 5s infinite ease-in-out}}
  .cloud{{fill:#9a8cc4;opacity:.1;filter:url(#soft);animation:drift 80s infinite alternate ease-in-out}}
  .win.blink{{animation:wb 8s infinite steps(1)}}
  .beacon{{fill:#ff4d4d;animation:bc 1.8s infinite}}
  .beam{{animation:sweepb 10s infinite alternate ease-in-out;mix-blend-mode:screen}}
  .flame{{transform-box:fill-box;transform-origin:50% 100%;animation:fl 1.6s infinite ease-in-out}}
  .flameglow{{animation:fg 1.6s infinite ease-in-out}}
  .trail{{stroke-width:1.6;stroke-linecap:round;stroke-dasharray:26 140}}
  .trail.warm{{stroke:#ffd9a0;animation:road 5s infinite linear}}
  .trail.red{{stroke:#ff5a5a;animation:road 6.5s infinite linear reverse}}
  .trail.slow{{animation-duration:9s;opacity:.6}}
  .ring{{fill:none;stroke:{CYAN};stroke-opacity:.28}}
  .sweep{{animation:spin 4s infinite linear}}
  .blip{{fill:{CYAN};animation:blip 4s infinite both}}
  .blip.gold{{fill:{GOLD}}}
  .row{{animation:rowin {CYCLE}s infinite both}}
  .rowtxt{{fill:#cfe3ff}}
  .noise{{animation:fade {CYCLE}s infinite both}}
  .prov{{animation:goldtxt {CYCLE}s infinite both}}
  .strike{{stroke:#6f8fb8;stroke-width:1;stroke-dasharray:260;animation:strike {CYCLE}s infinite both}}
  .tag{{fill:{GOLD};letter-spacing:1.5px;animation:mark {CYCLE}s infinite both}}
  .hl{{fill:{GOLD};fill-opacity:.12;stroke:{GOLD};stroke-width:1;animation:mark {CYCLE}s infinite both}}
  .bar{{fill:{CYAN};fill-opacity:.55;transform-box:fill-box;transform-origin:50% 100%;animation:bar 3.7s infinite ease-in-out alternate}}
  .glow{{animation:pulse 6s infinite ease-in-out}}
  .breathe{{animation:breathe 5s infinite ease-in-out}}
  .led{{fill:{CYAN};animation:bc 2.6s infinite}}
  .tail{{animation:tail 3.4s infinite ease-in-out}}
  .steam{{fill:none;stroke:#cfd8ef;stroke-opacity:.35;stroke-width:1.5;stroke-linecap:round;animation:steam 4s infinite ease-out}}
  .s2{{animation-delay:-2s}}
  .leaf{{transform-box:fill-box;transform-origin:0 100%;animation:leaf 6s infinite ease-in-out alternate}}
  .l2{{animation-delay:-3s}}
  .dust{{fill:#bfe6ff;animation:dust 10s infinite linear}}
  .shoot{{animation:shoot 11s infinite ease-out}}
  .cursor{{fill:{GOLD};animation:bc 1.1s infinite steps(1)}}

  @keyframes tw{{0%,100%{{opacity:.85}}50%{{opacity:.15}}}}
  @keyframes drift{{from{{transform:translateX(-50px)}}to{{transform:translateX(50px)}}}}
  @keyframes wb{{0%{{opacity:.9}}60%{{opacity:.08}}}}
  @keyframes bc{{0%,100%{{opacity:1}}50%{{opacity:.1}}}}
  @keyframes sweepb{{from{{transform:rotate(-24deg)}}to{{transform:rotate(24deg)}}}}
  @keyframes fl{{0%,100%{{transform:scale(1,1)}}30%{{transform:scale(.92,1.08)}}60%{{transform:scale(1.06,.9)}}}}
  @keyframes fg{{0%,100%{{opacity:.85}}50%{{opacity:.55}}}}
  @keyframes road{{to{{stroke-dashoffset:-332}}}}
  @keyframes spin{{to{{transform:rotate(360deg)}}}}
  @keyframes blip{{0%{{opacity:0}}3%{{opacity:1}}40%{{opacity:.15}}100%{{opacity:0}}}}
  @keyframes rowin{{0%{{opacity:0}}4%,88%{{opacity:1}}94%,100%{{opacity:0}}}}
  @keyframes fade{{0%,48%{{fill:#cfe3ff}}56%,100%{{fill:#4d6487}}}}
  @keyframes strike{{0%,48%{{stroke-dashoffset:260}}58%,100%{{stroke-dashoffset:0}}}}
  @keyframes goldtxt{{0%,58%{{fill:#cfe3ff}}64%,100%{{fill:{GOLD}}}}}
  @keyframes mark{{0%,58%{{opacity:0}}64%,100%{{opacity:1}}}}
  @keyframes bar{{from{{transform:scaleY(.35)}}to{{transform:scaleY(1)}}}}
  @keyframes pulse{{0%,100%{{opacity:.2}}50%{{opacity:.32}}}}
  @keyframes breathe{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-2px)}}}}
  @keyframes tail{{0%,100%{{transform:rotate(0deg)}}50%{{transform:rotate(-16deg)}}}}
  @keyframes steam{{0%{{opacity:0;transform:translateY(6px)}}30%{{opacity:1}}100%{{opacity:0;transform:translateY(-12px)}}}}
  @keyframes leaf{{from{{transform:rotate(-2deg)}}to{{transform:rotate(3deg)}}}}
  @keyframes dust{{0%{{opacity:0;transform:translate(0,0)}}20%{{opacity:.7}}100%{{opacity:0;transform:translate(14px,-40px)}}}}
  @keyframes shoot{{0%{{opacity:0;transform:translate(0,0)}}2%{{opacity:1}}8%{{opacity:0;transform:translate(260px,90px)}}100%{{opacity:0;transform:translate(260px,90px)}}}}
  @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>

<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{HORIZON + 30}" fill="url(#cityglow)"/>
{stars()}
  <line x1="150" y1="40" x2="230" y2="66" stroke="url(#beam)" stroke-width="2" class="shoot" style="stroke:#fff6d8;stroke-opacity:.9"/>
  <circle cx="330" cy="78" r="70" fill="url(#moonGlow)"/>
  <circle cx="330" cy="78" r="22" fill="#f3e4bf" mask="url(#crescent)"/>
{clouds()}
{beams()}
{"".join(far)}
{"".join(mid)}
{"".join(mid_l)}
{monas()}
{"".join(tw)}
{"".join(tw_l)}
{"".join(beacons)}
{traffic()}

  <!-- window frame -->
  <rect x="0" y="0" width="{W}" height="{DESK}" fill="url(#glass)"/>
  <rect x="0" y="0" width="{W}" height="6" fill="{INK}"/>
  <rect x="196" y="0" width="7" height="{DESK}" fill="{INK}" opacity=".9"/>
  <rect x="954" y="0" width="7" height="{DESK}" fill="{INK}" opacity=".9"/>

  <!-- desk and screens -->
  <rect x="0" y="{DESK}" width="{W}" height="{H - DESK}" fill="url(#desk)"/>
  <ellipse cx="600" cy="{DESK + 4}" rx="380" ry="60" fill="url(#pool)"/>
{monitor_frames()}
{radar()}
{triage()}
  <rect x="492" y="240" width="6" height="2" class="cursor"/>
{chart()}
{dust()}
{props()}
{cat()}
{person()}

  <text x="28" y="34" class="eyebrow">NIGHT WATCH</text>
  <text x="{W - 28}" y="34" text-anchor="end" class="clock">JAKARTA &#183; 03:12 WIB</text>
  <rect width="{W}" height="{H}" fill="url(#vignette)"/>
  <rect width="{W}" height="{H}" filter="url(#grain)" opacity=".05"/>
</g>
</svg>
'''


def main():
    out = ROOT / "assets" / "nightwatch.svg"
    out.write_text(build(), encoding="utf-8", newline="\n")
    print("wrote", out.relative_to(ROOT), out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
