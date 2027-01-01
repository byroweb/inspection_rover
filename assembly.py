"""Where every part goes. Each item: name, solid, group ('fixed', 'pan' or 'tilt'), printed or
mock, colour, and an explode direction. Everything is at pan 0, tilt 0, in the plate frame."""
from dataclasses import dataclass, field

from build123d import *  # noqa: F401,F403
import params as P
from parts import covers, interface_plate, mocks, mounts, pan_tilt as pt, power_radio as pr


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
    "ribbon_liner": (interface_plate.make_liner, Rot(180, 0, 0), 1, "flange on the bed"),
    "pan_base": (pt.make_base, Rot(180, 0, 0), 1, "deck on the bed (upside down)"),
    "pan_shaft": (pt.make_shaft, Rot(180, 0, 0), 1, "gear on the bed, tube up; 0.12-0.16 mm layers"),
    "pan_servo_gear": (pt.make_servo_gear, Rot(180, 0, 0), 1, "top face on the bed, horn pocket up"),
    "pan_collar": (pt.make_collar, Rot(), 1, "flat"),
    "pan_yoke": (pt.make_yoke, Rot(), 1, "flat, arms up"),
    "tilt_bracket": (pt.make_tilt_bracket, Rot(0, 90, 0), 1, "camera face on the bed"),
    "gear_housing": (pt.make_gear_housing, Rot(180, 0, 0), 1, "roof on the bed"),
    "camera_pod": (pt.make_pod, Rot(0, 90, 0), 1, "face on the bed; supports inside the hood"),
    "servo_cap": (pt.make_servo_cap, Rot(-90, 0, 0), 1, "outer end on the bed"),
    "tail_panel": (mounts.make_tail_panel, Rot(0, 90, 0), 1, "face on the bed; supports under the curved edges"),
    "nose_panel": (mounts.make_nose_panel, Rot(0, 90, 0), 1, "face on the bed; supports under the curved edges"),
    "charge_plug": (mounts.make_port_plug, Rot(0, 90, 0), 1, "flange on the bed; TPU, no supports"),
    "tail_bracket": (mounts.make_tail_bracket, Rot(), 1, "base on the bed; supports under the posts"),
    "nose_bracket": (mounts.make_nose_bracket, Rot(), 1, "base on the bed; supports under the posts"),
    "switch_panel": (pr.make_switch_panel, Rot(), 1, "foot on the bed"),
    "vtx_tray": (pr.make_vtx_tray, Rot(), 1, "flat; small support under the antenna shelf"),
    "receiver_mast": (pr.make_receiver_mast, Rot(), 1, "foot on the bed"),
    "hull_front_left": (lambda: covers.make_hull_front(1), Rot(180, 0, 0), 1, "roof on the bed; supports under the sloped edges"),
    "hull_front_right": (lambda: covers.make_hull_front(-1), Rot(180, 0, 0), 1, "roof on the bed; supports under the sloped edges"),
    "hull_rear": (covers.make_hull_rear, Rot(180, 0, 0), 1, "roof on the bed; supports under the low tail deck"),
    "fender_front_left": (lambda: covers.make_fender(True, 1), Rot(), 1, "flat"),
    "fender_front_right": (lambda: covers.make_fender(True, -1), Rot(), 1, "flat"),
    "fender_rear_left": (lambda: covers.make_fender(False, 1), Rot(), 1, "flat"),
    "fender_rear_right": (lambda: covers.make_fender(False, -1), Rot(), 1, "flat"),
    "lifting_clip_a": (lambda: covers.make_clip(1), Rot(0, -90, 0), 2, "on its side, as placed; front left and rear right"),
    "lifting_clip_b": (lambda: covers.make_clip(-1), Rot(0, -90, 0), 2, "on its side, as placed; front right and rear left"),
    "ribbon_clamp": (pt.make_ribbon_clamp, Rot(), 6, "flat; two per clamping point"),
    "tether_eyelet": (mounts.make_eyelet, Rot(), 2, "foot on the bed, 100 % infill"),
}

