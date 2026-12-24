from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import struct
import time
from pathlib import Path

import numpy as np

from debug_glb_surface_voxelizer import read_voxel_stream


ROOT = Path(__file__).resolve().parent
SOURCE_GEOMETRY = ROOT / "glb_surface_voxels.bin"
APPROVED_GEOMETRY = ROOT / "spacecraft_surface_geometry_240.approved.bin"
SCHEMATIC = ROOT / "spacecraft_surface_geometry_240_white_concrete.schem"
MANIFEST = ROOT / "spacecraft_surface_geometry_240_manifest.json"
DATA_VERSION = 4903

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12


def nbt_name(name: str) -> bytes:
    encoded = name.encode("utf-8")
    return struct.pack(">H", len(encoded)) + encoded


def named_tag(tag_type: int, name: str, payload: bytes) -> bytes:
    return bytes([tag_type]) + nbt_name(name) + payload


def tag_short(name: str, value: int) -> bytes:
    return named_tag(TAG_SHORT, name, struct.pack(">h", value))


def tag_int(name: str, value: int) -> bytes:
    return named_tag(TAG_INT, name, struct.pack(">i", value))


def tag_long(name: str, value: int) -> bytes:
    return named_tag(TAG_LONG, name, struct.pack(">q", value))


def tag_string(name: str, value: str) -> bytes:
    return named_tag(TAG_STRING, name, nbt_name(value))


def tag_byte_array(name: str, value: bytes) -> bytes:
    return named_tag(TAG_BYTE_ARRAY, name, struct.pack(">i", len(value)) + value)


def tag_int_array(name: str, values: list[int]) -> bytes:
    payload = struct.pack(">i", len(values))
    payload += b"".join(struct.pack(">i", value) for value in values)
    return named_tag(TAG_INT_ARRAY, name, payload)


def tag_empty_compound_list(name: str) -> bytes:
    return named_tag(TAG_LIST, name, bytes([TAG_COMPOUND]) + struct.pack(">i", 0))


def tag_compound(name: str, children: list[bytes]) -> bytes:
    return named_tag(TAG_COMPOUND, name, b"".join(children) + bytes([TAG_END]))


def make_schematic_nbt(volume: np.ndarray, data_version: int) -> tuple[bytes, bytes]:
    nx, ny, nz = (int(value) for value in volume.shape)
    # Sponge v3 index: x + z*Width + y*Width*Length.
    palette_indices = np.transpose(volume, (1, 2, 0)).reshape(-1).astype(np.uint8)
    # Palette contains only IDs 0 and 1, so each entry's canonical VarInt is one byte.
    block_data = palette_indices.tobytes(order="C")
    metadata = tag_compound(
        "Metadata",
        [
            tag_string("Name", "Spacecraft Surface Geometry 240 White Concrete"),
            tag_string("Author", "OpenAI Codex"),
            tag_long("Date", int(time.time() * 1000)),
        ],
    )
    palette = tag_compound(
        "Palette",
        [
            tag_int("minecraft:air", 0),
            tag_int("minecraft:white_concrete", 1),
        ],
    )
    blocks = tag_compound(
        "Blocks",
        [
            palette,
            tag_byte_array("Data", block_data),
            # Included explicitly for WorldEdit readers that expect this empty list.
            tag_empty_compound_list("BlockEntities"),
        ],
    )
    schematic = tag_compound(
        "Schematic",
        [
            tag_int("Version", 3),
            tag_int("DataVersion", data_version),
            metadata,
            tag_short("Width", nx),
            tag_short("Height", ny),
            tag_short("Length", nz),
            tag_int_array("Offset", [0, 0, 0]),
            blocks,
            tag_empty_compound_list("Entities"),
        ],
    )
    root = named_tag(TAG_COMPOUND, "", schematic + bytes([TAG_END]))
    return root, block_data


class NbtReader:
    def __init__(self, data: bytes):
        self.data = data
        self.position = 0

    def take(self, count: int) -> bytes:
        result = self.data[self.position : self.position + count]
        if len(result) != count:
            raise EOFError("Unexpected end of NBT stream")
        self.position += count
        return result

    def unpack(self, fmt: str):
        return struct.unpack(fmt, self.take(struct.calcsize(fmt)))[0]

    def string(self) -> str:
        return self.take(self.unpack(">H")).decode("utf-8")

    def payload(self, tag_type: int):
        if tag_type == TAG_BYTE:
            return self.unpack(">b")
        if tag_type == TAG_SHORT:
            return self.unpack(">h")
        if tag_type == TAG_INT:
            return self.unpack(">i")
        if tag_type == TAG_LONG:
            return self.unpack(">q")
        if tag_type == TAG_FLOAT:
            return self.unpack(">f")
        if tag_type == TAG_DOUBLE:
            return self.unpack(">d")
        if tag_type == TAG_BYTE_ARRAY:
            return self.take(self.unpack(">i"))
        if tag_type == TAG_STRING:
            return self.string()
        if tag_type == TAG_LIST:
            child_type = self.unpack(">B")
            count = self.unpack(">i")
            return {"element_type": child_type, "items": [self.payload(child_type) for _ in range(count)]}
        if tag_type == TAG_COMPOUND:
            result = {}
            while True:
                child_type = self.unpack(">B")
                if child_type == TAG_END:
                    return result
                name = self.string()
                result[name] = self.payload(child_type)
        if tag_type == TAG_INT_ARRAY:
            return [self.unpack(">i") for _ in range(self.unpack(">i"))]
        if tag_type == TAG_LONG_ARRAY:
            return [self.unpack(">q") for _ in range(self.unpack(">i"))]
        raise ValueError(f"Unsupported NBT tag type {tag_type}")

    def root(self) -> tuple[str, dict]:
        tag_type = self.unpack(">B")
        if tag_type != TAG_COMPOUND:
            raise ValueError("NBT root is not a compound")
        name = self.string()
        value = self.payload(tag_type)
        if self.position != len(self.data):
            raise ValueError("Trailing bytes found after NBT root")
        return name, value


