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
| `interface_plate` | 1 | underside on the bed | 129.2 |
| `ribbon_liner` | 1 | flange on the bed | 0.9 |
| `pan_base` | 1 | deck on the bed (upside down) | 34.8 |
| `pan_shaft` | 1 | gear on the bed, tube up; 0.12-0.16 mm layers | 17.3 |
| `pan_servo_gear` | 1 | top face on the bed, horn pocket up | 6.2 |
| `pan_collar` | 1 | flat | 2.2 |
| `pan_yoke` | 1 | flat, arms up | 22.5 |
| `tilt_bracket` | 1 | camera face on the bed | 16.1 |
| `gear_housing` | 1 | roof on the bed | 28.7 |
| `camera_pod` | 1 | face on the bed; supports inside the hood | 24.9 |
| `servo_cap` | 1 | outer end on the bed | 18.8 |
| `tail_panel` | 1 | face on the bed; supports under the curved edges | 18.2 |
| `nose_panel` | 1 | face on the bed; supports under the curved edges | 17.4 |
| `charge_plug` | 1 | flange on the bed; TPU, no supports | 1.5 |
| `tail_bracket` | 1 | base on the bed; supports under the posts | 28.0 |
| `nose_bracket` | 1 | base on the bed; supports under the posts | 10.7 |
| `switch_panel` | 1 | foot on the bed | 16.4 |
| `vtx_tray` | 1 | flat; small support under the antenna shelf | 10.8 |
| `receiver_mast` | 1 | foot on the bed | 3.5 |
| `hull_front_left` | 1 | roof on the bed; supports under the sloped edges | 37.7 |
| `hull_front_right` | 1 | roof on the bed; supports under the sloped edges | 43.0 |
| `hull_rear` | 1 | roof on the bed; supports under the sloping tail | 136.6 |
| `fender_front_left` | 1 | flat | 22.2 |
| `fender_front_right` | 1 | flat | 22.2 |
| `fender_rear_left` | 1 | flat | 23.0 |
| `fender_rear_right` | 1 | flat | 23.0 |
| `lifting_clip_a` | 2 | on its side, as placed; front left and rear right | 2.3 |
| `lifting_clip_b` | 2 | on its side, as placed; front right and rear left | 2.3 |
| `ribbon_clamp` | 6 | flat; two per clamping point | 0.9 |
| `tow_eye` | 1 | ring on the bed, 100 % infill | 9.2 |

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
  estimates about 232 mm for the front camera, slack included, out of 300 mm. The rear one needs about 225 mm.
- To take a board out, lift the whole deck: see Taking it apart.

## Covers

Dust covers in the rounded shape of an M4 Sherman hull. Two front halves, one rear lid and four fenders
close the electronics bay, the deck and the space over the tracks. The track sides, front and rear stay
open so dirt falls out.

The covers come apart as three pieces: a rear lid and two side units.

1. On the bench, build each side unit: front hull half, front fender and rear fender. Two screws join the fenders
   and three hold the hull half to its fender. Drop a lifting clip through the slot near each end of the unit, hook
   pointing in, and put an M3 x 8 button head into it from below. They all stay together from then on.
2. Put 2 mm foam strip along the edges of the lower chassis plate. Slide each side unit in from the side, round
   the pan base, and put in its two deck screws.
3. Screw the fan under the roof of the lid, blowing down, and plug it in. Lower the lid over the antenna and the
   switch. Two screws go in from above and one from each side.

### Picking it up

Four clips hook under the sloping end lips of the lower chassis plate, one at each corner, so the chassis hangs
from the fenders when you lift the robot by its sides. They slide in with the side units. Hold it low on both
sides near the corners, not by the camera head or the lid. Print the clips in PETG, on their side, 100 % infill,
and try the first lift just above a table. If a clip will not slide in, sand the hook's upper face.

### Taking it apart

All cover screws are M3 and take the same 2.5 mm hex key if you buy cap heads.

| To reach | Take off | Screws |
| --- | --- | --- |
| VTX, fan, receiver, kill switch, fuse | lid, straight up; unplug the fan | 4 |
| The sides of the Pi and STM32 board, their plugs | lid, then the side unit, straight out | 4 + 2 a side |
| Rear camera | tow eye and tail panel | 4 |
| ToF sensor | nose panel | 2 |
| A whole board | all covers, the pan base, then four deck screws; lift the deck | 8 + 4 + 4 |

The camera head stays on for everything but the last row: one deck screw sits under the pan base. Leave slack in
the ribbons and servo leads, and put a plug in every lead that crosses from deck to chassis.

- **Camera head clearance.** The raised front wall curves round the sweep of the camera head. The gap to the
  flashlight's back end is at least 6.5 mm at every pan and tilt angle. A longer flashlight changes that.
- **VTX cooling.** A 12 V, 40 x 40 x 10 mm fan pulls air in through the roof and blows it on the VTX, 9 mm below.
  The air leaves through the slots behind the camera head, at the tail and low in the sides. Share the VTX's
  battery feed so the two always run together. Start the VTX at 25 mW, and check its temperature with the covers
  on before using more power.

Glue fine mesh behind the slots and the fan grille against dust. The Pi is
now in a closed space, so run the 60 minute heat test before relying on it.

## End panels

Two panels close the open ends of the chassis. The rear one holds the camera and a plugged
charging opening; the front one holds the ToF sensor. Nothing is drilled.

1. Bolt each bracket to the floor from below, through holes already there. The front ones and the
   rear pair nearest the tail are over 4 mm: use washers.
2. Hook the panel behind the upper steel lip, swing it down over the lower one, and put in its screws: two at the
   front, four at the rear. The rear four go through the tow eye first.

