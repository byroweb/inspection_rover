"""Every hardware dimension and clearance, in mm. Edit here, then run `make all`.

Lines tagged MEASURE are placeholders: nobody has put calipers on that part yet.
`python build.py --measure` lists them.

Plate frame, used by every part: X forward, Y left, Z up, origin at the middle of
the interface plate, Z = 0 on top of the grid bosses (the face parts bolt to).
"""

# ---------------------------------------------------------------- printing and fits
WALL = 2.4            # minimum wall: 6 perimeters at 0.4
BED = (220, 220)      # MEASURE printer bed; the interface plate is the part that needs it
FIT_CLEAR = 0.3       # added to screw clearance holes
FIT_PRESS = -0.1      # added to press-fit holes
FIT_SLIDE = 0.2       # added to sliding and turning fits

# ---------------------------------------------------------------- fasteners
M3 = 3.0 + FIT_CLEAR
M3_HEAD = 5.7         # button or cap head
M3_HEAD_ACCESS = 7.0  # bore a hex driver and the head pass through
M3_INSERT_D = 4.1     # heat-set hole
M3_INSERT_L = 5.5
M3_INSERT_HOLE = M3_INSERT_L + 1.0   # room for displaced plastic
M3_BOSS = M3_INSERT_D + 2 * 3.05     # 3 mm wall round the insert
M3_NUT_AF, M3_NUT_H = 5.5 + 0.2, 2.6
M25 = 2.5 + FIT_CLEAR
M25_NUT_AF, M25_NUT_H = 5.0 + 0.2, 2.2
M2 = 2.0 + FIT_CLEAR
M2_PILOT = 1.6        # M2 thread-forming screw into PETG

# ---------------------------------------------------------------- chassis (geometry is in chassis.py)
SPROCKETS_FRONT = True  # MEASURE which end leads: True = drive sprockets and motors at the front
CHASSIS_L, CHASSIS_W = 270.0, 193.5  # top plate length, width across the tracks (from the maker's STEP)
CHASSIS_TOP_Z = 119.4  # floor to top plate as drawn; expect a little less once loaded
# M3 screws to the top plate, plate frame. All four land in the plate's long slots, clear of the grid.
CHASSIS_HOLES = [(50, 57.4), (50, -65.4), (-72, 65.4), (-72, -65.4)]

# ---------------------------------------------------------------- 1 interface plate
PITCH = 20.0
GRID_NX, GRID_NY = 11, 7
PLATE_L, PLATE_W = 212.0, 150.0
PLATE_T = 4.0         # web between bosses
PLATE_H = 8.0         # boss top above the plate's underside
PLATE_X = 15.0        # plate centre ahead of the top plate centre
HEAD_RELIEF = 13.0    # holes over the pillar screws standing on the top plate
GROMMETS = False      # keep off: the STM32 (IMU) is on the chassis, so the rear camera must be rigid to it
GROMMET_GAP = 2.0     # plate to chassis with grommets
GROMMET_HOLE = 6.4    # MEASURE groove diameter of the grommets used
# Openings: x0, x1, y0, y1. The first two sit over the wide slots in the top plate.
PASS = [(-12, -2, -20, 20),        # camera ribbons, up from the Pi, through the liner in a 3.2 mm slit
        (29, 43, -58, -30),        # front sensor leads
        (29, 72, -10, 10),         # room for the ribbon to turn up into the pan shaft
        (41, 68, 33.5, 50.5)]      # bottom of the pan servo
VENTS = (-50, 50, 30)              # air for the boards, and ways up for cables: x range and y half range of the openings between bosses
TETHER_AT = [(-100, 50), (-100, -50)]  # eyelet centres; their bosses take through bolts and nuts

