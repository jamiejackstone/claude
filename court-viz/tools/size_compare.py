"""Hero Dome size comparison: the current 17 x 12.19 m plan beside a longer 14 x 24.38 m option, same scale.

Writes an A3-landscape SVG; tools/size_compare.mjs turns it into a PDF and PNG.
python3 tools/size_compare.py renders/floor
"""
import math
import sys
from pathlib import Path

NAVY, GOLD, GREEN, RED = "#14264e", "#fba91a", "#9bd13b", "#e63950"
TILE, RUNOFF, KEY, CONT, CONT2 = "#6e7276", "#7d8186", "#a7a9ac", "#14264e", "#1e3566"
INK, MUTED, WHITE = "#14264e", "#475569", "#ffffff"
S = 26  # px per metre
CW = 2.44  # container width
L40 = 12.19

out = []


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;")


def rect(x, y, w, h, fill="none", stroke="none", sw=0, extra=""):
    out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def line(x1, y1, x2, y2, col, sw, extra=""):
    out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}" {extra}/>')


def text(x, y, t, size, col=INK, weight=400, anchor="start", family="Montserrat", extra=""):
    out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}, Arial, sans-serif" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}" {extra}>{esc(t)}</text>')


def arc(cx, cy, r, a0, a1, col, sw):
    """Arc in screen space, angles in degrees (0 = +x, clockwise positive since y is down)."""
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    out.append(f'<path d="M{x0:.1f},{y0:.1f} A{r:.1f},{r:.1f} 0 {large} 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{col}" stroke-width="{sw}"/>')


def dim_h(x1, x2, y, label, col=MUTED):
    line(x1, y, x2, y, col, 1.2)
    for x in (x1, x2):
        line(x, y - 5, x, y + 5, col, 1.2)
    text((x1 + x2) / 2, y - 6, label, 13, col, 700, "middle")


def dim_v(y1, y2, x, label, col=MUTED):
    line(x, y1, x, y2, col, 1.2)
    for y in (y1, y2):
        line(x - 5, y, x + 5, y, col, 1.2)
    cx, cy = x - 8, (y1 + y2) / 2
    text(cx, cy, label, 13, col, 700, "middle", extra=f'transform="rotate(-90 {cx:.1f} {cy:.1f})"')


def container(x, y, w, h, label, gold_stripe=True):
    rect(x, y, w, h, CONT, WHITE, 1.5)
    cx, cy = x + w / 2, y + h / 2
    vertical = h > w
    rot = f'transform="rotate(-90 {cx:.1f} {cy + 4:.1f})"' if vertical else ""
    text(cx, cy + 4, label, 12, WHITE, 700, "middle", extra=rot)


def hoop(cx, cy, facing):
    """Portable hoop seen from above: base behind, board and rim in front. facing = unit vector (dx, dy) into the court."""
    dx, dy = facing
    bx, by = cx - dx * 0.75 * S, cy - dy * 0.75 * S
    bw, bd = (1.2 * S, 0.8 * S) if dx == 0 else (0.8 * S, 1.2 * S)
    rect(bx - bw / 2, by - bd / 2, bw, bd, "#3a3d42", "#cbd5e1", 1, 'stroke-dasharray="4 3"')
    if dx == 0:
        line(cx - 0.9 * S, cy, cx + 0.9 * S, cy, "#111827", 4)
    else:
        line(cx, cy - 0.9 * S, cx, cy + 0.9 * S, "#111827", 4)
    out.append(f'<circle cx="{cx + dx * 0.33 * S:.1f}" cy="{cy + dy * 0.33 * S:.1f}" r="{0.23 * S:.1f}" fill="none" stroke="#ea580c" stroke-width="2.5"/>')


