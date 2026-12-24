from __future__ import annotations

from pathlib import Path

import numpy as np


OBJ = Path(
    r"C:\Users\Administrator\Documents\3D 2\Meshy_AI_Spacecraft_Hull_3D_Re_0719170543_image-to-3d-texture_obj"
    r"\Meshy_AI_Spacecraft_Hull_3D_Re_0719170543_image-to-3d-texture_obj"
    r"\Meshy_AI_Spacecraft_Hull_3D_Re_0719170543_image-to-3d-texture.obj"
)

vertices: list[tuple[float, float, float]] = []
faces = 0
with OBJ.open("r", encoding="utf-8", errors="replace") as handle:
    for line in handle:
        if line.startswith("v "):
            x, y, z = line.split()[1:4]
            vertices.append((float(x), float(y), float(z)))
        elif line.startswith("f "):
            faces += 1

points = np.asarray(vertices, dtype=np.float32)
mins = points.min(axis=0)
maxs = points.max(axis=0)
size = maxs - mins

print(f"vertices={len(points):,}")
print(f"faces={faces:,}")
print(f"min={mins.tolist()}")
print(f"max={maxs.tolist()}")
print(f"size={size.tolist()}")

for start_percent in (90, 94, 96, 98):
    threshold = mins[0] + size[0] * start_percent / 100
    rear = points[points[:, 0] >= threshold]
    robust_y = np.percentile(rear[:, 1], [2, 50, 98])
    robust_z = np.percentile(rear[:, 2], [2, 50, 98])
    print(
        f"rear_x>={start_percent}% count={len(rear):,} "
        f"y_p02/p50/p98={robust_y.tolist()} z_p02/p50/p98={robust_z.tolist()}"
    )

print("longitudinal robust section sizes (percent, count, Y span, Z span):")
for percent in range(0, 101, 5):
    x_value = mins[0] + size[0] * percent / 100
    section = points[np.abs(points[:, 0] - x_value) <= size[0] * 0.008]
    if len(section):
        y_span = np.diff(np.percentile(section[:, 1], [2, 98]))[0]
        z_span = np.diff(np.percentile(section[:, 2], [2, 98]))[0]
        print(f"  {percent:3d}% {len(section):6,d} {y_span:.4f} {z_span:.4f}")
