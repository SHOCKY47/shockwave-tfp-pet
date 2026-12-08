"""
Option 05 TFP Shockwave — v2 High-Framerate Articulated Animation & .codex-pet Production Engine.

Fixes EVERY animation critique to AAA quality while staying 100% locked to candidates/05_dark_ide_neon.jpg:
  1. Silky 36-frame @ 20fps Idle with 10-frame curved mechanical shutter blink strictly clipped inside optic socket
  2. Silky 16-frame @ 20fps Zero-Twitch Heavy Mecha Sprint (articulated Option 05 limbs + dynamic spiked hose)
  3. True 5-Beat Mechanical Transformer Hinge-and-Gantry Transformation (Robot <-> H-Tank, ZERO flash cloud!)
  4. High-framerate Cybertronian H-Tank Drive + Charge + Hyperflux Singularity Blast
  5. Intricate 3D-Projected Spinning Holographic Earth Globe (real spherical continents + 23.5 deg tilt + target pins)
  6. Comic Jagged Polygon Speech Bubble ("ILLOGICAL!") in bold crimson manga style during Error Overload
  7. Exports clean .codex-pet v1 (8x9) & v2 (8x11) bundles + high-richness Orca Plugin Atlas!
"""

from __future__ import annotations

import json
import math
import os
import zipfile
from typing import Dict, List, Sequence, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "extracted_sprites")
PARTS_DIR = os.path.join(EXT_DIR, "rig_parts")
GIFS_DIR = os.path.join(ROOT, "gifs")
DIST_DIR = os.path.join(ROOT, "dist")
AUDIT_DIR = os.path.join(DIST_DIR, "audit_strips")

CW, CH = 192, 208
BASELINE_Y = 203  # Matches ultron-2 exact ground baseline!
# Internal supersampled rig stage (2x native cell = 384 x 416 for razor-clean rotations!)
SW, SH = 384, 416
S_BASE_Y = BASELINE_Y * 2  # 406

for d in (GIFS_DIR, DIST_DIR, AUDIT_DIR):
    os.makedirs(d, exist_ok=True)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(t: float) -> float:
    x = clamp(t, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def ease_out_cubic(t: float) -> float:
    x = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(t: float) -> float:
    x = clamp(t, 0.0, 1.0)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(t: float) -> float:
    x = clamp(t, 0.0, 1.0)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def load_font(size: int):
    for p in (
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
    ):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Rigid-Body Pivot Compositor (2x Supersampled, Zero Cropping!)
# ---------------------------------------------------------------------------

def composite_part(
    canvas: Image.Image,
    part: Image.Image,
    pivot_src: Tuple[float, float],
    dest_pivot: Tuple[float, float],
    angle_deg: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
    opacity: float = 1.0,
) -> None:
    """
    Places a rigid mecha bitmap part on `canvas` by scaling around `pivot_src`,
    rotating clockwise by `angle_deg`, and landing `pivot_src` at `dest_pivot`.
    """
    if opacity <= 0.01 or abs(sx) < 0.02 or abs(sy) < 0.02:
        return
    bb = part.getbbox()
    if not bb:
        return
    x0, y0, x1, y1 = bb
    crop = part.crop(bb)
    px = (pivot_src[0] - x0) * sx
    py = (pivot_src[1] - y0) * sy

    nw = max(1, int(round(crop.width * abs(sx))))
    nh = max(1, int(round(crop.height * abs(sy))))
    scaled = crop.resize((nw, nh), Image.LANCZOS)
    if sx < 0:
        scaled = scaled.transpose(Image.FLIP_LEFT_RIGHT)
        px = nw - px

    if abs(angle_deg) > 0.05:
        # PIL rotate is CCW, so negate for intuitive clockwise degrees
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        # Rotate with expand=True; track exact pivot coordinate inside expanded bbox
        cx0, cy0 = nw * 0.5, nh * 0.5
        rot = scaled.rotate(-angle_deg, resample=Image.BICUBIC, expand=True)
        cx1, cy1 = rot.width * 0.5, rot.height * 0.5
        dx, dy = px - cx0, py - cy0
        rpx = cx1 + dx * ca - dy * sa
        rpy = cy1 + dx * sa + dy * ca
        img_final = rot
    else:
        img_final = scaled
        rpx, rpy = px, py

    if opacity < 0.995:
        arr = np.array(img_final, dtype=np.float32)
        arr[:, :, 3] *= clamp(opacity, 0.0, 1.0)
        img_final = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    dx0 = int(round(dest_pivot[0] - rpx))
    dy0 = int(round(dest_pivot[1] - rpy))
    # Safely clip/alpha_composite onto canvas even when partially out of bounds
    ix0 = max(0, dx0)
    iy0 = max(0, dy0)
    ix1 = min(canvas.width, dx0 + img_final.width)
    iy1 = min(canvas.height, dy0 + img_final.height)
    if ix1 > ix0 and iy1 > iy0:
        sub = img_final.crop((ix0 - dx0, iy0 - dy0, ix1 - dx0, iy1 - dy0))
        canvas.alpha_composite(sub, (ix0, iy0))


def draw_dynamic_spiked_hose(
    canvas: Image.Image,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    radius: float = 11.0,
    segments: int = 12,
    spike_side: int = 1,
    phase: float = 0.0,
) -> None:
    """
    Renders Option 05's exact spiked silver-and-neon-pink flexible tread-hose dynamically
    between any two live articulated joint points (back reactor port <-> cannon breech)!
    """
    d = ImageDraw.Draw(canvas)

    def bez(t: float) -> Tuple[float, float]:
        m = 1.0 - t
        return (
            m**3 * p0[0] + 3 * m**2 * t * p1[0] + 3 * m * t**2 * p2[0] + t**3 * p3[0],
            m**3 * p0[1] + 3 * m**2 * t * p1[1] + 3 * m * t**2 * p2[1] + t**3 * p3[1],
        )

    def tan(t: float) -> Tuple[float, float]:
        m = 1.0 - t
        return (
            3 * m**2 * (p1[0] - p0[0]) + 6 * m * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0]),
            3 * m**2 * (p1[1] - p0[1]) + 6 * m * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1]),
        )

    pts = [bez(i / 28.0) for i in range(29)]

    # 1. Dark charcoal trapezoidal tank-tread spikes sticking out along outer curve
    for i in range(1, segments):
        t = clamp((i + (phase % 1.0) * 0.2) / segments, 0.08, 0.92)
        x, y = bez(t)
        tx, ty = tan(t)
        tl = math.hypot(tx, ty) or 1.0
        ux, uy = tx / tl, ty / tl
        nx, ny = -uy * spike_side, ux * spike_side
        b1 = (x - ux * 5.0 + nx * (radius * 0.6), y - uy * 5.0 + ny * (radius * 0.6))
        b2 = (x + ux * 5.0 + nx * (radius * 0.6), y + uy * 5.0 + ny * (radius * 0.6))
        t2 = (x + ux * 3.0 + nx * (radius + 10.5), y + uy * 3.0 + ny * (radius + 10.5))
        t1 = (x - ux * 3.0 + nx * (radius + 10.5), y - uy * 3.0 + ny * (radius + 10.5))
        d.polygon([b1, b2, t2, t1], fill=(78, 82, 98, 255), outline=(44, 38, 64, 255))

    # 2. Dark plum ink outline + silver tube + glowing pink core line
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(44, 38, 64, 255), width=int(radius * 2 + 6))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(208, 212, 228, 255), width=int(radius * 2 - 2))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(244, 134, 234, 255), width=max(4, int(radius * 0.8)))
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(255, 220, 252, 255), width=max(2, int(radius * 0.35)))

    # 3. Crisp metallic ring bands across segments
    for i in range(1, segments):
        t = i / segments
        x, y = bez(t)
        tx, ty = tan(t)
        tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl, tx / tl
        d.line(
            [(x - nx * radius, y - ny * radius), (x + nx * radius, y + ny * radius)],
            fill=(44, 38, 64, 255),
            width=3,
        )


# ---------------------------------------------------------------------------
# Silky Curved Mechanical Shutter Blink (Clipped 100% Inside Circular Optic!)
# ---------------------------------------------------------------------------

