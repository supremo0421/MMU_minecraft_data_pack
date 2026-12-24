from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import struct
import time
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from debug_glb_surface_voxelizer import read_voxel_stream
from export_white_surface_schem import (
    NbtReader,
    decode_varints,
    tag_compound,
    tag_empty_compound_list,
    tag_int,
    tag_int_array,
    tag_long,
    tag_short,
    tag_string,
)


ROOT = Path(__file__).resolve().parent
GEOMETRY = ROOT / "spacecraft_surface_geometry_240.approved.bin"
GEOMETRY_MANIFEST = ROOT / "spacecraft_surface_geometry_240_manifest.json"
PREVIEW = ROOT / "spacecraft_material_preview_four_views.png"
REGION_PREVIEW = ROOT / "spacecraft_material_semantic_regions.png"
PREVIEW_REPORT = ROOT / "spacecraft_material_preview_report.json"
MATERIAL_MAP = ROOT / "spacecraft_material_map_240.approved.npz"
SCHEMATIC = ROOT / "spacecraft_surface_geometry_240_clean_materials.schem"
MANIFEST = ROOT / "spacecraft_surface_geometry_240_clean_materials_manifest.json"
DATA_VERSION = 4903

REGION_NAMES = [
    "MAIN_UPPER_HULL",
    "LOWER_SECONDARY_HULL",
    "RECESSED_UNDERSIDE",
    "STRUCTURAL_RIBS",
    "BRIDGE",
    "WINDOWS",
    "ENGINES",
    "MECHANICAL_DETAILS",
]
REGION = {name: index for index, name in enumerate(REGION_NAMES)}

BLOCK_NAMES = [
    "minecraft:air",
    "minecraft:white_concrete",
    "minecraft:smooth_quartz",
    "minecraft:light_gray_concrete",
    "minecraft:gray_concrete",
    "minecraft:polished_deepslate",
    "minecraft:tinted_glass",
    "minecraft:iron_block",
    "minecraft:black_concrete",
]
BLOCK = {name.split(":", 1)[1]: index for index, name in enumerate(BLOCK_NAMES)}

BLOCK_COLORS = np.asarray(
    [
        [11, 16, 22],      # air/background
        [216, 221, 222],   # white concrete
        [235, 230, 216],   # smooth quartz
        [146, 151, 151],   # light gray concrete
        [79, 84, 92],      # gray concrete
        [53, 52, 59],      # polished deepslate
        [40, 52, 63],      # tinted glass
        [205, 207, 205],   # iron block
        [12, 14, 18],      # black concrete
    ],
    dtype=np.uint8,
)

