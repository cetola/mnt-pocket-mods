# Fan grille and USB hub cradle for the Noctua NH-L9i

A FreeCAD macro that makes two parts in one document, for the 92 mm fan of a
Noctua NH-L9i. This is serious overkill for this board. It exists only because I
happen to have one of these units.

The lid for the same cooler is a separate macro. See
[its notes](pocket-top-cover-nh-l9.md).

| Body | What it is |
|---|---|
| `Shroud` | Fan grille with four short posts |
| `UsbClip` | Snap-in cradle for a USB hub, with a tab for zip-tying cables |

## Status

**Do not print or assemble without checking these.**

- **The screw holes do not line up.** The cradle's two holes are moved
  `CLIP_HOLE_OUTWARD` toward its open edge, away from the grille's fan screws.
  The two parts cannot share screws. How the cradle attaches is not decided.
  Setting it to 0 lines them up again. The value is 4 mm. The original notes
  said 3 mm, so check which you want.
- **The screws are probably too short.** The grille alone stacks 3.0 mm. The
  cradle adds a 6 mm base under the screw heads. The length of the screws now on
  the grille was never recorded.
- **The snap fit is untested.** Only the far rail has a lip. The lip and two end
  walls may not hold the hub down. The 6 mm rail may be too stiff to snap over.
  If it is, thin the rail or the lip near the lip first.

## Not checked against real parts

- The cradle uses the two fan screws on the +Y side. That choice was arbitrary.
- The hub is 107.4 x 31.2 x 9.9 mm. Its long side runs parallel to the screws,
  which are 82.5 mm apart. Its width points away from the fan.
- The cable notches are 5 mm wide, for a 4.5 mm cable leaving the middle of each
  short end. They cut the full height of the end walls, since the height of the
  cable exit is not known.
- The zip-tie slots are sized for a common tie, not a particular one.

## History

The grille is the same as the earlier `v2` version, without its four corner cable
hooks.

The cradle started as a clip with a channel, rail, lip and C-shaped loop. Then:

| Version | Change |
|---|---|
| 3.0 | A flat platform with zip ties over the hub. An exact fit was not needed |
| 3.1 | A snap-in cradle, so the hub needs no ties. Heavier walls. The cable tab moved to the middle |
| 3.2 | Removed the near rail and lip, which blocked the hub's USB ports. Added the cable notches |
| 3.3 | Moved the cradle's screw holes toward the open edge |

## Model notes

- The platform and the screw bosses are separate pads. Drawing their crossing
  outlines in one sketch gave an invalid solid, even though FreeCAD reported it
  as valid.
- The lip chamfer lets the hub push the rail outward instead of catching on a
  square corner. The macro finds that edge by its position, because several
  edges share the same bounding box.
- The grille holes skip the area around each screw post.

## Parameters

All are at the top of the macro. Units are mm.

| Name | Meaning |
|---|---|
| `FAN_SIZE`, `FAN_CORNER` | Grille plate width and corner radius |
| `SCREW_DX`, `SCREW_DY`, `SCREW_D` | Fan screw position from the centre and hole diameter |
| `POST_D`, `STANDOFF` | Screw post diameter and height |
| `GRID_T`, `CHAMFER` | Grille thickness and edge chamfer |
| `HOLE_D`, `PITCH`, `GRID_AREA_R` | Airflow hole diameter, spacing and area radius |
| `HUB_L`, `HUB_W`, `HUB_H` | Hub size. `HUB_H` is only for reference |
| `PLATFORM_MARGIN`, `PLATFORM_T` | Base border around the cradle and base thickness |
| `BOSS_D` | Screw boss diameter |
| `HUB_CLEAR_SIDE` | Gap on each side of the hub |
| `RAIL_T`, `RAIL_H` | Rail thickness and height |
| `END_WALL_T` | End wall thickness |
| `LIP_DEPTH`, `LIP_T`, `LIP_CHAMFER` | Lip overhang, thickness and lead-in chamfer |
| `BASE_CHAMFER` | Bevel around the bottom of the base |
| `CABLE_GAP_W` | Cable notch width |
| `CTAB_LEN`, `CTAB_WIDTH`, `CTAB_OVERLAP` | Cable tab reach, width and overlap into the rail |
| `ZTIE_SLOT_LEN`, `ZTIE_SLOT_WID`, `CTAB_SLOT_GAP` | Zip-tie slot size and spacing |
| `CLIP_HOLE_OUTWARD` | How far the cradle's screw holes move toward the open edge |
