from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
IMAGE_ROOT = Path(r"C:\Users\Administrator\Desktop\minecraft blueprint")
REFERENCES = {
    "underside": IMAGE_ROOT / "KakaoTalk_20260608_150439495.png",
    "side": IMAGE_ROOT / "KakaoTalk_20260608_150439495_01.png",
    "front": IMAGE_ROOT / "KakaoTalk_20260608_150439495_02.png",
}

report: dict[str, dict] = {}
for role, path in REFERENCES.items():
    image = Image.open(path).convert("RGBA")
    alpha = np.asarray(image.getchannel("A"))
    mask = alpha >= 96
    ys, xs = np.nonzero(mask)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    report[role] = {
        "path": str(path),
        "size": list(image.size),
        "alpha_bbox": bbox,
        "foreground_pixels": int(mask.sum()),
        "foreground_fraction": float(mask.mean()),
    }

    # Ten-percent grid for manual semantic tracing. This is analysis only;
    # the actual generator consumes normalized component/cross-section data.
    gridded = image.copy()
    draw = ImageDraw.Draw(gridded)
    width, height = gridded.size
    for i in range(11):
        x = round(i * (width - 1) / 10)
        y = round(i * (height - 1) / 10)
        draw.line((x, 0, x, height - 1), fill=(255, 197, 57, 160), width=max(1, width // 700))
        draw.line((0, y, width - 1, y), fill=(255, 197, 57, 160), width=max(1, width // 700))
        draw.text((x + 3, 3), f"{i * 10}%", fill=(255, 220, 120, 255))
        draw.text((3, y + 3), f"{i * 10}%", fill=(255, 220, 120, 255))
    gridded.save(ROOT / f"reference_{role}_grid.png")

(ROOT / "reference_image_analysis.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=True, indent=2))