PAN = Pos(*P.PAN_AT, 0)
YOKE = PAN * Pos(0, 0, pt.YOKE_Z)
TILT = YOKE * Pos(0, 0, P.TILT_AXIS)           # tilt axis is Y through this origin
SERVO_AT = PAN * Pos(0, pt.C, 0)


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
    olive, drab, trim = "#6b7045", "#575c3a", "#484d4c"
    out = []

    def add(name, shape, group="fixed", color=A, explode=(0, 0, 0), part=""):
        out.append(Item(name, shape, group, bool(part), color, explode, part))

    add("Interface plate", s["interface_plate"], part="interface_plate", color=B, explode=(0, 0, 25))
    add("Ribbon liner", s["ribbon_liner"], part="ribbon_liner", color=D, explode=(0, 0, 12))
    add("Pan base", PAN * s["pan_base"], part="pan_base", explode=(25, 0, 55))
    add("Pan collar", PAN * s["pan_collar"], "pan", part="pan_collar", color=C_, explode=(25, 0, 30))
    add("Pan shaft", PAN * s["pan_shaft"], "pan", part="pan_shaft", color=trim, explode=(25, 0, 95))
    add("Pan servo gear", SERVO_AT * s["pan_servo_gear"], part="pan_servo_gear", color=D, explode=(25, 25, 95))
    add("Yoke", YOKE * s["pan_yoke"], "pan", part="pan_yoke", color=trim, explode=(25, 0, 120))
    add("Tilt bracket", TILT * s["tilt_bracket"], "tilt", part="tilt_bracket", color=trim, explode=(25, 0, 165))
    add("Gear housing", PAN * s["gear_housing"], part="gear_housing", color=olive, explode=(25, 0, 108))
    add("Camera pod", TILT * s["camera_pod"], "tilt", part="camera_pod", color=olive, explode=(95, 0, 190))
    add("Head back shell", YOKE * s["servo_cap"], "pan", part="servo_cap", color=olive, explode=(25, 85, 120))
    add("Tail panel", mounts.tail_frame() * s["tail_panel"], part="tail_panel", color="#6b7045", explode=(-70, 0, -12))
    add("Charging plug", mounts.tail_frame() * s["charge_plug"], part="charge_plug", color=black, explode=(-95, 0, -12))
    add("Tail bracket", mounts.tail_frame() * s["tail_bracket"], part="tail_bracket", color=D, explode=(-35, 0, -12))
    add("Nose bracket", mounts.nose_frame() * s["nose_bracket"], part="nose_bracket", color=D, explode=(35, 0, -12))
    add("Kill switch panel", s["switch_panel"], part="switch_panel", color=trim, explode=(0, -35, 45))
    add("VTX tray", s["vtx_tray"], part="vtx_tray", color=trim, explode=(0, 35, 45))
    add("Receiver mast", s["receiver_mast"], part="receiver_mast", color=trim, explode=(-30, -35, 45))
    add("Kill switch", mocks.switch(), color="#8a2f2f", explode=(0, -60, 45))
    add("VTX", mocks.vtx(), color="#33679b", explode=(0, 35, 65))
    add("Video antenna", mocks.antenna(), color=black, explode=(0, 35, 90))
    add("Radio receiver", mocks.receiver(), color=pcb, explode=(-10, -35, 45))
    add("VTX fan", mocks.fan(), color=black, explode=(-60, 0, 100))
    for name, part, col, e in (("Hull front left", "hull_front_left", olive, (20, 70, 40)), ("Hull front right", "hull_front_right", olive, (20, -70, 40)),
                               ("Hull rear", "hull_rear", olive, (-60, 0, 130)),
                               ("Fender front left", "fender_front_left", drab, (20, 70, -10)), ("Fender front right", "fender_front_right", drab, (20, -70, -10)),
                               ("Fender rear left", "fender_rear_left", drab, (-40, 70, -10)), ("Fender rear right", "fender_rear_right", drab, (-40, -70, -10))):
        add(name, s[part], part=part, color=col, explode=e)
    for end in ("front", "rear"):
        for name, side in (("left", 1), ("right", -1)):
            which, move = covers.clip_place(end == "front", side)
            part = "lifting_clip_a" if which > 0 else "lifting_clip_b"
            add(f"Lifting clip {end} {name}", move * s[part], part=part, color=trim, explode=(20 if end == "front" else -40, 70 * side, 12))
    add("Nose panel", mounts.nose_frame() * s["nose_panel"], part="nose_panel", color=olive, explode=(70, 0, -12))
    for i, (x, y) in enumerate(P.TETHER_AT):
        add(f"Tether eyelet {i + 1}", Pos(x, y, 0) * s["tether_eyelet"], part="tether_eyelet", color=trim,
            explode=(-30, 20 if y > 0 else -20, 45))

    add("Front flashlight", TILT * Pos(P.LIGHT_FRONT - P.LIGHT_L / 2, pt.LIGHT_Y, 0) * mocks.light(), "tilt", black, (70, 0, 165))
    add("Rear flashlight", mounts.rear_light_frame() * Pos(-P.LIGHT_L / 2, 0, 0) * mocks.light(),
        color=black, explode=(-150, 0, 105))
    for i, z in enumerate((0, 3.3)):
        add(f"Yoke ribbon clamp {i + 1}", YOKE * Pos(-20, 0, P.M3_INSERT_HOLE + 1.2 + z) * s["ribbon_clamp"], "pan",
            part="ribbon_clamp", color=trim, explode=(10, 0, 128 + 8 * i))

    add("Chassis", mocks.chassis(), color=metal)
    add("Tracks", mocks.tracks(), color=dark)
    for name, which, board, color in (("Raspberry Pi 5", "pi", mocks.pi5, pcb), ("STM32 controller", "stm32", mocks.stm32, "#33679b")):
        add(name, mocks.board_place(which, board()), color=color)
        add(name.split()[0] + " standoffs", mocks.standoffs(which), color=metal)
    add("Pan servo", SERVO_AT * Pos(0, 0, P.RISER - P.PAN_DECK) * mocks.servo(), color="#3f6fb5",
        explode=(25, 0, 25))
    add("Tilt servo", TILT * Pos(0, pt.SERVO_Y + pt.ARM_T, 0) * Rot(90, 0, 0) * mocks.servo(),
        "pan", "#3f6fb5", (25, 40, 120))
    add("Pi camera", TILT * Pos(pt.FACE_X, pt.PI_Y, 0) * mocks.camera(), "tilt", pcb, (0, 0, 165))
    add("FPV camera", TILT * Pos(pt.FACE_X - 1.2, pt.FPV_Y, 0) * mocks.fpv(), "tilt", black, (0, 0, 165))
    add("Rear camera", mounts.rear_frame() * mocks.camera(), color=pcb, explode=(-40, 0, -12))
    add("ToF sensor", mounts.tof_frame() * Pos(-6.5, 0, 0) * mocks.tof(), color=pcb, explode=(30, 0, -10))
    return out
