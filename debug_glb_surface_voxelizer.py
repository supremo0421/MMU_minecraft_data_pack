from __future__ import annotations

import json
import locale
import math
import struct
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
GLB = ROOT / "Meshy_AI_Spacecraft_Hull_3D_Re_0719161633_image-to-3d-texture.glb"
TRIANGLE_STREAM = ROOT / "glb_world_space_triangles.bin"
VOXEL_STREAM = ROOT / "glb_surface_voxels.bin"
COMPARISON = ROOT / "glb_surface_voxel_debug_comparison.png"
PREVIEW = ROOT / "glb_surface_voxel_white_preview.png"
SHADED_COMPARISON = ROOT / "glb_surface_voxel_shaded_views.png"
REPORT = ROOT / "glb_surface_voxel_debug_report.json"
RASTERIZER_SOURCE = ROOT / "GlbSurfaceVoxelizer" / "Program.cs"
RASTERIZER_EXE = ROOT / "GlbSurfaceVoxelizer" / "GlbSurfaceVoxelizer.exe"
CSC = Path("C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe")
TARGET_LENGTH = 240
NOISE_COMPONENT_THRESHOLD = 4

COMPONENT_DTYPES = {
    5120: np.dtype("i1"),
    5121: np.dtype("u1"),
    5122: np.dtype("<i2"),
    5123: np.dtype("<u2"),
    5125: np.dtype("<u4"),
    5126: np.dtype("<f4"),
}
TYPE_COMPONENTS = {
    "SCALAR": 1,
    "VEC2": 2,
    "VEC3": 3,
    "VEC4": 4,
    "MAT2": 4,
    "MAT3": 9,
    "MAT4": 16,
}


def load_glb(path: Path) -> tuple[dict, bytes]:
    with path.open("rb") as handle:
        magic, version, total_length = struct.unpack("<4sII", handle.read(12))
        if magic != b"glTF" or version != 2:
            raise ValueError("Expected a binary glTF 2.0 file")
        if total_length != path.stat().st_size:
            raise ValueError("GLB header length does not match the file size")
        chunks: list[tuple[int, bytes]] = []
        while handle.tell() < total_length:
            chunk_length, chunk_type = struct.unpack("<II", handle.read(8))
            chunks.append((chunk_type, handle.read(chunk_length)))
    json_chunks = [data for kind, data in chunks if kind == 0x4E4F534A]
    bin_chunks = [data for kind, data in chunks if kind == 0x004E4942]
    if len(json_chunks) != 1 or not bin_chunks:
        raise ValueError("GLB must contain one JSON chunk and at least one BIN chunk")
    return json.loads(json_chunks[0]), bin_chunks[0]


def read_accessor(document: dict, binary: bytes, accessor_index: int) -> np.ndarray:
    accessor = document["accessors"][accessor_index]
    if "sparse" in accessor:
        raise NotImplementedError("Sparse accessors are not used by this model")
    view = document["bufferViews"][accessor["bufferView"]]
    dtype = COMPONENT_DTYPES[accessor["componentType"]]
    components = TYPE_COMPONENTS[accessor["type"]]
    count = accessor["count"]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    element_bytes = dtype.itemsize * components
    stride = view.get("byteStride", element_bytes)
    if stride == element_bytes:
        result = np.frombuffer(
            binary, dtype=dtype, count=count * components, offset=offset
        ).reshape(count, components)
    else:
        result = np.ndarray(
            shape=(count, components),
            dtype=dtype,
            buffer=binary,
            offset=offset,
            strides=(stride, dtype.itemsize),
        )
    return result.copy()


def quaternion_matrix(quaternion: list[float]) -> np.ndarray:
    x, y, z, w = (float(value) for value in quaternion)
    length = math.sqrt(x * x + y * y + z * z + w * w)
    if length == 0:
        return np.eye(4, dtype=np.float64)
    x, y, z, w = x / length, y / length, z / length, w / length
    matrix = np.eye(4, dtype=np.float64)
    matrix[:3, :3] = [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]
    return matrix


def node_local_matrix(node: dict) -> np.ndarray:
    if "matrix" in node:
        # glTF matrices are serialized column-major and act on column vectors.
        return np.asarray(node["matrix"], dtype=np.float64).reshape(4, 4, order="F")
    translation = np.eye(4, dtype=np.float64)
    translation[:3, 3] = np.asarray(node.get("translation", [0, 0, 0]), dtype=np.float64)
    rotation = quaternion_matrix(node.get("rotation", [0, 0, 0, 1]))
    scale = np.eye(4, dtype=np.float64)
    scale[0, 0], scale[1, 1], scale[2, 2] = node.get("scale", [1, 1, 1])
    return translation @ rotation @ scale


