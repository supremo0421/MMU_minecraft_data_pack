from __future__ import annotations

import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


GLB = Path(__file__).with_name(
    "Meshy_AI_Spacecraft_Hull_3D_Re_0719161633_image-to-3d-texture.glb"
)
OUT = Path(__file__).with_name("glb_orthographic_projections.png")


def load_positions(path: Path) -> tuple[np.ndarray, dict]:
    with path.open("rb") as handle:
        magic, version, _ = struct.unpack("<4sII", handle.read(12))
        if magic != b"glTF" or version != 2:
            raise ValueError("Expected a binary glTF 2.0 file")
        json_len, json_type = struct.unpack("<II", handle.read(8))
        if json_type != 0x4E4F534A:
            raise ValueError("First GLB chunk is not JSON")
        doc = json.loads(handle.read(json_len))
        bin_len, bin_type = struct.unpack("<II", handle.read(8))
        if bin_type != 0x004E4942:
            raise ValueError("Second GLB chunk is not BIN")
        blob = handle.read(bin_len)

    primitive = doc["meshes"][0]["primitives"][0]
    accessor = doc["accessors"][primitive["attributes"]["POSITION"]]
    view = doc["bufferViews"][accessor["bufferView"]]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    positions = np.frombuffer(
        blob, dtype="<f4", count=accessor["count"] * 3, offset=offset
    ).reshape((-1, 3)).copy()
    return positions, doc


def draw_projection(
    canvas: Image.Image,
    xy: tuple[int, int, int, int],
    points: np.ndarray,
    a: int,
    b: int,
    title: str,
) -> None:
    draw = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = xy
    draw.rectangle(xy, fill=(14, 18, 24), outline=(90, 104, 118), width=2)
    mins = points[:, [a, b]].min(axis=0)
    maxs = points[:, [a, b]].max(axis=0)
    span = np.maximum(maxs - mins, 1e-9)
    margin = 22
    sx = (x1 - x0 - 2 * margin) / span[0]
    sy = (y1 - y0 - 2 * margin) / span[1]
    scale = min(sx, sy)
    px = x0 + margin + (points[:, a] - mins[0]) * scale
    py = y1 - margin - (points[:, b] - mins[1]) * scale
    # A deterministic stride retains all major details without making the PNG huge.
    stride = max(1, len(points) // 90000)
    for xx, yy in zip(px[::stride].astype(int), py[::stride].astype(int)):
        if x0 <= xx <= x1 and y0 <= yy <= y1:
            canvas.putpixel((xx, yy), (211, 225, 235))
    draw.text((x0 + 10, y0 + 7), title, fill=(255, 211, 98))


positions, document = load_positions(GLB)
image = Image.new("RGB", (1600, 1050), (7, 10, 14))
draw_projection(image, (20, 20, 1580, 500), positions, 0, 1, "SIDE: X length / Y height")
draw_projection(image, (20, 525, 1050, 1030), positions, 0, 2, "TOP: X length / Z width")
draw_projection(image, (1075, 525, 1580, 1030), positions, 2, 1, "END: Z width / Y height")
image.save(OUT)

mins = positions.min(axis=0)
maxs = positions.max(axis=0)
print(f"vertices={len(positions):,}")
print(f"min={mins.tolist()}")
print(f"max={maxs.tolist()}")
print(f"size={(maxs - mins).tolist()}")
print(f"projection={OUT}")
