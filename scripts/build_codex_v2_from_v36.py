#!/usr/bin/env python3
"""
Generate standard Codex Desktop / codex-pets.net v2 (1536x2288, 11 rows x 8 cols, 192x208/cell,
spritesheet.webp, spriteVersionNumber: 2) bundles directly from the approved V3.6 360px material
spritesheets (04 Worn Metal, 05 Deep Navy, 06 Deep Indigo).
"""
from __future__ import annotations

import json
import math
import os
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CW, CH = 192, 208
COLS, ROWS = 8, 11
W_SRC, H_SRC = 666, 720

VARIANTS = {
    "04": {
        "slug": "shockwave-tfp-04-worn-metal",
        "displayName": "Shockwave (TFP · Worn Metal)",
        "description": (
            "Transformers: Prime Shockwave — Worn Purple Satin Metal edition. "
            "Features H-Tank rolling drive, 5-beat mechanical transformation, "
            "spinning 3D Earth hologram while working, LOGICAL. salute, "
            "ILLOGICAL! overload, and 16-direction 360° cyclops optic tracking."
        ),
        "cy_ref": 377,
    },
    "05": {
        "slug": "shockwave-tfp-05-deep-navy",
        "displayName": "Shockwave (TFP · Deep Navy)",
        "description": (
            "Transformers: Prime Shockwave — Deep Navy Armor edition. "
            "Features H-Tank rolling drive, 5-beat mechanical transformation, "
            "spinning 3D Earth hologram while working, LOGICAL. salute, "
            "ILLOGICAL! overload, and 16-direction 360° cyclops optic tracking."
        ),
        "cy_ref": 382,
    },
    "06": {
        "slug": "shockwave-tfp-06-deep-indigo",
        "displayName": "Shockwave (TFP · Deep Indigo)",
        "description": (
            "Transformers: Prime Shockwave — Deep Indigo Enamel Metal edition. "
            "Features H-Tank rolling drive, 5-beat mechanical transformation, "
            "spinning 3D Earth hologram while working, LOGICAL. salute, "
            "ILLOGICAL! overload, and 16-direction 360° cyclops optic tracking."
        ),
        "cy_ref": 371,
    },
}


def premul_resize(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255.0
    a = arr[..., 3:4]
    pm = np.concatenate([arr[..., :3] * a, a], axis=-1)
    chans = [Image.fromarray(pm[..., i], "F").resize(size, Image.Resampling.HAMMING) for i in range(4)]
    out = np.stack([np.asarray(c) for c in chans], axis=-1)
    al = np.clip(out[..., 3:4], 0.0, 1.0)
    rgb = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 0.0)
    res = np.concatenate([np.clip(rgb, 0.0, 1.0), al], axis=-1)
    return Image.fromarray((res * 255.0 + 0.5).astype(np.uint8), "RGBA")


def shifted(im: Image.Image, dx: float, dy: float) -> Image.Image:
    return im.transform(im.size, Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.Resampling.BICUBIC)


def optic_2d(robot_hd: Image.Image, cy_ref: int, dx: float, dy: float) -> Image.Image:
    """Shift the cyclops optic cleanly inside the circular lens socket on the 666x720 approved robot."""
    cx = 395.0 / 1206.0 * W_SRC
    cy = cy_ref / 1304.0 * H_SRC
    r = 78.0 / 1206.0 * W_SRC
    out = robot_hd.copy()
    patch = robot_hd.crop((int(cx - r - 4), int(cy - r - 4), int(cx + r + 5), int(cy + r + 5)))
    yy, xx = np.mgrid[0:patch.height, 0:patch.width]
    rad = np.sqrt((xx - patch.width / 2.0) ** 2 + (yy - patch.height / 2.0) ** 2)
    mask = Image.fromarray(np.uint8(np.clip((r - rad) / 10.0, 0.0, 1.0) * 255))
    out.paste(shifted(patch, dx * 15.0, dy * 13.0), (int(cx - r - 4), int(cy - r - 4)), mask)
    return out


def sample_indices(total: int, count: int) -> list[int]:
    if count <= 1:
        return [0]
    return [int(round(i * (total - 1) / (count - 1))) for i in range(count)]


