# The +Z face (Z = T, chamfered edge) is the BOTTOM of the printed lid. Z = 0 is
# the TOP, and the fan collar rises from it toward -Z.
import math
import os
import FreeCAD as App
import Part
import Sketcher

L        = 200.2
W        = 125.8
R        = 7.417
T        = 1.5
HOLE_D   = 2.2
HOLES = [
    (5.402,   4.902), (68.502,  4.902), (131.752, 4.902), (194.802, 4.902),
    (5.402, 120.902), (194.802, 120.902), (100.102, 120.952),
]
SCREW_CSK   = 0.9
TOP_CHAMFER = 0.5

CPU_POCKET_L  = 40.5
CPU_POCKET_W  = 40.5
CPU_POCKET_R  = 2.25
CPU_POCKET_CX = 85.75
CPU_POCKET_CY = 70.0

WALL_H = 10.0 + 20.0 - 3.6
WALL_T = 4.0

FAN_SIZE   = 40.0
SLOT_INSET = 8.5
SLOT_W     = 5.0
SLOT_DEPTH = WALL_H / 2.0
SLOT_R     = 1.5
EDGE_R     = 0.5

WIN_H     = WALL_H - 20.0
WINDOWS   = [(-16.0, -11.0, 2.0), (-7.0, 7.0, 3.0), (11.0, 16.0, 2.0)]

FLARE     = 1.0
LID_RIB_W = 2.0
LID_RIB_H = 3.0
LID_RIB_X = CPU_POCKET_L / 2.0 + WALL_T / 2.0
LID_RIB_PITCH = 28.0
LID_RIB_CHAM = 0.5

BUT_OUT  = 8.0
BUT_UP   = 12.0
BUT_W    = 4.0
BUT_POS  = [-18.0, -9.0, 9.0, 18.0]
BUT_CHAM = 0.6

BOSS_POS    = 23.0
BOSS_R      = 4.5
INSERT_HOLE = 4.0
INSERT_DEEP = 7.0

COVER_LIFT = 12.0
FAN_PROUD  = 2.5
PLATE_T    = 2.0
CLEAR_D    = 3.4
HEAD_D     = 6.5
GRILLE_D   = 38.0

ADD_LOGO    = True
LOGO_CX     = 158.5
LOGO_CY     = 63.0
LOGO_W      = 82.0
LOGO_ROT    = 135.0
LOGO_BORDER = 1.2
LOGO_CHAM   = 0.4
HEX_FLAT    = 3.2
HEX_WALL    = 0.9
LOGO_PATH   = [(16, 102), (16, 38), (80, 102), (80, 38), (144, 102), (144, 38),
               (208, 102), (208, 38), (272, 38)]
LOGO_STROKE = 32.0
LID_RIB_END = 9.0

doc = App.newDocument("TopCoverNH")
body = doc.addObject("PartDesign::Body", "Body")
V = App.Vector
Z = V(0, 0, 1)

xy = None
for f in body.Origin.OriginFeatures:
    if "XY" in f.Label or "XY" in f.Name:
        xy = f
        break


def new_sketch(name, zoff=0.0):
    sk = doc.addObject("Sketcher::SketchObject", name)
    body.addObject(sk)
    if xy is not None:
        sk.AttachmentSupport = [(xy, "")]
        sk.MapMode = "FlatFace"
        if zoff:
            pl = App.Placement()
            pl.Base = V(0, 0, zoff)
            sk.AttachmentOffset = pl
    return sk


