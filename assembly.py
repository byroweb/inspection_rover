"""Where every part goes. Each item: name, solid, group ('fixed', 'pan' or 'tilt'), printed or
mock, colour, and an explode direction. Everything is at pan 0, tilt 0, in the plate frame."""
from dataclasses import dataclass, field

from build123d import *  # noqa: F401,F403
import params as P
from parts import interface_plate, mocks, mounts, pan_tilt as pt, trays


@dataclass
class Item:
    name: str
    shape: object
    group: str = "fixed"
    printed: bool = True
    color: str = "#d98a3d"
    explode: tuple = (0, 0, 0)
    part: str = ""        # printed part it is a copy of
    extra: dict = field(default_factory=dict)


# part name -> (maker, turn into printing position, how many to print, print note)
PRINTED = {
    "interface_plate": (interface_plate.make, Rot(), 1, "underside on the bed"),
    "pi5_tray": (trays.make_pi, Rot(), 1, "floor on the bed"),
    "stm32_tray": (trays.make_stm32, Rot(), 1, "floor on the bed"),
    "pan_base": (pt.make_base, Rot(180, 0, 0), 1, "deck on the bed (upside down)"),
    "pan_shaft": (pt.make_shaft, Rot(180, 0, 0), 1, "gear on the bed, tube up; 0.12-0.16 mm layers"),
    "pan_servo_gear": (pt.make_servo_gear, Rot(180, 0, 0), 1, "top face on the bed, horn pocket up"),
    "pan_collar": (pt.make_collar, Rot(), 1, "flat"),
    "pan_yoke": (pt.make_yoke, Rot(), 1, "flat, arms up"),
    "tilt_bracket": (pt.make_tilt_bracket, Rot(0, 90, 0), 1, "camera face on the bed"),
    "rear_camera_mount": (mounts.make_rear_mount, Rot(), 1, "foot on the bed; supports under the hood only"),
    "tof_nose_mount": (mounts.make_tof_mount, Rot(180, 0, 0), 1, "top face on the bed (upside down)"),
    "light_clamp_base": (mounts.make_light_clamp_base, Rot(), 2, "flat"),
    "light_clamp_cap": (mounts.make_light_clamp_cap, Rot(0, 90, 0), 2, "on its side"),
    "ribbon_clamp": (pt.make_ribbon_clamp, Rot(), 6, "flat; two per clamping point"),
    "tether_eyelet": (mounts.make_eyelet, Rot(), 2, "foot on the bed, 100 % infill"),
}

PAN = Pos(*P.PAN_AT, 0)
YOKE = PAN * Pos(0, 0, pt.YOKE_Z)
TILT = YOKE * Pos(0, 0, P.TILT_AXIS)           # tilt axis is Y through this origin
SERVO_AT = PAN * Pos(0, pt.C, 0)
STM_Z = PI_Z = trays.FLOOR


def pan_tilt_transform(pan, tilt):
    """(pan group, tilt group) moves for a pose in degrees: +pan looks left, +tilt looks up."""
    p = PAN * Rot(0, 0, pan) * PAN.inverse()
    return p, p * TILT * Rot(0, -tilt, 0) * TILT.inverse()


def printed_parts():
    return {name: make() for name, (make, *_) in PRINTED.items()}


