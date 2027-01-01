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
| `interface_plate` | 1 | underside on the bed | 129.0 |
| `ribbon_liner` | 1 | flange on the bed | 0.9 |
| `pan_base` | 1 | deck on the bed (upside down) | 34.8 |
| `pan_shaft` | 1 | gear on the bed, tube up; 0.12-0.16 mm layers | 14.0 |
| `pan_servo_gear` | 1 | top face on the bed, horn pocket up | 6.2 |
| `pan_collar` | 1 | flat | 2.2 |
| `pan_yoke` | 1 | flat, arms up | 20.8 |
| `tilt_bracket` | 1 | camera face on the bed | 17.2 |
| `rear_camera_mount` | 1 | foot on the bed (upside down); supports under the camera wall | 27.2 |
| `tof_nose_mount` | 1 | foot on the bed (upside down) | 4.1 |
| `switch_panel` | 1 | foot on the bed | 13.3 |
| `vtx_tray` | 1 | flat; small support under the antenna shelf | 9.3 |
| `receiver_mast` | 1 | foot on the bed | 3.5 |
| `hull_front_left` | 1 | roof on the bed; supports under the sloped edges | 33.0 |
| `hull_front_right` | 1 | roof on the bed; supports under the sloped edges | 38.3 |
| `hull_rear` | 1 | roof on the bed; supports under the low tail deck | 94.7 |
| `fender_front_left` | 1 | flat | 20.6 |
| `fender_front_right` | 1 | flat | 20.6 |
| `fender_rear_left` | 1 | flat | 19.1 |
| `fender_rear_right` | 1 | flat | 17.4 |
| `ribbon_clamp` | 6 | flat; two per clamping point | 0.9 |
| `tether_eyelet` | 2 | foot on the bed, 100 % infill | 4.1 |

PETG, 0.4 mm nozzle, 0.2 mm layers, 6 perimeters, 30 % infill unless noted.

Not modelled yet: clock-spring drum, holders for the video switch, overlay board and small sensor
boards, cable clips, and the test fixtures (bench stand, hatch template, ArUco plaque, pan/tilt jig, mock pier).
The middle of the plate is free for them.

## Power and radio on the plate

- The kill switch sits in a recess on the robot's right side, inside the track width. Wire it after the fuse and before
  the STM32 and VTX split, so it cuts everything.
- The VTX stands 6 mm off its tray for air. Keep the top of its antenna under 79 mm above the socket for
  the 230 mm height limit, or use a folding one.
- The receiver zip-ties to the mast under the rear cover, one antenna upright through the
  slot in the roof. Tape the second one level under the roof, so the two sit 90° apart (not modelled).

## Boards on the chassis

The Pi 5 and the STM32 board need no printed parts. The chassis lower plate already has M3 holes 49 x 58 mm
apart, which is the Pi's own pattern. The Pi goes at the front set, camera connectors toward the middle,
and the STM32 board at the rear set, near the battery leads, VTX and receiver. Both lie across the robot
on 5 mm M2.5 standoffs.

- Clear height between the plates is 25.1 mm. The Pi's USB sockets leave about 2.6 mm.
- The camera ribbons go up through a 3.2 mm slit beside the Pi, inside the printed liner. `make check`
  estimates about 232 mm for the front camera, slack included, out of 300 mm. The rear camera ribbon
  stays between the plates: over the STM32 board to the tail, about 215 mm.
- To reach the boards, undo the four pillar screws through the holes in the interface plate and lift the
  whole deck off. Leave enough slack in the ribbons and servo leads.

## Covers

Dust covers in the rounded shape of an M4 Sherman hull. Two front halves, one rear piece and four fenders
close the electronics bay, the deck and the space over the tracks. The track sides, front and rear stay
open so dirt falls out.

1. Put 2 mm foam strip along the edges of the lower chassis plate and set the four fenders on it.
2. Slide the two front halves in from the sides, round the pan base. The camera head stays on.
3. Unscrew the video antenna, then lower the rear piece over the switch.
4. Screw the covers to the grid (6 screws), then through the sides, nose and tail into the fenders (12).

The side slots and the grille over the VTX let air through. Glue fine mesh behind them against dust. The Pi is
now in a closed space, so run the 60 minute heat test before relying on it.

## Camera and sensor in the hull

- The rear camera and its flashlight are in one unit at the tail, the ToF sensor in one at the nose. Both hang
  under the ends of the steel top plate on slots it already has, with their faces flush with the hull.
- Press the inserts in from the underside, so the screws pull them into the plastic. Use washers on top.
- Fit both units before the covers. The hull lifts off over them.
- The rear flashlight slides in from behind and sticks out 7 mm. Pull it out to switch it on or charge it. Turn
  the grip screw under the tail only until the light stops sliding by itself.