def decode_varints(data: bytes, expected_count: int) -> np.ndarray:
    result = np.empty(expected_count, dtype=np.int32)
    output_index = 0
    value = 0
    shift = 0
    for byte in data:
        value |= (byte & 0x7F) << shift
        if byte & 0x80:
            shift += 7
            if shift >= 35:
                raise ValueError("VarInt is too long")
            continue
        if output_index >= expected_count:
            raise ValueError("Block data contains too many entries")
        result[output_index] = value
        output_index += 1
        value = 0
        shift = 0
    if shift or output_index != expected_count:
        raise ValueError("Block data VarInt count does not match schematic dimensions")
    return result


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    source_before = sha256_file(SOURCE_GEOMETRY)
    volume, geometry_metadata = read_voxel_stream(SOURCE_GEOMETRY)
    if list(volume.shape) != [240, 85, 114]:
        raise ValueError(f"Approved geometry dimensions changed unexpectedly: {volume.shape}")
    if int(np.count_nonzero(volume)) != 75753:
        raise ValueError("Approved geometry occupied-block count changed unexpectedly")

    shutil.copyfile(SOURCE_GEOMETRY, APPROVED_GEOMETRY)
    if sha256_file(APPROVED_GEOMETRY) != source_before:
        raise ValueError("Approved geometry snapshot differs from the validated source")

    raw_nbt, block_data = make_schematic_nbt(volume, DATA_VERSION)
    compressed = gzip.compress(raw_nbt, compresslevel=9, mtime=0)
    SCHEMATIC.write_bytes(compressed)

    root_name, root = NbtReader(gzip.decompress(SCHEMATIC.read_bytes())).root()
    schematic = root["Schematic"]
    blocks = schematic["Blocks"]
    dimensions = [schematic["Width"], schematic["Height"], schematic["Length"]]
    expected_entries = math_product(dimensions)
    decoded = decode_varints(blocks["Data"], expected_entries)
    decoded_volume = decoded.reshape((dimensions[1], dimensions[2], dimensions[0])).transpose(2, 0, 1) == 1

    validations = {
        "gzip_round_trip": gzip.decompress(SCHEMATIC.read_bytes()) == raw_nbt,
        "root_name_empty": root_name == "",
        "nested_schematic_compound": "Schematic" in root,
        "format_version_3": schematic["Version"] == 3,
        "data_version_4903": schematic["DataVersion"] == DATA_VERSION,
        "dimensions_exact": dimensions == list(volume.shape),
        "offset_zero": schematic["Offset"] == [0, 0, 0],
        "palette_exact": blocks["Palette"] == {
            "minecraft:air": 0,
            "minecraft:white_concrete": 1,
        },
        "block_entities_empty": blocks["BlockEntities"]["items"] == [],
        "entities_empty": schematic["Entities"]["items"] == [],
        "varint_entry_count_exact": len(decoded) == volume.size,
        "occupied_count_exact": int(np.count_nonzero(decoded == 1)) == 75753,
        "air_count_exact": int(np.count_nonzero(decoded == 0)) == volume.size - 75753,
        "geometry_coordinates_identical": bool(np.array_equal(decoded_volume, volume)),
        "approved_geometry_binary_identical": sha256_file(APPROVED_GEOMETRY) == source_before,
    }
    if not all(validations.values()):
        failed = [name for name, passed in validations.items() if not passed]
        raise ValueError(f"Schematic validation failed: {failed}")

    manifest = {
        "status": "approved_geometry_exported_and_round_trip_verified",
        "source_geometry": str(SOURCE_GEOMETRY),
        "approved_geometry_snapshot": str(APPROVED_GEOMETRY),
        "schematic": str(SCHEMATIC),
        "format": "Sponge Schematic v3",
        "minecraft_data_version": DATA_VERSION,
        "dimensions_xyz": dimensions,
        "voxel_pitch": geometry_metadata["pitch"],
        "surface_blocks": 75753,
        "air_blocks": int(volume.size - 75753),
        "palette": blocks["Palette"],
        "interior_fill": False,
        "dilation": 0,
        "smoothing": False,
        "convex_hull": False,
        "removed_components": geometry_metadata["removed_tiny_components"],
        "source_geometry_sha256": source_before,
        "approved_geometry_sha256": sha256_file(APPROVED_GEOMETRY),
        "block_coordinate_mask_sha256": sha256_bytes(volume.astype(np.uint8).tobytes(order="C")),
        "schematic_block_data_sha256": sha256_bytes(block_data),
        "schematic_sha256": sha256_file(SCHEMATIC),
        "validations": validations,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def math_product(values: list[int]) -> int:
    result = 1
    for value in values:
        result *= value
    return result


if __name__ == "__main__":
    main()