# ---------------------------------------------------------------- plan A: current, 17 m span x 12.19 m
def plan_a(ox, oy):
    span, length = 17.0, L40
    X = lambda x: ox + (CW + x) * S  # x from the left container's inner face
    Y = lambda z: oy + z * S
    rect(X(0), Y(0), span * S, length * S, RUNOFF)
    container(ox, oy, CW * S, length * S, "RECEPTION 40 ft")
    container(X(span), Y(0), CW * S, length * S / 2 - 1, "STORE 20 ft")
    container(X(span), Y(length / 2) + 1, CW * S, length * S / 2 - 1, "STORE 20 ft")
    cl, cwid = 14.8, 10.0
    cx0, cz0 = (span - cl) / 2, (length - cwid) / 2
    rect(X(cx0), Y(cz0), cl * S, cwid * S, TILE)
    g = 2.5
    rect(X(cx0), Y(cz0), cl * S, cwid * S, "none", GOLD, g)
    line(X(span / 2), Y(cz0), X(span / 2), Y(cz0 + cwid), RED, g)
    # mini keys and arcs across the width, hoops on the container sides
    for side in (0, 1):
        bx = X(cx0) if side == 0 else X(cx0 + cl)
        d = 1 if side == 0 else -1
        kz0 = Y(length / 2 - 1.25)
        kx = bx if side == 0 else bx - 2.75 * S
        rect(kx, kz0, 2.75 * S, 2.5 * S, KEY, GOLD, g)
        rimx = bx + d * 1.2 * S
        arc(rimx, Y(length / 2), 4.0 * S, -90 if side == 0 else 90, 90 if side == 0 else 270, GOLD, g)
        hoop(bx + d * 0.87 * S, Y(length / 2), (d, 0))
    # 3x3 hoop at the back wall
    hoop(X(span / 2), Y(cz0) + 0.87 * S, (0, 1))
    # pickleball (three children's courts across)
    for x in (span / 2 - 2.6, span / 2 + 2.6):
        line(X(x), Y(cz0), X(x), Y(cz0 + cwid), GREEN, 1.6)
    line(X(cx0), Y(length / 2 - 1.8), X(cx0 + cl), Y(length / 2 - 1.8), GREEN, 1.6)
    line(X(cx0), Y(length / 2 + 1.8), X(cx0 + cl), Y(length / 2 + 1.8), GREEN, 1.6)
    # doors
    rect(X(span / 2 - 1.5), Y(length) - 3, 3 * S, 6, GOLD)
    text(X(span / 2), Y(length) + 18, "Roller door", 11, MUTED, 700, "middle")
    # dims
    dim_h(ox, X(span) + CW * S, oy - 34, "21.9 m overall")
    dim_h(X(0), X(span), oy - 14, "17.0 m span")
    dim_v(Y(0), Y(length), ox - 16, "12.2 m")
    dim_h(X(cx0), X(cx0 + cl), Y(cz0 + cwid) + 22, "court 14.8 m", WHITE)
    return X(span) + CW * S, Y(length)