def add_rounded_rect(sk, x0, y0, x1, y1, r):
    i0 = sk.GeometryCount
    segs = [
        ("line", V(x0 + r, y0, 0),     V(x1 - r, y0, 0)),
        ("arc",  V(x1 - r, y0 + r, 0), -math.pi / 2, 0.0),
        ("line", V(x1, y0 + r, 0),     V(x1, y1 - r, 0)),
        ("arc",  V(x1 - r, y1 - r, 0), 0.0, math.pi / 2),
        ("line", V(x1 - r, y1, 0),     V(x0 + r, y1, 0)),
        ("arc",  V(x0 + r, y1 - r, 0), math.pi / 2, math.pi),
        ("line", V(x0, y1 - r, 0),     V(x0, y0 + r, 0)),
        ("arc",  V(x0 + r, y0 + r, 0), math.pi, 3 * math.pi / 2),
    ]
    for s in segs:
        if s[0] == "line":
            sk.addGeometry(Part.LineSegment(s[1], s[2]), False)
        else:
            _, c, a0, a1 = s
            sk.addGeometry(Part.ArcOfCircle(Part.Circle(c, Z, r), a0, a1), False)
    for k in range(8):
        sk.addConstraint(Sketcher.Constraint("Coincident", i0 + k, 2, i0 + (k + 1) % 8, 1))


def add_rect(sk, x0, y0, x1, y1):
    i0 = sk.GeometryCount
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k in range(4):
        a, b = pts[k], pts[(k + 1) % 4]
        sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
    for k in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", i0 + k, 2, i0 + (k + 1) % 4, 1))


def add_circles(sk, pts, dia):
    for (x, y) in pts:
        sk.addGeometry(Part.Circle(V(x, y, 0), Z, dia / 2.0), False)


def pad(sketch, length, name, reversed=False):
    p = doc.addObject("PartDesign::Pad", name)
    p.Profile = sketch
    p.Length = length
    p.Reversed = reversed
    body.addObject(p)
    doc.recompute()
    return p


def pocket(sketch, length, name, reversed=False):
    p = doc.addObject("PartDesign::Pocket", name)
    p.Profile = sketch
    p.Length = length
    p.Reversed = reversed
    body.addObject(p)
    doc.recompute()
    return p


def countersink_holes(tip, name, zlvl, hole_dia, depth):
    names = []
    for i, e in enumerate(tip.Shape.Edges):
        bb = e.BoundBox
        if abs(bb.ZMin - zlvl) < 1e-6 and abs(bb.ZMax - zlvl) < 1e-6:
            if abs(bb.XLength - hole_dia) < 0.05 and abs(bb.YLength - hole_dia) < 0.05:
                names.append("Edge%d" % (i + 1))
    if len(names) != len(HOLES):
        raise RuntimeError("%s: expected %d hole rims, found %d" % (name, len(HOLES), len(names)))
    c = doc.addObject("PartDesign::Chamfer", name)
    c.Base = (tip, names)
    c.Size = depth
    body.addObject(c)
    doc.recompute()
    return c


def fillet(tip, name, radius, want):
    names = ["Edge%d" % (i + 1) for i, e in enumerate(tip.Shape.Edges) if want(e)]
    if not names:
        raise RuntimeError("%s: no matching edges" % name)
    f = doc.addObject("PartDesign::Fillet", name)
    f.Base = (tip, names)
    f.Radius = radius
    body.addObject(f)
    doc.recompute()
    if not f.Shape.isValid() or "Invalid" in f.State:
        raise RuntimeError("%s: fillet failed, try a smaller radius" % name)
    return f


def add_windows(sk, centre):
    for x0, x1, ch in WINDOWS:
        x0, x1 = centre + x0, centre + x1
        pts = [(x0, 0.0), (x1, 0.0), (x1, -(WIN_H - ch)), (x1 - ch, -WIN_H),
               (x0 + ch, -WIN_H), (x0, -(WIN_H - ch))]
        i0 = sk.GeometryCount
        for k in range(6):
            a, b = pts[k], pts[(k + 1) % 6]
            sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
        for k in range(6):
            sk.addConstraint(Sketcher.Constraint("Coincident", i0 + k, 2, i0 + (k + 1) % 6, 1))