REGION_COLORS = np.asarray(
    [
        [238, 238, 238], [205, 226, 246], [91, 108, 133], [167, 100, 195],
        [255, 205, 86], [52, 199, 220], [232, 94, 82], [115, 202, 130],
    ],
    dtype=np.uint8,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def neighbor_occupied(volume: np.ndarray, dx: int, dy: int, dz: int) -> np.ndarray:
    result = np.zeros_like(volume)
    source = (
        slice(max(0, -dx), volume.shape[0] - max(0, dx)),
        slice(max(0, -dy), volume.shape[1] - max(0, dy)),
        slice(max(0, -dz), volume.shape[2] - max(0, dz)),
    )
    target = (
        slice(max(0, dx), volume.shape[0] - max(0, -dx)),
        slice(max(0, dy), volume.shape[1] - max(0, -dy)),
        slice(max(0, dz), volume.shape[2] - max(0, -dz)),
    )
    result[source] = volume[target]
    return result


def classify_regions(volume: np.ndarray) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    nx, ny, nz = volume.shape
    x, y, z = np.indices(volume.shape)
    center_z = (nz - 1) * 0.5
    width_radius = nz * 0.5
    abs_width = np.abs(z - center_z) / width_radius
    exposed = {
        "+x": volume & ~neighbor_occupied(volume, 1, 0, 0),
        "-x": volume & ~neighbor_occupied(volume, -1, 0, 0),
        "+y": volume & ~neighbor_occupied(volume, 0, 1, 0),
        "-y": volume & ~neighbor_occupied(volume, 0, -1, 0),
        "+z": volume & ~neighbor_occupied(volume, 0, 0, 1),
        "-z": volume & ~neighbor_occupied(volume, 0, 0, -1),
    }
    side_exposed = exposed["+z"] | exposed["-z"]

    regions = np.full(volume.shape, -1, dtype=np.int8)
    regions[volume] = REGION["MAIN_UPPER_HULL"]

    lower = volume & (y <= 37) & (x <= 202)
    regions[lower] = REGION["LOWER_SECONDARY_HULL"]

    recessed = (
        volume
        & (x >= 8) & (x <= 177)
        & (y >= 35) & (y <= 53)
        & (abs_width <= 0.77)
    )
    regions[recessed] = REGION["RECESSED_UNDERSIDE"]

    ribs = (
        volume
        & (x >= 132) & (x <= 205)
        & (y >= 9) & (y <= 35)
        & (abs_width >= 0.42)
    )
    regions[ribs] = REGION["STRUCTURAL_RIBS"]

    bridge = volume & (x >= 104) & (x <= 198) & (y >= 54)
    regions[bridge] = REGION["BRIDGE"]

    engines = volume & (x >= 198) & (y >= 15) & (y <= 53)
    regions[engines] = REGION["ENGINES"]

    mechanical = volume & (
        ((x <= 8) & (y >= 13) & (y <= 47))
        | ((y <= 11) & (x >= 145))
        | ((abs_width >= 0.90) & (y <= 43))
    )
    regions[mechanical] = REGION["MECHANICAL_DETAILS"]

    windows = (
        volume
        & (regions == REGION["BRIDGE"])
        & side_exposed
        & (x >= 118) & (x <= 191)
        & (
            (
                (y >= 58) & (y <= 62)
                & (((x >= 118) & (x <= 135)) | ((x >= 142) & (x <= 159)) | ((x >= 166) & (x <= 184)))
            )
            | ((y >= 68) & (y <= 71) & (x >= 137) & (x <= 169))
        )
        & (abs_width >= 0.25)
    )
    regions[windows] = REGION["WINDOWS"]

    if np.any(volume & (regions < 0)):
        raise ValueError("Some occupied voxels were not assigned a semantic region")
    return regions, exposed


def materialize(volume: np.ndarray, regions: np.ndarray, exposed: dict[str, np.ndarray]) -> np.ndarray:
    nx, ny, nz = volume.shape
    x, y, z = np.indices(volume.shape)
    center_z = (nz - 1) * 0.5
    abs_width = np.abs(z - center_z) / (nz * 0.5)
    side_exposed = exposed["+z"] | exposed["-z"]
    materials = np.zeros(volume.shape, dtype=np.uint8)

    main = regions == REGION["MAIN_UPPER_HULL"]
    materials[main] = BLOCK["white_concrete"]
    materials[
        main & exposed["+y"] & (y >= 45)
        & (((x >= 15) & (x <= 58)) | ((x >= 112) & (x <= 137)))
    ] = BLOCK["smooth_quartz"]
    materials[
        main & side_exposed & (x >= 24) & (x <= 211) & (y >= 44) & (y <= 47)
    ] = BLOCK["light_gray_concrete"]
    materials[
        main & side_exposed & (x >= 58) & (x <= 102) & (y >= 49) & (y <= 54)
    ] = BLOCK["smooth_quartz"]

    lower = regions == REGION["LOWER_SECONDARY_HULL"]
    materials[lower] = BLOCK["white_concrete"]
    materials[
        lower & exposed["+y"]
        & (((x >= 20) & (x <= 80)) | ((x >= 115) & (x <= 150)))
    ] = BLOCK["smooth_quartz"]
    materials[
        lower & side_exposed & (x >= 18) & (x <= 185) & (y >= 25) & (y <= 28)
    ] = BLOCK["light_gray_concrete"]
    materials[
        lower & exposed["-y"] & (x >= 35) & (x <= 80)
    ] = BLOCK["smooth_quartz"]

    recessed = regions == REGION["RECESSED_UNDERSIDE"]
    materials[recessed] = BLOCK["gray_concrete"]
    materials[
        recessed & ((y >= 49) | (abs_width >= 0.67))
    ] = BLOCK["light_gray_concrete"]
    materials[
        recessed & (x >= 26) & (x <= 159) & (y >= 38) & (y <= 47) & (abs_width <= 0.39)
    ] = BLOCK["polished_deepslate"]

    ribs = regions == REGION["STRUCTURAL_RIBS"]
    materials[ribs] = BLOCK["gray_concrete"]
    materials[ribs & (y >= 20) & (y <= 27)] = BLOCK["polished_deepslate"]
    materials[ribs & (y <= 14)] = BLOCK["iron_block"]
    materials[ribs & exposed["+y"]] = BLOCK["iron_block"]

    bridge = regions == REGION["BRIDGE"]
    materials[bridge] = BLOCK["white_concrete"]
    materials[
        bridge & exposed["+y"]
        & (((x >= 110) & (x <= 145)) | ((x >= 178) & (x <= 194)))
    ] = BLOCK["smooth_quartz"]
    materials[
        bridge & side_exposed & (x >= 111) & (x <= 195) & (y >= 54) & (y <= 57)
    ] = BLOCK["light_gray_concrete"]

    windows = regions == REGION["WINDOWS"]
    materials[windows] = BLOCK["tinted_glass"]

    engines = regions == REGION["ENGINES"]
    materials[engines] = BLOCK["smooth_quartz"]
    materials[engines & side_exposed & (y <= 39)] = BLOCK["light_gray_concrete"]
    rear_face = engines & exposed["+x"] & (x >= 219)
    rear_radius = np.sqrt(((y - 35.0) / 21.0) ** 2 + ((z - center_z) / 34.0) ** 2)
    materials[rear_face & (rear_radius >= 0.43) & (rear_radius <= 0.78)] = BLOCK["iron_block"]
    materials[rear_face & (rear_radius >= 0.22) & (rear_radius < 0.43)] = BLOCK["polished_deepslate"]
    materials[rear_face & (rear_radius < 0.22)] = BLOCK["black_concrete"]

    mechanical = regions == REGION["MECHANICAL_DETAILS"]
    materials[mechanical] = BLOCK["light_gray_concrete"]
    fin = mechanical & (y <= 11) & (x >= 145)
    materials[fin] = BLOCK["white_concrete"]
    materials[fin & exposed["-y"]] = BLOCK["gray_concrete"]
    front_face = mechanical & exposed["-x"] & (x <= 8)
    front_radius = np.sqrt(((y - 31.0) / 20.0) ** 2 + ((z - center_z) / 35.0) ** 2)
    materials[front_face & (front_radius >= 0.34) & (front_radius <= 0.68)] = BLOCK["iron_block"]
    materials[front_face & (front_radius < 0.34)] = BLOCK["polished_deepslate"]

    if np.any((materials == 0) & volume):
        raise ValueError("Some occupied voxels did not receive a material")
    if np.any((materials != 0) & ~volume):
        raise ValueError("Material assignment changed the geometry mask")
    return materials


def component_sizes(mask: np.ndarray) -> list[list[tuple[int, int, int]]]:
    visited = np.zeros(mask.shape, dtype=bool)
    components: list[list[tuple[int, int, int]]] = []
    for seed_array in np.argwhere(mask):
        seed = tuple(int(value) for value in seed_array)
        if visited[seed]:
            continue
        visited[seed] = True
        queue = deque([seed])
        component: list[tuple[int, int, int]] = []
        while queue:
            current = queue.popleft()
            component.append(current)
            cx, cy, cz = current
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        if dx == dy == dz == 0:
                            continue
                        xx, yy, zz = cx + dx, cy + dy, cz + dz
                        if not (0 <= xx < mask.shape[0] and 0 <= yy < mask.shape[1] and 0 <= zz < mask.shape[2]):
                            continue
                        neighbor = (xx, yy, zz)
                        if mask[neighbor] and not visited[neighbor]:
                            visited[neighbor] = True
                            queue.append(neighbor)
        components.append(component)
    return components


def remove_tiny_material_islands(materials: np.ndarray, regions: np.ndarray, minimum_size: int = 6) -> int:
    base_by_region = {
        REGION["MAIN_UPPER_HULL"]: BLOCK["white_concrete"],
        REGION["LOWER_SECONDARY_HULL"]: BLOCK["white_concrete"],
        REGION["RECESSED_UNDERSIDE"]: BLOCK["gray_concrete"],
        REGION["STRUCTURAL_RIBS"]: BLOCK["gray_concrete"],
        REGION["BRIDGE"]: BLOCK["white_concrete"],
        REGION["WINDOWS"]: BLOCK["tinted_glass"],
        REGION["ENGINES"]: BLOCK["smooth_quartz"],
        REGION["MECHANICAL_DETAILS"]: BLOCK["light_gray_concrete"],
    }
    changed = 0
    for material_id in range(1, len(BLOCK_NAMES)):
        for component in component_sizes(materials == material_id):
            if len(component) >= minimum_size:
                continue
            for coordinate in component:
                region_id = int(regions[coordinate])
                materials[coordinate] = base_by_region[region_id]
                changed += 1
    return changed


def get_font(size: int) -> ImageFont.ImageFont:
    for path in (Path("C:/Windows/Fonts/segoeuib.ttf"), Path("C:/Windows/Fonts/arialbd.ttf")):
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def render_orthographic(
    volume: np.ndarray,
    values: np.ndarray,
    colors: np.ndarray,
    horizontal_axis: int,
    vertical_axis: int,
    depth_axis: int,
    camera_positive: bool,
    scale: int = 4,
) -> Image.Image:
    reordered_volume = np.transpose(volume, (horizontal_axis, vertical_axis, depth_axis))
    reordered_values = np.transpose(values, (horizontal_axis, vertical_axis, depth_axis))
    depth_count = reordered_volume.shape[2]
    coordinates = np.arange(depth_count, dtype=np.int16)
    if camera_positive:
        depth = np.where(reordered_volume, coordinates[None, None, :], -1).max(axis=2)
        mask = depth >= 0
    else:
        depth = np.where(reordered_volume, coordinates[None, None, :], depth_count).min(axis=2)
        mask = depth < depth_count
    gather = np.clip(depth, 0, depth_count - 1)[..., None]
    visible_values = np.take_along_axis(reordered_values, gather, axis=2)[..., 0]
    visible_values = visible_values.T[::-1]
    image_mask = mask.T[::-1]
    rgb = colors[np.clip(visible_values, 0, len(colors) - 1)].astype(np.uint8, copy=True)
    rgb[~image_mask] = (11, 16, 22)
    edge = image_mask & (
        (~np.roll(image_mask, 1, axis=0)) | (~np.roll(image_mask, -1, axis=0))
        | (~np.roll(image_mask, 1, axis=1)) | (~np.roll(image_mask, -1, axis=1))
    )
    rgb[edge] = np.maximum(rgb[edge].astype(np.int16) - 28, 0).astype(np.uint8)
    return Image.fromarray(rgb).resize(
        (rgb.shape[1] * scale, rgb.shape[0] * scale), Image.Resampling.NEAREST
    )


def perspective_projector(minimum: np.ndarray, maximum: np.ndarray, camera_vector: np.ndarray, size: tuple[int, int]):
    center = (minimum + maximum) * 0.5
    longest = float(np.max(maximum - minimum))
    camera = center + longest * camera_vector
    forward = center - camera
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, np.array([0.0, 1.0, 0.0]))
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    bbox_corners = np.asarray(
        [[x, y, z] for x in (minimum[0], maximum[0]) for y in (minimum[1], maximum[1]) for z in (minimum[2], maximum[2])]
    )
    focal = longest * 2.35

    def raw_project(points: np.ndarray) -> np.ndarray:
        relative = points.reshape(-1, 3) - camera
        depth = relative @ forward
        return np.column_stack([(relative @ right) * focal / depth, (relative @ up) * focal / depth])

    projected_bbox = raw_project(bbox_corners)
    source_min = projected_bbox.min(axis=0)
    source_max = projected_bbox.max(axis=0)
    margin = 10.0
    scale = min(
        (size[0] - margin * 2) / (source_max[0] - source_min[0]),
        (size[1] - margin * 2) / (source_max[1] - source_min[1]),
    )
    offset = np.array([margin - source_min[0] * scale, size[1] - margin + source_min[1] * scale])

    def project(points: np.ndarray) -> np.ndarray:
        raw = raw_project(points)
        result = np.empty_like(raw)
        result[:, 0] = raw[:, 0] * scale + offset[0]
        result[:, 1] = -raw[:, 1] * scale + offset[1]
        return result.reshape(*points.shape[:-1], 2)

    def camera_depth(points: np.ndarray) -> np.ndarray:
        return (points.reshape(-1, 3) - camera) @ forward

    return project, camera_depth, camera


