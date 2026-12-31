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
GROMMETS = True       # soft-mount the whole deck (STM32 and rear camera stay rigid to each other)
GROMMET_GAP = 2.0     # plate to chassis with grommets
GROMMET_HOLE = 6.4    # MEASURE groove diameter of the grommets used
PASS_L, PASS_W = 28.0, 14.0
PASS = [(36, 8, 90), (36, -44, 90)]  # x, y, angle; both sit over the wide slot in the top plate
TETHER_AT = [(-100, 50), (-100, -50)]  # eyelet centres; their bosses take through bolts and nuts

# ---------------------------------------------------------------- 2 Pi 5
PI_L, PI_W, PI_T = 85.0, 56.0, 1.5
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]  # from the SD-card / USB-C corner
PI_STANDOFF = 6.0
PI_COOLER_H = 15.0
PI_AT = (-12.0, 34.0)  # board centre

# ---------------------------------------------------------------- 3 STM32 controller
STM_L, STM_W, STM_T = 90.0, 60.0, 1.6  # MEASURE board outline
STM_HOLES = [(4, 4), (86, 4), (4, 56), (86, 56)]  # MEASURE hole centres from one corner
STM_HOLE_D = M3       # MEASURE hole size
STM_PARTS_H = 16.0    # MEASURE tallest connector above the board
STM_STANDOFF = 6.0
STM_AT = (-14.5, -36.0)

# ---------------------------------------------------------------- Arducam B0311 (camera facing +X, cable down)
CAM_W, CAM_H, CAM_T = 25.0, 24.0, 1.1
CAM_HOLE_Y = 10.5     # MEASURE half the hole spacing across the board
CAM_HOLES_Z = (10.0, -2.5)  # MEASURE hole rows above the board centre
CAM_LENS_Z = -2.5     # MEASURE lens centre above the board centre
CAM_DEPTH = 12.4      # board back to lens front, wide version
CAM_WINDOW = 13.0     # MEASURE square the lens module passes through
CAM_STANDOFF = 4.0
CAM_PLATE_T = 3.0
CAM_VFOV = 67.0       # vertical field of view of the wide module, degrees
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
RISER = 30.0          # top of the pan base; 27 is the least that clears the servo
PAN_BORE = 18.0
PAN_TUBE = 24.0
PAN_STOP = 95.0       # hard stop, each way
GEAR_M, GEAR_T = 1.0, 42  # 1:1, so +/-90 pan is the servo's full 180
GEAR_BACKLASH = 0.15
PAN_DECK = 5.0
PAN_BEARING = 14.0    # length of the plain bearing
TILT_MIN, TILT_MAX = -30.0, 60.0
TILT_AXIS = 28.0      # above the yoke's underside

# ---------------------------------------------------------------- 5 rear camera
REAR_X = -92.0        # front of the camera wall, plate frame
REAR_LENS_Z = 42.0
REAR_PITCH = 10.0     # degrees down: 0, 10 or 20
REAR_HOOD = 6.0

# ---------------------------------------------------------------- 6 nose ToF
TOF_W, TOF_H, TOF_T = 25.4, 17.8, 1.6  # MEASURE breakout board
TOF_HOLES = [(-10.2, 6.4), (10.2, 6.4)]  # MEASURE from the board centre
TOF_SENSOR = (0.0, 0.0)  # MEASURE sensor centre from the board centre
TOF_FOV = 63.0        # diagonal cone, degrees
TOF_PITCH = 12.0      # degrees down
TOF_DROP = 26.0       # sensor below the boss plane
TOF_GAP = 3.0         # bracket ahead of the chassis nose

# ---------------------------------------------------------------- 10 flashlights
LIGHT_D = 25.0        # MEASURE flashlight body
LIGHT_L = 90.0        # MEASURE; over about 92 the front light shows in shot or hits the pan gear
LIGHT_HEAD_D = 27.0   # MEASURE flashlight head
LIGHT_BACK = 1.0      # flashlight middle behind its clamp, so the head stays out of the camera view
LIGHT_SCREWS = 40.0   # two grid pitches; allows a body up to about 30 mm

# ---------------------------------------------------------------- limits from the brief
MAX_HEIGHT = 230.0
