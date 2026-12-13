"""
awg_condenser.py - Mô hình tham số cụm hút khí + ngưng tụ AWG (text-to-CAD bằng Python).
Xuất các tệp STL vào cad/out/ (mở bằng 3D Viewer / MeshLab / Blender).

Chạy:  python awg_condenser.py
"""
import os

from cadlib import Mesh

# ------------------------------------------------------------------ tham số
DUCT_W, DUCT_H, DUCT_L, WALL = 220, 170, 140, 3
FAN_D, FAN_HOLE = 120, 116
FILTER_Y, FILTER_T = 60, 8

PRECOOL_W, PRECOOL_H, PRECOOL_D = 200, 150, 60
PRECOOL_PLATES, PRECOOL_GAP = 12, 5

COIL_W, COIL_H, COIL_DEPTH = 200, 150, 110
COIL_ROWS, COIL_COLS = 8, 6
TUBE_D, FIN_PITCH_Y, TUBE_PITCH_Z = 9.52, 15, 25
TUBE_PITCH_Y_HALF = 7.5
FIN_PITCH, FIN_T = 4, 0.8

TRAY_W, TRAY_D, TRAY_H, TRAY_SLOPE, DRAIN_D = 230, 180, 40, 12, 13
COMP_D, COMP_H = 90, 110

Y_PRECOOL = DUCT_L                 # 140
Y_COIL = Y_PRECOOL + PRECOOL_D + 10      # 210
Y_TRAY = Y_PRECOOL + PRECOOL_D - 10      # 190


# ------------------------------------------------------------------ chi tiết
def intake_duct() -> Mesh:
    m = Mesh()
    z0 = 0
    # 4 thành ống
    m.box(-DUCT_W / 2, 0, z0, DUCT_W, DUCT_L, WALL)                  # đáy
    m.box(-DUCT_W / 2, 0, z0 + DUCT_H - WALL, DUCT_W, DUCT_L, WALL)  # nắp
    m.box(-DUCT_W / 2, 0, z0, WALL, DUCT_L, DUCT_H)                  # trái
    m.box(DUCT_W / 2 - WALL, 0, z0, WALL, DUCT_L, DUCT_H)            # phải
    # mặt bích quạt Ø120
    m.ring((0, 0, DUCT_H / 2), (0, WALL, DUCT_H / 2), FAN_HOLE / 2, FAN_D / 2 + 8)
    # thanh giữ lọc G4
    for z in (10, DUCT_H - 10 - FILTER_T):
        m.box(-DUCT_W / 2, FILTER_Y, z, DUCT_W, FILTER_T + 6, FILTER_T)
    return m


def precooler() -> Mesh:
    m = Mesh()
    x0, z0 = -PRECOOL_W / 2, (DUCT_H - PRECOOL_H) / 2
    # vỏ
    m.box(x0, Y_PRECOOL, z0, PRECOOL_W, PRECOOL_D, WALL)
    m.box(x0, Y_PRECOOL, z0 + PRECOOL_H - WALL, PRECOOL_W, PRECOOL_D, WALL)
    m.box(x0, Y_PRECOOL, z0, WALL, PRECOOL_D, PRECOOL_H)
    m.box(x0 + PRECOOL_W - WALL, Y_PRECOOL, z0, WALL, PRECOOL_D, PRECOOL_H)
    # chồng tấm trao đổi nhiệt
    for i in range(PRECOOL_PLATES):
        m.box(x0 + WALL, Y_PRECOOL + WALL + i * PRECOOL_GAP, z0 + WALL,
              PRECOOL_W - 2 * WALL, 1.0, PRECOOL_H - 2 * WALL)
    return m