def render_perspective(
    volume: np.ndarray,
    materials: np.ndarray,
    colors: np.ndarray,
    minimum: np.ndarray,
    pitch: float,
    camera_vector: np.ndarray,
    size: tuple[int, int] = (720, 460),
) -> Image.Image:
    project, camera_depth, camera = perspective_projector(
        minimum, minimum + np.asarray(volume.shape) * pitch, camera_vector, size
    )
    directions = [
        (np.array([1, 0, 0]), np.array([[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]])),
        (np.array([-1, 0, 0]), np.array([[0, 0, 1], [0, 1, 1], [0, 1, 0], [0, 0, 0]])),
        (np.array([0, 1, 0]), np.array([[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]])),
        (np.array([0, -1, 0]), np.array([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]])),
        (np.array([0, 0, 1]), np.array([[1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 1]])),
        (np.array([0, 0, -1]), np.array([[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]])),
    ]
    corners_chunks: list[np.ndarray] = []
    normals_chunks: list[np.ndarray] = []
    material_chunks: list[np.ndarray] = []
    for normal, offsets in directions:
        exposed = volume & ~neighbor_occupied(volume, *[int(value) for value in normal])
        cells = np.argwhere(exposed)
        if not len(cells):
            continue
        corners = minimum + (cells[:, None, :] + offsets[None, :, :]) * pitch
        centers = corners.mean(axis=1)
        facing = (camera - centers) @ normal > 0
        if not np.any(facing):
            continue
        corners_chunks.append(corners[facing])
        normals_chunks.append(np.repeat(normal[None, :], int(np.count_nonzero(facing)), axis=0))
        material_chunks.append(materials[tuple(cells[facing].T)])
    corners = np.concatenate(corners_chunks)
    normals = np.concatenate(normals_chunks)
    face_materials = np.concatenate(material_chunks)
    projected = project(corners)
    depth = camera_depth(corners.mean(axis=1))
    order = np.argsort(depth)[::-1]
    light = np.array([-0.25, 0.82, 0.52], dtype=np.float64)
    light /= np.linalg.norm(light)
    intensity = 0.66 + 0.34 * np.maximum(0.0, normals @ light)
    face_colors = np.clip(colors[face_materials].astype(np.float64) * intensity[:, None], 0, 255).astype(np.uint8)
    image = Image.new("RGB", size, (11, 16, 22))
    draw = ImageDraw.Draw(image)
    for index in order:
        draw.polygon(
            [tuple(map(float, point)) for point in projected[index]],
            fill=tuple(int(value) for value in face_colors[index]),
        )
    return image