# ---------------------------------------------------------------- 2 boards on the chassis lower plate
# Both use M3 holes already in that plate, 49 x 58 mm apart, on M2.5 standoffs.
BOARD_STANDOFF = 5.0
BOARD_GAP_MIN = 1.5   # least space left under the top plate
PI_L, PI_W, PI_T = 85.0, 56.0, 1.5
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]  # from the SD-card / USB-C corner
PI_COOLER_H = 15.0
PI_USB_H = 16.0
# The kit's STM32 board, from Hiwonder's chassis specification: 85 x 60 x 16, holes 57 x 49.
STM_L, STM_W, STM_T = 85.0, 60.0, 1.6
STM_HOLES = [(4.0, 5.5), (61.0, 5.5), (4.0, 54.5), (61.0, 54.5)]  # MEASURE distance from the edges
STM_HOLE_D = 2.8      # MEASURE hole size
STM_PARTS_H = 15.4    # MEASURE tallest connector above the board

# ---------------------------------------------------------------- Arducam B0311 (camera facing +X, cable down)
CAM_W, CAM_H, CAM_T = 25.0, 24.0, 1.1
CAM_HOLE_Y = 10.5     # MEASURE half the hole spacing across the board
CAM_HOLES_Z = (10.0, -2.5)  # MEASURE hole rows above the board centre
CAM_LENS_Z = -2.5     # MEASURE lens centre above the board centre
CAM_DEPTH = 12.4      # board back to lens front, wide version
CAM_WINDOW = 13.0     # MEASURE square the lens module passes through
CAM_STANDOFF = 4.0
CAM_PLATE_T = 3.0
CAM_VFOV, CAM_HFOV = 67.0, 102.0  # field of view of the wide module, degrees
FFC_W = 16.0

# ---------------------------------------------------------------- SMRAZA S51 (SG90-size placeholders)
SV_L, SV_W, SV_H = 22.8, 12.2, 22.7  # MEASURE body
SV_EAR_L, SV_EAR_T = 32.2, 2.5  # MEASURE across the ears, ear thickness
SV_EAR_Z = 15.9       # MEASURE body bottom to underside of the ears
SV_HOLES = 28.0       # MEASURE ear hole spacing
SV_SHAFT = 5.9        # MEASURE near end of the body to the shaft centre
SV_BOSS_D, SV_BOSS_H = 11.8, 4.0  # MEASURE round boss under the spline
SV_SPLINE_H = 2.8     # MEASURE spline above the boss
SV_HORN_HUB, SV_HORN_W, SV_HORN_T = 7.2, 5.6, 1.8  # MEASURE horn hub diameter, arm width, arm thickness
SV_HORN_LEN = 14.0    # MEASURE arm from the shaft centre (trim the horn to this)
SV_FIT = 0.4          # body cut-out clearance

# ---------------------------------------------------------------- FPV camera
FPV = 19.0            # MEASURE body square (19 micro, 14 nano)
FPV_D = 20.0          # MEASURE body depth without the lens
FPV_LENS_D = 14.0     # MEASURE
FPV_HOLE_BACK = 9.0   # MEASURE side screw hole behind the front of the body

# ---------------------------------------------------------------- 4 pan / tilt head
PAN_AT = (60.0, 0.0)
RISER = 22.0          # top of the pan base; the servo dips into an opening in the interface plate
PAN_BORE = 18.0
PAN_TUBE = 24.0
PAN_STOP = 95.0       # hard stop, each way
GEAR_M, GEAR_T = 1.0, 42  # 1:1, so +/-90 pan is the servo's full 180
GEAR_BACKLASH = 0.15
PAN_DECK = 5.0
PAN_BEARING = 14.0    # length of the plain bearing
TILT_MIN, TILT_MAX = -30.0, 60.0
TILT_AXIS = 24.5      # above the yoke's underside

# ---------------------------------------------------------------- 5, 6 panels in the open ends of the chassis
END_X = (112.9, -130.7)  # corners of the sloped steel lips, front and rear
END_Z = -65.4         # middle of the opening between them
FLOOR_IN = -93.6      # inside of the chassis floor
NOSE_HOLES_X, NOSE_HOLES_Y = 91.2, 23.9   # 4.3 mm holes in the floor behind the nose (washers)
TAIL_HOLES_X, TAIL_HOLES_Y = -92.7, 21.5  # 3.2 mm holes in the floor behind the tail
REAR_PITCH = 10.0     # rear camera, degrees down
M3_PILOT = 2.7        # M3 grub screw straight into PETG