def apply_silky_optic_blink(head_img: Image.Image, blink: float) -> Image.Image:
    """
    Draws smooth upper + lower curved dark-lavender mechanical shutter eyelids
    strictly clipped INSIDE the exact circular cyclops eye socket of rob_head
    (center=(104, 93), r=28 in 340x380 hires coords). ZERO overshoot!
    """
    if blink <= 0.02:
        return head_img
    out = head_img.copy()
    ox, oy, r = 104, 93, 27

    # Build strict circular clip mask matching the inner cyclops lens!
    clip = Image.new("L", out.size, 0)
    ImageDraw.Draw(clip).ellipse([ox - r, oy - r, ox + r, oy + r], fill=255)

    lid_layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lid_layer)

    # Upper lid descends 62% of travel; lower lid rises 38% -> authentic expressive robot eye!
    close = clamp(blink, 0.0, 1.0)
    top_y = (oy - r) + (2 * r) * (0.60 * close)
    bot_y = (oy + r) - (2 * r) * (0.40 * close)

    # Upper armored eyelid (lavender-plum with specular bevel + dark ink rim!)
    d.rectangle([ox - r - 4, oy - r - 4, ox + r + 4, int(round(top_y))], fill=(106, 94, 164, 255))
    d.line([(ox - r - 2, int(round(top_y)) - 3), (ox + r + 2, int(round(top_y)) - 3)], fill=(154, 142, 214, 255), width=3)
    d.line([(ox - r - 2, int(round(top_y))), (ox + r + 2, int(round(top_y)))], fill=(42, 36, 66, 255), width=4)

    # Lower armored eyelid
    d.rectangle([ox - r - 4, int(round(bot_y)), ox + r + 4, oy + r + 4], fill=(82, 72, 134, 255))
    d.line([(ox - r - 2, int(round(bot_y))), (ox + r + 2, int(round(bot_y)))], fill=(42, 36, 66, 255), width=4)

    # When nearly closed, emit a sleek thin warm crimson horizontal gleam along the seam
    if close > 0.78:
        seam_y = int(round((top_y + bot_y) * 0.5))
        d.line([(ox - 16, seam_y), (ox + 16, seam_y)], fill=(255, 130, 96, 230), width=3)

    # Apply strict circular socket mask so eyelids NEVER spill onto helmet rim!
    l_arr = np.array(lid_layer, dtype=np.uint8)
    c_arr = np.array(clip, dtype=np.uint8)
    l_arr[:, :, 3] = (l_arr[:, :, 3].astype(np.uint16) * c_arr.astype(np.uint16) // 255).astype(np.uint8)
    out.alpha_composite(Image.fromarray(l_arr, mode="RGBA"))
    return out


# ---------------------------------------------------------------------------
# Intricate 3D-Projected Spinning Holographic Earth Globe (4x Supersampled!)
# ---------------------------------------------------------------------------

# Stylized accurate simplified world continent outlines (lon_deg, lat_deg)
CONTINENTS: List[List[Tuple[float, float]]] = [
    # North America
    [(-162, 62), (-140, 68), (-110, 68), (-82, 62), (-64, 46), (-76, 34), (-82, 25),
     (-96, 24), (-106, 20), (-116, 32), (-125, 48), (-142, 58)],
    # South America
    [(-79, 9), (-62, 10), (-48, 0), (-36, -8), (-41, -23), (-55, -36), (-68, -53),
     (-74, -44), (-72, -20), (-80, -4)],
    # Greenland
    [(-52, 60), (-42, 62), (-22, 74), (-32, 82), (-58, 78)],
    # Europe
    [(-9, 38), (2, 43), (-4, 49), (10, 56), (22, 68), (44, 66), (48, 52), (34, 44),
     (24, 38), (12, 42), (0, 38)],
    # Africa
    [(-16, 15), (-6, 35), (12, 34), (32, 31), (42, 12), (50, 11), (40, -10), (32, -26),
     (20, -34), (14, -22), (10, 3), (-6, 5)],
    # Asia
    [(34, 42), (48, 52), (62, 68), (108, 72), (148, 68), (168, 62), (142, 52), (130, 36),
     (120, 24), (108, 12), (98, 16), (86, 22), (76, 8), (68, 24), (56, 26), (42, 14), (36, 34)],
    # Australia
    [(114, -22), (132, -12), (144, -14), (153, -28), (146, -38), (134, -34), (116, -34)],
    # Japan / SE Asia islands
    [(131, 32), (141, 37), (144, 43), (138, 39)],
]

# Glowing neon-pink Cybertronian Energon / Space Bridge target pins on Earth
EARTH_PINS: List[Tuple[float, float]] = [
    (-115.0, 36.0),  # Jasper, Nevada (Transformers: Prime main setting!)
    (116.0, 39.0),   # East Asia Energon vein
    (28.0, 48.0),    # Eurasia Predacon fossil site
    (-58.0, -24.0),  # South America Space Bridge relay
]


def project_sphere(lon_deg: float, lat_deg: float, spin_deg: float, tilt_deg: float = 23.5) -> Tuple[float, float, float]:
    """Projects (lon, lat) onto tilted unit 3D sphere; returns (x, y, z) where z > 0 faces viewer."""
    lam = math.radians(lon_deg + spin_deg)
    phi = math.radians(lat_deg)
    # Standard sphere coords (y up)
    x0 = math.cos(phi) * math.sin(lam)
    y0 = math.sin(phi)
    z0 = math.cos(phi) * math.cos(lam)
    # Apply axial tilt around Z axis (and slight -14 deg pitch toward viewer so northern hemisphere shines)
    ta = math.radians(tilt_deg)
    x1 = x0 * math.cos(ta) - y0 * math.sin(ta)
    y1 = x0 * math.sin(ta) + y0 * math.cos(ta)
    z1 = z0
    pa = math.radians(-14.0)
    y2 = y1 * math.cos(pa) - z1 * math.sin(pa)
    z2 = y1 * math.sin(pa) + z1 * math.cos(pa)
    return (x1, -y2, z2)  # screen y points down


def render_earth_hologram(size: int, spin_deg: float, pulse: float) -> Image.Image:
    """
    Renders a finely detailed, 2x supersampled 3D rotating cyan-blue & neon-pink
    Cybertronian Holographic Earth Globe with tilted wireframe, continents, orbital rings & pins!
    """
    S = size * 2  # Supersample 2x for razor-fine glowing holographic lines!
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    dg = ImageDraw.Draw(glow_layer)

    cx, cy = S * 0.5, S * 0.5
    R = S * 0.34

    # 1. Outer translucent holographic atmosphere orb
    d.ellipse([cx - R - 4, cy - R - 4, cx + R + 4, cy + R + 4], fill=(16, 68, 118, 86))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(22, 92, 152, 112), outline=(112, 238, 255, 230), width=3)
    dg.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(76, 224, 255, 220), width=6)

    # 2. Curved 3D Latitude & Longitude Graticule Lines
    for lat in (-60, -30, 0, 30, 60):
        pts_f: List[Tuple[float, float]] = []
        pts_b: List[Tuple[float, float]] = []
        for step in range(0, 361, 10):
            x, y, z = project_sphere(step, lat, spin_deg)
            pt = (cx + x * R, cy + y * R)
            if z >= 0:
                if pts_f:
                    d.line([pts_f[-1], pt], fill=(92, 226, 255, 130 if lat != 0 else 185), width=2 if lat == 0 else 1)
                pts_f.append(pt)
                pts_b = []
            else:
                if pts_b:
                    d.line([pts_b[-1], pt], fill=(54, 150, 198, 52), width=1)
                pts_b.append(pt)
                pts_f = []

    for lon in range(0, 360, 30):
        pts_f = []
        pts_b = []
        for lat in range(-85, 86, 8):
            x, y, z = project_sphere(lon, lat, spin_deg)
            pt = (cx + x * R, cy + y * R)
            if z >= 0:
                if pts_f:
                    d.line([pts_f[-1], pt], fill=(92, 226, 255, 115), width=1)
                pts_f.append(pt)
                pts_b = []
            else:
                if pts_b:
                    d.line([pts_b[-1], pt], fill=(54, 150, 198, 45), width=1)
                pts_b.append(pt)
                pts_f = []

    # 3. 3D Projected World Continents (back hemisphere soft ghost + front hemisphere luminous cyan-emerald!)
    for poly in CONTINENTS:
        # Subdivide edges slightly so polygons hug the spherical curvature cleanly
        dense: List[Tuple[float, float]] = []
        for i in range(len(poly)):
            a = poly[i]
            b = poly[(i + 1) % len(poly)]
            for k in range(3):
                t = k / 3.0
                dense.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))

        proj = [project_sphere(lo, la, spin_deg) for lo, la in dense]
        front_pts = [(cx + x * R, cy + y * R) for x, y, z in proj if z > -0.05]
        back_pts = [(cx + x * R, cy + y * R) for x, y, z in proj if z <= 0.05]

        if len(back_pts) >= 3:
            d.polygon(back_pts, fill=(44, 148, 196, 48))
        if len(front_pts) >= 3:
            d.polygon(front_pts, fill=(84, 242, 228, 168), outline=(188, 255, 255, 235))
            dg.polygon(front_pts, outline=(90, 248, 236, 150))

    # 4. Glowing Neon-Pink Cybertronian Target Pins Orbiting on Continents!
    for idx, (lo, la) in enumerate(EARTH_PINS):
        x, y, z = project_sphere(lo, la, spin_deg)
        if z > 0.08:
            px, py = cx + x * R, cy + y * R
            pr = 4.0 + 2.5 * math.sin(pulse * math.tau + idx * 1.5)
            dg.ellipse([px - pr * 2.1, py - pr * 2.1, px + pr * 2.1, py + pr * 2.1], outline=(255, 110, 238, 200), width=2)
            d.ellipse([px - pr, py - pr, px + pr, py + pr], outline=(255, 140, 244, 245), width=2)
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 236, 255, 255))

    # 5. Tilted Orbital Cybertronian Satellite Ring & Curved HUD Brackets!
    ring_pts_front = []
    ring_pts_back = []
    for deg in range(0, 361, 8):
        rad = math.radians(deg)
        rx = math.cos(rad) * R * 1.32
        ry = math.sin(rad) * R * 0.36
        # Tilt ring by -22 deg
        a = math.radians(-22)
        tx = cx + rx * math.cos(a) - ry * math.sin(a)
        ty = cy + rx * math.sin(a) + ry * math.cos(a)
        if math.sin(rad) >= 0:
            ring_pts_front.append((tx, ty))
        else:
            ring_pts_back.append((tx, ty))
    if len(ring_pts_back) > 1:
        d.line(ring_pts_back, fill=(244, 130, 236, 95), width=2)
    if len(ring_pts_front) > 1:
        d.line(ring_pts_front, fill=(255, 152, 244, 215), width=3)
        dg.line(ring_pts_front, fill=(245, 120, 235, 160), width=5)

    # Orbiting mini Cybertronian satellite dot along ring
    sat_rad = math.radians(spin_deg * 2.0)
    srx, sry = math.cos(sat_rad) * R * 1.32, math.sin(sat_rad) * R * 0.36
    a = math.radians(-22)
    stx = cx + srx * math.cos(a) - sry * math.sin(a)
    sty = cy + srx * math.sin(a) + sry * math.cos(a)
    d.ellipse([stx - 4, sty - 4, stx + 4, sty + 4], fill=(255, 242, 255, 255))
    dg.ellipse([stx - 7, sty - 7, stx + 7, sty + 7], fill=(255, 120, 240, 220))

    # Crisp holographic scanlines across globe
    for sy in range(int(cy - R), int(cy + R), 6):
        d.line([(cx - R, sy), (cx + R, sy)], fill=(190, 250, 255, 22), width=1)

    # Outer curved HUD corner reticles
    hud_r = R * 1.22
    for start_a in (205, 315, 25, 135):
        d.arc([cx - hud_r, cy - hud_r, cx + hud_r, cy + hud_r], start_a, start_a + 32, fill=(120, 238, 255, 195), width=2)

    # Soft glow bloom composite + downsample cleanly to target size
    blurred = glow_layer.filter(ImageFilter.GaussianBlur(radius=4.5))
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(blurred)
    out.alpha_composite(img)
    return out.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Comic Jagged Red Polygon Speech Bubble ("ILLOGICAL!")
