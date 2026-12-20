# MNT Pocket Reform mods

FreeCAD scripts for Pocket Reform covers.

| File | What it makes |
|---|---|
| `pocket-top-cover.FCMacro` | Plain top cover |
| `pocket-top-cover-nh-l9.FCMacro` | Top cover for a Noctua NH-L9i cooler. See [the notes](docs/pocket-top-cover-nh-l9.md) |
| `pocket-top-cover-nf-a4x20.py` | Top cover for a Noctua NF-A4x20 fan. See [the notes](docs/pocket-top-cover-nf-a4x20.md) |
| `nh-l9-fan-grille-usb-hub.FCMacro` | Fan grille and USB hub cradle for the same cooler. See [the notes](docs/nh-l9-fan-grille-usb-hub.md) |
| `pocket-bottom-cover.FCMacro` | Plain bottom cover |
| `pocket-bottom-cover-heft.FCMacro` | Bottom cover with a weighted base |

The NH-L9 parts are serious overkill. I made them only because I happen to have
one of these units.

## Boards

| Folder | What it is |
|---|---|
| `display-back-arch-logo/` | MNT's display back plate (`pref-display-back-d7-gold`) with an Arch logo added. A 36 mm strip on each side has no copper pour, for Wi-Fi antennas. Includes the KiCad project and the logo image |

## Copying the fan cover script

Run `./copy_macros.sh` to copy the `.py` script and its 3D models to your
FreeCAD Macro folder.

The terms for Noctua's fan model are in [NOCTUA-README.txt](NOCTUA-README.txt).
See [LICENSE](LICENSE) for the license.