def triangles_from_indices(indices: np.ndarray, mode: int) -> np.ndarray:
    flat = indices.reshape(-1).astype(np.int64, copy=False)
    if mode == 4:
        usable = len(flat) - len(flat) % 3
        return flat[:usable].reshape(-1, 3)
    if mode == 5:
        if len(flat) < 3:
            return np.empty((0, 3), dtype=np.int64)
        result = np.empty((len(flat) - 2, 3), dtype=np.int64)
        for index in range(len(result)):
            result[index] = (
                [flat[index], flat[index + 1], flat[index + 2]]
                if index % 2 == 0
                else [flat[index + 1], flat[index], flat[index + 2]]
            )
        return result
    if mode == 6:
        if len(flat) < 3:
            return np.empty((0, 3), dtype=np.int64)
        return np.column_stack(
            [np.full(len(flat) - 2, flat[0]), flat[1:-1], flat[2:]]
        )
    raise NotImplementedError(f"Unsupported glTF primitive mode {mode}; expected triangles")


def collect_world_triangles(
    document: dict, binary: bytes
) -> tuple[np.ndarray, list[dict], list[dict]]:
    nodes = document.get("nodes", [])
    scenes = document.get("scenes", [])
    if scenes:
        active_scene = document.get("scene", 0)
        roots = scenes[active_scene].get("nodes", [])
    else:
        children = {child for node in nodes for child in node.get("children", [])}
        roots = [index for index in range(len(nodes)) if index not in children]

    triangle_chunks: list[np.ndarray] = []
    node_diagnostics: list[dict] = []
    primitive_diagnostics: list[dict] = []
    visiting: set[int] = set()

    def visit(node_index: int, parent_world: np.ndarray) -> None:
        if node_index in visiting:
            raise ValueError("Cycle detected in glTF node hierarchy")
        visiting.add(node_index)
        node = nodes[node_index]
        local = node_local_matrix(node)
        world = parent_world @ local
        node_diagnostics.append(
            {
                "node_index": node_index,
                "name": node.get("name", ""),
                "mesh": node.get("mesh"),
                "parent_world_times_local": world.tolist(),
            }
        )
        if "mesh" in node:
            mesh_index = node["mesh"]
            for primitive_index, primitive in enumerate(
                document["meshes"][mesh_index].get("primitives", [])
            ):
                if "POSITION" not in primitive.get("attributes", {}):
                    continue
                positions = read_accessor(
                    document, binary, primitive["attributes"]["POSITION"]
                ).astype(np.float64)
                homogeneous = np.column_stack([positions, np.ones(len(positions))])
                transformed = (world @ homogeneous.T).T
                transformed = transformed[:, :3] / transformed[:, 3:4]
                if "indices" in primitive:
                    indices = read_accessor(document, binary, primitive["indices"])
                else:
                    indices = np.arange(len(positions), dtype=np.int64)
                triangle_indices = triangles_from_indices(indices, primitive.get("mode", 4))
                triangle_indices = triangle_indices[
                    (triangle_indices[:, 0] != triangle_indices[:, 1])
                    & (triangle_indices[:, 1] != triangle_indices[:, 2])
                    & (triangle_indices[:, 2] != triangle_indices[:, 0])
                ]
                triangles = transformed[triangle_indices]
                triangle_chunks.append(triangles)
                primitive_diagnostics.append(
                    {
                        "node_index": node_index,
                        "mesh_index": mesh_index,
                        "primitive_index": primitive_index,
                        "mode": primitive.get("mode", 4),
                        "vertices": int(len(positions)),
                        "triangles": int(len(triangles)),
                        "material_ignored": primitive.get("material"),
                    }
                )
        for child in node.get("children", []):
            visit(child, world)
        visiting.remove(node_index)

    for root in roots:
        visit(root, np.eye(4, dtype=np.float64))
    if not triangle_chunks:
        raise ValueError("No triangle primitives were found in the active GLB scene")
    return np.concatenate(triangle_chunks, axis=0), node_diagnostics, primitive_diagnostics


