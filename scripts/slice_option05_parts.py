"""
Surgically slices the high-resolution Option 05 artwork (_hires_robot.png 340x380
and _hires_tank.png 360x320) into clean articulated RGBA mecha sub-assemblies
for genuine 2.5D Spine-style rigid-body mechanical transformation & smooth run/idle rigging!
"""

from __future__ import annotations

import os
from typing import Dict, List, Tuple
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "extracted_sprites")
PARTS_DIR = os.path.join(EXT_DIR, "rig_parts")
os.makedirs(PARTS_DIR, exist_ok=True)


def poly_mask(size: Tuple[int, int], pts: List[Tuple[float, float]]) -> Image.Image:
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def subtract_polys(base_mask: Image.Image, holes: List[List[Tuple[float, float]]]) -> Image.Image:
    m = base_mask.copy()
    d = ImageDraw.Draw(m)
    for h in holes:
        d.polygon(h, fill=0)
    return m


def extract_part(src: Image.Image, mask: Image.Image) -> Image.Image:
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    arr_s = np.array(src, dtype=np.uint8)
    arr_m = np.array(mask, dtype=np.uint8)
    out_arr = arr_s.copy()
    out_arr[:, :, 3] = (arr_s[:, :, 3].astype(np.uint16) * arr_m.astype(np.uint16) // 255).astype(np.uint8)
    return Image.fromarray(out_arr, mode="RGBA")


def main() -> None:
    rob = Image.open(os.path.join(EXT_DIR, "_hires_robot.png")).convert("RGBA")  # 340 x 380
    tnk = Image.open(os.path.join(EXT_DIR, "_hires_tank.png")).convert("RGBA")   # 360 x 320
    rw, rh = rob.size
    tw, th = tnk.size

    # ------------------------------------------------------------------
    # 1. ROBOT ARTICULATED PARTS (measured pixel-accurately from _grid_robot.png!)
    # ------------------------------------------------------------------
    # Right-viewer large rear wing cluster (x=220..340, y=10..150)
    m_wing_r = poly_mask((rw, rh), [
        (225, 10), (340, 10), (340, 150), (282, 148), (242, 104), (218, 70),
    ])
    # Left-viewer rear spikes behind helmet (tight right edge avoiding red eye!)
    m_wing_l = poly_mask((rw, rh), [
        (28, 0), (88, 0), (80, 44), (66, 98), (36, 112), (24, 52),
    ])

    # Iconic TFP Head (long bullet cranium + twin silver ear-blades + cyclops eye + cheek clamps)
    m_head = poly_mask((rw, rh), [
        (68, 28), (112, 0), (248, 0), (268, 56), (264, 92),
        (206, 112), (168, 128), (118, 134), (78, 132), (62, 102), (56, 66),
    ])

    # Broad Armored Torso + Wide Dark-Grey Trapezoidal Chest Window + Left Shoulder Armor
    m_cannon_hole = [
        (182, 200), (235, 178), (318, 182), (326, 250), (275, 290),
        (172, 292), (156, 248),
    ]
    m_torso = poly_mask((rw, rh), [
        (48, 112), (118, 124), (176, 112), (236, 102), (290, 122),
        (294, 172), (256, 198), (206, 212), (174, 226), (118, 224),
        (74, 200), (54, 172), (38, 156), (20, 148), (28, 118),
    ])
    m_arm_r_cut = [
        (0, 160), (56, 150), (74, 194), (68, 250), (62, 315), (0, 315),
    ]
    m_torso = subtract_polys(m_torso, [m_arm_r_cut, m_cannon_hole])

    # Right Arm (viewer's left: lavender curved gauntlet + silver upper arm + 4 claws)
    m_arm_r = poly_mask((rw, rh), [
        (0, 152), (48, 148), (74, 182), (72, 244), (64, 316), (0, 316),
    ])

    # Compact Silver Waist + Pelvis Core
    m_waist = poly_mask((rw, rh), [
        (114, 212), (182, 212), (176, 270), (116, 270),
    ])

    # Left-viewer Leg (trimmed cleanly to exclude right-hand claw & waist!)
    m_leg_l = poly_mask((rw, rh), [
        (74, 232), (118, 232), (144, 278), (148, 362), (52, 362), (62, 290),
    ])
    # Right-viewer Leg (trimmed cleanly to exclude cannon muzzle corner & rear hose!)
    m_leg_r = poly_mask((rw, rh), [
        (188, 286), (222, 278), (258, 274), (272, 316), (284, 380), (182, 380),
    ])

    # 2-Bone Articulated Leg Sub-Parts (Thigh + Lower Shin/Boot) for ZERO hip/knee detachment in Sprint!
    # Clean Upper Thigh + Silver Knee Crest (from left-viewer leg top half, y=228..294)
    m_thigh_l = poly_mask((rw, rh), [
        (74, 228), (120, 228), (140, 274), (132, 298), (74, 298), (68, 266),
    ])
    # Clean Lower Shin + Armored Silver-Clawed Boot (from left-viewer leg bottom half, y=276..362)
    m_shin_l = poly_mask((rw, rh), [
        (68, 276), (136, 276), (148, 358), (52, 358), (62, 304),
    ])
    # Clean Near-Side Lower Shin + Boot (from right-viewer leg bottom half, y=288..380)
    m_shin_r = poly_mask((rw, rh), [
        (186, 288), (266, 282), (284, 380), (182, 380),
    ])

    # Massive Left Arm Hyperflux Cannon (charcoal top carapace + lavender sleeve + pink ring + silver square muzzle!)
    m_cannon_robot = poly_mask((rw, rh), [
        (158, 246), (190, 208), (236, 184), (318, 182), (314, 212),
        (292, 258), (254, 286), (196, 294), (160, 278),
    ])

    # ------------------------------------------------------------------
    # 2. TANK ARTICULATED PARTS (measured pixel-accurately from _grid_tank.png!)
    # ------------------------------------------------------------------
    # Top Horizontal Hyperflux Siege Cannon (cleanest un-occluded horizontal turret cannon!)
    m_tank_cannon = poly_mask((tw, th), [
        (42, 34), (112, 24), (156, 0), (258, 0), (262, 42),
        (236, 86), (166, 98), (104, 114), (42, 102),
    ])

    # Tank Tucked Head Cowl + Swept Silver Ear-Blades + Glowing Cyclops Eye (trimmed cleanly below cannon!)
    m_tank_head = poly_mask((tw, th), [
        (116, 104), (168, 96), (218, 86), (262, 54), (282, 108),
        (242, 158), (168, 170), (116, 154),
    ])

    # Tank Swept Rear Razor Wings (far right sleek angled fins!)
    m_tank_wings = poly_mask((tw, th), [
        (232, 128), (358, 88), (360, 172), (280, 186), (222, 164),
    ])

    # Tank Front Sloped Glass Chest Prow + Pink Glowing Underchassis
    m_tank_prow = poly_mask((tw, th), [
        (78, 152), (118, 134), (234, 152), (242, 216), (186, 264),
        (116, 264), (78, 218),
    ])

    # Tank Front-Left Clawed Tread Pod (cleanly excludes chest prow edge on right!)
    m_tank_tread_fl = poly_mask((tw, th), [
        (0, 172), (82, 168), (82, 218), (110, 248), (64, 284), (0, 264),
    ])

    # Tank Front-Right Clawed Tread Pod (cleanly excludes pink waist at top-left!)
    m_tank_tread_fr = poly_mask((tw, th), [
        (158, 224), (214, 200), (246, 202), (282, 250), (256, 320), (144, 320), (144, 254),
    ])

    # Tank Rear-Right Crawler Tread Pod (rear-flank pod)
    m_tank_tread_rr = poly_mask((tw, th), [
        (246, 178), (356, 168), (356, 268), (266, 282), (246, 232),
    ])

    parts: Dict[str, Image.Image] = {
        "rob_wing_l": extract_part(rob, m_wing_l),
        "rob_wing_r": extract_part(rob, m_wing_r),
        "rob_head": extract_part(rob, m_head),
        "rob_torso": extract_part(rob, m_torso),
        "rob_arm_r": extract_part(rob, m_arm_r),
        "rob_waist": extract_part(rob, m_waist),
        "rob_leg_l": extract_part(rob, m_leg_l),
        "rob_leg_r": extract_part(rob, m_leg_r),
        "rob_thigh_l": extract_part(rob, m_thigh_l),
        "rob_shin_l": extract_part(rob, m_shin_l),
        "rob_shin_r": extract_part(rob, m_shin_r),
        "rob_cannon": extract_part(rob, m_cannon_robot),
        "tnk_cannon": extract_part(tnk, m_tank_cannon),
        "tnk_head": extract_part(tnk, m_tank_head),
        "tnk_wings": extract_part(tnk, m_tank_wings),
        "tnk_prow": extract_part(tnk, m_tank_prow),
        "tnk_tread_fl": extract_part(tnk, m_tank_tread_fl),
        "tnk_tread_fr": extract_part(tnk, m_tank_tread_fr),
        "tnk_tread_rr": extract_part(tnk, m_tank_tread_rr),
    }

    for name, im in parts.items():
        im.save(os.path.join(PARTS_DIR, f"{name}.png"))

    # Render verification sheet of all sliced parts on dark background!
    cols = 4
    rows = 4
    cw, ch = 220, 220
    sheet = Image.new("RGBA", (cols * cw, rows * ch + 34), (18, 20, 32, 255))
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, 0, sheet.width, 34], fill=(12, 13, 22, 255))
    d.text((12, 10), "OPTION 05 SURGICAL ARTICULATED RIG PARTS VERIFICATION", fill=(244, 238, 255, 255))

    for idx, (name, im) in enumerate(parts.items()):
        r, c = divmod(idx, cols)
        x, y = c * cw, 34 + r * ch
        d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=(22, 24, 38, 255), outline=(66, 56, 98, 255))
        bb = im.getbbox()
        if bb:
            crop = im.crop(bb)
            sc = min(180 / crop.width, 180 / crop.height)
            rs = crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.LANCZOS)
            sheet.alpha_composite(rs, (x + (cw - rs.width) // 2, y + (ch - rs.height) // 2 + 6))
        d.text((x + 8, y + 6), name, fill=(230, 215, 255, 255))

    vpath = os.path.join(EXT_DIR, "_verify_rig_parts.png")
    sheet.save(vpath)
    print("Sliced", len(parts), "parts ->", vpath)


if __name__ == "__main__":
    main()