def build_variant(style: str, out_base: Path) -> None:
    cfg = VARIANTS[style]
    src_dir = ROOT / "dist" / "codex-pet-v36-native" / f"shockwave-tfp-v36-{style}-material-360"
    src_sheet = Image.open(src_dir / "spritesheet.png").convert("RGBA")

    def crop_hd(row: int, col: int) -> Image.Image:
        return src_sheet.crop((col * W_SRC, row * H_SRC, (col + 1) * W_SRC, (row + 1) * H_SRC))

    def cell(row: int, col: int) -> Image.Image:
        return premul_resize(crop_hd(row, col), (CW, CH))

    robot_hd = crop_hd(0, 0)

    sheet = Image.new("RGBA", (COLS * CW, ROWS * CH), (0, 0, 0, 0))

    def put_row(row_idx: int, frames: list[Image.Image]) -> None:
        for c, fr in enumerate(frames):
            sheet.paste(fr, (c * CW, row_idx * CH))

    # Row 0: Idle (6 frames: neutral, glance right, blink, neutral, glance left, blink) + col 6 neutral look
    idle_cols = [0, 5, 13, 16, 21, 28, 0]
    put_row(0, [cell(0, c) for c in idle_cols])

    # Row 1: running-right (8 frames from 32f H-Tank drive)
    put_row(1, [cell(1, i * 4) for i in range(8)])

    # Row 2: running-left (8 frames from 32f H-Tank drive)
    put_row(2, [cell(2, i * 4) for i in range(8)])

    # Row 3: waving (4 frames from 32f LOGICAL. salute)
    put_row(3, [cell(3, i * 8) for i in range(4)])

    # Row 4: jumping (5 frames: 5-beat Robot -> H-Tank transformation)
    put_row(4, [cell(4, c) for c in [0, 4, 8, 12, 15]])

    # Row 5: failed (8 frames from 12f ILLOGICAL! overload)
    put_row(5, [cell(5, c) for c in sample_indices(12, 8)])

    # Row 6: waiting (6 frames from 32f ? pulse)
    put_row(6, [cell(6, c) for c in [0, 5, 11, 16, 21, 27]])

    # Row 7: running (6 frames from 32f 3D rotating Earth hologram)
    put_row(7, [cell(7, c) for c in [0, 5, 11, 16, 21, 27]])

    # Row 8: review (6 frames: gaze scan + blink)
    put_row(8, [cell(8, c) for c in [0, 5, 10, 16, 21, 28]])

    # Rows 9 & 10: 16-direction 360-deg look-around (0=Up, 90=Right, 180=Down, 270=Left)
    look_frames: list[Image.Image] = []
    for k in range(16):
        rad = math.radians(k * 22.5 - 90.0)
        dx, dy = math.cos(rad), math.sin(rad)
        fr_hd = optic_2d(robot_hd, cfg["cy_ref"], dx, dy)
        look_frames.append(premul_resize(fr_hd, (CW, CH)))
    put_row(9, look_frames[:8])
    put_row(10, look_frames[8:16])

    out_dir = out_base / cfg["slug"]
    out_dir.mkdir(parents=True, exist_ok=True)
    webp_path = out_dir / "spritesheet.webp"
    sheet.save(webp_path, format="WEBP", lossless=True, method=6)

    pet_json = {
        "id": cfg["slug"],
        "displayName": cfg["displayName"],
        "description": cfg["description"],
        "spritesheetPath": "spritesheet.webp",
        "spriteVersionNumber": 2,
    }
    (out_dir / "pet.json").write_text(json.dumps(pet_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    zip_path = out_base / f"{cfg['slug']}.codex-pet"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(out_dir / "pet.json", "pet.json")
        zf.write(webp_path, "spritesheet.webp")

    assert sheet.size == (1536, 2288)
    print(f"Built {cfg['slug']}: {sheet.size}, webp={webp_path.stat().st_size / 1e6:.2f} MB")


def main() -> None:
    out_base = ROOT / "dist" / "codex-v2-v36"
    for style in ("04", "05", "06"):
        build_variant(style, out_base)


if __name__ == "__main__":
    main()