- The rear camera sits about 100 mm above the floor, so wipe its lens more often.

## Wiring

`docs/wiring.html` has the receiver connection and the whole-robot diagram.

## How the head goes together

1. Melt in the inserts. Screw the pan servo under the base deck, then fit its horn and gear.
2. Drop the pan shaft into the bearing with the stop lug at the back. Clamp the collar from below.
3. Bolt the base to the plate through its four corner wells, then the yoke to the shaft.
4. Screw the tilt horn to the tilt bracket. Set the bracket between the arms and fit the idler screw.
   The idler screw goes in through the empty flashlight clamp.
5. Push the tilt servo in from outside, then drive the spline screw through the bracket before the
   FPV camera goes in.

Centre both servos electrically before fitting the horns.

## Fasteners

| Item | Count | Where |
| --- | --- | --- |
| M3 heat-set insert, 5.5 mm | 50 | grid 24, fenders 12, tail unit 5, nose unit 2 (only the ones used), pan shaft 4, yoke 2, tilt bracket 1 |
| M3 × 8 | 25 | tail unit 4 and nose unit 2 (with washers), tilt idler 1, covers to the grid 6, covers to the fenders 12 |
| M3 × 10 | 19 | pan base 4, yoke 4, rear flashlight grip 1, switch panel 4, VTX tray 4, receiver mast 2 |
| M3 × 8 thread-forming | 4 | VTX |
| M3 × 12 | 6 | ribbon clamps, two per clamping point |
| M3 × 14 + nut | 4 | tether eyelets, right through the plate |
| M3 × 16 + nut | 2 | pan collar, front flashlight clamp |
| M3 × 10 + washer + nut | 4 | interface plate to chassis top plate |
| M2.5 × 5 standoff, screw, washer, nut | 8 | Raspberry Pi 5 and STM32 board |
| M2 × 6 thread-forming | 15 | cameras 8, ToF 2, servo horns 4, FPV camera 1 |
| M2 × 8 thread-forming | 4 | servo ears |

## Still to measure

| `params.py` | Placeholder | What it is |
| --- | --- | --- |
| `BED` | (220, 220) | printer bed; the interface plate is the part that needs it |
| `SPROCKETS_FRONT` | True | which end leads: True = drive sprockets and motors at the front |
| `GROMMET_HOLE` | 6.4 | groove diameter of the grommets used |
| `STM_L, STM_W, STM_T` | 85.0, 56.0, 1.6 | board outline |
| `STM_HOLES` | [(3.75, 3.75), (61.25, 3.75), (3.75, 52.25), (61.25, 52.25)] | hole centres from one corner |
| `STM_HOLE_D` | 2.8 | hole size |
| `STM_PARTS_H` | 15.4 | tallest connector above the board |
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
| `LIGHT_D` | 19.05 | body where the clamp grips |
| `LIGHT_L` | 76.2 | LIGHT_L |
| `LIGHT_HEAD_D` | 19.05 | LIGHT_HEAD_D |
| `SWITCH_HOLE` | 12.2 | toggle switch bushing, 12 mm thread |
| `SWITCH_BODY` | (15.0, 28.5, 30.0) | width, height, depth behind the panel with terminals |
| `SWITCH_LEVER` | 27.0 | lever tip ahead of the panel |
| `VTX_HOLES` | 30.5 | hole spacing (the usual size for a 36 mm board) |
| `VTX_PILOT` | 2.5 | M3 thread-forming |
| `ANTENNA_L, ANTENNA_D` | 60.0, 15.0 | video antenna above its socket |

The chassis values come from the maker's drawing, not from the robot itself; check the four plate
screw positions on the real top plate before printing the interface plate.

## Known limits

- **Ribbon twist length.** The hollow shaft gives about 44 mm of straight ribbon, not the 80-100 mm
  asked for; the height limit leaves no room for more. The rest has to be a loop in the pan base, or
  the clock-spring drum.
- **Flashlight.** The clamps are sized for a Coast KL45R from its listed 3.0 x 0.75 in. Change `LIGHT_D`
  and `LIGHT_L` for another light, then run `make check`.
- **Heat.** The Pi's fan has about 5 mm above it. Watch the temperature on the first long run.
- **Grommets stay off.** The STM32 board's IMU sits on the chassis, so the rear camera has to be rigid to it.
- **STM32 board.** The size is Hiwonder's RRC Lite. Check yours, and that its plugs fit the space.
- **Bed.** The interface plate needs 212 × 150 mm.
- Nothing has been printed or load-tested. The tether eyelets have no rated load.