def write_triangle_stream(path: Path, triangles: np.ndarray) -> None:
    with path.open("wb") as handle:
        handle.write(b"TRI1")
        handle.write(struct.pack("<q", len(triangles)))
        handle.write(np.asarray(triangles, dtype="<f4").tobytes(order="C"))


def read_voxel_stream(path: Path) -> tuple[np.ndarray, dict]:
    with path.open("rb") as handle:
        if handle.read(4) != b"SVX1":
            raise ValueError("Unexpected voxel-stream magic")
        nx, ny, nz = struct.unpack("<iii", handle.read(12))
        pitch = struct.unpack("<d", handle.read(8))[0]
        minimum = struct.unpack("<ddd", handle.read(24))
        maximum = struct.unpack("<ddd", handle.read(24))
        triangle_count = struct.unpack("<i", handle.read(4))[0]
        candidate_tests = struct.unpack("<q", handle.read(8))[0]
        intersections = struct.unpack("<q", handle.read(8))[0]
        raw_count, clean_count, component_count, removed_components, threshold = struct.unpack(
            "<iiiii", handle.read(20)
        )
        saved_sizes = struct.unpack("<i", handle.read(4))[0]
        sizes = list(struct.unpack(f"<{saved_sizes}i", handle.read(saved_sizes * 4)))
        grid = np.frombuffer(handle.read(), dtype=np.uint8).copy()
    if grid.size != nx * ny * nz:
        raise ValueError("Voxel stream has an invalid payload length")
    metadata = {
        "dimensions": [nx, ny, nz],
        "pitch": pitch,
        "bbox_min": list(minimum),
        "bbox_max": list(maximum),
        "triangle_count": triangle_count,
        "candidate_triangle_voxel_tests": candidate_tests,
        "triangle_voxel_intersections": intersections,
        "raw_surface_voxels": raw_count,
        "clean_surface_voxels": clean_count,
        "component_count": component_count,
        "removed_tiny_components": removed_components,
        "noise_component_threshold": threshold,
        "largest_component_sizes": sizes,
    }
    return grid.reshape(nx, ny, nz).astype(bool), metadata


def rasterize_orthographic_triangles(
    grid_triangles: np.ndarray, horizontal_axis: int, vertical_axis: int, size: tuple[int, int]
) -> np.ndarray:
    width, height = size
    image = Image.new("L", size, 0)
    draw = ImageDraw.Draw(image)
    projected = grid_triangles[:, :, [horizontal_axis, vertical_axis]]
    for triangle in projected:
        draw.polygon(
            [(float(point[0]), float(height - point[1])) for point in triangle],
            fill=255,
        )
    return np.asarray(image) != 0


def perspective_projector(
    points: np.ndarray, minimum: np.ndarray, maximum: np.ndarray, size: tuple[int, int]
):
    center = (minimum + maximum) * 0.5
    longest = float(np.max(maximum - minimum))
    camera = center + longest * np.array([-1.75, 0.92, 1.48])
    forward = center - camera
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, np.array([0.0, 1.0, 0.0]))
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    relative = points.reshape(-1, 3) - camera
    depth = relative @ forward
    focal = longest * 2.35
    projected = np.column_stack(
        [(relative @ right) * focal / depth, (relative @ up) * focal / depth]
    )
    source_min = projected.min(axis=0)
    source_max = projected.max(axis=0)
    margin = 8.0
    scale = min(
        (size[0] - 2 * margin) / (source_max[0] - source_min[0]),
        (size[1] - 2 * margin) / (source_max[1] - source_min[1]),
    )
    offset = np.array(
        [
            margin - source_min[0] * scale,
            size[1] - margin + source_min[1] * scale,
        ]
    )

    def project(query: np.ndarray) -> np.ndarray:
        flat = query.reshape(-1, 3)
        rel = flat - camera
        z = rel @ forward
        xy = np.column_stack([(rel @ right) * focal / z, (rel @ up) * focal / z])
        result = np.empty_like(xy)
        result[:, 0] = xy[:, 0] * scale + offset[0]
        result[:, 1] = -xy[:, 1] * scale + offset[1]
        return result.reshape(*query.shape[:-1], 2)

    def camera_depth(query: np.ndarray) -> np.ndarray:
        return (query.reshape(-1, 3) - camera) @ forward

    return project, camera_depth, {
        "camera": camera.tolist(),
        "target": center.tolist(),
        "projection": "pinhole perspective",
        "focal_world_units": focal,
    }


