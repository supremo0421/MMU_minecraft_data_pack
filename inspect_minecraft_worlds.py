from __future__ import annotations

import gzip
import struct
from pathlib import Path


SAVE_ROOTS = [
    Path(r"C:\.minecraft\saves"),
    Path(r"C:\Users\Administrator\AppData\Roaming\.minecraft\saves"),
    Path(r"C:\Users\Administrator\curseforge\minecraft\Instances"),
]


def read_named_value(raw: bytes, name: str, kind: str):
    token = name.encode("utf-8")
    offset = raw.find(token)
    if offset < 0:
        return None
    payload = offset + len(token)
    if kind == "string":
        size = struct.unpack(">H", raw[payload : payload + 2])[0]
        return raw[payload + 2 : payload + 2 + size].decode("utf-8")
    if kind == "int":
        return struct.unpack(">i", raw[payload : payload + 4])[0]
    if kind == "long":
        return struct.unpack(">q", raw[payload : payload + 8])[0]
    raise ValueError(kind)


worlds: list[Path] = []
for root in SAVE_ROOTS:
    try:
        exists = root.exists()
    except PermissionError:
        continue
    if not exists:
        continue
    try:
        worlds.extend(root.rglob("level.dat"))
    except PermissionError:
        continue

for level_dat in sorted(set(worlds)):
    try:
        raw = gzip.decompress(level_dat.read_bytes())
        print(f"folder={level_dat.parent}")
        print(f"  LevelName={read_named_value(raw, 'LevelName', 'string')}")
        print(f"  DataVersion={read_named_value(raw, 'DataVersion', 'int')}")
        print(f"  LastPlayed={read_named_value(raw, 'LastPlayed', 'long')}")
        print(f"  size={level_dat.stat().st_size:,}")
    except Exception as exc:
        print(f"folder={level_dat.parent}\n  ERROR={exc}")