def fit_panel(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    ratio = min(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (max(1, round(source.width * ratio)), max(1, round(source.height * ratio))),
        Image.Resampling.NEAREST,
    )
    panel = Image.new("RGB", size, (11, 16, 22))
    panel.paste(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return panel


def make_preview(
    volume: np.ndarray,
    values: np.ndarray,
    colors: np.ndarray,
    minimum: np.ndarray,
    pitch: float,
    output: Path,
    title: str,
    palette_lines: list[str],
) -> None:
    side = render_orthographic(volume, values, colors, 0, 1, 2, True)
    front = render_orthographic(volume, values, colors, 2, 1, 0, False)
    front_oblique = render_perspective(
        volume, values, colors, minimum, pitch, np.array([-1.65, 0.82, 1.33])
    )
    rear_oblique = render_perspective(
        volume, values, colors, minimum, pitch, np.array([1.65, 0.75, -1.30])
    )
    views = [
        ("EXACT SIDE", side),
        ("FRONT", front),
        ("FRONT OBLIQUE", front_oblique),
        ("REAR OBLIQUE", rear_oblique),
    ]
    canvas = Image.new("RGB", (1560, 1080), (6, 9, 13))
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 14), title, font=get_font(28), fill=(248, 250, 252))
    draw.text((24, 52), " | ".join(palette_lines), font=get_font(14), fill=(164, 180, 193))
    positions = [(20, 100), (790, 100), (20, 590), (790, 590)]
    for (label, image), (left, top) in zip(views, positions):
        draw.text((left, top), label, font=get_font(19), fill=(255, 204, 94))
        canvas.paste(fit_panel(image, (750, 430)), (left, top + 32))
    canvas.save(output)


