from __future__ import annotations

import gzip
import json
import struct
from pathlib import Path


LEVEL = Path(__file__).with_name("target_world_level.dat")


class Reader:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def take(self, size: int) -> bytes:
        result = self.data[self.pos : self.pos + size]
        if len(result) != size:
            raise EOFError
        self.pos += size
        return result

    def unpack(self, fmt: str):
        return struct.unpack(fmt, self.take(struct.calcsize(fmt)))[0]

    def string(self) -> str:
        return self.take(self.unpack(">H")).decode("utf-8")

    def payload(self, kind: int):
        if kind == 1:
            return self.unpack(">b")
        if kind == 2:
            return self.unpack(">h")
        if kind == 3:
            return self.unpack(">i")
        if kind == 4:
            return self.unpack(">q")
        if kind == 5:
            return self.unpack(">f")
        if kind == 6:
            return self.unpack(">d")
        if kind == 7:
            return list(self.take(self.unpack(">i")))
        if kind == 8:
            return self.string()
        if kind == 9:
            child = self.unpack(">B")
            return [self.payload(child) for _ in range(self.unpack(">i"))]
        if kind == 10:
            result = {}
            while True:
                child = self.unpack(">B")
                if child == 0:
                    return result
                name = self.string()
                result[name] = self.payload(child)
        if kind == 11:
            return [self.unpack(">i") for _ in range(self.unpack(">i"))]
        if kind == 12:
            return [self.unpack(">q") for _ in range(self.unpack(">i"))]
        raise ValueError(kind)

    def root(self):
        kind = self.unpack(">B")
        name = self.string()
        return name, self.payload(kind)


name, root = Reader(gzip.decompress(LEVEL.read_bytes())).root()
data = root.get("Data", root)
summary = {
    "root_name": name,
    "LevelName": data.get("LevelName"),
    "DataVersion": data.get("DataVersion"),
    "Version": data.get("Version"),
    "spawn": data.get("spawn"),
    "GameType": data.get("GameType"),
    "allowCommands": data.get("allowCommands"),
    "WasModded": data.get("WasModded"),
    "ServerBrands": data.get("ServerBrands"),
}
print(json.dumps(summary, ensure_ascii=True, indent=2))