def rasterize_perspective_mesh(
    triangles: np.ndarray, project, size: tuple[int, int]
) -> np.ndarray:
    image = Image.new("L", size, 0)
    draw = ImageDraw.Draw(image)
    projected = project(triangles)
    for triangle in projected:
        draw.polygon([tuple(map(float, point)) for point in triangle], fill=255)
    return np.asarray(image) != 0


def rasterize_perspective_voxels(
    volume: np.ndarray,
    project,
    minimum: np.ndarray,
    pitch: float,
    size: tuple[int, int],
) -> np.ndarray:
    image = Image.new("L", size, 0)
    draw = ImageDraw.Draw(image)
    occupied = np.argwhere(volume)
    corner_offsets = np.asarray(
        [
            [0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0],
            [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1],
        ],
        dtype=np.float64,
    )
    visible_faces = (
        (0, 2, 6, 4),  # -X, camera is on the negative-X side
        (2, 3, 7, 6),  # +Y
        (4, 5, 7, 6),  # +Z
    )
    chunk_size = 8192
    for start in range(0, len(occupied), chunk_size):
        cells = occupied[start : start + chunk_size]
        corners = minimum + (cells[:, None, :] + corner_offsets[None, :, :]) * pitch
        projected = project(corners)
        for cube in projected:
            for face in visible_faces:
                draw.polygon([tuple(map(float, cube[index])) for index in face], fill=255)
    return np.asarray(image) != 0


def shade_for_normal(normal: np.ndarray, light=np.array([0.28, 0.78, 0.56])) -> int:
    length = float(np.linalg.norm(normal))
    if length < 1e-12:
        return 190
    unit = normal / length
    light = light / np.linalg.norm(light)
    intensity = 0.42 + 0.58 * max(0.0, float(np.dot(unit, light)))
    return int(round(155 + 96 * intensity))


def render_mesh_orthographic_shaded(
    triangles: np.ndarray,
    grid_triangles: np.ndarray,
    horizontal_axis: int,
    vertical_axis: int,
    depth_axis: int,
    size_cells: tuple[int, int],
    scale: int = 4,
) -> Image.Image:
    width, height = size_cells
    image = Image.new("RGB", (width * scale, height * scale), (11, 16, 22))
    draw = ImageDraw.Draw(image)
    projected = grid_triangles[:, :, [horizontal_axis, vertical_axis]]
    depth = grid_triangles[:, :, depth_axis].mean(axis=1)
    order = np.argsort(depth)
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    view = np.zeros(3, dtype=np.float64)
    view[depth_axis] = 1.0
    normals[np.einsum("ij,j->i", normals, view) < 0] *= -1
    for index in order:
        triangle = projected[index]
        color_value = shade_for_normal(normals[index])
        draw.polygon(
            [
                (float(point[0] * scale), float((height - point[1]) * scale))
                for point in triangle
            ],
            fill=(color_value, color_value, min(255, color_value + 3)),
        )
    return image


def render_voxel_orthographic_shaded(
    volume: np.ndarray,
    horizontal_axis: int,
    vertical_axis: int,
    depth_axis: int,
    scale: int = 4,
) -> Image.Image:
    reordered = np.transpose(volume, (horizontal_axis, vertical_axis, depth_axis))
    coordinates = np.arange(reordered.shape[2], dtype=np.float32)
    depth = np.where(reordered, coordinates[None, None, :], -1).max(axis=2)
    mask = depth >= 0
    image_depth = depth.T[::-1]
    image_mask = mask.T[::-1]
    safe_depth = np.where(image_mask, image_depth, 0)
    gradient_y, gradient_x = np.gradient(safe_depth)
    normal_x = -gradient_x
    normal_y = gradient_y
    normal_z = np.ones_like(safe_depth)
    norm = np.sqrt(normal_x * normal_x + normal_y * normal_y + normal_z * normal_z)
    light = np.array([0.28, 0.62, 0.73], dtype=np.float32)
    light /= np.linalg.norm(light)
    lambert = np.maximum(
        0.0,
        (normal_x * light[0] + normal_y * light[1] + normal_z * light[2]) / norm,
    )
    value = (176 + 72 * (0.38 + 0.62 * lambert)).clip(0, 255).astype(np.uint8)
    rgb = np.zeros((*image_mask.shape, 3), dtype=np.uint8)
    rgb[:] = (11, 16, 22)
    rgb[image_mask] = np.column_stack(
        [value[image_mask], value[image_mask], np.minimum(255, value[image_mask] + 3)]
    )
    edge = image_mask & (
        (~np.roll(image_mask, 1, axis=0))
        | (~np.roll(image_mask, -1, axis=0))
        | (~np.roll(image_mask, 1, axis=1))
        | (~np.roll(image_mask, -1, axis=1))
    )
    rgb[edge] = np.maximum(rgb[edge].astype(np.int16) - 42, 0).astype(np.uint8)
    return Image.fromarray(rgb).resize(
        (rgb.shape[1] * scale, rgb.shape[0] * scale), Image.Resampling.NEAREST
    )