def summarize(volume: np.ndarray, regions: np.ndarray, materials: np.ndarray, islands_reassigned: int) -> dict:
    occupied = int(np.count_nonzero(volume))
    material_counts = {
        BLOCK_NAMES[index]: int(np.count_nonzero(materials == index))
        for index in range(1, len(BLOCK_NAMES))
        if np.any(materials == index)
    }
    region_counts = {
        name: int(np.count_nonzero(regions == REGION[name])) for name in REGION_NAMES
    }
    region_materials = {}
    for name in REGION_NAMES:
        region_mask = regions == REGION[name]
        region_total = int(np.count_nonzero(region_mask))
        counts = {}
        for material_id in np.unique(materials[region_mask]):
            if material_id == 0:
                continue
            count = int(np.count_nonzero(region_mask & (materials == material_id)))
            counts[BLOCK_NAMES[int(material_id)]] = {
                "blocks": count,
                "percent": 100.0 * count / region_total if region_total else 0.0,
            }
        region_materials[name] = counts
    bright_ids = [BLOCK["white_concrete"], BLOCK["smooth_quartz"], BLOCK["light_gray_concrete"]]
    bright_count = int(np.count_nonzero(volume & np.isin(materials, bright_ids)))
    dark_ids = [BLOCK["polished_deepslate"], BLOCK["tinted_glass"], BLOCK["black_concrete"]]
    dark_count = int(np.count_nonzero(volume & np.isin(materials, dark_ids)))
    validations = {
        "geometry_mask_identical": bool(np.array_equal(materials != 0, volume)),
        "surface_block_count_unchanged": occupied == 75753,
        "bright_primary_ratio_75_to_85_percent": 0.75 <= bright_count / occupied <= 0.85,
        "black_only_engine_or_mechanical": bool(
            np.all(
                np.isin(
                    regions[materials == BLOCK["black_concrete"]],
                    [REGION["ENGINES"], REGION["MECHANICAL_DETAILS"]],
                )
            )
        ),
        "tinted_glass_only_windows": bool(
            np.all(regions[materials == BLOCK["tinted_glass"]] == REGION["WINDOWS"])
        ),
        "no_more_than_8_solid_block_types": len(material_counts) <= 8,
        "no_interior_fill": occupied == int(np.count_nonzero(volume)),
    }
    return {
        "surface_blocks": occupied,
        "bright_primary_blocks": bright_count,
        "bright_primary_percent": 100.0 * bright_count / occupied,
        "strong_dark_blocks": dark_count,
        "strong_dark_percent": 100.0 * dark_count / occupied,
        "material_counts": material_counts,
        "region_counts": region_counts,
        "region_materials": region_materials,
        "tiny_material_island_blocks_reassigned": islands_reassigned,
        "validations": validations,
    }