# ---------------------------------------------------------------- 6 nose ToF
TOF_W, TOF_H, TOF_T = 25.4, 17.8, 1.6  # MEASURE breakout board
TOF_HOLES = [(-10.2, 6.4), (10.2, 6.4)]  # MEASURE from the board centre
TOF_SENSOR = (0.0, 0.0)  # MEASURE sensor centre from the board centre
TOF_FOV = 63.0        # diagonal cone, degrees
TOF_PITCH = 0.0       # level: 62 mm up, its lower rows meet the floor about 150 mm ahead

# ---------------------------------------------------------------- 10 flashlights: Coast KL45R (3.0 x 0.75 in listed)
LIGHT_D = 19.05       # MEASURE body where the clamp grips
LIGHT_L = 76.2        # MEASURE
LIGHT_HEAD_D = 19.05  # MEASURE
LIGHT_FIT = 0.4       # added to the clamp bore
LIGHT_WALL = 3.0
LIGHT_FRONT = 25.5    # front light: its front end ahead of the tilt axis
LIGHT_REAR = 2.0      # rear light: how far it sticks out of its fairing
LIGHT_BUTTON = 25.4   # MEASURE middle of the on/off button behind the light's front end
LIGHT_BUTTON_W = 11.0  # MEASURE button width; a groove this wide lets it slide in
ROD = 3.4             # guide hole for a 3 mm rod, which presses the front light's button
AFT_LIGHT_AT = (-153.0, 0.0, 5.0)  # middle of the rear light's front end, on the aft deck
AFT_LIGHT_PITCH = 15.0  # degrees down

# ---------------------------------------------------------------- power and radio, on the rear half of the plate
SWITCH_HOLE = 12.2    # MEASURE toggle switch bushing, 12 mm thread
SWITCH_BODY = (15.0, 28.5, 30.0)  # MEASURE width, height, depth behind the panel with terminals
SWITCH_LEVER = 27.0   # MEASURE lever tip ahead of the panel
SWITCH_Z = 20.5
SWITCH_FACE_Y = -64.0    # the lever comes out through the side of the rear hull
SWITCH_SCREWS = [(-60, -60), (-40, -60), (-60, -40), (-40, -40)]
VTX_L, VTX_H = 36.0, 7.0  # FXT ARES, listed 36 x 36 x 7
VTX_HOLES = 30.5      # MEASURE hole spacing (the usual size for a 36 mm board)
VTX_PILOT = 2.5       # MEASURE M3 thread-forming
VTX_STANDOFF = 6.0
VTX_AT = (-50.0, 40.0)
VTX_SCREWS = [(-40, 60), (-60, 60), (-40, 40), (-60, 40)]
ANTENNA_SEAT = 38.0   # underside of the antenna head, level with the hull roof
ANTENNA_L, ANTENNA_D = 20.0, 17.5  # MEASURE Lumenier AXII 2 head (listed 78 x 17.5 with its 45 mm cable and plug)
ANTENNA_CABLE = 2.6   # slot for its RG178 cable
RX = (11.0, 16.0, 5.4)  # FrSky R-XSR, listed 16 x 11 x 5.4
FAN_L, FAN_T, FAN_HOLES = 40.0, 10.0, 32.0   # VTX fan, 12 V, 40 x 40 x 10, hung under the rear hull roof
FAN_AT = (-48.5, 32.5)
MAST_H = 70.0
MAST_Y = -20.0
FFC_L = 300.0         # camera ribbon length
FFC_LOOP = 40.0       # slack kept at the moving head

# ---------------------------------------------------------------- limits from the brief
MAX_HEIGHT = 230.0