# ---------------------------------------------------------------- plan B: 14 m span x 24.38 m, court along the length
def plan_b(ox, oy, length=2 * L40, cl=21.0, units=None):
    span = 14.0
    X = lambda x: ox + (CW + x) * S
    Y = lambda z: oy + z * S
    rect(X(0), Y(0), span * S, length * S, RUNOFF)
    units = units or ([(L40, "STORE 40 ft"), (L40, "RECEPTION 40 ft")], [(L40, "STORE 40 ft"), (L40, "SCHOOL STORE 40 ft")])
    for side, col in ((0, ox), (1, X(span))):
        z = 0.0
        for ln, label in units[side]:
            container(col, Y(z) + (1 if z else 0), CW * S, ln * S - (1 if z else 0) - 1, label)
            z += ln
    cwid = 12.0  # court width (across x); cl is the court length along z
    cx0, cz0 = (span - cwid) / 2, (length - cl) / 2
    rect(X(cx0), Y(cz0), cwid * S, cl * S, TILE)
    g = 2.5
    rect(X(cx0), Y(cz0), cwid * S, cl * S, "none", GOLD, g)
    mid = Y(length / 2)
    line(X(cx0), mid, X(cx0 + cwid), mid, GOLD, g)
    # the middle option (Jamie, 8 Dec 2026): no red halfway line and no centre circle; the gold halfway line does both jobs
    short = cl < 18
    if not short:
        line(X(cx0), mid + 3, X(cx0 + cwid), mid + 3, RED, g)
    if not short:
        out.append(f'<circle cx="{X(span / 2):.1f}" cy="{mid:.1f}" r="{(1.2 if short else 1.8) * S:.1f}" fill="none" stroke="{GOLD}" stroke-width="{g}"/>')
    # mini basketball at each end wall: key 4.0 x 5.0, free-throw circle, three-point arc, hoop under the high point
    for end in (0, 1):
        by = Y(cz0) if end == 0 else Y(cz0 + cl)
        d = 1 if end == 0 else -1
        kw, kd = (3.6, 4.0) if short else (4.0, 5.0)
        ky = by if end == 0 else by - kd * S
        rect(X(span / 2 - kw / 2), ky, kw * S, kd * S, KEY, GOLD, g)
        ftc = by + d * kd * S
        # free-throw D across the key's width; on the middle option it stays 0.9 m clear of the three-point line
        arc(X(span / 2), ftc, (kw / 2 if short else 1.8) * S, 0 if end == 0 else 180, 180 if end == 0 else 360, GOLD, g)
        rim = by + d * 1.2 * S
        r3 = 5.5 * S  # same shape as the longer option: straight corner lines, then the arc, clear of the free-throw D
        corner = min((cwid / 2 - 0.9) * S, r3)  # a small arc meets its corner lines at the rim
        ang = math.degrees(math.acos(min(1, corner / r3)))
        # straight corners to where the arc meets them
        meet = rim + d * r3 * math.sin(math.radians(ang))
        for sx in (-1, 1):
            line(X(span / 2) + sx * corner, by, X(span / 2) + sx * corner, meet, GOLD, g)
        if end == 0:
            arc(X(span / 2), rim, r3, ang, 180 - ang, GOLD, g)
        else:
            arc(X(span / 2), rim, r3, 180 + ang, 360 - ang, GOLD, g)
        hoop(X(span / 2), by + d * 0.87 * S, (0, d))
    # children's pickleball / badminton courts across the width, nets down the middle
    n = 4 if cl > 18 else 3
    q = cl / n
    for i in range(1, n):
        line(X(cx0), Y(cz0 + i * q), X(cx0 + cwid), Y(cz0 + i * q), GREEN, 1.6)
    for sx in (-1.8, 1.8):
        line(X(span / 2 + sx), Y(cz0), X(span / 2 + sx), Y(cz0 + cl), GREEN, 1.6)
    line(X(span / 2), Y(cz0), X(span / 2), Y(cz0 + cl), "#e5e7eb", 1.4, 'stroke-dasharray="6 4"')
    # roller door at the reception end, off to one side of the hoop
    rect(X(span - 4.2), Y(length) - 3, 3 * S, 6, GOLD)
    text(X(span - 2.7), Y(length) + 18, "Roller door", 11, MUTED, 700, "middle")
    rect(X(0.4), Y(0) - 3, 1.0 * S, 6, "#16a34a")
    text(X(0.9), Y(0) + 18, "Fire exit", 11, "#e5e7eb", 700, "start")
    dim_h(ox, X(span) + CW * S, oy - 34, "18.9 m overall")
    dim_h(X(0), X(span), oy - 14, "14.0 m span")
    dim_v(Y(0), Y(length), ox - 16, f"{length:.1f} m")
    dim_v(Y(cz0), Y(cz0 + cl), X(cx0 + cwid) + 0.6 * S, f"court {cl:.1f} m", WHITE)
    dim_h(X(cx0), X(cx0 + cwid), Y(cz0 + cl) + 0.8 * S, "court 12.0 m", WHITE)
    return X(span) + CW * S, Y(length)


W, H = 1587, 1123
L20 = 6.096
# the medium Hero Dome, as built in the 3D concept (Jamie, 9 Dec 2026): a 40 ft and a 20 ft each side, the two
# 20 ft stores at the back; listed from the back wall (fire exit) to the entrance end (roller door)
MID_UNITS = (
    [(L20, "STORE 2 · 20 ft"), (2 * L20, "RECEPTION, WC & VIEWING 40 ft")],
    [(L20, "STORE 1 · 20 ft"), (2 * L20, "COURTSIDE SEATING 40 ft")],
)