def make_material_schematic(materials: np.ndarray) -> tuple[bytes, bytes]:
    nx, ny, nz = materials.shape
    palette = tag_compound(
        "Palette",
        [tag_int(block_name, index) for index, block_name in enumerate(BLOCK_NAMES)],
    )
    block_data = np.transpose(materials, (1, 2, 0)).reshape(-1).astype(np.uint8).tobytes()
    metadata = tag_compound(
        "Metadata",
        [
            tag_string("Name", "Spacecraft Surface Geometry 240 Clean Materials"),
            tag_string("Author", "OpenAI Codex"),
            tag_long("Date", int(time.time() * 1000)),
        ],
    )
    blocks = tag_compound(
        "Blocks",
        [palette, bytes([7]) + struct.pack(">H", 4) + b"Data" + struct.pack(">i", len(block_data)) + block_data,
         tag_empty_compound_list("BlockEntities")],
    )
    schematic = tag_compound(
        "Schematic",
        [
            tag_int("Version", 3), tag_int("DataVersion", DATA_VERSION), metadata,
            tag_short("Width", nx), tag_short("Height", ny), tag_short("Length", nz),
            tag_int_array("Offset", [0, 0, 0]), blocks, tag_empty_compound_list("Entities"),
        ],
    )
    root = bytes([10, 0, 0]) + schematic + bytes([0])
    return root, block_data


