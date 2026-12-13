"""
make_gif.py - Dựng GIF xoay mô hình, tắt dần từng lớp từ ngoài vào trong.

Renderer phần mềm: đọc STL của từng cụm, phép chiếu trực giao có xoay quanh trục
đứng, tô phẳng theo ánh sáng, sắp xếp chiều sâu (painter's algorithm), vẽ bằng Pillow.

Dùng:
  python make_gif.py --test   # 3 khung hình PNG để kiểm tra
  python make_gif.py          # GIF đầy đủ -> ../cad/out/assembly_turntable.gif
"""
import math
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS_DIR = os.path.join(HERE, "..", "cad", "out", "parts")
OUT_GIF = os.path.join(HERE, "..", "cad", "out", "assembly_turntable.gif")

# bố trí lắp ráp giống condenser_awg.py (mm): core đặt tại Pos(10, 210, 85)
PARTS = [
    # (tên, màu RGB, dịch chuyển, các lớp chứa nó)
    ("duct",       (154, 167, 176), (0, 0, 0),      ("duct",)),
    ("housing",    (170, 180, 186), (0, 0, 0),      ("housing",)),
    ("precooler",  (176, 183, 189), (0, 0, 0),      ("precooler",)),
    ("demister",   (125, 134, 140), (0, 0, 0),      ("demister",)),
    ("tray",       (217, 221, 224), (0, 0, 0),      ("tray",)),
    ("core",       (200, 148, 106), (10, 210, 85),  ("core",)),
]

# thứ tự hiển thị các lớp; mỗi pha bỏ dần một lớp (từ ngoài vào trong)
PHASES = [
    ("housing", "duct", "demister", "tray", "precooler", "core"),
    ("duct", "demister", "tray", "precooler", "core"),
    ("demister", "tray", "precooler", "core"),
    ("precooler", "core"),
    ("core",),
]

W, H = 800, 600
N_FRAMES = 50
ELEV_DEG = 18.0
LIGHT = np.array([0.45, 0.75, -0.5])
LIGHT /= np.linalg.norm(LIGHT)


# ----------------------------------------------------------------- STL
def load_stl(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:5] == b"solid" and b"facet" in data[:2000]:
        tris = []
        cur = []
        for line in data.decode("ascii", "ignore").splitlines():
            line = line.strip()
            if line.startswith("vertex"):
                _, x, y, z = line.split()
                cur.append((float(x), float(y), float(z)))
                if len(cur) == 3:
                    tris.append(cur)
                    cur = []
        return np.array(tris, dtype=np.float64)
    n = struct.unpack("<I", data[80:84])[0]
    arr = np.frombuffer(data[84:84 + n * 50], dtype=np.uint8).reshape(n, 50)
    vals = arr[:, :48].copy().view("<f4").reshape(n, 12)
    return vals[:, 3:12].reshape(n, 3, 3).astype(np.float64)


def rot_matrix(yaw_deg, elev_deg):
    """Xoay quanh trục z (yaw) rồi nghiêng (elev) - trả ma trận 3x3."""
    a = math.radians(yaw_deg)
    e = math.radians(elev_deg)
    rz = np.array([[math.cos(a), -math.sin(a), 0],
                   [math.sin(a), math.cos(a), 0],
                   [0, 0, 1]])
    rx = np.array([[1, 0, 0],
                   [0, math.cos(e), -math.sin(e)],
                   [0, math.sin(e), math.cos(e)]])
    return rx @ rz


def main():
    test = "--test" in sys.argv

    # nạp tất cả chi tiết
    parts = []
    all_min = np.full(3, 1e9)
    all_max = np.full(3, -1e9)
    for name, color, offset, layers in PARTS:
        v = load_stl(os.path.join(PARTS_DIR, f"{name}.stl")) + np.array(offset)
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        parts.append({"name": name, "color": color, "layers": layers,
                      "v": v, "n": n})
        all_min = np.minimum(all_min, v.reshape(-1, 3).min(axis=0))
        all_max = np.maximum(all_max, v.reshape(-1, 3).max(axis=0))
        print(f"nạp {name:10s} {len(v):6d} tam giác")

    center = (all_min + all_max) / 2
    extent = (all_max - all_min).max()
    scale = 0.82 * min(W, H) / extent

    frames = []
    total = 3 if test else N_FRAMES
    for k in range(total):
        yaw = 360.0 * k / N_FRAMES
        rot = rot_matrix(yaw, ELEV_DEG)
        active = PHASES[min(int(k / N_FRAMES * len(PHASES)), len(PHASES) - 1)]

        polys = []
        for p in parts:
            if not any(l in active for l in p["layers"]):
                continue
            vv = (p["v"] - center) @ rot.T
            nn = p["n"] @ rot.T
            # backface culling (camera nhìn dọc +y, đặt ở -y)
            keep = nn[:, 1] < 0
            vv, nn = vv[keep], nn[keep]
            sx = W / 2 + scale * vv[:, :, 0]
            sy = H / 2 - scale * vv[:, :, 2]
            depth = vv[:, :, 1].mean(axis=1)
            shade = 0.38 + 0.62 * np.clip(-(nn @ LIGHT), 0, 1)
            for i in range(len(vv)):
                r, g, b = p["color"]
                col = (int(r * shade[i]), int(g * shade[i]), int(b * shade[i]))
                polys.append((depth[i], (sx[i, 0], sy[i, 0], sx[i, 1], sy[i, 1],
                                         sx[i, 2], sy[i, 2]), col))
        polys.sort(key=lambda t: -t[0])   # xa trước, gần sau

        img = Image.new("RGB", (W, H), (250, 250, 250))
        drw = ImageDraw.Draw(img)
        for _, pts, col in polys:
            drw.polygon([pts[0:2], pts[2:4], pts[4:6]], fill=col)
        frames.append(img)
        print(f"khung {k + 1}/{total}: yaw {yaw:5.1f}°  lớp {active}  "
              f"{len(polys)} đa giác")

    if test:
        for i, im in enumerate(frames):
            im.save(os.path.join(HERE, f"_frame_{i:02d}.png"))
        return

    # bảng màu chung cho mọi khung (tránh nhấp nháy màu) và giảm dung lượng
    pal_src = frames[len(frames) // 2].quantize(colors=128,
                                               method=Image.Quantize.MEDIANCUT)
    quantized = [f.quantize(palette=pal_src, dither=Image.Dither.NONE)
                 for f in frames]
    quantized[0].save(OUT_GIF, save_all=True, append_images=quantized[1:],
                      duration=140, loop=0, optimize=True)
    size_mb = os.path.getsize(OUT_GIF) / 1e6
    print(f"đã ghi {OUT_GIF} ({size_mb:.1f} MB, {len(frames)} khung)")


if __name__ == "__main__":
    main()