def sheet_plan():
    """The medium Hero Dome's own floor plan, larger, with its markings and key figures."""
    global S
    out.clear()
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0, 0, W, H, "#f8fafc")
    text(60, 70, "HERO DOME · FLOOR PLAN", 40, INK, 400, family="Lilita One")
    text(60, 100, "Concept only. 14 m span × 18.3 m on a 40 ft and a 20 ft container a side. Court along the length, a hoop at each end wall.", 16, MUTED)
    S0, S = S, 38
    ox, oy = 790, 205
    plan_b(ox, oy, length=3 * L20, cl=16.0, units=MID_UNITS)
    # public entrance in the reception's front end, beside the roller door end
    ey = oy + 3 * L20 * S
    rect(ox + 0.74 * S, ey - 3, 0.9 * S, 6, "#16a34a")
    text(ox + 1.2 * S, ey + 18, "Entrance", 11, MUTED, 700, "middle")
    text(ox + (CW + 7.0) * S, oy - 58, "BACK WALL · FIRE EXIT", 12, MUTED, 700, "middle")
    text(ox + (CW + 7.0) * S, ey + 44, "ENTRANCE END · ROLLER DOOR", 12, MUTED, 700, "middle")
    S = S0
    rows = [
        ("Canopy (span × length)", "14.0 × 18.3 m"),
        ("Floor under the canopy", "256 m²"),
        ("Footprint, with containers", "18.9 × 18.3 m (345 m²)"),
        ("Main court", "16 × 12 m (192 m²)"),
        ("Court space per child, class of 30", "6.4 m²"),
        ("Height at the crown", "about 6.8 m (to confirm)"),
        ("Hoops", "2 portable, at the end walls"),
        ("Children's racket courts", "3, nets down the middle"),
        ("Containers", "2 × 40 ft + 2 × 20 ft stores"),
    ]
    ty = 170
    rect(60, ty - 26, 680, 38, NAVY)
    text(72, ty, "Key figures", 15, GOLD, 700)
    for i, (a, b) in enumerate(rows):
        y = ty + 40 + i * 38
        if i % 2:
            rect(60, y - 25, 680, 36, "#eef2f7")
        text(72, y, a, 14, INK, 700)
        text(390, y, b, 14, MUTED)
    my = 590
    text(60, my, "MARKINGS", 22, INK, 400, family="Lilita One")
    marks = [
        "Court 16 × 12 m, gold boundary and halfway line (also the dodgeball line).",
        "Keys 3.6 × 4.0 m, filled light grey, with a free-throw D as wide as the key.",
        "Rim 1.2 m in from each baseline, under the highest point of the roof.",
        "Three-point line: straight sides 0.9 m in from the sidelines, then a 5.5 m arc.",
        "No centre circle and no red line, to keep the floor clean.",
        "Pickleball / badminton: three children's courts in green, nets down the middle.",
    ]
    for i, t in enumerate(marks):
        text(72, my + 32 + i * 28, "· " + t, 14, INK)
    ny = 830
    text(60, ny, "LAYOUT", 22, INK, 400, family="Lilita One")
    notes = [
        "A 40 ft and a 20 ft each side; the two 20 ft equipment stores at the back.",
        "Reception 40 ft: check-in, accessible WC and a glazed viewing window.",
        "Courtside seating 40 ft: open to the court, with tiered benches.",
        "Roller door in the corner of the entrance end, clear of the hoop.",
        "Run-off at each end is about 1.15 m: hoop bases to be checked with the supplier.",
    ]
    for i, t in enumerate(notes):
        text(72, ny + 32 + i * 28, "· " + t, 14, INK)
    ly = 1040
    for i, (col, label) in enumerate([(GOLD, "Basketball and dodgeball"), (GREEN, "Pickleball / badminton"), (KEY, "Keys"), (NAVY, "Containers")]):
        x = 60 + i * 260
        rect(x, ly - 12, 26, 12, col)
        text(x + 34, ly, label, 13, INK, 700)
    text(60, 1080, "Concept only: markings illustrative, not to an official standard. All sizes to confirm with the canopy supplier and on site.", 12, MUTED)
    out.append("</svg>")
    return "\n".join(out)


def sheet_mid():
    """Second sheet: the middle option (a 40 ft and a 20 ft container a side) with all three options compared."""
    out.clear()
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    rect(0, 0, W, H, "#f8fafc")
    text(60, 70, "HERO DOME · MIDDLE OPTION", 40, INK, 400, family="Lilita One")
    text(60, 100, "Concept only. 14 m span × 18.3 m, a 40 ft and a 20 ft container each side. Court along the length; hoops at the end walls, under the high point.", 16, MUTED)
    plan_b(860, 250, length=3 * L20, cl=16.0, units=MID_UNITS)
    rows = [
        ("", "A · current", "C · middle", "B · longer"),
        ("Canopy (span × length)", "17.0 × 12.2 m", "14.0 × 18.3 m", "14.0 × 24.4 m"),
        ("Floor under the canopy", "207 m²", "256 m²", "341 m²"),
        ("Footprint, with containers", "21.9 × 12.2 m", "18.9 × 18.3 m", "18.9 × 24.4 m"),
        ("Footprint area", "267 m²", "345 m²", "461 m²"),
        ("Main court", "14.8 × 10 m", "16 × 12 m", "21 × 12 m"),
        ("Court area", "148 m²", "192 m²", "252 m²"),
        ("Court space per child, class of 30", "4.9 m²", "6.4 m²", "8.4 m²"),
        ("Hoops", "Sides, lower roof", "Ends, highest roof", "Ends, highest roof"),
        ("Children's racket courts", "3", "3", "4"),
        ("Containers", "1 × 40 ft + 2 × 20 ft", "2 × 40 ft + 2 × 20 ft", "4 × 40 ft"),
    ]
    ty = 200
    for i, r in enumerate(rows):
        y = ty + i * 40
        if i == 0:
            rect(60, y - 26, 740, 38, NAVY)
        elif i % 2 == 0:
            rect(60, y - 26, 740, 38, "#eef2f7")
        for j, (x, t) in enumerate(zip((72, 340, 490, 645), r)):
            if i == 0:
                text(x, y, t, 15, GOLD, 700)
            else:
                text(x, y, t, 14, INK if j == 0 else MUTED, 700 if j in (0, 2) else 400)
    notes = [
        "Middle option: about 30% more court than now, at less cost than the longer option.",
        "Containers: a 40 ft and a 20 ft each side, stores at the back (Jamie, 9 Dec 2026).",
        "Roller door in a corner of the end wall, clear of the hoop.",
        "Run-off at the court ends is about 1.15 m: check the hoop bases fit.",
    ]
    for i, t in enumerate(notes):
        text(72, 690 + i * 30, "· " + t, 15, INK)
    ly = 1000
    for i, (col, label) in enumerate([(GOLD, "Basketball (halfway line also for dodgeball)"), (GREEN, "Pickleball / badminton"), (KEY, "Keys")]):
        x = 60 + i * 380
        rect(x, ly - 12, 26, 12, col)
        text(x + 34, ly, label, 13, INK, 700)
    text(60, 1050, "Concept only: court markings illustrative, not to an official standard. All sizes to confirm with the canopy supplier and on site.", 12, MUTED)
    out.append("</svg>")
    return "\n".join(out)