# ---------------------------------------------------------------------------

def draw_comic_illogical_bubble(canvas: Image.Image, scale: float = 1.0, shake_x: float = 0.0, shake_y: float = 0.0) -> None:
    """
    Draws a bold manga/comic spiky crimson-red polygon speech bubble with stylized
    red "ILLOGICAL!" typography pointing cleanly at Shockwave's head (2x supersampled canvas).
    """
    if scale <= 0.05:
        return
    # Positioned upper-left/top-right in 384x416 space where Shockwave's silhouette has clean sky room
    bx, by = 262 + shake_x, 62 + shake_y
    bw, bh = 104 * scale, 44 * scale

    # Spiky 14-point manga shout polygon + tail pointing cleanly at Shockwave's helmet brow (NOT into eye!)
    pts: List[Tuple[float, float]] = []
    n_spikes = 14
    for i in range(n_spikes * 2):
        ang = (i / (n_spikes * 2)) * math.tau - 0.15
        deg = (math.degrees(ang) + 360) % 360
        is_outer = (i % 2 == 0)
        rx = bw * (1.04 if is_outer else 0.84)
        ry = bh * (1.08 if is_outer else 0.82)
        if 125 <= deg <= 152 and is_outer:
            # Crisp pointer tail stops cleanly at helmet edge without covering his glowing optic!
            pts.append((bx - bw * 0.90, by + bh * 1.12))
        else:
            pts.append((bx + math.cos(ang) * rx, by + math.sin(ang) * ry))

    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Outer crimson glow + comic drop shadow
    shadow_pts = [(x + 4, y + 5) for x, y in pts]
    d.polygon(shadow_pts, fill=(140, 12, 34, 175))
    # Bold red comic polygon fill (deep dark-crimson interior so bright red/white lettering POPS!)
    d.polygon(pts, fill=(38, 12, 26, 245), outline=(255, 38, 66, 255))
    # Thick double comic border + inner warning rim
    for k in range(len(pts)):
        d.line([pts[k], pts[(k + 1) % len(pts)]], fill=(255, 42, 72, 255), width=max(2, int(5 * scale)))
    inner_pts = [(bx + (x - bx) * 0.88, by + (y - by) * 0.86) for x, y in pts]
    d.polygon(inner_pts, outline=(255, 130, 148, 170))

    # Stylized bold crimson-red comic lettering "ILLOGICAL!"
    fsize = max(12, int(round(32 * scale)))
    font = load_font(fsize)
    text = "ILLOGICAL!"
    tb = d.textbbox((0, 0), text, font=font)
    tw_t, th_t = tb[2] - tb[0], tb[3] - tb[1]
    tx = bx - tw_t * 0.5
    ty = by - th_t * 0.56

    # Thick dark outline + bright crimson fill + crisp hot top glint
    for ox, oy in ((-2, -2), (2, -2), (-2, 2), (2, 2), (0, 3)):
        d.text((tx + ox, ty + oy), text, fill=(16, 4, 12, 255), font=font)
    d.text((tx, ty), text, fill=(255, 46, 74, 255), font=font)
    d.text((tx, ty - 1), text, fill=(255, 110, 122, 210), font=font)

    glow = layer.filter(ImageFilter.GaussianBlur(radius=4.0))
    canvas.alpha_composite(glow)
    canvas.alpha_composite(layer)


# ---------------------------------------------------------------------------
# Articulated Option 05 Rig Renderer (Idle, Run, 5-Beat Mechanical Transform!)
# ---------------------------------------------------------------------------