def wall_sketch(name, plane, offset):
    sk = doc.addObject("Sketcher::SketchObject", name)
    body.addObject(sk)
    ref = [f for f in body.Origin.OriginFeatures if plane in f.Name][0]
    sk.AttachmentSupport = [(ref, "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(V(0, 0, offset), App.Rotation())
    return sk


def chamfer_at(tip, name, zlvl, size, min_diag=5.0):
    names = []
    for i, e in enumerate(tip.Shape.Edges):
        bb = e.BoundBox
        if abs(bb.ZMin - zlvl) < 1e-6 and abs(bb.ZMax - zlvl) < 1e-6:
            if math.hypot(bb.XLength, bb.YLength) > min_diag:
                names.append("Edge%d" % (i + 1))
    if not names:
        App.Console.PrintWarning("%s: no matching edges, skipped.\n" % name)
        return tip
    try:
        c = doc.addObject("PartDesign::Chamfer", name)
        c.Base = (tip, names)
        c.Size = size
        body.addObject(c)
        doc.recompute()
        return c
    except Exception as ex:
        App.Console.PrintWarning(
            "%s failed (%s) - lower the size or chamfer by hand.\n" % (name, str(ex)[:60]))
        return tip


out = new_sketch("Sketch_Outline")
add_rounded_rect(out, 0, 0, L, W, R)
doc.recompute()
tip = pad(out, T, "Plate")

hs = new_sketch("Sketch_Holes")
add_circles(hs, HOLES, HOLE_D)
doc.recompute()
tip = pocket(hs, T + 1.0, "ScrewHoles", reversed=True)

tip = chamfer_at(tip, "TopChamfer", T, TOP_CHAMFER)
tip = countersink_holes(tip, "ScrewCountersinks", 0.0, HOLE_D, SCREW_CSK)

cx0, cx1 = CPU_POCKET_CX - CPU_POCKET_L / 2.0, CPU_POCKET_CX + CPU_POCKET_L / 2.0
cy0, cy1 = CPU_POCKET_CY - CPU_POCKET_W / 2.0, CPU_POCKET_CY + CPU_POCKET_W / 2.0
cpu_sk = new_sketch("Sketch_CPUPocket")
add_rounded_rect(cpu_sk, cx0, cy0, cx1, cy1, CPU_POCKET_R)
doc.recompute()
tip = pocket(cpu_sk, T + 1.0, "CPUPocket", reversed=True)

wall_sk = new_sketch("Sketch_FanWalls")
add_rounded_rect(wall_sk, cx0, cy0, cx1, cy1, CPU_POCKET_R)
add_rounded_rect(wall_sk, cx0 - WALL_T, cy0 - WALL_T, cx1 + WALL_T, cy1 + WALL_T,
                 CPU_POCKET_R + WALL_T)
doc.recompute()
tip = pad(wall_sk, WALL_H, "FanWalls", reversed=True)

slot_sk = new_sketch("Sketch_CableSlots", zoff=-WALL_H)
# Compass, looking at the top face: north is +Y, so east is -X and west is +X.
a1 = FAN_SIZE / 2.0 - SLOT_INSET
a0 = a1 - SLOT_W
r0 = CPU_POCKET_L / 2.0 - 1.0
r1 = CPU_POCKET_L / 2.0 + WALL_T + 1.0
cx, cy = CPU_POCKET_CX, CPU_POCKET_CY
add_rect(slot_sk, cx + a0, cy + r0, cx + a1, cy + r1)
add_rect(slot_sk, cx - r1, cy + a0, cx - r0, cy + a1)
add_rect(slot_sk, cx - a1, cy - r1, cx - a0, cy - r0)
add_rect(slot_sk, cx + r0, cy - a1, cx + r1, cy - a0)
doc.recompute()
tip = pocket(slot_sk, SLOT_DEPTH, "CableSlots", reversed=True)

reach = CPU_POCKET_L / 2.0 + WALL_T + 5.0
# The XZ plane's normal is -Y and the YZ plane's is +X, hence the signs and
# the opposite 'reversed' flags. In both sketches, sketch y is global Z.
ns_sk = wall_sketch("Sketch_WindowsNS", "XZ_Plane", -(cy + reach))
add_windows(ns_sk, cx)
doc.recompute()
tip = pocket(ns_sk, 2 * reach, "WindowsNS", reversed=True)
ew_sk = wall_sketch("Sketch_WindowsEW", "YZ_Plane", cx + reach)
add_windows(ew_sk, cy)
doc.recompute()
tip = pocket(ew_sk, 2 * reach, "WindowsEW", reversed=False)

def wall_offset(p):
    qx = abs(p.x - cx) - (CPU_POCKET_L / 2.0 - CPU_POCKET_R)
    qy = abs(p.y - cy) - (CPU_POCKET_W / 2.0 - CPU_POCKET_R)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - CPU_POCKET_R


def is_collar_base(e):
    bb = e.BoundBox
    if abs(bb.ZMin) > 1e-6 or abs(bb.ZMax) > 1e-6:
        return False
    d = wall_offset(e.valueAt((e.FirstParameter + e.LastParameter) / 2.0))
    return 1e-3 < d < WALL_T + 1e-3


flare_names = ["Edge%d" % (i + 1) for i, e in enumerate(tip.Shape.Edges) if is_collar_base(e)]
flare = doc.addObject("PartDesign::Chamfer", "CollarFlare")
flare.Base = (tip, flare_names)
flare.Size = FLARE
body.addObject(flare)
doc.recompute()
if not flare.Shape.isValid() or "Invalid" in flare.State:
    raise RuntimeError("CollarFlare: chamfer failed, try a smaller FLARE")
tip = flare

rib_sk = new_sketch("Sketch_LidRibs")
for x in (cx - LID_RIB_X, cx + LID_RIB_X):
    for y0, y1 in ((LID_RIB_END, cy - 20.0), (cy + 20.0, W - LID_RIB_END)):
        add_rect(rib_sk, x - LID_RIB_W / 2.0, y0, x + LID_RIB_W / 2.0, y1)
for start, step in ((cx - LID_RIB_X, -LID_RIB_PITCH), (cx + LID_RIB_X, LID_RIB_PITCH)):
    x = start + step
    while LID_RIB_END - 2.0 < x < L - LID_RIB_END + 2.0:
        add_rect(rib_sk, x - LID_RIB_W / 2.0, LID_RIB_END, x + LID_RIB_W / 2.0, W - LID_RIB_END)
        x += step
doc.recompute()
tip = pad(rib_sk, LID_RIB_H, "LidRibs", reversed=True)


def is_rib_top(e):
    bb = e.BoundBox
    if abs(bb.ZMin + LID_RIB_H) > 1e-6 or abs(bb.ZMax + LID_RIB_H) > 1e-6:
        return False
    return wall_offset(e.valueAt((e.FirstParameter + e.LastParameter) / 2.0)) > WALL_T + 1e-3


rib_names = ["Edge%d" % (i + 1) for i, e in enumerate(tip.Shape.Edges) if is_rib_top(e)]
cham = doc.addObject("PartDesign::Chamfer", "RibChamfer")
cham.Base = (tip, rib_names)
cham.Size = LID_RIB_CHAM
body.addObject(cham)
doc.recompute()
if not cham.Shape.isValid() or "Invalid" in cham.State:
    raise RuntimeError("RibChamfer: chamfer failed, try a smaller LID_RIB_CHAM")
tip = cham

def fuse_into(name, shape):
    feat = doc.addObject("Part::Feature", name + "Shape")
    feat.Shape = shape
    other = doc.addObject("PartDesign::Body", name + "Body")
    other.BaseFeature = feat
    doc.recompute()
    join = doc.addObject("PartDesign::Boolean", name)
    body.addObject(join)
    join.addObjects([other])
    join.Type = "Fuse"
    doc.recompute()
    if not join.Shape.isValid() or "Invalid" in join.State:
        raise RuntimeError("%s: fuse failed" % name)
    feat.Visibility = False
    other.Visibility = False
    return join


def stroke_outline(path, width):
    def side(pts, off):
        segs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            d = math.hypot(bx - ax, by - ay)
            nx, ny = -(by - ay) / d * off, (bx - ax) / d * off
            segs.append(((ax + nx, ay + ny), (bx - ax, by - ay)))
        out = [segs[0][0]]
        for (p, r), (q, t) in zip(segs, segs[1:]):
            k = ((q[0] - p[0]) * t[1] - (q[1] - p[1]) * t[0]) / (r[0] * t[1] - r[1] * t[0])
            out.append((p[0] + k * r[0], p[1] + k * r[1]))
        p, r = segs[-1]
        out.append((p[0] + r[0], p[1] + r[1]))
        return out
    return side(path, width / 2.0) + side(path, -width / 2.0)[::-1]


def polygon(pts, z):
    return Part.makePolygon([V(x, y, z) for x, y in pts + pts[:1]])


def logo_shape():
    raw = stroke_outline(LOGO_PATH, LOGO_STROKE)
    us, vs = [u for u, v in raw], [v for u, v in raw]
    k = LOGO_W / (max(us) - min(us))
    c, sn = math.cos(math.radians(LOGO_ROT)), math.sin(math.radians(LOGO_ROT))
    raw = [(c * u - sn * v, sn * u + c * v) for u, v in raw]
    us, vs = [u for u, v in raw], [v for u, v in raw]
    um, vm = (max(us) + min(us)) / 2.0, (max(vs) + min(vs)) / 2.0
    # Seen from the top face, screen right is -X and screen up is +Y.
    pts = [(LOGO_CX - k * (u - um), LOGO_CY - k * (v - vm)) for u, v in raw]
    face = Part.Face(polygon(pts, 0.0))
    slab = face.extrude(V(0, 0, -LID_RIB_H))
    top = [e for e in slab.Edges if abs(e.BoundBox.ZMax + LID_RIB_H) < 1e-6]
    slab = slab.makeChamfer(LOGO_CHAM, top)

    inner = face.makeOffset2D(-LOGO_BORDER, 2)
    clip = Part.Compound(inner.Faces).extrude(V(0, 0, -LID_RIB_H))

    def hexagon(x, y, flat, z):
        r = flat / math.sqrt(3.0)
        return polygon([(x + r * math.cos(math.pi / 3 * i), y + r * math.sin(math.pi / 3 * i))
                        for i in range(6)], z)

    cells = []
    pitch = HEX_FLAT + HEX_WALL
    dx = pitch * math.sqrt(3.0) / 2.0
    bb = face.BoundBox
    for col in range(int(bb.XLength / dx) + 2):
        for row in range(int(bb.YLength / pitch) + 2):
            x = bb.XMin + col * dx
            y = bb.YMin + row * pitch + (col % 2) * pitch / 2.0
            zc = -LID_RIB_H + LOGO_CHAM
            low = Part.Face(hexagon(x, y, HEX_FLAT, 0.0)).extrude(V(0, 0, zc))
            mouth = Part.makeLoft([hexagon(x, y, HEX_FLAT, zc),
                                   hexagon(x, y, HEX_FLAT + 2 * LOGO_CHAM, -LID_RIB_H)],
                                  True, True)
            cell = low.fuse(mouth).common(clip)
            if cell.Volume > 3.0:
                cells.extend(cell.Solids)
    return pts, slab.cut(Part.Compound(cells))


if ADD_LOGO:
    logo_pts, logo = logo_shape()
    clr = new_sketch("Sketch_LogoClear", zoff=-LID_RIB_H)
    for i in range(len(logo_pts)):
        a, b = logo_pts[i], logo_pts[(i + 1) % len(logo_pts)]
        clr.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
    doc.recompute()
    tip = pocket(clr, LID_RIB_H, "LogoClear", reversed=True)
    tip = fuse_into("Logo", logo)

def buttress(pos):
    face_y = cy + CPU_POCKET_W / 2.0 + WALL_T
    x = cx + pos - BUT_W / 2.0
    y_in = face_y - 2.0
    pts = [V(x, y_in, 0), V(x, face_y + BUT_OUT, 0), V(x, face_y, -BUT_UP), V(x, y_in, -BUT_UP)]
    solid = Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(BUT_W, 0, 0))
    slopes = [e for e in solid.Edges
              if e.BoundBox.XLength < 1e-6 and e.BoundBox.YLength > 1 and e.BoundBox.ZLength > 1]
    return solid.makeChamfer(BUT_CHAM, slopes)


parts = []
for turn in (0, 90, 180, 270):
    for pos in BUT_POS:
        b = buttress(pos)
        b.rotate(V(cx, cy, 0), Z, turn)
        parts.append(b)
tip = fuse_into("Buttresses", Part.Compound(parts))

def is_slot_corner(e):
    bb = e.BoundBox
    return (abs(e.Length - WALL_T) < 1e-4 and bb.ZLength < 1e-6
            and (abs(bb.ZMin + WALL_H) < 1e-4 or abs(bb.ZMin + WALL_H - SLOT_DEPTH) < 1e-4))


def is_wall_edge(e):
    if e.BoundBox.ZMax > -WALL_H + SLOT_DEPTH + 1e-4:
        return False
    d = wall_offset(e.valueAt((e.FirstParameter + e.LastParameter) / 2.0))
    return abs(d) < 1e-3 or abs(d - WALL_T) < 1e-3


tip = fillet(tip, "SlotCorners", SLOT_R, is_slot_corner)
tip = fillet(tip, "WallEdges", EDGE_R, is_wall_edge)

# Bosses go on after the fillets, to keep the fillet edge selection simple.
corners = [(cx + i * BOSS_POS, cy + j * BOSS_POS) for i in (-1, 1) for j in (-1, 1)]
tip = fuse_into("CoverBosses", Part.Compound(
    [Part.makeCylinder(BOSS_R, WALL_H, V(x, y, 0), V(0, 0, -1)) for x, y in corners]))
pilot_sk = new_sketch("Sketch_InsertHoles", zoff=-WALL_H)
add_circles(pilot_sk, corners, INSERT_HOLE)
doc.recompute()
tip = pocket(pilot_sk, INSERT_DEEP, "InsertHoles", reversed=True)

body.Tip = tip
doc.recompute()
def rounded_square(half, r, z, h):
    box = Part.makeBox(2 * half, 2 * half, h, V(-half, -half, z))
    edges = [e for e in box.Edges if abs(e.BoundBox.ZLength - h) < 1e-6]
    return box.makeFillet(r, edges)


def cover_body():
    total = PLATE_T + FAN_PROUD
    half = CPU_POCKET_L / 2.0 + WALL_T
    body = rounded_square(half, CPU_POCKET_R + WALL_T, 0, total)
    corners = [(i * BOSS_POS, j * BOSS_POS) for i in (-1, 1) for j in (-1, 1)]
    body = body.fuse([Part.makeCylinder(BOSS_R, total, V(x, y, 0)) for x, y in corners])
    body = body.cut(rounded_square(CPU_POCKET_L / 2.0, CPU_POCKET_R, PLATE_T, FAN_PROUD + 1))
    for x, y in corners:
        body = body.cut(Part.makeCylinder(CLEAR_D / 2.0, total + 2, V(x, y, -1)))
        body = body.cut(Part.makeCone(HEAD_D / 2.0, CLEAR_D / 2.0, (HEAD_D - CLEAR_D) / 2.0,
                                      V(x, y, 0)))
    return body.removeSplitter()


def disc(r):
    return Part.makeCylinder(r, PLATE_T, V(0, 0, 0))


def zigzags(pitch=6.0, rib=1.3):
    step = 9.0
    path = []
    u = -4 * step
    while u <= 4 * step:
        path += [(u, -step / 2.0), (u, step / 2.0)]
        u += step
    bars = []
    for k in range(-5, 6):
        y0 = k * pitch
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            d = math.hypot(bx - ax, by - ay)
            nx, ny = -(by - ay) / d * rib / 2.0, (bx - ax) / d * rib / 2.0
            pts = [V(ax + nx, ay + y0 + ny, 0), V(bx + nx, by + y0 + ny, 0),
                   V(bx - nx, by + y0 - ny, 0), V(ax - nx, ay + y0 - ny, 0)]
            bars.append(Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0, 0, PLATE_T)))
        for x, y in path:
            bars.append(Part.makeCylinder(rib / 2.0, PLATE_T, V(x, y + y0, 0)))
    return disc(GRILLE_D / 2.0).cut(Part.Compound(bars))


