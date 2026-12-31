# Inspection rover: printed parts

Parametric bolt-on parts for a tracked crawlspace inspection robot on the Hiwonder full-metal
suspension chassis. The parts are Python code ([build123d](https://build123d.readthedocs.io)), and
every dimension lives in `params.py`.

> Many hardware dimensions are still placeholders. Print nothing that touches the STM32 board,
> servos or cameras until the matching values in [Still to measure](#still-to-measure) are confirmed.

## Build

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
make all        # out/<part>.step, out/<part>.stl, out/assembly.step, out/viewer.html
make check      # overlaps through the pan/tilt range, height, width, camera view, screw access
make measure    # list the values still to measure
```

- `out/<part>.stl` is already turned the right way up for printing.
- `out/<part>.step` and `out/assembly.step` (all parts and hardware stand-ins, named and in place)
  open in any CAD program.
- `out/viewer.html` opens in a browser (it loads three.js from the web). Drag the section arrow to
  move the cut and the half rings to tilt it. Double-click a part in the list to isolate it.

| File | What it holds |
| --- | --- |
| `params.py` | hardware dimensions, fits, layout |
| `chassis.py` | chassis dimensions and top-plate openings, from the maker's STEP file |
| `parts/` | one function per part, plus `mocks.py` with hardware stand-ins |
| `assembly.py` | where each part goes, print orientation, quantities |
| `build.py`, `check.py`, `viewer/` | export, checks, 3D viewer |

### The real chassis in the viewer

The maker's STEP file is not in this repository. If you have it, this swaps the plain chassis for
the real one in a second viewer, `vendor/viewer.html` (ignored by git):

```bash
python tools/import_chassis.py "Chassis Model Drawing.stp" && make all
```

## Parts so far

| Part | Print | On the bed | cm³ each |
| --- | --- | --- | --- |
| `interface_plate` | 1 | underside on the bed | 144.5 |
| `pi5_tray` | 1 | floor on the bed | 18.7 |
| `stm32_tray` | 1 | floor on the bed | 19.0 |
| `pan_base` | 1 | deck on the bed (upside down) | 42.5 |
| `pan_shaft` | 1 | gear on the bed, tube up; 0.12-0.16 mm layers | 14.0 |
| `pan_servo_gear` | 1 | top face on the bed, horn pocket up | 6.2 |
| `pan_collar` | 1 | flat | 2.2 |
| `pan_yoke` | 1 | flat, arms up | 20.9 |
| `tilt_bracket` | 1 | camera face on the bed | 14.2 |
| `rear_camera_mount` | 1 | foot on the bed; supports under the hood only | 25.8 |
| `tof_nose_mount` | 1 | top face on the bed (upside down) | 15.7 |
| `light_clamp_base` | 2 | flat | 7.1 |
| `light_clamp_cap` | 2 | on its side | 4.0 |
| `ribbon_clamp` | 6 | flat; two per clamping point | 0.9 |
| `tether_eyelet` | 2 | foot on the bed, 100 % infill | 4.1 |

PETG, 0.4 mm nozzle, 0.2 mm layers, 6 perimeters, 30 % infill unless noted.

Not modelled yet: clock-spring drum, receiver and antenna holders, video bay, power panel, cable
clips, and the test fixtures (bench stand, hatch template, ArUco plaque, pan/tilt jig, mock pier).
The plate has free grid on both sides of the pan base and behind the trays for them.

## How the head goes together

1. Melt in the inserts. Screw the pan servo under the base deck, then fit its horn and gear.
2. Drop the pan shaft into the bearing with the stop lug at the back. Clamp the collar from below.
3. Bolt the base to the plate through its four corner wells, then the yoke to the shaft.
4. Screw the tilt horn to the tilt bracket. Set the bracket between the arms and fit the idler screw.
5. Push the tilt servo in from outside, then drive the spline screw through the bracket before the
   FPV camera goes in.

Centre both servos electrically before fitting the horns.

## Fasteners

| Item | Count | Where |
| --- | --- | --- |
| M3 heat-set insert, 5.5 mm | 33 | grid 22 (only the ones used), pan shaft 4, yoke 2, tilt bracket 3, rear mount 2 |
| M3 × 10 | 23 | trays 8, pan base 4, yoke 4, rear mount 4, ToF mount 2, tilt idler 1 |
| M3 × 12 | 6 | ribbon clamps, two per clamping point |
| M3 × 12 + nut | 4 | STM32 board |
| M3 × 14 + nut | 4 | tether eyelets, right through the plate |
| M3 × 16 + nut | 1 | pan collar |
| M3 × 30 | 4 | flashlight clamps (changes with `LIGHT_D`) |
| M3 + washer | 4 | plate to chassis; length depends on the grommets and chassis |
| M2.5 × 12 + nut | 4 | Raspberry Pi 5 |
| M2 × 6 thread-forming | 15 | cameras 8, ToF 2, servo horns 4, FPV camera 1 |
| M2 × 8 thread-forming | 4 | servo ears |

## Still to measure

| `params.py` | Placeholder | What it is |
| --- | --- | --- |
| `BED` | (220, 220) | printer bed; the interface plate is the part that needs it |
| `SPROCKETS_FRONT` | True | which end leads: True = drive sprockets and motors at the front |
| `GROMMET_HOLE` | 6.4 | groove diameter of the grommets used |
| `STM_L, STM_W, STM_T` | 90.0, 60.0, 1.6 | board outline |
| `STM_HOLES` | [(4, 4), (86, 4), (4, 56), (86, 56)] | hole centres from one corner |
| `STM_HOLE_D` | M3 | hole size |
| `STM_PARTS_H` | 16.0 | tallest connector above the board |
| `CAM_HOLE_Y` | 10.5 | half the hole spacing across the board |
| `CAM_HOLES_Z` | (10.0, -2.5) | hole rows above the board centre |
| `CAM_LENS_Z` | -2.5 | lens centre above the board centre |
| `CAM_WINDOW` | 13.0 | square the lens module passes through |
| `SV_L, SV_W, SV_H` | 22.8, 12.2, 22.7 | body |
| `SV_EAR_L, SV_EAR_T` | 32.2, 2.5 | across the ears, ear thickness |
| `SV_EAR_Z` | 15.9 | body bottom to underside of the ears |
| `SV_HOLES` | 28.0 | ear hole spacing |
| `SV_SHAFT` | 5.9 | near end of the body to the shaft centre |
| `SV_BOSS_D, SV_BOSS_H` | 11.8, 4.0 | round boss under the spline |
| `SV_SPLINE_H` | 2.8 | spline above the boss |
| `SV_HORN_HUB, SV_HORN_W, SV_HORN_T` | 7.2, 5.6, 1.8 | horn hub diameter, arm width, arm thickness |
| `SV_HORN_LEN` | 14.0 | arm from the shaft centre (trim the horn to this) |
| `FPV` | 19.0 | body square (19 micro, 14 nano) |
| `FPV_D` | 20.0 | body depth without the lens |
| `FPV_LENS_D` | 14.0 | FPV_LENS_D |
| `FPV_HOLE_BACK` | 9.0 | side screw hole behind the front of the body |
| `TOF_W, TOF_H, TOF_T` | 25.4, 17.8, 1.6 | breakout board |
| `TOF_HOLES` | [(-10.2, 6.4), (10.2, 6.4)] | from the board centre |
| `TOF_SENSOR` | (0.0, 0.0) | sensor centre from the board centre |
| `LIGHT_D` | 25.0 | flashlight body |
| `LIGHT_L` | 90.0 | ; over about 92 the front light shows in shot or hits the pan gear |
| `LIGHT_HEAD_D` | 27.0 | flashlight head |

The chassis values come from the maker's drawing, not from the robot itself; check the four plate
screw positions on the real top plate before printing the interface plate.

## Known limits

- **Ribbon twist length.** The hollow shaft gives about 44 mm of straight ribbon, not the 80-100 mm
  asked for; the height limit leaves no room for more. The rest has to be a loop in the pan base, or
  the clock-spring drum.
- **Front flashlight.** Longer than about 92 mm it either shows in the camera's view or its tail hits
  the pan gear at full right pan and full up tilt. With the two-deck
  chassis it also makes the robot about 249 mm tall (264 mm tilted up), over the 230 mm limit, and
  `make check` fails on that. Without it the robot is 218 mm. The light mount needs a redesign.
- **Cables.** Two openings line up with the wide front slot in the top plate; the smaller one leaves
  about 8 x 13 mm, so check that the motor plugs fit.
- **Bed.** The interface plate needs 212 × 150 mm.
- Nothing has been printed or load-tested. The tether eyelets have no rated load.
