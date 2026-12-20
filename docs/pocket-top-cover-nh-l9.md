# Pocket Reform top cover for the Noctua NH-L9i

A FreeCAD macro that builds a lid for a Noctua NH-L9i cooler and its 92 mm fan.
This is serious overkill for this board. It exists only because I happen to have
one of these units.

It replaces the hand-edited `pocket-top-cover-v3-nh.FCStd` and starts from the
plain lid in `pocket-top-cover.FCMacro`.

## Status

**Do not print or order the screws yet.**

- **Screw length is not settled.** Every candidate screw is too long. See
  [Screws](#screws).
- **The vent pocket position is not checked** against the real board. It was
  carried over from the `v3-nh` file.
- Measure the real parts before printing. A wrong fan size in an early
  `nh-l9-fan-grille-usb-hub.FCMacro` went unnoticed until someone used calipers.

Test print history:

- 2026-07-20: lid, CPU pocket and vent pocket. It confirmed that the CPU pocket
  is 40.5 x 40.5 mm (an earlier guess was 42 x 40.5) and in the right place.
- 2026-07-21: the first print with ribs had them on the wrong face.

## Mounting

Remove the heatsink's spring arms. Its base then has four threaded M4 holes, on
the north and south sides of the CPU pocket. The screws go through the lid into
those holes. No inserts, posts or tall walls are needed. An earlier plan used
them to reach the fan's corner holes.

The heatsink flange is wider than the CPU pocket, so it rests on the lid around
the pocket. Two ribs sit under it on the +Z face, flush with the pocket edge.

Measured on the heatsink:

- Thread: M4-0.7, checked with a thread checker.
- Hole depth: 3.5 mm at most.
- Hole position: 4.5 mm out from the CPU pocket edge to the hole centre.
- Hole spacing: 22 mm between the two holes on one side. A separate "9 mm from
  the pocket edge" measurement agrees to within 0.25 mm.

The notes for the NF-A4x20 cover call the +Z face the bottom of the lid. The
original notes for this cover called it the top, outer face. Check which way the
lid goes before printing.

## Screws

The candidates are McMaster 90729A265, 266 and 267: 316 stainless, M4, hex drive,
flat head, 100 degrees, 1.6 mm head. The STEP files confirm the 100 degrees.

Lengths measured from the STEP files, head to tip:

| Screw | Length | Reach into the hole |
|---|---|---|
| 90729A265 | 6.226 mm | 4.48 mm |
| 90729A266 | 8.226 mm | 6.48 mm |
| 90729A267 | 10.226 mm | 8.48 mm |

The lid and rib are 1.75 mm thick and the hole is 3.5 mm deep. Even the shortest
screw bottoms out about 1 mm before its head sits flush. A screw about 4.75 mm
long, head included, would leave a 0.5 mm margin.

This assumes McMaster's length includes the head. Check a drawing or spec sheet.

The ribs were 1.5 mm. That held the flange off the thermal pad, so they are now
0.25 mm. The first screw choice, an M4 x 6 button head with no countersink, was
dropped at the same time.

## Countersink angle

`MOUNT_CSK_DEPTH` is the depth from the face down to where the cone meets the
hole. It is not the slant length.

`MOUNT_CSK_ANGLE = 50` gives a 100 degree countersink in this model. A simple
test part suggested that 40 would, but 40 gives 80 degrees here. The cause is not
known. If the hole size, rib shape or number of holes changes, measure the angle
again.

## Orientation

The screw holes are not symmetric: four along one long edge and three along the
other. The lid fits one way only.

The CPU and vent pocket positions were checked two ways against the `v3-nh`
file, and both agreed.

## Model

| Feature | What it is |
|---|---|
| `Plate` | The lid. It must fit the chassis |
| `ScrewHoles` | 7 chassis screw holes |
| `TopChamfer` | 0.5 mm edge chamfer |
| `CPUPocket` | Window for the heatsink base |
| `VentPocket` | Window for air and wires |
| `MountRibs` | 2 ribs beside the CPU pocket |
| `MountHoles` | 4 M4 clearance holes |
| `MountCountersink` | Countersinks for the flat head screws |

## Parameters

All are at the top of the macro. Units are mm unless noted.

| Name | Meaning |
|---|---|
| `L`, `W`, `R`, `T` | Lid length, width, corner radius and thickness. They must match the chassis |
| `HOLES`, `HOLE_D` | Chassis screw positions and hole diameter |
| `TOP_CHAMFER` | Lid edge chamfer |
| `CPU_POCKET_L`, `_W`, `_CX`, `_CY` | CPU pocket size and centre |
| `VENT_POCKET_L`, `_W`, `_R`, `_CX`, `_CY` | Vent pocket size, corner radius and centre |
| `ADD_MOUNTS` | Set to `False` to leave off the ribs and mounting holes |
| `MOUNT_HOLE_D` | M4 clearance hole diameter |
| `MOUNT_HOLE_OFFSET` | CPU pocket edge to hole centre |
| `MOUNT_HOLE_SPACING` | Between the two holes on one side |
| `MOUNT_RIB_ADD_T` | Rib height above the lid |
| `MOUNT_RIB_DEPTH` | How far a rib reaches from the pocket. More than `MOUNT_HOLE_OFFSET` |
| `MOUNT_RIB_MARGIN_X` | Rib length past the outer holes |
| `MOUNT_CSK_DEPTH`, `_ANGLE` | Countersink depth and FreeCAD chamfer angle |
| `MOUNT_CSK_INCLUDED_DEG` | The angle that results. Used only in the printed message |