class Option05Rig:
    def __init__(self):
        self.parts: Dict[str, Image.Image] = {}
        for fn in os.listdir(PARTS_DIR):
            if fn.endswith(".png"):
                self.parts[fn[:-4]] = Image.open(os.path.join(PARTS_DIR, fn)).convert("RGBA")
        # Create a subtly shaded far-side copy of the side-3/4 profile shin & thigh for clean depth separation!
        def darken_depth(im: Image.Image, factor: float = 0.84) -> Image.Image:
            arr = np.array(im, dtype=np.float32)
            arr[:, :, :3] *= factor
            return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
        self.parts["rob_thigh_far"] = darken_depth(self.parts["rob_thigh_l"], 0.84)
        self.parts["rob_shin_far"] = darken_depth(self.parts["rob_shin_l"], 0.84)
        self.hires_robot = Image.open(os.path.join(EXT_DIR, "_hires_robot.png")).convert("RGBA")
        self.hires_tank = Image.open(os.path.join(EXT_DIR, "_hires_tank.png")).convert("RGBA")

    def draw_articulated_leg(
        self,
        canvas: Image.Image,
        hip_pos: Tuple[float, float],
        thigh_deg: float,
        knee_bend_deg: float,
        thigh_part: Image.Image,
        shin_part: Image.Image,
        shin_pivot: Tuple[float, float],
        scale: float = 1.0,
    ) -> Tuple[float, float]:
        """
        Draws a mechanically sealed 2-bone (Hip -> Thigh -> Knee -> Shin/Boot) Option 05 leg
        with dark-charcoal hip & knee ball-joints so ZERO hip or knee detachment can ever occur!
        Returns exact world foot coordinate (fx, fy).
        """
        hx, hy = hip_pos
        d = ImageDraw.Draw(canvas)

        # 1. Sealed mechanical hip ball-joint inside pelvis socket
        r_hip = 16.0 * scale
        d.ellipse([hx - r_hip, hy - r_hip, hx + r_hip, hy + r_hip], fill=(64, 68, 84, 255), outline=(42, 36, 66, 255), width=3)

        # 2. Compute knee world position from locked hip pivot
        l_thigh = 40.0 * scale
        t_rad = math.radians(thigh_deg)
        kx = hx - l_thigh * math.sin(t_rad)
        ky = hy + l_thigh * math.cos(t_rad)

        # 3. Upper Thigh bitmap (Option 05 thigh + silver knee crest) pinned to hip!
        composite_part(
            canvas,
            thigh_part,
            (102, 246),
            (hx, hy),
            angle_deg=thigh_deg,
            sx=scale,
            sy=scale,
        )

        # 4. Sealed mechanical knee cylinder joint (bridges thigh -> shin smoothly up to 60 deg bend!)
        r_kn = 15.0 * scale
        d.ellipse([kx - r_kn, ky - r_kn, kx + r_kn, ky + r_kn], fill=(56, 60, 74, 255), outline=(42, 36, 66, 255), width=3)
        d.ellipse([kx - r_kn * 0.45, ky - r_kn * 0.45, kx + r_kn * 0.45, ky + r_kn * 0.45], fill=(168, 174, 196, 255))

        # 5. Lower Armored Shin & Silver-Clawed Boot pinned directly to knee pivot!
        shin_deg = thigh_deg + knee_bend_deg
        composite_part(
            canvas,
            shin_part,
            shin_pivot,
            (kx, ky),
            angle_deg=shin_deg,
            sx=scale,
            sy=scale,
        )

        # Return approximate foot heel world position for accurate ground-friction sparks
        l_shin = 66.0 * scale
        s_rad = math.radians(shin_deg)
        return (kx - l_shin * math.sin(s_rad), ky + l_shin * math.cos(s_rad))

    def render_robot_pose(
        self,
        *,
        facing_right: bool = False,
        body_dx: float = 0.0,
        body_dy: float = 0.0,
        body_tilt: float = 0.0,
        head_dy: float = 0.0,
        head_tilt: float = 0.0,
        blink: float = 0.0,
        wing_rot: float = 0.0,
        arm_r_rot: float = 0.0,
        arm_r_dx: float = 0.0,
        arm_r_dy: float = 0.0,
        cannon_rot: float = 0.0,
        cannon_dx: float = 0.0,
        cannon_dy: float = 0.0,
        use_2bone_legs: bool = False,
        thigh_f_deg: float = 0.0,
        knee_f_deg: float = 0.0,
        thigh_n_deg: float = 0.0,
        knee_n_deg: float = 0.0,
        hose_sway: float = 0.0,
        friction_phase: float = -1.0,
        earth_spin: float = -1.0,
        earth_pulse: float = 0.0,
    ) -> Image.Image:
        """
        Assembles Shockwave from our high-res Option 05 bitmap parts on 384x416 canvas,
        then cleanly downsamples to native 192x208 .codex-pet cell!
        """
        c = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        ox = 22.0 + body_dx
        oy = 28.0 + body_dy

        # Helper for body-attached pivot coords (applying subtle torso lean around hip pivot (152, 232))
        hip_px, hip_py = ox + 152.0, oy + 232.0
        b_rad = math.radians(body_tilt)
        cb, sb = math.cos(b_rad), math.sin(b_rad)

        def upper_pt(sx: float, sy: float) -> Tuple[float, float]:
            dx = (ox + sx) - hip_px
            dy = (oy + sy) - hip_py
            return (hip_px + dx * cb - dy * sb, hip_py + dx * sb + dy * cb)

        # 1. Rear Back-Wings (pivot cleanly behind shoulders!)
        composite_part(c, self.parts["rob_wing_l"], (62, 102), upper_pt(62, 102), angle_deg=body_tilt - wing_rot)
        composite_part(c, self.parts["rob_wing_r"], (242, 114), upper_pt(242, 114), angle_deg=body_tilt + wing_rot)

        # 2. Articulated Spiked Power Hose (dynamic Bézier linking dorsal port -> cannon breech!)
        hose_start = upper_pt(258, 178)
        can_piv = upper_pt(248 + cannon_dx, 198 + cannon_dy)
        cr = math.radians(body_tilt + cannon_rot)
        bx = can_piv[0] + 26 * math.cos(cr) - 42 * math.sin(cr)
        by = can_piv[1] + 26 * math.sin(cr) + 42 * math.cos(cr)
        draw_dynamic_spiked_hose(
            c,
            hose_start,
            (hose_start[0] + 64 + hose_sway, hose_start[1] + 44),
            (bx + 44 + hose_sway, by + 68),
            (bx - 12, by + 34),
            radius=9.5,
            segments=10,
            spike_side=1,
        )

        # 3. Heavy Articulated Legs (100% locked inside Pelvis Hip Sockets — ZERO hip disconnection!)
        foot_f = (ox + 100, S_BASE_Y - 4)
        foot_n = (ox + 220, S_BASE_Y - 4)
        if use_2bone_legs:
            # Far hip socket & Near hip socket at matching hip height, pinned solidly inside pelvis!
            hip_f = upper_pt(124, 248)
            hip_n = upper_pt(178, 248)
            # Mechanical dark-charcoal pelvic chassis housing sealing BOTH hip sockets together
            dp = ImageDraw.Draw(c)
            dp.rounded_rectangle(
                [min(hip_f[0], hip_n[0]) - 22, min(hip_f[1], hip_n[1]) - 18,
                 max(hip_f[0], hip_n[0]) + 22, max(hip_f[1], hip_n[1]) + 20],
                radius=14,
                fill=(54, 58, 74, 255),
                outline=(42, 36, 66, 255),
                width=3,
            )
            # Draw Far Leg FIRST using shaded side-3/4 profile leg (BOTH feet point cleanly in walking direction!)
            foot_f = self.draw_articulated_leg(
                c, hip_f, thigh_f_deg, knee_f_deg,
                self.parts["rob_thigh_far"], self.parts["rob_shin_far"], (102, 286), scale=0.95
            )
            # Draw Compact Silver Waist OVER hip bridge so pelvis-to-thigh seam looks 100% solid!
            composite_part(c, self.parts["rob_waist"], (150, 236), upper_pt(150, 236), angle_deg=body_tilt * 0.65)
            # Draw Near Leg IN FRONT using crisp full-brightness side-3/4 profile leg (ZERO front-facing limping foot!)
            foot_n = self.draw_articulated_leg(
                c, hip_n, thigh_n_deg, knee_n_deg,
                self.parts["rob_thigh_l"], self.parts["rob_shin_l"], (102, 286), scale=0.98
            )
        else:
            composite_part(c, self.parts["rob_leg_l"], (112, 246), (ox + 112, oy + 246))
            composite_part(c, self.parts["rob_leg_r"], (218, 286), (ox + 218, oy + 286))
            composite_part(c, self.parts["rob_waist"], (150, 236), upper_pt(150, 236), angle_deg=body_tilt * 0.6)

        # 3b. Physically Accurate Ground-Friction Kick-Up Dust & Streaks (behind pushing heel!)
        # In pre-flip left-facing space, Shockwave sprints LEFT (-x), so ground friction kicks RIGHT (+x) & UP (-y)!
        if friction_phase >= 0.0:
            # Pick whichever foot is currently pushing backward near the ground (highest x, lowest y)
            push_x = max(foot_f[0], foot_n[0]) + 16.0
            push_y = S_BASE_Y - 6.0
            df = ImageDraw.Draw(c)
            # Crisp anime ground-friction speed lines skimming BACKWARD (+x) behind pushing heel!
            u1 = (friction_phase * 2.0) % 1.0
            u2 = (friction_phase * 2.0 + 0.5) % 1.0
            for idx_u, uu in enumerate((u1, u2)):
                fade = 1.0 - uu
                if fade < 0.08:
                    continue
                # Friction dash kicking straight backward (+x)
                sx0 = push_x + 4 + uu * 28
                sx1 = sx0 + 26 * fade
                sy0 = push_y - idx_u * 6
                df.line([(sx0, sy0), (sx1, sy0 - 2 * fade)], fill=(246, 150, 238, int(215 * fade)), width=3)
                # Rising small dust cloud puff drifting BACKWARD (+x) and UPWARD (-y)
                px_d = push_x + 12 + uu * 46
                py_d = push_y - 4 - uu * 26 - idx_u * 4
                pr_d = max(2.0, (1.0 - uu * 0.65) * 9.5)
                df.ellipse([px_d - pr_d, py_d - pr_d, px_d + pr_d, py_d + pr_d], fill=(182, 168, 224, int(170 * fade)))
                df.ellipse([px_d - pr_d * 0.5, py_d - pr_d * 0.5, px_d + pr_d * 0.5, py_d + pr_d * 0.5], fill=(252, 206, 250, int(195 * fade)))

        # 5. Right Claw Arm (viewer left — Shoulder Pivot (48, 166))
        composite_part(
            c,
            self.parts["rob_arm_r"],
            (48, 166),
            upper_pt(48 + arm_r_dx, 166 + arm_r_dy),
            angle_deg=body_tilt + arm_r_rot,
        )

        # 6. Broad Torso + Smoky-Grey Trapezoidal Chest Window
        composite_part(c, self.parts["rob_torso"], (152, 168), upper_pt(152, 168), angle_deg=body_tilt)

        # 7. Iconic TFP Head + Silky Clipped Curved Mechanical Shutter Blink!
        head_img = apply_silky_optic_blink(self.parts["rob_head"], blink)
        composite_part(c, head_img, (132, 114), upper_pt(132, 114 + head_dy), angle_deg=body_tilt * 0.5 + head_tilt)

        # 8. Massive Left Arm Hyperflux Cannon (Elbow/Shoulder Pivot (248, 198))
        composite_part(
            c,
            self.parts["rob_cannon"],
            (248, 198),
            can_piv,
            angle_deg=body_tilt + cannon_rot,
        )

        # 9. Optional Intricate 3D-Projected Spinning Holographic Earth Globe (Working Mode!)
        if earth_spin >= 0.0:
            # Project cleanly in open space above Shockwave's raised right forearm — ZERO overlap with his cyclops eye!
            em_x, em_y = ox + 30, oy + 204
            gx, gy = 70, 152 + int(round(math.sin(earth_pulse * math.tau) * 4))
            # Soft cyan projector cone from forearm emitter up to Earth globe
            beam = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            db = ImageDraw.Draw(beam)
            db.polygon([(em_x, em_y), (gx - 38, gy + 26), (gx + 38, gy + 26)], fill=(76, 224, 255, 62))
            db.polygon([(em_x, em_y), (gx - 18, gy + 20), (gx + 18, gy + 20)], fill=(140, 248, 255, 60))
            # Rising holographic telemetry specks inside light cone
            for k in range(5):
                u = (earth_pulse * 2.0 + k * 0.2) % 1.0
                sx = lerp(em_x, gx + (k - 2) * 12, u)
                sy = lerp(em_y, gy + 18, u)
                db.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(220, 255, 255, int(205 * (1 - u))))
            c.alpha_composite(beam.filter(ImageFilter.GaussianBlur(radius=3.0)))
            c.alpha_composite(beam)

            globe = render_earth_hologram(122, earth_spin, earth_pulse)
            c.alpha_composite(globe, (gx - globe.width // 2, gy - globe.height // 2))

        if facing_right:
            c = c.transpose(Image.FLIP_LEFT_RIGHT)

        return c.resize((CW, CH), Image.LANCZOS)

    def render_mechanical_transform_frame(self, t: float, facing_right: bool = True) -> Image.Image:
        """
        TRUE 5-BEAT MECHANICAL TRANSFORMER HINGE-AND-GANTRY TRANSFORMATION (t = 0.0 Robot -> 1.0 H-Tank)!
        ZERO magic flash cloud! ZERO blurry fade cheat!
        Every physical rigid-body component rotates, retracts, hinges, and locks in authentic staggered beats:
          Beat 1 (0.00..0.22): Right arm retracts up-forward, Cannon unlocks upward, Head begins vertical drop
          Beat 2 (0.20..0.48): Waist compresses vertically, Chest/Glass Prow drops & pitches forward, 4 Wings sweep back -42 deg
          Beat 3 (0.42..0.72): Legs reverse-fold backward into Rear Treads, Arms/Shoulders fold down into Twin Front Clawed Treads
          Beat 4 (0.64..0.90): Hyperflux Cannon swings 110 deg up dorsal gantry arc onto Top Turret + Spiked Hose arches up + Rail Slide Forward!
          Beat 5 (0.88..1.00): Mechanical *CLACK!* recoil lock-in & chassis suspension settle -> Exact Option 05 H-Tank!
        """
        c = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))

        # Staggered mechanical sub-timelines (each beat sharp and continuous!)
        b1_unlock = ease_in_out_cubic(clamp(t / 0.22))               # Arms unlock + head start drop
        b2_core   = ease_in_out_cubic(clamp((t - 0.16) / 0.34))      # Waist collapse, chest prow drop, wing sweep, head seat
        b3_treads = ease_in_out_cubic(clamp((t - 0.36) / 0.34))      # Legs -> rear treads, shoulders/arms -> front clawed treads
        b4_cannon = ease_in_out_cubic(clamp((t - 0.36) / 0.50))      # Continuous visible 110-deg dorsal gantry swing onto top turret!
        b5_lock   = smoothstep(clamp((t - 0.86) / 0.14))             # Forward rail slide + mechanical CLACK bounce!

        # Robot base origin on 384x416 stage: (22, 28); Tank base origin: (12, 86) (grounded at y=406!)
        rx0, ry0 = 22.0, 28.0
        tx0, ty0 = 12.0, 86.0

        # Subtle physical suspension compress on final lock-in
        lock_kick = math.sin(b5_lock * math.pi) * 6.0 if t > 0.86 else 0.0
        chassis_y_drop = lerp(0.0, 72.0, b2_core) + lock_kick

        # ------------------------------------------------------------------
        # 1. BACK-WINGS: Hinge-rotate cleanly backward -40 deg into Tank Rear Stabilizer Fins!
        # ------------------------------------------------------------------
        if b2_core < 0.72:
            # Left minor rear spike tucks inward behind turret
            composite_part(
                c,
                self.parts["rob_wing_l"],
                (62, 102),
                (rx0 + 62 + b2_core * 44, ry0 + 102 + chassis_y_drop + b2_core * 26),
                angle_deg=b2_core * 46.0,
                sx=lerp(1.0, 0.55, b2_core),
                sy=lerp(1.0, 0.55, b2_core),
            )
        # Main sweeping razor wings: rotate cleanly backward from upright into horizontal-swept tank fins!
        if b2_core < 0.65:
            wt = b2_core / 0.65
            composite_part(
                c,
                self.parts["rob_wing_r"],
                (242, 114),
                (lerp(rx0 + 242, tx0 + 258, wt), lerp(ry0 + 114, ty0 + 148, wt) + lock_kick),
                angle_deg=lerp(0.0, 28.0, wt),
            )
        else:
            wt = clamp((b2_core - 0.65) / 0.35)
            composite_part(
                c,
                self.parts["tnk_wings"],
                (258, 148),
                (tx0 + 258, ty0 + 148 + lock_kick),
                angle_deg=lerp(-18.0, 0.0, wt),
            )

        # ------------------------------------------------------------------
        # 2. LIVE ARTICULATED SPIKED HOSE (Physically lifts from hanging low U-loop to high dorsal C-arch!)
        # ------------------------------------------------------------------
        # Compute live cannon breech position along the 110-deg dorsal gantry swing arc!
        # Arc: Robot hip (285, 250) -> swung out-up (332, 185) -> over dorsal deck (292, 108) -> turret lock (238, 128)
        arc_ang = lerp(math.radians(62), math.radians(-58), b4_cannon)
        arc_cx, arc_cy = 186.0, 206.0
        arc_rx = lerp(115.0, 125.0, math.sin(b4_cannon * math.pi))
        arc_ry = lerp(92.0, 112.0, math.sin(b4_cannon * math.pi))
        can_piv_x = lerp(rx0 + 248, tx0 + 206, b4_cannon) + math.sin(b4_cannon * math.pi) * 52.0
        can_piv_y = lerp(ry0 + 198 + chassis_y_drop * 0.45, ty0 + 54, b4_cannon) - math.sin(b4_cannon * math.pi) * 28.0
        # Forward rail slide during Beat 5!
        rail_slide = lerp(18.0, 0.0, b5_lock) if b4_cannon > 0.7 else 18.0 * b4_cannon
        can_piv_x += rail_slide - (math.sin(b5_lock * math.pi) * 5.0 if t > 0.88 else 0.0)
        can_piv_y += lock_kick * 0.8

        # Spiked hose anchors
        hose_back = (lerp(rx0 + 254, tx0 + 286, b4_cannon), lerp(ry0 + 196 + chassis_y_drop * 0.6, ty0 + 148, b4_cannon) + lock_kick)
        hose_breech = (can_piv_x + lerp(16, 46, b4_cannon), can_piv_y + lerp(28, -4, b4_cannon))
        ctrl1 = (
            lerp(hose_back[0] + 62, tx0 + 324, b4_cannon),
            lerp(hose_back[1] + 55, ty0 + 82, b4_cannon),
        )
        ctrl2 = (
            lerp(hose_breech[0] + 42, tx0 + 294, b4_cannon),
            lerp(hose_breech[1] + 66, ty0 + 22, b4_cannon),
        )
        draw_dynamic_spiked_hose(
            c,
            hose_back,
            ctrl1,
            ctrl2,
            hose_breech,
            radius=9.8,
            segments=11,
            spike_side=1 if b4_cannon < 0.5 else -1,
            phase=t * 2.0,
        )

        # ------------------------------------------------------------------
        # 3. LEGS -> REAR CRAWLER TREAD PODS (Hinge backward-flat!)
        # ------------------------------------------------------------------
        if b3_treads < 0.52:
            lt = b3_treads / 0.52
            # Left leg bends deeply & folds backward underneath front hull
            composite_part(
                c,
                self.parts["rob_leg_l"],
                (112, 246),
                (lerp(rx0 + 112, tx0 + 96, lt), lerp(ry0 + 246, ty0 + 206, lt) + lock_kick),
                angle_deg=lerp(0.0, 56.0, lt),
                sy=lerp(1.0, 0.72, lt),
            )
            # Right leg splays backward-right rotating horizontal into rear crawler pod!
            composite_part(
                c,
                self.parts["rob_leg_r"],
                (218, 286),
                (lerp(rx0 + 218, tx0 + 286, lt), lerp(ry0 + 286, ty0 + 228, lt) + lock_kick),
                angle_deg=lerp(0.0, -58.0, lt),
                sy=lerp(1.0, 0.74, lt),
            )
        else:
            # Rear crawler tread pod rotates flat down onto the ground!
            rt = (b3_treads - 0.52) / 0.48
            composite_part(
                c,
                self.parts["tnk_tread_rr"],
                (296, 224),
                (lerp(tx0 + 272, tx0 + 296, rt), lerp(ty0 + 202, ty0 + 224, rt) + lock_kick * 0.5),
                angle_deg=lerp(-32.0, 0.0, rt),
            )

        # ------------------------------------------------------------------
        # 4. FRONT-LEFT CLAWED TREAD POD (Deploys cleanly inward-downward from Right Arm Clamshell!)
        # ------------------------------------------------------------------
        if b3_treads < 0.48:
            # Right arm tucks cleanly inward-forward (stays inside frame!) then hinges down into front tread pod!
            arm_t = b3_treads / 0.48
            arm_rot = lerp(0.0, 18.0, b1_unlock) + lerp(0.0, 26.0, arm_t)
            composite_part(
                c,
                self.parts["rob_arm_r"],
                (48, 166),
                (lerp(rx0 + 48, tx0 + 68, arm_t), lerp(ry0 + 166, ty0 + 196, b2_core) + lock_kick),
                angle_deg=arm_rot,
                sx=lerp(1.0, 0.88, arm_t),
                sy=lerp(1.0, 0.72, arm_t),
            )
        else:
            ft = (b3_treads - 0.48) / 0.52
            composite_part(
                c,
                self.parts["tnk_tread_fl"],
                (64, 220),
                (lerp(tx0 + 82, tx0 + 58, ft), lerp(ty0 + 196, ty0 + 224, ft) + lock_kick * 0.5),
                angle_deg=lerp(36.0, 0.0, ft),
            )

        # ------------------------------------------------------------------
        # 5. WAIST ACCORDION COLLAPSE + CHEST GLASS PROW DROP & PITCH!
        # ------------------------------------------------------------------
        if b2_core < 0.78:
            composite_part(
                c,
                self.parts["rob_waist"],
                (150, 236),
                (rx0 + 150, lerp(ry0 + 236, ty0 + 224, b2_core) + lock_kick),
                sy=lerp(1.0, 0.35, b2_core),
            )

        if b2_core < 0.58:
            ct = b2_core / 0.58
            composite_part(
                c,
                self.parts["rob_torso"],
                (152, 168),
                (lerp(rx0 + 152, tx0 + 156, ct), lerp(ry0 + 168, ty0 + 196, ct) + lock_kick),
                angle_deg=lerp(0.0, -7.0, ct),
                sx=lerp(1.0, 1.04, ct),
                sy=lerp(1.0, 0.94, ct),
            )
        else:
            ct = (b2_core - 0.58) / 0.42
            composite_part(
                c,
                self.parts["tnk_prow"],
                (156, 198),
                (tx0 + 156, lerp(ty0 + 186, ty0 + 198, ct) + lock_kick),
                angle_deg=lerp(7.0, 0.0, ct),
            )

        # ------------------------------------------------------------------
        # 6. FRONT-RIGHT CLAWED TREAD POD (Foreground fender rotates flat onto ground!)
        # ------------------------------------------------------------------
        if b3_treads >= 0.36:
            ft2 = clamp((b3_treads - 0.36) / 0.64)
            composite_part(
                c,
                self.parts["tnk_tread_fr"],
                (212, 260),
                (lerp(tx0 + 236, tx0 + 212, ft2), lerp(ty0 + 226, ty0 + 260, ft2) + lock_kick * 0.5),
                angle_deg=lerp(-42.0, 0.0, ft2),
                sx=lerp(0.76, 1.0, ft2),
                sy=lerp(0.76, 1.0, ft2),
            )

        # ------------------------------------------------------------------
        # 7. HEAD VERTICAL ELEVATOR RETRACTION INTO TURRET COWL!
        # ------------------------------------------------------------------
        head_drop_y = lerp(ry0 + 114, ty0 + 124, clamp(b1_unlock * 0.35 + b2_core * 0.65)) + lock_kick
        if b2_core < 0.62:
            ht = b2_core / 0.62
            composite_part(
                c,
                self.parts["rob_head"],
                (132, 114),
                (lerp(rx0 + 132, tx0 + 188, ht), head_drop_y),
                angle_deg=lerp(0.0, -6.0, ht),
                sx=lerp(1.0, 0.86, ht),
                sy=lerp(1.0, 0.82, ht),
            )
        else:
            ht = (b2_core - 0.62) / 0.38
            composite_part(
                c,
                self.parts["tnk_head"],
                (188, 122),
                (tx0 + 188, lerp(ty0 + 114, ty0 + 124, ht) + lock_kick),
                angle_deg=lerp(-6.0, 0.0, ht),
            )

        # ------------------------------------------------------------------
        # 8. HYPERFLUX CANNON 110-DEG DORSAL GANTRY SWING & RAIL LOCK!
        # ------------------------------------------------------------------
        if b4_cannon < 0.46:
            # Robot arm cannon unlocks & swings steeply UPWARD along the side!
            ct_g = b4_cannon / 0.46
            c_ang = lerp(0.0, -24.0, b1_unlock) + lerp(0.0, 48.0, ct_g)
            composite_part(
                c,
                self.parts["rob_cannon"],
                (248, 198),
                (can_piv_x, can_piv_y),
                angle_deg=c_ang,
                sx=lerp(1.0, 1.12, ct_g),
                sy=lerp(1.0, 1.12, ct_g),
            )
        else:
            # Top horizontal turret cannon swings cleanly over roof, levels to 0 deg, and slides forward on rail!
            ct_g = (b4_cannon - 0.46) / 0.54
            c_ang = lerp(24.0, 0.0, ct_g)
            composite_part(
                c,
                self.parts["tnk_cannon"],
                (206, 54),
                (can_piv_x, can_piv_y),
                angle_deg=c_ang,
            )

        # At exact endpoints t=0 / t=1, snap cleanly to pixel-perfect full reference artwork!
        if t <= 0.001:
            c = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            c.alpha_composite(self.hires_robot, (int(rx0), int(ry0)))
        elif t >= 0.999:
            c = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            c.alpha_composite(self.hires_tank, (int(tx0), int(ty0)))

        if facing_right:
            c = c.transpose(Image.FLIP_LEFT_RIGHT)
        return c.resize((CW, CH), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Helpers for Other Audited Option 05 Poses + Packing
# ---------------------------------------------------------------------------

def load_audited(name: str, target_h: int = 190, max_w: int = 182, ox: int = 0, oy: int = 0) -> Image.Image:
    im = Image.open(os.path.join(EXT_DIR, f"{name}.png")).convert("RGBA")
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    crop = im.crop(bb)
    sc = min(target_h / crop.height, max_w / crop.width)
    nw, nh = max(1, int(round(crop.width * sc))), max(1, int(round(crop.height * sc)))
    rs = crop.resize((nw, nh), Image.LANCZOS)
    cell = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    cell.alpha_composite(rs, (CW // 2 - nw // 2 + ox, BASELINE_Y - nh + oy))
    return cell


def flip_h(im: Image.Image) -> Image.Image:
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def add_laser_scan_cone(im: Image.Image, scan_x_offset: float, alpha_scale: float = 0.95) -> Image.Image:
    out = im.copy()
    ox, oy = 68, 60
    vfx = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(vfx)
    tx = ox - 12 + scan_x_offset
    ty = BASELINE_Y - 2
    spread = 26
    d.polygon([(ox, oy), (tx - spread, ty), (tx + spread, ty)], fill=(255, 58, 96, int(65 * alpha_scale)))
    d.polygon([(ox, oy), (tx - spread * 0.45, ty), (tx + spread * 0.45, ty)], fill=(255, 130, 155, int(68 * alpha_scale)))
    for frac in (0.38, 0.62, 0.84):
        lx = ox + (tx - spread - ox) * frac
        rx = ox + (tx + spread - ox) * frac
        yy = oy + (ty - oy) * frac
        d.line([(lx, yy), (rx, yy)], fill=(255, 190, 212, int(145 * alpha_scale)), width=1)
    d.ellipse([tx - spread, ty - 6, tx + spread, ty + 6], fill=(255, 68, 118, int(82 * alpha_scale)), outline=(255, 175, 205, int(185 * alpha_scale)), width=2)
    out.alpha_composite(vfx.filter(ImageFilter.GaussianBlur(radius=2.2)))
    out.alpha_composite(vfx)
    return out


def add_waiting_ping(im: Image.Image, phase: float) -> Image.Image:
    out = im.copy()
    vfx = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(vfx)
    bx, by = 36, 98 + int(round(math.sin(phase * math.tau) * 3))
    d.rounded_rectangle([bx - 22, by - 14, bx + 22, by + 14], radius=7, fill=(24, 26, 48, 205), outline=(245, 140, 235, 240), width=2)
    for k in range(3):
        active = ((int(phase * 6) % 3) == k)
        dx = bx - 10 + k * 10
        r = 3.6 if active else 2.4
        d.ellipse([dx - r, by - r, dx + r, by + r], fill=(255, 230, 255, 255) if active else (150, 128, 210, 185))
    out.alpha_composite(vfx.filter(ImageFilter.GaussianBlur(radius=3.0)))
    out.alpha_composite(vfx)
    return out


def add_optic_gaze_v2(rig: Option05Rig, angle_deg: float) -> Image.Image:
    rad = math.radians(angle_deg - 90.0)
    dx, dy = math.cos(rad), math.sin(rad)
    im = rig.render_robot_pose(
        facing_right=False,
        body_dx=dx * 4.5,
        body_dy=dy * 2.5,
        head_tilt=dx * 4.0,
        wing_rot=dx * 2.0,
    )
    # Shift bright warm golden core inside cyclops optic (cx=68, cy=60 in 192x208)
    ox, oy = 68 + dx * 2.2, 60 + dy * 1.2
    ov = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.ellipse([ox - 10, oy - 10, ox + 10, oy + 10], fill=(242, 68, 64, 190))
    gx, gy = ox + dx * 4.2, oy + dy * 3.8
    d.ellipse([gx - 5.5, gy - 5.5, gx + 5.5, gy + 5.5], fill=(255, 168, 84, 245))
    d.ellipse([gx - 3.2, gy - 3.2, gx + 3.2, gy + 3.2], fill=(255, 248, 206, 255))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(radius=2.6)))
    im.alpha_composite(ov)
    return im


def save_dark_gif(frames: List[Image.Image], out_path: str, fps: float, label: str, size: Tuple[int, int] = (240, 260)) -> None:
    dur = max(20, int(round(1000.0 / fps)))
    pad_top = 26
    out_frames: List[Image.Image] = []
    for fr in frames:
        up = fr.resize(size, Image.LANCZOS)
        card = Image.new("RGBA", (size[0], size[1] + pad_top), (18, 20, 32, 255))
        d = ImageDraw.Draw(card)
        for gx in range(0, card.width, 24):
            d.line([(gx, pad_top), (gx, card.height)], fill=(26, 29, 44, 255), width=1)
        for gy in range(pad_top, card.height, 24):
            d.line([(0, gy), (card.width, gy)], fill=(26, 29, 44, 255), width=1)
        gy_base = pad_top + int(round(BASELINE_Y * size[1] / CH))
        d.line([(14, gy_base), (card.width - 14, gy_base)], fill=(128, 86, 178, 160), width=2)
        d.rectangle([0, 0, card.width, pad_top], fill=(12, 13, 22, 255))
        d.line([(0, pad_top), (card.width, pad_top)], fill=(238, 132, 230, 255), width=2)
        d.text((10, 7), label, fill=(244, 238, 255, 255))
        card.alpha_composite(up, (0, pad_top))
        out_frames.append(card.convert("P", palette=Image.ADAPTIVE, colors=256))
    out_frames[0].save(
        out_path,
        save_all=True,
        append_images=out_frames[1:],
        duration=dur,
        loop=0,
        optimize=False,
        disposal=2,
    )


def save_audit_strip(frames: List[Image.Image], path: str, title: str, max_cols: int = 8) -> None:
    cols = min(max_cols, len(frames))
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGBA", (cols * CW, rows * CH + 32), (18, 20, 32, 255))
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, 0, sheet.width, 32], fill=(12, 13, 22, 255))
    d.text((12, 9), title, fill=(244, 238, 255, 255))
    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        x, y = c * CW, 32 + r * CH
        d.rectangle([x, y, x + CW - 1, y + CH - 1], fill=(20, 22, 34, 255), outline=(66, 54, 102, 255))
        d.line([(x + 12, y + BASELINE_Y), (x + CW - 12, y + BASELINE_Y)], fill=(132, 82, 180, 120), width=1)
        sheet.alpha_composite(fr, (x, y))
        d.text((x + 6, y + 4), f"F{i}", fill=(255, 228, 130, 255))
    sheet.save(path)