- The rear camera points 10° down.
- **Tow eye.** One ring under the rear camera, 38 mm above the floor, so a pull hardly tips the robot. Its four
  screws clamp eye and panel to the bracket, and four more hold the bracket to the chassis floor. Print eye and
  bracket in PETG at 100 % infill. Test it with a slow pull on a luggage scale before trusting it under a house.
- Rear ribbon: up through the wide slot behind the STM32 board, then between the plates to the Pi, about 225 mm.
  ToF wires: up through the 9 mm hole in the deck, under the Pi.
- **Charging.** Hiwonder's guides for its other robots charge this size of pack through its own 5.5 x 2.5 mm plug:
  robot off, unplug the pack from the robot, plug in the 12.6 V charger. The opening is there to reach that plug.
  Check your pack's label first, stay with it while it charges, and do not charge it under a house.

## Flashlights

Both lights sit with the on/off button facing up. Nothing has to come off to switch them.

- **Front:** push a 3 mm rod straight down the funnel-shaped hole in the camera pod's roof. Keep the head level
  while you press. Dull the end of the rod so it does not cut the button.
- **Rear:** it lies inside the sloping roof of the rear hull, 15° down, with a window over the button for a
  finger. Slide it in from behind, button up, and nip it with a grub screw through the small slanted hole in the
  roof, right of the light. To take it out, loosen the screw and push it back with a finger in the window. It
  lifts off with the lid.

Measure from the front end of the light to the middle of its button and set `LIGHT_BUTTON`; 25.4 mm is a guess
from "about an inch". Set `LIGHT_BUTTON_W` to the button's width.

## Wiring

`docs/wiring.html` has the receiver connection and the whole-robot diagram.

## How the head goes together

1. Melt in the inserts. Screw the pan servo under the base deck, then fit its horn and gear.
2. Drop the pan shaft into the bearing with the stop lug at the back. Clamp the collar from below.
3. Lower the gear housing over both gears. Four M3 x 30 screws go down through its corners and the base into
   the plate. Then bolt the yoke to the shaft.
4. Screw the tilt horn to the tilt bracket. Set the bracket between the arms and fit the idler screw.
   The idler screw goes in through the empty flashlight ring.
5. Push the tilt servo in from outside, then drive the spline screw through the bracket before the
   FPV camera goes in.
6. Clamp the camera ribbon, slide the back shell on from the servo side, and put in its two screws.
7. Slide the camera pod on from the front and put in its two screws from above.
8. Turn the flashlight so its button faces up, slide it in from the front, and nip it with the grub screw
   through the rear one of the two small holes in the pod's roof.

To take the whole head off, turn it until each corner of the gear housing is clear and undo the four long screws.
To see the gears, take off the pod, the back shell and the yoke, then lift the housing.

Centre both servos electrically before fitting the horns.

## Fasteners

| Item | Count | Where |
| --- | --- | --- |
| M3 heat-set insert, 5.5 mm | 63 | grid 24, fenders 12, lifting clips 4, end brackets 12, pan shaft 4, yoke 4, tilt bracket 3 |
| M3 × 8 | 29 | end brackets to the floor 6, tilt idler 1, camera pod 2, back shell 2, covers to the grid 6, covers to the fenders 8, lifting clips 4 (button heads) |
| M3 × 8 grub screw | 2 | front and rear flashlight |
| M3 × 30 | 4 | gear housing and pan base, right down to the plate |
| M3 × 10 | 20 | fender joints 4, nose panel 2, yoke 4, switch panel 4, VTX tray 4, receiver mast 2 |
| M3 × 8 thread-forming | 4 | VTX |
| M3 × 12 | 6 | ribbon clamps, two per clamping point |
| M3 × 14 | 4 | tow eye, through the tail panel into the bracket |
| M3 × 16 + nut | 5 | VTX fan 4, pan collar |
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
| `STM_HOLES` | [(4.0, 5.5), (61.0, 5.5), (4.0, 54.5), (61.0, 54.5)] | distance from the edges |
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
| `LIGHT_BUTTON` | 25.4 | middle of the on/off button behind the light's front end |
| `LIGHT_BUTTON_W` | 11.0 | button width; a groove this wide lets it slide in |
| `SWITCH_HOLE` | 12.2 | toggle switch bushing, 12 mm thread |
| `SWITCH_BODY` | (15.0, 28.5, 30.0) | width, height, depth behind the panel with terminals |
| `SWITCH_LEVER` | 27.0 | lever tip ahead of the panel |
| `VTX_HOLES` | 30.5 | hole spacing (the usual size for a 36 mm board) |
| `VTX_PILOT` | 2.5 | M3 thread-forming |
| `ANTENNA_L, ANTENNA_D` | 20.0, 17.5 | Lumenier AXII 2 head (listed 78 x 17.5 with its 45 mm cable and plug) |

The chassis values come from the maker's drawing, not from the robot itself; check the four plate
screw positions on the real top plate before printing the interface plate.

## Known limits

- **Ribbon twist length.** The hollow shaft gives about 48 mm of straight ribbon, not the 80-100 mm
  asked for; the height limit leaves no room for more. The rest has to be a loop in the pan base, or
  the clock-spring drum.
- **Flashlight.** The clamps are sized for a Coast KL45R from its listed 3.0 x 0.75 in. Change `LIGHT_D`
  and `LIGHT_L` for another light, then run `make check`.
- **Heat.** The Pi's fan has about 5 mm above it. Watch the temperature on the first long run.
- **Grommets stay off.** The STM32 board's IMU sits on the chassis, so the rear camera has to be rigid to it.
- **STM32 board.** The size is Hiwonder's RRC Lite. Check yours, and that its plugs fit the space.
- **Bed.** The interface plate needs 212 × 150 mm.
- Nothing has been printed or load-tested. The tow eye has no rated load.