def items(parts=None):
    s = parts or printed_parts()
    A, B, C_, D = "#e08a3c", "#c9743a", "#e6a562", "#b9643a"     # printed parts
    pcb, dark, metal, black = "#2f7d5b", "#4b5563", "#9aa3ad", "#3a3f47"
    out = []

    def add(name, shape, group="fixed", color=A, explode=(0, 0, 0), part=""):
        out.append(Item(name, shape, group, bool(part), color, explode, part))

    add("Interface plate", s["interface_plate"], part="interface_plate", color=B, explode=(0, 0, 25))
    add("Pi 5 tray", s["pi5_tray"], part="pi5_tray", explode=(0, 25, 55))
    add("STM32 tray", s["stm32_tray"], part="stm32_tray", explode=(0, -25, 55))
    add("Pan base", PAN * s["pan_base"], part="pan_base", explode=(25, 0, 55))
    add("Pan collar", PAN * s["pan_collar"], "pan", part="pan_collar", color=C_, explode=(25, 0, 30))
    add("Pan shaft", PAN * s["pan_shaft"], "pan", part="pan_shaft", color=C_, explode=(25, 0, 95))
    add("Pan servo gear", SERVO_AT * s["pan_servo_gear"], part="pan_servo_gear", color=D, explode=(25, 25, 95))
    add("Yoke", YOKE * s["pan_yoke"], "pan", part="pan_yoke", explode=(25, 0, 120))
    add("Tilt bracket", TILT * s["tilt_bracket"], "tilt", part="tilt_bracket", color=C_, explode=(25, 0, 165))
    add("Rear camera mount", s["rear_camera_mount"], part="rear_camera_mount", explode=(-30, 0, 55))
    add("ToF nose mount", s["tof_nose_mount"], part="tof_nose_mount", explode=(45, 0, 40))
    for i, (x, y) in enumerate(P.TETHER_AT):
        add(f"Tether eyelet {i + 1}", Pos(x, y, 0) * s["tether_eyelet"], part="tether_eyelet", color=D,
            explode=(-30, 20 if y > 0 else -20, 45))

    front = TILT * Pos(0, 0, pt.TOP_Z)
    rear = mounts.rear_frame() * Pos(-7.5, 0, mounts.REAR_TOP)
    for where, f, g, e in (("Front", front, "tilt", (25, 0, 185)), ("Rear", rear, "fixed", (-30, 0, 90))):
        up = (e[0], e[1], e[2] + 30)
        add(f"{where} light clamp", f * s["light_clamp_base"], g, part="light_clamp_base", explode=e)
        add(f"{where} light cap", f * s["light_clamp_cap"], g, part="light_clamp_cap", color=C_, explode=up)
        add(f"{where} flashlight", f * Pos(-P.LIGHT_BACK, 0, mounts.LIGHT_AXIS) * mocks.light(), g, black,
            (e[0], 0, e[2] + 15))
    for i, z in enumerate((0, 3.3)):
        add(f"Yoke ribbon clamp {i + 1}", YOKE * Pos(-20, 0, P.M3_INSERT_HOLE + 1.2 + z) * s["ribbon_clamp"], "pan",
            part="ribbon_clamp", color=D, explode=(10, 0, 128 + 8 * i))

    add("Chassis", mocks.chassis(), color=metal)
    add("Tracks", mocks.tracks(), color=dark)
    # Board frames start with the SD card at -X and USB-C at -Y; the Pi goes in turned round.
    add("Raspberry Pi 5", Pos(*P.PI_AT, PI_Z + P.PI_STANDOFF) * Rot(0, 0, 180) * mocks.pi5(), color=pcb,
        explode=(0, 25, 85))
    add("STM32 controller", Pos(*P.STM_AT, STM_Z + P.STM_STANDOFF) * mocks.stm32(), color="#33679b",
        explode=(0, -25, 85))
    add("Pan servo", SERVO_AT * Pos(0, 0, P.RISER - P.PAN_DECK) * mocks.servo(), color="#3f6fb5",
        explode=(25, 0, 25))
    add("Tilt servo", TILT * Pos(0, pt.SERVO_Y + pt.ARM_T, 0) * Rot(90, 0, 0) * Rot(0, 0, 90) * mocks.servo(),
        "pan", "#3f6fb5", (25, 40, 120))
    add("Pi camera", TILT * Pos(pt.FACE_X, pt.PI_Y, 0) * mocks.camera(), "tilt", pcb, (0, 0, 165))
    add("FPV camera", TILT * Pos(pt.FACE_X - 1.2, pt.FPV_Y, 0) * mocks.fpv(), "tilt", black, (0, 0, 165))
    add("Rear camera", mounts.rear_frame() * mocks.camera(), color=pcb, explode=(0, 0, 60))
    add("ToF sensor", mounts.tof_frame() * Pos(-6.5, 0, 0) * mocks.tof(), color=pcb, explode=(20, 0, 40))
    return out
