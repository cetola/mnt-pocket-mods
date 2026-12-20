# Pocket Reform top cover for the Noctua NF-A4x20

A FreeCAD script that builds a lid with a collar for a Noctua NF-A4x20 fan over
a single 20 x 20 x 10 mm heatsink, plus a separate grille cover. It is based on
`pocket-top-cover.FCMacro` and `pocket-top-cover-nh-l9.FCMacro`. Written for
FreeCAD 26.3.

## Parts

| Object | What it is | Printing |
|---|---|---|
| `Body` | Lid and fan collar | +Z face on the bed, collar up |
| `FanCover` | Zigzag grille | Exports ready to print, grille down |
| `ScrewsMock`, `InsertsMock`, `FanMock` | For looking at only | Do not print |

Select one part in the tree, then File > Export. Neither part needs supports.

## Files

Keep these beside the script. Without them it still runs, but shows plain shapes
or leaves the fan out.

| File | Source |
|---|---|
| `92125A128.step` | McMaster-Carr model of the screw |
| `94459A140.step` | McMaster-Carr model of the insert |
| `NF-A4x20_Public-CAD.stp` | Noctua's fan model |
| `NF-A4x20_Public-CAD.brep` | The same model, converted. The script loads it first, because converting the STEP file crashes OpenCASCADE 7.9 on aarch64 |

`copy_macros.sh` copies these and the script to the FreeCAD Macro folder.
It finds the folder for any version and asks before it copies. It only copies changed files and needs `rsync`. Use `-f` to copy
everything without it.

## Hardware

- 4 x M3 heat-set inserts, McMaster 94459A140: 4.72 mm over the knurls, 5.74 mm
  long, 3.91 mm lead-in. Needs a 4 mm hole in at least 6.5 mm of material.
- 4 x M3 x 8 flat head screws, 90 degrees, McMaster 92125A128: 6 mm head,
  1.7 mm tall.
- 7 x M2 x 5 countersunk screws for the lid.

## Orientation

- The **bottom** is the +Z face with the chamfered edge. It fits down into the
  laptop case. The NH-L9i version had its ribs there.
- The **top** is the Z = 0 face. The collar rises from it toward -Z.
- FreeCAD's "Top" view shows the bottom. Use "Bottom" to see the collar.
- Looking at the top face, **north** is the edge with 3 screw holes. That makes
  east -X and west +X.
- The screw holes are not symmetric, so the lid fits one way only.

## Design

### Lid

- 200.2 x 125.8 x 1.5 mm with 7.417 mm corners and a 0.5 mm chamfer.
- Seven 2.2 mm screw holes with 90 degree countersinks, 4.0 mm across, on the top
  face.
- A 40.5 x 40.5 mm fan opening with 2.25 mm corners, centred on the CPU. The fan
  is 40 x 40 mm with 2.0 mm corners. A print test confirmed the position.

### Collar

- 26.4 mm tall (10 mm heatsink + 20 mm fan - 3.6 mm below the lid) and 4 mm
  thick.
- One 5 mm cable slot per wall, so the fan goes in at any of four rotations.
  Each starts 8.5 mm from a fan corner and goes half way down. Slots sit at the
  west end of the north wall, the north end of the east wall, the east end of the
  south wall and the south end of the west wall.
- Slot corners and wall edges are rounded so wires see no sharp edges.
- Three exhaust windows per wall, below the fan. Their roofs are 45 degree
  corners and bridges of 10 mm or less.
- A 1 mm flare at the base and 16 triangular buttresses. An earlier print with
  2 x 1.5 mm legs snapped by hand.

### Ribs and logo

- Ribs 2 mm wide and 3 mm tall on the top face, 28 mm apart. There is none on the
  fan's centre line, where it would block the windows.
- A raised MNT Reform logo filled with honeycomb. Its centre line is in
  `LOGO_PATH`.

### Fan cover

- The fan stands 2.5 mm above the collar. The cover has a recess for that, so the
  grille rests on the fan and holds it down.
- 4.5 mm thick: a 2 mm grille and a 2.5 mm rim.

## Parameters

All are at the top of the script. Units are mm unless noted.

| Name | Meaning |
|---|---|
| `L`, `W`, `R`, `T` | Lid length, width, corner radius and thickness. They must match the chassis. |
| `HOLES`, `HOLE_D` | Chassis screw positions and hole diameter |
| `SCREW_CSK`, `TOP_CHAMFER` | Countersink depth and lid edge chamfer |
| `CPU_POCKET_L`, `_W`, `_R`, `_CX`, `_CY` | Fan opening size, corner radius and centre |
| `WALL_H`, `WALL_T` | Collar height and thickness |
| `FAN_SIZE` | Fan frame width |
| `SLOT_INSET`, `SLOT_W`, `SLOT_DEPTH` | Cable slot distance from the fan corner, width and depth |
| `SLOT_R`, `EDGE_R` | Slot corner radius and wall edge radius |
| `WIN_H`, `WINDOWS` | Window height, and each window as (start, end, roof corner) from the fan centre |
| `FLARE` | Chamfer at the collar base |
| `LID_RIB_W`, `_H`, `_X`, `_PITCH`, `_CHAM`, `_END` | Rib width, height, first line from fan centre, spacing, top chamfer and gap to the lid edge |
| `BUT_OUT`, `BUT_UP`, `BUT_W`, `BUT_POS`, `BUT_CHAM` | Buttress reach, height, thickness, positions and chamfer |
| `BOSS_POS`, `BOSS_R` | Insert boss position from the fan centre and radius |
| `INSERT_HOLE`, `INSERT_DEEP` | Insert hole diameter and depth. Drill it (No. 22) if it prints tight. |
| `COVER_LIFT` | How far the cover is shown above the collar. 0 is seated. |
| `FAN_PROUD` | How far the fan stands above the collar |
| `PLATE_T`, `GRILLE_D` | Grille thickness and open diameter |
| `CLEAR_D`, `HEAD_D` | Screw clearance hole and countersink diameter |
| `ADD_LOGO` | Set to `False` to leave the logo off |
| `LOGO_CX`, `_CY`, `_W`, `_ROT` | Logo centre, width and clockwise rotation in degrees |
| `LOGO_BORDER`, `LOGO_CHAM` | Outline width and chamfer |
| `HEX_FLAT`, `HEX_WALL` | Honeycomb cell size across the flats and wall width |
| `LOGO_PATH`, `LOGO_STROKE` | Logo centre line and stroke width in SVG units |

## To check

- Measure whether the 2.5 mm is to the fan frame or its corner pads. A deeper
  recess shortens the screw's reach by the same amount.
- Watch CPU temperature under load. PETG or ASA will take heat better than PLA.