W, H = 1587, 1123
out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
out.append('<style>@font-face{font-family:"Lilita One";src:url("LilitaOne-Regular.ttf")}</style>')
rect(0, 0, W, H, "#f8fafc")
text(60, 70, "HERO DOME · SIZE OPTIONS", 40, INK, 400, family="Lilita One")
text(60, 100, "Concept only, same scale (1 m = 26 px). Current plan beside a longer option that fits a 30-child PE class.", 16, MUTED)

# plan A (top left), plan B (right)
text(60, 160, "A · CURRENT PLAN", 24, INK, 400, family="Lilita One")
text(60, 184, "17 m span × 12.2 m. Court across the span; side hoops near the containers.", 14, MUTED)
plan_a(76, 250)
text(700, 160, "B · LONGER OPTION", 24, INK, 400, family="Lilita One")
text(700, 184, "14 m span × 24.4 m. Court along the length; hoops at the end walls, under the high point.", 14, MUTED)
plan_b(716, 260)

# comparison table under plan A
rows = [
    ("", "A · current", "B · longer"),
    ("Canopy (span × length)", "17.0 × 12.2 m", "14.0 × 24.4 m"),
    ("Floor under the canopy", "207 m²", "341 m²"),
    ("Footprint, with containers", "21.9 × 12.2 m (267 m²)", "18.9 × 24.4 m (461 m²)"),
    ("Main court", "14.8 × 10 m (148 m²)", "21 × 12 m (252 m²)"),
    ("Court space per child, class of 30", "4.9 m²", "8.4 m²"),
    ("Hoops", "Sides, lower roof", "Ends, highest roof"),
    ("Children's racket courts", "3", "4"),
    ("Containers", "1 × 40 ft + 2 × 20 ft", "4 × 40 ft"),
]
ty = 690
for i, (a, b, c) in enumerate(rows):
    y = ty + i * 34
    if i == 0:
        rect(60, y - 22, 580, 32, NAVY)
        text(70, y, a, 14, WHITE, 700)
        text(318, y, b, 14, GOLD, 700)
        text(495, y, c, 14, GOLD, 700)
    else:
        if i % 2 == 0:
            rect(60, y - 22, 580, 32, "#eef2f7")
        text(70, y, a, 13, INK, 700)
        text(318, y, b, 13, MUTED)
        text(495, y, c, 13, MUTED)

# legend
ly = 1030
for i, (col, label) in enumerate([(GOLD, "Basketball"), (RED, "Dodgeball halfway"), (GREEN, "Pickleball / badminton"), (KEY, "Keys")]):
    x = 60 + i * 230
    rect(x, ly - 12, 26, 12, col)
    text(x + 34, ly, label, 13, INK, 700)
text(60, 1070, "Concept only: court markings illustrative, not to an official standard. All sizes to confirm with the canopy supplier and on site.", 12, MUTED)
out.append("</svg>")

dest = Path(sys.argv[1] if len(sys.argv) > 1 else "renders/floor")
dest.mkdir(parents=True, exist_ok=True)
f = dest / "Hero Dome size options.svg"
f.write_text("\n".join(out))
print(f)
f2 = dest / "Hero Dome size options - middle.svg"
f2.write_text(sheet_mid())
print(f2)
f3 = dest / "Hero Dome floor plan - medium.svg"
f3.write_text(sheet_plan())
print(f3)