def at_corners(shape):
    parts = []
    for i in (-1, 1):
        for j in (-1, 1):
            c = shape.copy()
            c.translate(V(i * BOSS_POS, j * BOSS_POS, 0))
            parts.append(c)
    return Part.Compound(parts)


def vendor_part(filename, turn_x, fallback):
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        part = Part.read(os.path.join(here, filename))
        part.rotate(V(0, 0, 0), V(1, 0, 0), turn_x)
        part.translate(V(0, 0, -part.optimalBoundingBox(False).ZMin))
        return part
    except Exception:
        App.Console.PrintMessage("%s not found next to the script, plain shape shown.\n" % filename)
        return fallback


def mock_screws():
    head = Part.makeCone(3.0, 1.5, 1.5, V(0, 0, 0))
    plain = head.fuse(Part.makeCylinder(1.5, 6.5, V(0, 0, 1.5)))
    return at_corners(vendor_part("92125A128.step", 180, plain))


def mock_inserts():
    ring = Part.makeCylinder(4.72 / 2.0, 5.74).cut(Part.makeCylinder(1.5, 5.74))
    return at_corners(vendor_part("94459A140.step", -90, ring))


def show(name, shape, z):
    obj = doc.addObject("Part::Feature", name)
    shape = shape.copy()
    shape.translate(V(cx, cy, z))
    obj.Shape = shape
    return obj