def render_mesh_perspective_shaded(
    triangles: np.ndarray, project, camera_depth, size: tuple[int, int]
) -> Image.Image:
    image = Image.new("RGB", size, (11, 16, 22))
    draw = ImageDraw.Draw(image)
    projected = project(triangles)
    depth = camera_depth(triangles).reshape(-1, 3).mean(axis=1)
    order = np.argsort(depth)[::-1]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    for index in order:
        color_value = shade_for_normal(normals[index])
        draw.polygon(
            [tuple(map(float, point)) for point in projected[index]],
            fill=(color_value, color_value, min(255, color_value + 3)),
        )
    return image


def render_voxel_perspective_shaded(
    volume: np.ndarray,
    project,
    camera_depth,
    minimum: np.ndarray,
    pitch: float,
    size: tuple[int, int],
    camera: np.ndarray,
) -> Image.Image:
    directions = [
        (np.array([1, 0, 0]), np.array([[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]])),
        (np.array([-1, 0, 0]), np.array([[0, 0, 1], [0, 1, 1], [0, 1, 0], [0, 0, 0]])),
        (np.array([0, 1, 0]), np.array([[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]])),
        (np.array([0, -1, 0]), np.array([[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]])),
        (np.array([0, 0, 1]), np.array([[1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 1]])),
        (np.array([0, 0, -1]), np.array([[0, 0, 0], [0, 1, 0], [1, 1, 0], [1, 0, 0]])),
    ]
    cells_chunks: list[np.ndarray] = []
    corners_chunks: list[np.ndarray] = []
    normals_chunks: list[np.ndarray] = []
    for normal, offsets in directions:
        shifted = np.zeros_like(volume)
        dx, dy, dz = (int(value) for value in normal)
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
        shifted[source] = volume[target]
        cells = np.argwhere(volume & ~shifted)
        if not len(cells):
            continue
        face_corners = minimum + (cells[:, None, :] + offsets[None, :, :]) * pitch
        centers = face_corners.mean(axis=1)
        camera_facing = (camera - centers) @ normal > 0
        if not np.any(camera_facing):
            continue
        cells_chunks.append(cells[camera_facing])
        corners_chunks.append(face_corners[camera_facing])
        normals_chunks.append(np.repeat(normal[None, :], int(np.count_nonzero(camera_facing)), axis=0))
    corners = np.concatenate(corners_chunks, axis=0)
    normals = np.concatenate(normals_chunks, axis=0)
    projected = project(corners)
    centers = corners.mean(axis=1)
    depth = camera_depth(centers)
    order = np.argsort(depth)[::-1]
    colors = np.array([shade_for_normal(normal) for normal in normals], dtype=np.uint8)
    image = Image.new("RGB", size, (11, 16, 22))
    draw = ImageDraw.Draw(image)
    for index in order:
        value = int(colors[index])
        draw.polygon(
            [tuple(map(float, point)) for point in projected[index]],
            fill=(value, value, min(255, value + 3)),
        )
    return image


def projection_metrics(original: np.ndarray, voxel: np.ndarray, tolerance: int = 1) -> dict:
    intersection = int(np.count_nonzero(original & voxel))
    union = int(np.count_nonzero(original | voxel))
    original_count = int(np.count_nonzero(original))
    voxel_count = int(np.count_nonzero(voxel))
    filter_size = tolerance * 2 + 1
    original_dilated = np.asarray(
        Image.fromarray(original.astype(np.uint8) * 255).filter(
            ImageFilter.MaxFilter(filter_size)
        )
    ) != 0
    voxel_dilated = np.asarray(
        Image.fromarray(voxel.astype(np.uint8) * 255).filter(
            ImageFilter.MaxFilter(filter_size)
        )
    ) != 0
    return {
        "raw_iou": intersection / union if union else 1.0,
        "raw_precision_voxel_vs_glb": intersection / voxel_count if voxel_count else 1.0,
        "raw_recall_glb_covered": intersection / original_count if original_count else 1.0,
        f"voxel_within_{tolerance}px_of_glb": float(
            np.count_nonzero(voxel & original_dilated) / voxel_count
        ) if voxel_count else 1.0,
        f"glb_within_{tolerance}px_of_voxel": float(
            np.count_nonzero(original & voxel_dilated) / original_count
        ) if original_count else 1.0,
        "original_pixels": original_count,
        "voxel_pixels": voxel_count,
    }