def condenser_core() -> Mesh:
    m = Mesh()
    x0, z0 = -COIL_W / 2, (DUCT_H - COIL_H) / 2
    n_fins = int(COIL_W // FIN_PITCH)
    # cánh nhôm
    for i in range(n_fins):
        m.box(x0 + i * FIN_PITCH, Y_COIL, z0, FIN_T, COIL_DEPTH, COIL_H)
    # ống đồng 8 hàng x 6 cột, chạy dọc trục x
    for r in range(COIL_ROWS):
        y = Y_COIL + TUBE_PITCH_Y_HALF + r * FIN_PITCH_Y
        for c in range(COIL_COLS):
            z = z0 + TUBE_PITCH_Z / 2 + c * TUBE_PITCH_Z
            m.cylinder((x0 - 6, y, z), (x0 + COIL_W + 6, y, z), TUBE_D / 2, n=20)
    # ống góp dọc hai đầu
    m.cylinder((x0 - 10, Y_COIL + 8, z0 - 10), (x0 - 10, Y_COIL + 8, z0 + COIL_H + 10),
               6, n=16)
    m.cylinder((x0 + COIL_W + 10, Y_COIL + COIL_DEPTH - 8, z0 - 10),
               (x0 + COIL_W + 10, Y_COIL + COIL_DEPTH - 8, z0 + COIL_H + 10), 6, n=16)
    # tấm kẹp hai đầu
    m.box(x0 - 8, Y_COIL - 4, z0 - 4, 8, COIL_DEPTH + 8, COIL_H + 8)
    m.box(x0 + COIL_W, Y_COIL - 4, z0 - 4, 8, COIL_DEPTH + 8, COIL_H + 8)
    return m


def drip_tray() -> Mesh:
    m = Mesh()
    x0 = -TRAY_W / 2
    zb = -TRAY_H - TRAY_SLOPE
    # đáy dốc (nêm)
    bottom = [(x0, Y_TRAY, zb), (x0 + TRAY_W, Y_TRAY, zb),
              (x0 + TRAY_W, Y_TRAY + TRAY_D, zb), (x0, Y_TRAY + TRAY_D, zb)]
    top = [(x0, Y_TRAY, 0), (x0 + TRAY_W, Y_TRAY, 0),
           (x0 + TRAY_W, Y_TRAY + TRAY_D, -TRAY_SLOPE), (x0, Y_TRAY + TRAY_D, -TRAY_SLOPE)]
    m.prism(bottom, top)
    # thành
    m.box(x0, Y_TRAY, zb, TRAY_W, WALL, TRAY_H + TRAY_SLOPE)
    m.box(x0, Y_TRAY + TRAY_D - WALL, zb, TRAY_W, WALL, TRAY_H)
    m.box(x0, Y_TRAY, zb, WALL, TRAY_D, TRAY_H + TRAY_SLOPE)
    m.box(x0 + TRAY_W - WALL, Y_TRAY, zb, WALL, TRAY_D, TRAY_H + TRAY_SLOPE)
    # lỗ thoát + ống xả
    m.cylinder((x0 + TRAY_W - 25, Y_TRAY + TRAY_D / 2, zb),
               (x0 + TRAY_W - 25, Y_TRAY + TRAY_D / 2 + 25, zb), DRAIN_D / 2, n=16)
    return m


def compressor_block() -> Mesh:
    m = Mesh()
    x, y = 60, Y_TRAY + TRAY_D + 60
    m.cylinder((x, y, -COMP_H), (x, y, 0), COMP_D / 2, n=32)
    m.cylinder((x, y, 0), (x, y, 20), 30, n=32)
    return m


def condenser_fan() -> Mesh:
    m = Mesh()
    m.ring((90, Y_COIL + COIL_DEPTH + 90, 20), (90, Y_COIL + COIL_DEPTH + 93, 20),
           40, 46, n=32)
    return m


def assembly() -> Mesh:
    m = Mesh()
    for part in (intake_duct(), precooler(), condenser_core(),
                 drip_tray(), compressor_block(), condenser_fan()):
        m.tris.extend(part.tris)
    return m


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
    os.makedirs(out, exist_ok=True)
    parts = {
        "intake_duct": intake_duct(),
        "condenser_core": condenser_core(),
        "drip_tray": drip_tray(),
        "assembly": assembly(),
    }
    for name, mesh in parts.items():
        path = os.path.join(out, f"{name}.stl")
        mesh.save_stl(path, name)
        (mn, mx) = mesh.bounds()
        size = tuple(round(b - a, 1) for a, b in zip(mn, mx))
        print(f"{name:15s} {len(mesh.tris):6d} tam giác  kích thước {size} mm -> {path}")


if __name__ == "__main__":
    main()