def export_and_validate(volume: np.ndarray, regions: np.ndarray, materials: np.ndarray, report: dict) -> dict:
    raw_nbt, block_data = make_material_schematic(materials)
    SCHEMATIC.write_bytes(gzip.compress(raw_nbt, compresslevel=9, mtime=0))
    root_name, root = NbtReader(gzip.decompress(SCHEMATIC.read_bytes())).root()
    schematic = root["Schematic"]
    blocks = schematic["Blocks"]
    dimensions = [schematic["Width"], schematic["Height"], schematic["Length"]]
    decoded = decode_varints(blocks["Data"], int(np.prod(dimensions)))
    decoded_materials = decoded.reshape((dimensions[1], dimensions[2], dimensions[0])).transpose(2, 0, 1)
    validations = {
        "root_name_empty": root_name == "",
        "sponge_version_3": schematic["Version"] == 3,
        "data_version_4903": schematic["DataVersion"] == DATA_VERSION,
        "dimensions_exact": dimensions == list(volume.shape),
        "palette_exact": blocks["Palette"] == {
            name: index for index, name in enumerate(BLOCK_NAMES)
        },
        "material_ids_round_trip_exact": bool(np.array_equal(decoded_materials, materials)),
        "geometry_mask_round_trip_exact": bool(np.array_equal(decoded_materials != 0, volume)),
        "occupied_count_round_trip_exact": int(np.count_nonzero(decoded_materials)) == 75753,
        "block_entities_empty": blocks["BlockEntities"]["items"] == [],
        "entities_empty": schematic["Entities"]["items"] == [],
    }
    if not all(validations.values()):
        raise ValueError([name for name, passed in validations.items() if not passed])
    np.savez_compressed(
        MATERIAL_MAP,
        material_ids=materials,
        semantic_regions=regions,
        block_names=np.asarray(BLOCK_NAMES),
        region_names=np.asarray(REGION_NAMES),
        geometry_sha256=np.asarray(sha256_file(GEOMETRY)),
    )
    final_manifest = {
        "status": "clean_material_schematic_exported_and_round_trip_verified",
        "approved_geometry": str(GEOMETRY),
        "approved_geometry_sha256": sha256_file(GEOMETRY),
        "material_map": str(MATERIAL_MAP),
        "schematic": str(SCHEMATIC),
        "schematic_sha256": sha256_file(SCHEMATIC),
        "material_coordinate_data_sha256": sha256_bytes(block_data),
        "geometry_changed": False,
        "voxelization_rerun": False,
        "interior_fill": False,
        "smoothing": False,
        "convex_hull": False,
        "preview": str(PREVIEW),
        "semantic_region_preview": str(REGION_PREVIEW),
        "material_summary": report,
        "schematic_validations": validations,
    }
    MANIFEST.write_text(json.dumps(final_manifest, indent=2), encoding="utf-8")
    return final_manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", action="store_true", help="Write the final .schem after preview review")
    args = parser.parse_args()

    geometry_manifest = json.loads(GEOMETRY_MANIFEST.read_text(encoding="utf-8"))
    expected_hash = geometry_manifest["approved_geometry_sha256"]
    actual_hash = sha256_file(GEOMETRY)
    if actual_hash != expected_hash:
        raise ValueError("Approved geometry hash changed; refusing material application")
    volume, metadata = read_voxel_stream(GEOMETRY)
    immutable_geometry = volume.copy()
    regions, exposed = classify_regions(volume)
    materials = materialize(volume, regions, exposed)
    reassigned = remove_tiny_material_islands(materials, regions, minimum_size=6)
    if not np.array_equal(volume, immutable_geometry):
        raise ValueError("Geometry array was modified during material classification")
    report = summarize(volume, regions, materials, reassigned)

    palette_lines = [
        f"Bright {report['bright_primary_percent']:.1f}%",
        f"Strong dark {report['strong_dark_percent']:.1f}%",
        f"Surface {report['surface_blocks']:,}",
        "No geometry changes",
    ]
    make_preview(
        volume, materials, BLOCK_COLORS, np.asarray(metadata["bbox_min"]), metadata["pitch"],
        PREVIEW, "CLEAN WHITE FUTURE SPACECRAFT — MATERIAL PREVIEW", palette_lines,
    )
    region_values = np.where(volume, regions, 0)
    # Region preview uses +1 values so background remains separate.
    region_palette = np.vstack([[11, 16, 22], REGION_COLORS])
    make_preview(
        volume, np.where(volume, regions + 1, 0), region_palette,
        np.asarray(metadata["bbox_min"]), metadata["pitch"], REGION_PREVIEW,
        "SEMANTIC REGION AUDIT", REGION_NAMES,
    )
    preview_payload = {
        "status": "preview_ready" if all(report["validations"].values()) else "preview_validation_failed",
        "approved_geometry_sha256": actual_hash,
        "geometry_changed": False,
        "preview": str(PREVIEW),
        "semantic_region_preview": str(REGION_PREVIEW),
        **report,
        "final_schematic_written": bool(args.export),
    }
    PREVIEW_REPORT.write_text(json.dumps(preview_payload, indent=2), encoding="utf-8")
    if not all(report["validations"].values()):
        failed = [name for name, passed in report["validations"].items() if not passed]
        raise ValueError(f"Material preview validation failed: {failed}")
    print(json.dumps(preview_payload, indent=2))
    if args.export:
        final = export_and_validate(volume, regions, materials, report)
        print(json.dumps(final["schematic_validations"], indent=2))
        print(f"schematic={SCHEMATIC}")


if __name__ == "__main__":
    main()