def get_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def mask_to_panel(mask: np.ndarray, size: tuple[int, int], color=(238, 243, 246)) -> Image.Image:
    source = Image.fromarray(mask.astype(np.uint8) * 255, mode="L")
    ratio = min(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (max(1, round(source.width * ratio)), max(1, round(source.height * ratio))),
        Image.Resampling.NEAREST,
    )
    panel = Image.new("RGB", size, (11, 16, 22))
    solid = Image.new("RGB", resized.size, color)
    panel.paste(solid, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2), resized)
    return panel


def overlay_panel(original: np.ndarray, voxel: np.ndarray, size: tuple[int, int]) -> Image.Image:
    overlay = np.zeros((*original.shape, 3), dtype=np.uint8)
    overlay[original & voxel] = (235, 240, 244)
    overlay[original & ~voxel] = (255, 79, 82)
    overlay[~original & voxel] = (58, 214, 226)
    source = Image.fromarray(overlay, mode="RGB")
    ratio = min(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (max(1, round(source.width * ratio)), max(1, round(source.height * ratio))),
        Image.Resampling.NEAREST,
    )
    panel = Image.new("RGB", size, (11, 16, 22))
    panel.paste(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return panel


def make_images(view_masks: dict[str, tuple[np.ndarray, np.ndarray]], metrics: dict) -> None:
    title_font = get_font(26)
    label_font = get_font(19)
    small_font = get_font(15)
    panel_size = (500, 300)
    header_height = 84
    row_height = 350
    comparison = Image.new("RGB", (1580, header_height + row_height * 4), (6, 9, 13))
    draw = ImageDraw.Draw(comparison)
    draw.text((24, 15), "GLB triangle surface -> 240-block voxel grid", font=title_font, fill=(248, 250, 252))
    draw.text((24, 50), "Original GLB | Surface voxels | Overlay (red=missing, cyan=extra)", font=small_font, fill=(162, 180, 194))
    for row, (name, (original, voxel)) in enumerate(view_masks.items()):
        top = header_height + row * row_height
        draw.text((24, top + 6), name.upper(), font=label_font, fill=(255, 204, 94))
        draw.text((170, top + 8), f"IoU {metrics[name]['raw_iou']:.4f}", font=small_font, fill=(188, 202, 212))
        comparison.paste(mask_to_panel(original, panel_size, (245, 247, 249)), (20, top + 40))
        comparison.paste(mask_to_panel(voxel, panel_size, (245, 247, 249)), (540, top + 40))
        comparison.paste(overlay_panel(original, voxel, panel_size), (1060, top + 40))
    comparison.save(COMPARISON)

    preview = Image.new("RGB", (1300, 820), (6, 9, 13))
    preview_draw = ImageDraw.Draw(preview)
    preview_draw.text((24, 16), "WHITE_CONCRETE GEOMETRY TEST — surface only", font=title_font, fill=(248, 250, 252))
    positions = [(20, 75), (660, 75), (20, 445), (660, 445)]
    for (name, (_, voxel)), position in zip(view_masks.items(), positions):
        preview_draw.text((position[0], position[1]), name.upper(), font=label_font, fill=(255, 204, 94))
        preview.paste(mask_to_panel(voxel, (620, 315)), (position[0], position[1] + 32))
    preview.save(PREVIEW)


def fit_rgb_panel(source: Image.Image, size: tuple[int, int]) -> Image.Image:
    ratio = min(size[0] / source.width, size[1] / source.height)
    resized = source.resize(
        (max(1, round(source.width * ratio)), max(1, round(source.height * ratio))),
        Image.Resampling.NEAREST,
    )
    panel = Image.new("RGB", size, (11, 16, 22))
    panel.paste(resized, ((size[0] - resized.width) // 2, (size[1] - resized.height) // 2))
    return panel


def make_shaded_images(shaded_views: dict[str, tuple[Image.Image, Image.Image]]) -> None:
    title_font = get_font(26)
    label_font = get_font(19)
    small_font = get_font(15)
    panel_size = (740, 300)
    header_height = 88
    row_height = 348
    image = Image.new("RGB", (1540, header_height + row_height * 4), (6, 9, 13))
    draw = ImageDraw.Draw(image)
    draw.text((24, 14), "SINGLE-MATERIAL GEOMETRY REVIEW", font=title_font, fill=(248, 250, 252))
    draw.text((24, 50), "Original GLB (left) vs surface voxels (right) — lighting only, no texture/material mapping", font=small_font, fill=(162, 180, 194))
    for row, (name, (original, voxel)) in enumerate(shaded_views.items()):
        top = header_height + row * row_height
        draw.text((24, top + 5), name.upper(), font=label_font, fill=(255, 204, 94))
        draw.text((430, top + 7), "ORIGINAL GLB", font=small_font, fill=(188, 202, 212))
        draw.text((1175, top + 7), "VOXEL", font=small_font, fill=(188, 202, 212))
        image.paste(fit_rgb_panel(original, panel_size), (20, top + 38))
        image.paste(fit_rgb_panel(voxel, panel_size), (780, top + 38))
    image.save(SHADED_COMPARISON)

    preview = Image.new("RGB", (1300, 820), (6, 9, 13))
    preview_draw = ImageDraw.Draw(preview)
    preview_draw.text((24, 16), "WHITE_CONCRETE GEOMETRY TEST — surface blocks only", font=title_font, fill=(248, 250, 252))
    positions = [(20, 75), (660, 75), (20, 445), (660, 445)]
    for (name, (_, voxel)), position in zip(shaded_views.items(), positions):
        preview_draw.text((position[0], position[1]), name.upper(), font=label_font, fill=(255, 204, 94))
        preview.paste(fit_rgb_panel(voxel, (620, 315)), (position[0], position[1] + 32))
    preview.save(PREVIEW)


def main() -> None:
    document, binary = load_glb(GLB)
    triangles, node_diagnostics, primitive_diagnostics = collect_world_triangles(document, binary)
    minimum = triangles.reshape(-1, 3).min(axis=0)
    maximum = triangles.reshape(-1, 3).max(axis=0)
    extent = maximum - minimum
    pitch = float(extent.max() / TARGET_LENGTH)
    write_triangle_stream(TRIANGLE_STREAM, triangles)

    compile_process = subprocess.run(
        [str(CSC), "/nologo", "/optimize+", f"/out:{RASTERIZER_EXE}", str(RASTERIZER_SOURCE)],
        cwd=ROOT,
        text=True,
        encoding=locale.getpreferredencoding(False),
        errors="replace",
        capture_output=True,
    )
    if compile_process.returncode != 0:
        raise RuntimeError(f"C# triangle rasterizer compilation failed:\n{compile_process.stdout}\n{compile_process.stderr}")
    command = [
        str(RASTERIZER_EXE), str(TRIANGLE_STREAM), "-",
        str(TARGET_LENGTH), str(NOISE_COMPONENT_THRESHOLD),
    ]
    process = subprocess.run(command, cwd=ROOT, capture_output=True)
    rasterizer_log = process.stderr.decode(locale.getpreferredencoding(False), errors="replace")
    if process.returncode != 0:
        raise RuntimeError(f"C# triangle rasterizer failed:\n{rasterizer_log}")
    VOXEL_STREAM.write_bytes(process.stdout)
    print(rasterizer_log, end="")

    volume, voxel_metadata = read_voxel_stream(VOXEL_STREAM)
    nx, ny, nz = volume.shape
    grid_triangles = (triangles - np.asarray(voxel_metadata["bbox_min"])) / voxel_metadata["pitch"]

    side_voxel = np.any(volume, axis=2).T[::-1]
    front_voxel = np.any(volume, axis=0)[::-1]
    top_voxel = np.any(volume, axis=1).T[::-1]
    side_original = rasterize_orthographic_triangles(grid_triangles, 0, 1, (nx, ny))
    front_original = rasterize_orthographic_triangles(grid_triangles, 2, 1, (nz, ny))
    top_original = rasterize_orthographic_triangles(grid_triangles, 0, 2, (nx, nz))

    perspective_size = (640, 430)
    project, camera_depth, camera_metadata = perspective_projector(
        triangles, np.asarray(voxel_metadata["bbox_min"]), np.asarray(voxel_metadata["bbox_max"]), perspective_size
    )
    perspective_original = rasterize_perspective_mesh(triangles, project, perspective_size)
    perspective_voxel = rasterize_perspective_voxels(
        volume, project, np.asarray(voxel_metadata["bbox_min"]), voxel_metadata["pitch"], perspective_size
    )

    view_masks = {
        "exact side": (side_original, side_voxel),
        "front": (front_original, front_voxel),
        "top": (top_original, top_voxel),
        "perspective": (perspective_original, perspective_voxel),
    }
    metrics = {
        name: projection_metrics(original, voxel, 2 if name == "perspective" else 1)
        for name, (original, voxel) in view_masks.items()
    }
    ortho_pass = all(
        data["voxel_within_1px_of_glb"] >= 0.95
        and data["glb_within_1px_of_voxel"] >= 0.95
        for name, data in metrics.items()
        if name != "perspective"
    )
    perspective_pass = (
        metrics["perspective"]["voxel_within_2px_of_glb"] >= 0.92
        and metrics["perspective"]["glb_within_2px_of_voxel"] >= 0.92
    )
    make_images(view_masks, metrics)

    shaded_views = {
        "exact side": (
            render_mesh_orthographic_shaded(triangles, grid_triangles, 0, 1, 2, (nx, ny)),
            render_voxel_orthographic_shaded(volume, 0, 1, 2),
        ),
        "front": (
            render_mesh_orthographic_shaded(triangles, grid_triangles, 2, 1, 0, (nz, ny)),
            render_voxel_orthographic_shaded(volume, 2, 1, 0),
        ),
        "top": (
            render_mesh_orthographic_shaded(triangles, grid_triangles, 0, 2, 1, (nx, nz)),
            render_voxel_orthographic_shaded(volume, 0, 2, 1),
        ),
        "perspective": (
            render_mesh_perspective_shaded(triangles, project, camera_depth, perspective_size),
            render_voxel_perspective_shaded(
                volume, project, camera_depth, np.asarray(voxel_metadata["bbox_min"]),
                voxel_metadata["pitch"], perspective_size,
                np.asarray(camera_metadata["camera"])
            ),
        ),
    }
    make_shaded_images(shaded_views)

    report = {
        "source": str(GLB),
        "status": "geometry_silhouette_pass" if ortho_pass and perspective_pass else "algorithm_review_required",
        "rules": {
            "convex_hull": False,
            "bounding_volume_as_geometry": False,
            "interior_fill": False,
            "texture_or_material_geometry_decisions": False,
            "surface_dilation_voxels": 0,
            "minecraft_test_block": "minecraft:white_concrete",
        },
        "world_space_mesh": {
            "active_scene": document.get("scene", 0),
            "node_count": len(document.get("nodes", [])),
            "mesh_count": len(document.get("meshes", [])),
            "primitive_count_processed": len(primitive_diagnostics),
            "triangles": int(len(triangles)),
            "bbox_min": minimum.tolist(),
            "bbox_max": maximum.tolist(),
            "extent_xyz": extent.tolist(),
            "longest_axis": "XYZ"[int(np.argmax(extent))],
            "target_longest_blocks": TARGET_LENGTH,
            "voxel_pitch": pitch,
            "nodes": node_diagnostics,
            "primitives": primitive_diagnostics,
        },
        "surface_rasterizer": {
            "algorithm": "triangle-vs-unit-AABB SAT: 3 box normals + triangle normal + 9 edge-cross-axis tests",
            **voxel_metadata,
        },
        "camera": camera_metadata,
        "silhouette_metrics": metrics,
        "validation_gate": {
            "orthographic_pass": ortho_pass,
            "perspective_pass": perspective_pass,
            "overall_pass": ortho_pass and perspective_pass,
        },
        "outputs": {
            "comparison": str(COMPARISON),
            "shaded_geometry_comparison": str(SHADED_COMPARISON),
            "white_preview": str(PREVIEW),
            "report": str(REPORT),
            "voxel_debug_stream": str(VOXEL_STREAM),
        },
        "final_schematic_written": False,
        "materials_enabled": False,
    }
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"comparison={COMPARISON}")
    print(f"preview={PREVIEW}")
    print(f"report={REPORT}")
    print(f"validation={report['status']}")


if __name__ == "__main__":
    main()