seat = -WALL_H - FAN_PROUD - PLATE_T
cover = show("FanCover", cover_body().cut(zigzags()), seat - COVER_LIFT)
screws = show("ScrewsMock", mock_screws(), seat + 0.1 - 2 * COVER_LIFT)
show("InsertsMock", mock_inserts(), -WALL_H)

try:
    here = os.path.dirname(os.path.abspath(__file__))
    model = os.path.join(here, "NF-A4x20_Public-CAD.brep")
    # Converting the STEP file segfaults OpenCASCADE 7.9 on aarch64.
    if not os.path.exists(model):
        model = os.path.join(here, "NF-A4x20_Public-CAD.stp")
    fan = Part.read(model)
    fan.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    # The STEP origin is not on a fan face, so place it by its bounding box.
    top = min(so.BoundBox.ZMin for so in fan.Solids)
    show("FanMock", fan, -WALL_H - FAN_PROUD - top)
except Exception:
    App.Console.PrintMessage("Fan model not found next to the script, so it is not shown.\n")
doc.recompute()

try:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.activeDocument().activeView().fitAll()
except Exception:
    pass

App.Console.PrintMessage(
    "\nTop cover (NF-A4x20) built: %.1f x %.1f x %.1f mm lid.\n"
    "  CPU pocket: %.1f x %.1f mm (r%.2f) at (%.2f, %.2f)\n"
    % (L, W, T, CPU_POCKET_L, CPU_POCKET_W, CPU_POCKET_R, CPU_POCKET_CX, CPU_POCKET_CY))