def pack_codex_pet(rows_frames: List[List[Image.Image]], out_dir: str, zip_path: str, pet_id: str, display_name: str, version: int) -> str:
    os.makedirs(out_dir, exist_ok=True)
    num_rows = len(rows_frames)
    sheet = Image.new("RGBA", (8 * CW, num_rows * CH), (0, 0, 0, 0))
    for r, row in enumerate(rows_frames):
        for c, fr in enumerate(row[:8]):
            sheet.alpha_composite(fr, (c * CW, r * CH))
    webp_path = os.path.join(out_dir, "spritesheet.webp")
    sheet.save(webp_path, format="WEBP", lossless=True, quality=100, method=6)

    manifest = {
        "id": pet_id,
        "displayName": display_name,
        "description": "Decepticon Shockwave (Transformers: Prime, Option 05 Dark-IDE Neon) — silky articulated idle, smooth sprint, real mechanical Robot <-> Cybertronian H-Tank transformation, spinning 3D Earth hologram, and comic ILLOGICAL! alert.",
        "spritesheetPath": "spritesheet.webp",
    }
    if version >= 2:
        manifest["spriteVersionNumber"] = 2
    json_path = os.path.join(out_dir, "pet.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
        f.write("\n")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(json_path, "pet.json")
        zf.write(webp_path, "spritesheet.webp")

    bg = Image.new("RGBA", (sheet.width, sheet.height), (20, 22, 34, 255))
    bg.alpha_composite(sheet)
    d = ImageDraw.Draw(bg)
    rnames = ["R0 idle", "R1 run-right", "R2 run-left", "R3 waving", "R4 transform", "R5 ILLOGICAL!", "R6 waiting", "R7 H-Tank fire", "R8 Earth/Scan", "R9 look 0-157", "R10 look 180-337"]
    for r in range(num_rows):
        for c in range(8):
            d.rectangle([c * CW, r * CH, (c + 1) * CW - 1, (r + 1) * CH - 1], outline=(108, 74, 152, 150), width=1)
            if c == 0:
                d.text((6, r * CH + 4), rnames[r], fill=(255, 224, 120, 255))
    vpath = os.path.join(DIST_DIR, f"verify_codex_pet_v{version}_grid.png")
    bg.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(vpath)
    return vpath


def main() -> None:
    rig = Option05Rig()

    # ==================================================================
    # 1. SILKY 36-FRAME IDLE + 10-FRAME CURVED MECHANICAL SHUTTER BLINK!
    # ==================================================================
    blink_curve = {
        16: 0.14, 17: 0.42, 18: 0.78, 19: 0.98, 20: 1.00,
        21: 0.76, 22: 0.42, 23: 0.16, 24: 0.04,
    }
    gif_idle_36: List[Image.Image] = []
    for i in range(36):
        u = i / 36.0
        b = math.sin(u * math.tau * 2.0)
        b_lag = math.sin(u * math.tau * 2.0 - 0.65)
        gif_idle_36.append(
            rig.render_robot_pose(
                facing_right=False,
                body_dy=b * 3.0,
                head_dy=b * 1.4,
                head_tilt=math.sin(u * math.tau) * 1.8,
                blink=blink_curve.get(i, 0.0),
                wing_rot=b_lag * 3.2,
                arm_r_rot=b_lag * 2.8,
                cannon_rot=-b_lag * 2.4,
                hose_sway=b_lag * 5.0,
            )
        )
    # Audit the 10-frame blink close-up!
    save_audit_strip(gif_idle_36[15:25], os.path.join(AUDIT_DIR, "audit_01_silky_blink_10f.png"), "AUDIT 01: SILKY 10-FRAME MECHANICAL SHUTTER BLINK (CLIPPED INSIDE OPTIC)", max_cols=5)

    # ==================================================================
    # 2. SILKY 16-FRAME 2-BONE HIP+KNEE HEAVY MECHA SPRINT (ZERO DETACHMENT!)
    # ==================================================================
    def stride_2bone(ph: float) -> Tuple[float, float]:
        """
        Authentic forward athletic running leg angles (pre-flip left-facing):
          ph=0     : Front Foot Strike -> thigh forward (+30 deg), knee slightly bent (-8 deg)
          ph=pi/2  : Mid-Stance Push   -> thigh vertical (0 deg), knee absorbs (-14 deg)
          ph=pi    : Rear Toe-Off      -> thigh driven back (-26 deg), knee curls (-28 deg)
          ph=3pi/2 : High-Knee Swing   -> thigh drives forward (+14 deg), knee folds (-52 deg) lifting boot high!
        """
        thigh = 28.0 * math.cos(ph) + 3.0
        # Smooth asymmetric knee flexion: straightest at foot strike (ph~0), deepest heel kick during rear-to-front swing (ph~1.35*pi)!
        knee = -28.0 + 20.0 * math.cos(ph - 0.55) - 6.0 * math.sin(ph * 2.0)
        knee = min(-5.0, knee)  # Mechanical knee NEVER hyper-extends backward!
        return (thigh, knee)

    run_16_r: List[Image.Image] = []
    for i in range(16):
        u = i / 16.0
        ph = u * math.tau
        th_f, kn_f = stride_2bone(ph)
        th_n, kn_n = stride_2bone(ph + math.pi)

        # Smooth natural double-frequency vertical sprint bounce (lowest on foot contact, highest on push-off flight!)
        bounce = -abs(math.sin(ph)) * 12.0 + 18.0

        run_16_r.append(
            rig.render_robot_pose(
                facing_right=True,
                body_dx=10.0,  # Slight right offset so rear dust trail stays cleanly inside 192px cell!
                body_dy=bounce,
                body_tilt=-9.0 + math.sin(ph * 2.0) * 1.8,  # Flipped horizontally -> leans eagerly forward RIGHT!
                head_dy=math.sin(ph * 2.0 - 0.4) * 2.0,
                head_tilt=3.5,
                wing_rot=9.0 + math.sin(ph * 2.0 - 0.7) * 4.5,
                use_2bone_legs=True,
                thigh_f_deg=th_f,
                knee_f_deg=kn_f,
                thigh_n_deg=th_n,
                knee_n_deg=kn_n,
                # Counter-swinging arms (opposite leg drive: right claw forward when near leg drives forward!)
                arm_r_rot=math.cos(ph + math.pi) * 24.0 - 8.0,
                cannon_rot=math.cos(ph) * 15.0 - 4.0,
                hose_sway=math.cos(ph - 0.6) * 12.0 + 8.0,
                friction_phase=u,
            )
        )
    run_16_l = [flip_h(fr) for fr in run_16_r]
    save_audit_strip(run_16_r, os.path.join(AUDIT_DIR, "audit_02_smooth_run_16f.png"), "AUDIT 02: 2-BONE HIP+KNEE LOCKED ROBOT SPRINT RIGHT + BACKWARD FRICTION DUST", max_cols=8)

    # ==================================================================
    # 3. TRUE 5-BEAT MECHANICAL TRANSFORM (ROBOT <-> H-TANK, ZERO FLASH CLOUD!)
    # ==================================================================
    tf_forward_22 = [rig.render_mechanical_transform_frame(i / 21.0, facing_right=True) for i in range(22)]
    tf_reverse_22 = list(reversed(tf_forward_22))
    # Hold cleanly at Robot (4f) -> Transform Forward (22f) -> Tank Rumble (8f) -> Transform Back (22f) -> Robot (4f)
    tank_r_base = [load_audited(f"tank_r_{i}", target_h=158, max_w=184, oy=(-4 if i == 1 else (-2 if i == 3 else (1 if i == 2 else 0)))) for i in range(4)]
    tank_charge_r = load_audited("tank_charge", target_h=160, max_w=186, ox=2)
    tank_fire_r = load_audited("tank_fire", target_h=158, max_w=190, ox=4, oy=-1)

    gif_transform_60 = [tf_forward_22[0]] * 4 + tf_forward_22 + [tf_forward_22[-1]] * 6 + tf_reverse_22 + [tf_forward_22[0]] * 4
    # Audit 12 evenly spaced forward mechanical beats!
    tf_12_idxs = [int(round(k * 21 / 11.0)) for k in range(12)]
    save_audit_strip([tf_forward_22[i] for i in tf_12_idxs], os.path.join(AUDIT_DIR, "audit_03_mechanical_transform_12f.png"), "AUDIT 03: TRUE 5-BEAT MECHANICAL TRANSFORM (ROBOT -> H-TANK, ZERO FLASH CLOUD)", max_cols=6)

    # ==================================================================
    # 4. H-TANK HIGH-FRAMERATE DRIVE + CHARGE + HYPERFLUX SINGULARITY BLAST!
    # ==================================================================
    # Smooth 8-frame drive cycle (interpolating suspension height subtly) + charge + fire
    tank_drive_8_r = [
        tank_r_base[0],
        tank_r_base[0].transform(tank_r_base[0].size, Image.AFFINE, (1, 0, 0, 0, 1, 2), resample=Image.BICUBIC),
        tank_r_base[1],
        tank_r_base[1].transform(tank_r_base[1].size, Image.AFFINE, (1, 0, 0, 0, 1, -1), resample=Image.BICUBIC),
        tank_r_base[2],
        tank_r_base[2].transform(tank_r_base[2].size, Image.AFFINE, (1, 0, 0, 0, 1, -1), resample=Image.BICUBIC),
        tank_r_base[3],
        tank_r_base[3].transform(tank_r_base[3].size, Image.AFFINE, (1, 0, 0, 0, 1, 1), resample=Image.BICUBIC),
    ]
    tank_drive_8_l = [flip_h(fr) for fr in tank_drive_8_r]
    gif_tank_fire_26 = (
        tank_drive_8_r
        + tank_drive_8_r
        + [tank_charge_r, tank_charge_r, tank_charge_r]
        + [tank_fire_r, tank_fire_r, tank_fire_r]
        + [tank_r_base[2].transform(tank_r_base[2].size, Image.AFFINE, (1, 0, 4, 0, 1, 0), resample=Image.BICUBIC)]
        + [tank_r_base[3], tank_r_base[0], tank_r_base[1]]
    )

    # ==================================================================
    # 5. WORKING: INTRICATE 3D SPINNING HOLOGRAPHIC EARTH GLOBE! (32 frames @ 18fps)
    # ==================================================================
    gif_earth_32: List[Image.Image] = []
    for i in range(32):
        u = i / 32.0
        b = math.sin(u * math.tau * 2.0)
        gif_earth_32.append(
            rig.render_robot_pose(
                facing_right=False,
                body_dx=22.0,               # Shifts Shockwave slightly right so 3D Earth shines unobstructed beside his forearm!
                body_dy=b * 2.2,
                head_tilt=-4.5 + math.sin(u * math.tau) * 2.0,
                wing_rot=b * 2.6,
                arm_r_rot=26.0 + b * 2.0,   # Right forearm raised gracefully projecting the 3D Earth!
                arm_r_dx=4.0,
                arm_r_dy=-4.0,
                cannon_rot=-4.0 - b * 1.8,
                hose_sway=b * 4.0,
                earth_spin=u * 360.0,
                earth_pulse=u,
            )
        )
    earth_8_idxs = [int(round(k * 31 / 7.0)) for k in range(8)]
    save_audit_strip([gif_earth_32[i] for i in earth_8_idxs], os.path.join(AUDIT_DIR, "audit_05_earth_hologram_8f.png"), "AUDIT 05: SPINNING 3D HOLOGRAPHIC EARTH GLOBE PROJECTED FROM RIGHT FOREARM", max_cols=4)

    # ==================================================================
    # 6. FAILED: "ILLOGICAL!" WITH MANGA RED JAGGED POLYGON SPEECH BUBBLE!
    # ==================================================================
    shock1 = load_audited("robot_shock_1", target_h=186, max_w=180)
    shock2 = load_audited("robot_shock_2", target_h=186, max_w=182)
    alert = load_audited("robot_alert", target_h=188, max_w=178)
    salute = load_audited("robot_salute", target_h=190, max_w=180)
    idle0 = gif_idle_36[0]

    gif_illogical_24: List[Image.Image] = []
    for i in range(24):
        u = i / 24.0
        c2 = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        if i == 0 or i >= 22:
            base = idle0
            b_sc = 0.0
            sx = sy = 0.0
        elif i >= 19:
            base = alert
            b_sc = max(0.0, 1.0 - (i - 18) / 3.5)
            sx = sy = 0.0
        else:
            base = shock1 if (i % 2 == 1) else shock2
            # Snappy manga pop-in overshoot spring for red jagged "ILLOGICAL!" bubble!
            pop_t = clamp((i - 1) / 4.0)
            b_sc = ease_out_back(pop_t) if i < 16 else lerp(1.0, 0.85, (i - 16) / 3.0)
            sx = math.sin(i * 3.1) * 5.0
            sy = math.cos(i * 3.7) * 3.0
        up_base = base.resize((SW, SH), Image.LANCZOS)
        ix, iy = int(round(sx)), int(round(sy))
        # Safe shifted paste
        c2.alpha_composite(up_base, (max(0, ix), max(0, iy))) if (ix >= 0 and iy >= 0) else c2.alpha_composite(
            up_base.crop((max(0, -ix), max(0, -iy), SW, SH)), (max(0, ix), max(0, iy))
        )
        if b_sc > 0.05:
            draw_comic_illogical_bubble(c2, scale=b_sc, shake_x=sx * 0.6, shake_y=sy * 0.6)
        gif_illogical_24.append(c2.resize((CW, CH), Image.LANCZOS))

    ill_8_idxs = [0, 2, 4, 7, 10, 14, 19, 23]
    save_audit_strip([gif_illogical_24[i] for i in ill_8_idxs], os.path.join(AUDIT_DIR, "audit_06_illogical_bubble_8f.png"), "AUDIT 06: MANGA JAGGED RED POLYGON 'ILLOGICAL!' SPEECH BUBBLE", max_cols=4)

    # ==================================================================
    # 7. SAVE ALL 6 POLISHED OPTION 05 GIFs + COMBINED SHOWCASE GIF!
    # ==================================================================
    save_dark_gif(gif_idle_36, os.path.join(GIFS_DIR, "01_idle_optic.gif"), fps=20, label="01 IDLE + SILKY SHUTTER BLINK (20FPS)")
    save_dark_gif(run_16_r, os.path.join(GIFS_DIR, "02_robot_run_drag.gif"), fps=13, label="02 ROBOT WALK/RUN (16F / 13FPS)")
    save_dark_gif(gif_transform_60, os.path.join(GIFS_DIR, "03_transform_robot_tank.gif"), fps=20, label="03 MECHANICAL TRANSFORM: ROBOT <-> H-TANK")
    save_dark_gif(gif_tank_fire_26, os.path.join(GIFS_DIR, "04_tank_drive_and_fire.gif"), fps=18, label="04 H-TANK DRIVE + HYPERFLUX BLAST")
    save_dark_gif(gif_earth_32, os.path.join(GIFS_DIR, "05_working_earth_holo.gif"), fps=18, label="05 WORKING: 3D EARTH HOLOGRAM")
    save_dark_gif(gif_illogical_24, os.path.join(GIFS_DIR, "06_illogical_overload.gif"), fps=16, label="06 FAILED: COMIC 'ILLOGICAL!'")

    # Combined 6-panel 20fps showcase GIF
    panels = [
        ("01 IDLE + SILKY BLINK", gif_idle_36),
        ("02 ROBOT RUN (16F)", run_16_r),
        ("03 MECHANICAL TRANSFORM", gif_transform_60),
        ("04 H-TANK + BLAST", gif_tank_fire_26),
        ("05 3D EARTH HOLOGRAM", gif_earth_32),
        ("06 COMIC 'ILLOGICAL!'", gif_illogical_24),
    ]
    total_f = 60
    pw, ph = 192, 208
    pad = 14
    top_h = 42
    bw = pad + 3 * (pw + pad)
    bh = top_h + 2 * (ph + 26 + pad)
    sc_frames: List[Image.Image] = []
    for fi in range(total_f):
        board = Image.new("RGBA", (bw, bh), (16, 18, 28, 255))
        d = ImageDraw.Draw(board)
        d.rectangle([0, 0, bw, 32], fill=(11, 12, 20, 255))
        d.line([(0, 32), (bw, 32)], fill=(238, 134, 232, 255), width=2)
        d.text((14, 9), "OPTION 05 TFP SHOCKWAVE v2  //  SILKY BLINK · 16F SPRINT · MECHANICAL TRANSFORM · 3D EARTH · COMIC ILLOGICAL!", fill=(246, 240, 255, 255))
        for idx, (lbl, seq) in enumerate(panels):
            r, c = divmod(idx, 3)
            x = pad + c * (pw + pad)
            y = top_h + r * (ph + 26 + pad)
            d.rounded_rectangle([x - 2, y - 2, x + pw + 2, y + ph + 22], radius=8, fill=(22, 24, 38, 255), outline=(92, 66, 136, 255), width=1)
            d.line([(x + 12, y + BASELINE_Y), (x + pw - 12, y + BASELINE_Y)], fill=(120, 76, 168, 120), width=1)
            board.alpha_composite(seq[fi % len(seq)], (x, y))
            d.text((x + 8, y + ph + 4), lbl, fill=(236, 224, 255, 255))
        sc_frames.append(board.convert("P", palette=Image.ADAPTIVE, colors=256))
    sc_frames[0].save(
        os.path.join(GIFS_DIR, "shockwave_option05_showcase.gif"),
        save_all=True,
        append_images=sc_frames[1:],
        duration=55,
        loop=0,
        optimize=False,
        disposal=2,
    )

    # ==================================================================
    # 8. EXPORT .codex-pet v1 (8x9) & v2 (8x11) + RICH HIGH-FPS PLUGIN ATLAS!
    # ==================================================================
    # Clean sampled rows for .codex-pet standard slots (zero drop-frame look!)
    pet_idle_6 = [gif_idle_36[0], gif_idle_36[6], gif_idle_36[17], gif_idle_36[20], gif_idle_36[22], gif_idle_36[30]]
    pet_run_r_8 = [run_16_r[i * 2] for i in range(8)]
    pet_run_l_8 = [run_16_l[i * 2] for i in range(8)]
    pet_wave_4 = [idle0, salute, salute, idle0]
    # Jumping/Transform Row 4 (5f): genuine mechanical fold frames (ZERO flash cloud!)
    pet_jump_5 = [tf_forward_22[0], tf_forward_22[5], tf_forward_22[11], tf_forward_22[17], tf_forward_22[21]]
    pet_failed_8 = [gif_illogical_24[i] for i in (0, 2, 4, 7, 10, 14, 19, 23)]
    pet_waiting_6 = [add_waiting_ping(idle0 if k % 2 == 0 else alert, k / 6.0) for k in range(6)]
    pet_tank_6 = [tank_r_base[0], tank_r_base[1], tank_r_base[2], tank_r_base[3], tank_charge_r, tank_fire_r]
    pet_tank_8 = [tank_r_base[0], tank_r_base[1], tank_r_base[2], tank_r_base[3], tank_charge_r, tank_fire_r, tank_fire_r, tank_r_base[2]]
    pet_earth_6 = [gif_earth_32[int(round(k * 31 / 5.0))] for k in range(6)]
    look_row9 = [add_optic_gaze_v2(rig, k * 22.5) for k in range(8)]
    look_row10 = [add_optic_gaze_v2(rig, (k + 8) * 22.5) for k in range(8)]

    rows_v1 = [pet_idle_6, pet_run_r_8, pet_run_l_8, pet_wave_4, pet_jump_5, pet_failed_8, pet_waiting_6, pet_tank_6, pet_earth_6]
    rows_v2 = rows_v1[:7] + [pet_tank_8, pet_earth_6, look_row9, look_row10]

    v1_v = pack_codex_pet(rows_v1, os.path.join(DIST_DIR, "codex-pet-v1", "shockwave-tfp"), os.path.join(DIST_DIR, "shockwave-tfp-v1.codex-pet.zip"), "shockwave-tfp", "Shockwave (TFP)", 1)
    v2_v = pack_codex_pet(rows_v2, os.path.join(DIST_DIR, "codex-pet-v2", "shockwave-tfp"), os.path.join(DIST_DIR, "shockwave-tfp-v2.codex-pet.zip"), "shockwave-tfp-v2", "Shockwave (TFP v2)", 2)

    # Rich Multi-Frame Plugin Atlas (supports full 16-frame run, 16-frame mechanical transform, 16-frame Earth holo, silky blink & comic ILLOGICAL!)
    review_scan_8 = [add_laser_scan_cone(idle0, -22 + 44 * (0.5 - 0.5 * math.cos(k / 8 * math.tau))) for k in range(8)]
    # 16 columns wide so silky 16f animations live on a single row!
    tf_16_r = [tf_forward_22[int(round(k * 21 / 15.0))] for k in range(16)]
    tf_16_l = [flip_h(fr) for fr in tf_16_r]
    idle_16 = [gif_idle_36[int(round(k * 35 / 15.0))] for k in range(16)]
    earth_16 = [gif_earth_32[k * 2] for k in range(16)]
    ill_12 = [gif_illogical_24[k * 2] for k in range(12)]
    tank_fire_8_r = [tank_r_base[0], tank_r_base[1], tank_r_base[2], tank_r_base[3], tank_charge_r, tank_charge_r, tank_fire_r, tank_fire_r]
    tank_fire_8_l = [flip_h(fr) for fr in tank_fire_8_r]

    plugin_rows: List[Tuple[str, List[Image.Image], int]] = [
        ("robot_idle", idle_16, 16),
        ("robot_run_right", run_16_r, 20),
        ("robot_run_left", run_16_l, 20),
        ("transform_to_tank_r", tf_16_r, 20),
        ("transform_to_tank_l", tf_16_l, 20),
        ("tank_drive_right", tank_drive_8_r, 18),
        ("tank_drive_left", tank_drive_8_l, 18),
        ("tank_fire_right", tank_fire_8_r, 14),
        ("tank_fire_left", tank_fire_8_l, 14),
        ("robot_working", earth_16, 16),
        ("robot_waiting", pet_waiting_6, 8),
        ("robot_review", review_scan_8, 12),
        ("robot_salute", pet_wave_4, 8),
        ("robot_failed", ill_12, 16),
        ("look_0_7", look_row9, 1),
        ("look_8_15", look_row10, 1),
    ]
    MAX_COLS = 16
    p_sheet = Image.new("RGBA", (MAX_COLS * CW, len(plugin_rows) * CH), (0, 0, 0, 0))
    atlas_meta = {"cellWidth": CW, "cellHeight": CH, "baselineY": BASELINE_Y, "cols": MAX_COLS, "animations": {}}
    for r, (name, seq, fps_rec) in enumerate(plugin_rows):
        for c, fr in enumerate(seq[:MAX_COLS]):
            p_sheet.alpha_composite(fr, (c * CW, r * CH))
        atlas_meta["animations"][name] = {"row": r, "frames": min(MAX_COLS, len(seq)), "fps": fps_rec}

    # Save lossy-high-quality WebP (q=92) so plugin atlas stays super fast to load (~1.8MB) & crisp!
    p_sheet.save(os.path.join(DIST_DIR, "plugin_atlas.webp"), format="WEBP", quality=92, method=4)
    with open(os.path.join(DIST_DIR, "plugin_atlas.json"), "w", encoding="utf-8") as f:
        json.dump(atlas_meta, f, indent=2)

    print("ALL v2 Option 05 production animations & bundles built successfully!")
    print("  v1 verify:", v1_v)
    print("  v2 verify:", v2_v)
    print("  audit strips:", AUDIT_DIR)


if __name__ == "__main__":
    main()
