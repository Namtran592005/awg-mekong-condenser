"""
condenser_awg.py - Cụm hút khí + ngưng tụ AWG ĐBSCL (mô hình tham số build123d).
Đơn vị: mm. Trục y: chiều dòng khí. z: thẳng đứng.

Cấu tạo dàn ống-cánh chuẩn ngành:
  - Cánh nhôm 0,12 mm, bước 2 mm, có lỗ xỏ ống Ø9,62.
  - 8 hàng × 6 cột ống đồng Ø9,52, nối serpentine bằng cút chữ U (6 circuit).
  - Ống góp vào/ra Ø12 một đầu, tấm kẹp hai đầu, khung đỡ.
  - Ống hút khí, bộ tiền làm lạnh, khay nước dốc, máy nén + bình tách lỏng.

Chạy:  cad run condenser_awg.py
"""
import math

import build123d as bd
from cad import model

A = bd.Align

# ---------------------------------------------------------------- tham số
DUCT_W, DUCT_H, DUCT_L, WALL = 220, 170, 140, 3
FAN_HOLE = 116
FAN_SCREW_R = 4.2

# dàn ống-cánh (dùng cho cả bản vẽ kỹ thuật)
CORE = dict(
    face_w=200.0,      # x
    face_h=150.0,      # z
    depth=110.0,       # y
    rows=8,            # số hàng ống theo chiều sâu
    cols=6,            # số ống theo chiều cao
    tube_od=9.52,
    tube_wall=1.0,
    row_pitch=13.0,
    col_pitch=25.0,
    fin_pitch=2.0,
    fin_t=0.12,
)
CORE["fin_count"] = int(CORE["face_w"] / CORE["fin_pitch"])
CORE["n_tubes"] = CORE["rows"] * CORE["cols"]

PRECOOL_W, PRECOOL_H, PRECOOL_D = 200, 150, 60
PRECOOL_PLATES, PRECOOL_GAP = 12, 4.8

TRAY_W, TRAY_D, TRAY_H, TRAY_SLOPE = 230, 180, 40, 12
DRAIN_R = 6.5

HOUSING_W, HOUSING_H, HOUSING_D, HWALL = 260, 240, 255, 3
Z_HOUSE = -60                      # đáy vỏ kín

Y_PRECOOL = DUCT_L                          # 140
Y_COIL = Y_PRECOOL + PRECOOL_D + 10          # 210
Y_TRAY = Y_PRECOOL + PRECOOL_D - 10          # 190


def box_at(x, y, z, dx, dy, dz):
    """Hộp đặc, góc (x, y, z) là góc min."""
    return bd.Pos(x, y, z) * bd.Box(dx, dy, dz, align=(A.MIN, A.MIN, A.MIN))


def cyl_x(x0, x1, y, z, r):
    """Trụ tròn theo trục x, từ x0 tới x1."""
    return bd.Pos((x0 + x1) / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(r, x1 - x0)


def cyl_y(y0, y1, x, z, r):
    """Trụ tròn theo trục y, từ y0 tới y1."""
    return bd.Pos(x, (y0 + y1) / 2, z) * bd.Rot(90, 0, 0) * bd.Cylinder(r, y1 - y0)


def cyl_z(z0, z1, x, y, r):
    """Trụ tròn theo trục z, từ z0 tới z1."""
    return bd.Pos(x, y, (z0 + z1) / 2) * bd.Cylinder(r, z1 - z0)


# ---------------------------------------------------------------- dàn lạnh
def _tube_positions():
    """Vị trí tâm các ống (y, z) trong mặt cắt dàn."""
    c = CORE
    y0 = (c["depth"] - c["row_pitch"] * (c["rows"] - 1)) / 2
    return [(y0 + r * c["row_pitch"], (col - (c["cols"] - 1) / 2) * c["col_pitch"])
            for r in range(c["rows"]) for col in range(c["cols"])]


def _fin_shape():
    """Một lá cánh 0,12 mm có lỗ xỏ ống, đặt tại x = 0 (cánh vuông góc trục ống)."""
    c = CORE
    plate = box_at(0, 0, -c["face_h"] / 2, c["fin_t"], c["depth"], c["face_h"])
    holes = bd.Compound(children=[
        cyl_x(-1, c["fin_t"] + 1, y, z, c["tube_od"] / 2 + 0.05)
        for y, z in _tube_positions()
    ])
    return plate - holes


def _u_bend(p1, p2, r_tube, out_dir):
    """Cút chữ U nối hai đầu ống bằng nửa vòng bán nguyệt, quay ra hướng out_dir."""
    d = bd.Vector(p2) - bd.Vector(p1)
    R = d.length / 2
    mid = (bd.Vector(p1) + bd.Vector(p2)) * 0.5
    apex = mid + bd.Vector(out_dir) * R
    arc = bd.ThreePointArc(tuple(p1), tuple(apex), tuple(p2))
    profile = bd.Plane(origin=p1, z_dir=tuple(out_dir)) * bd.Circle(r_tube)
    return bd.sweep(profile, path=bd.Wire([arc]))


def condenser_core_shape():
    c = CORE
    x0 = -c["face_w"] / 2
    fin_start = x0 + 1

    # cánh - dựng một lá rồi nhân bản
    fin = _fin_shape()
    fins = bd.Compound(children=[
        bd.Pos(fin_start + i * c["fin_pitch"], 0, 0) * fin for i in range(c["fin_count"])
    ])
    fins.label = "fins"
    fins.color = "#c9d2d8"

    # thân ống + cút U serpentine: mỗi cột ống là 1 circuit 8 pass
    tubes, bends = [], []
    r_od = c["tube_od"] / 2
    ts = _tube_positions()
    x_end = c["face_w"] / 2 + 4          # đầu ống nhô 4 mm khỏi cánh

    for col in range(c["cols"]):
        col_tubes = [ts[r * c["cols"] + col] for r in range(c["rows"])]
        for r, (y, z) in enumerate(col_tubes):
            tubes.append(cyl_x(x0 - 4, x_end, y, z, r_od))
            if r > 0:
                side = 1 if (r - 1) % 2 == 0 else -1
                p1 = (x_end if side > 0 else x0 - 4, col_tubes[r - 1][0], z)
                p2 = (x_end if side > 0 else x0 - 4, y, z)
                bends.append(_u_bend(p1, p2, r_od, (side, 0, 0)))

    tubes_c = bd.Compound(children=tubes)
    tubes_c.label = "tubes"
    tubes_c.color = "#b87333"
    bends_c = bd.Compound(children=bends)
    bends_c.label = "return_bends"
    bends_c.color = "#b87333"

    # ống góp vào/ra Ø12 một đầu + 6 nhánh phân phối mỗi ống góp (hàn liền = 1 khối)
    z_cols = [(col - (c["cols"] - 1) / 2) * c["col_pitch"] for col in range(c["cols"])]
    y_bot = ts[0][0]
    y_top = ts[(c["rows"] - 1) * c["cols"]][0]
    headers = (
        bd.Pos(x0 - 25, y_bot, 0) * bd.Cylinder(6, c["face_h"])
        + bd.Pos(x0 - 25, y_top, 0) * bd.Cylinder(6, c["face_h"])
    )
    for z in z_cols:
        headers += cyl_x(x0 - 25, x0 - 4, y_bot, z, r_od)   # nhánh vào
        headers += cyl_x(x0 - 25, x0 - 4, y_top, z, r_od)   # nhánh ra
    headers.label = "headers"
    headers.color = "#b87333"

    # tấm kẹp hai đầu (nhôm 1,5 mm) có lỗ xỏ ống - nằm giữa bó cánh và cút U
    holes = bd.Compound(children=[cyl_x(x0 - 6, x_end + 6, y, z, r_od + 0.1)
                                  for y, z in ts])
    plate_l = box_at(x0 - 2.0, -2, -c["face_h"] / 2 - 2, 1.5, c["depth"] + 4,
                     c["face_h"] + 4) - holes
    plate_r = box_at(x_end - 2.5, -2, -c["face_h"] / 2 - 2, 1.5, c["depth"] + 4,
                     c["face_h"] + 4) - holes
    plates = plate_l + plate_r
    plates.label = "tube_sheets"
    plates.color = "#8f9aa1"

    core = bd.Compound(children=[fins, tubes_c, bends_c, headers, plates])
    core.label = "condenser_core"
    return core


# ---------------------------------------------------------------- ống hút khí
def intake_duct_shape():
    outer = box_at(-DUCT_W / 2, 0, 0, DUCT_W, DUCT_L, DUCT_H)
    inner = box_at(-DUCT_W / 2 + WALL, -1, WALL, DUCT_W - 2 * WALL,
                   DUCT_L + 2, DUCT_H - 2 * WALL)
    shell = outer - inner
    # mặt bích quạt Ø116 + 4 lỗ M4
    flange = box_at(-75, 0, 10, 150, WALL, 150) - cyl_y(-2, WALL + 2, 0, DUCT_H / 2,
                                                        FAN_HOLE / 2)
    for dx, dz in ((-52, -52), (52, -52), (-52, 52), (52, 52)):
        flange -= cyl_y(-2, WALL + 2, dx, DUCT_H / 2 + dz, FAN_SCREW_R / 2)
    # ray giữ lọc G4
    rails = box_at(-DUCT_W / 2, 60, 10, DUCT_W, 8, 6) \
        + box_at(-DUCT_W / 2, 60, DUCT_H - 16, DUCT_W, 8, 6)
    part = shell + flange + rails
    part.label = "intake_duct"
    part.color = "#9aa7b0"
    return part


# ---------------------------------------------------------------- tiền làm lạnh
def precooler_shape():
    x0, z0 = -PRECOOL_W / 2, (DUCT_H - PRECOOL_H) / 2
    outer = box_at(x0, Y_PRECOOL, z0, PRECOOL_W, PRECOOL_D, PRECOOL_H)
    inner = box_at(x0 + WALL, Y_PRECOOL + WALL, z0 + WALL,
                   PRECOOL_W - 2 * WALL, PRECOOL_D - 2 * WALL, PRECOOL_H - 2 * WALL)
    shell = outer - inner
    plates = bd.Compound(children=[
        box_at(x0 + WALL, Y_PRECOOL + WALL + i * PRECOOL_GAP, z0 + WALL,
               PRECOOL_W - 2 * WALL, 1.0, PRECOOL_H - 2 * WALL)
        for i in range(PRECOOL_PLATES)
    ])
    nozzles = cyl_y(Y_PRECOOL - 15, Y_PRECOOL, x0 + 20, z0 + 20, 8) \
        + cyl_y(Y_PRECOOL - 15, Y_PRECOOL, x0 + 20, z0 + PRECOOL_H - 20, 8)
    part = bd.Compound(children=[shell + nozzles, plates])
    part.label = "precooler"
    part.color = "#b0b7bd"
    return part


# ---------------------------------------------------------------- khay nước
def drip_tray_shape():
    x0 = -TRAY_W / 2
    zb = -TRAY_H - TRAY_SLOPE
    y_mid = Y_TRAY + TRAY_D / 2
    x_drain = x0 + TRAY_W - 25
    y_drain = Y_TRAY + TRAY_D - 15
    floor = bd.Pos(0, y_mid, zb + TRAY_H / 2 - 2) \
        * bd.Rot(-3.8, 0, 0) * bd.Box(TRAY_W - 4, TRAY_D - 2, 3)
    walls = box_at(x0, Y_TRAY, zb, TRAY_W, WALL, TRAY_H + TRAY_SLOPE) \
        + box_at(x0, Y_TRAY + TRAY_D - WALL, zb, TRAY_W, WALL, TRAY_H) \
        + box_at(x0, Y_TRAY, zb, WALL, TRAY_D, TRAY_H + TRAY_SLOPE) \
        + box_at(x0 + TRAY_W - WALL, Y_TRAY, zb, WALL, TRAY_D, TRAY_H + TRAY_SLOPE)
    # phễu xả nước Ø13 xuyên đáy vỏ, khoét lỗ suốt sau khi hàn liền
    drain = cyl_z(-66, -30, x_drain, y_drain, DRAIN_R)
    bore = cyl_z(-67, -28, x_drain, y_drain, DRAIN_R - 1.5)
    part = (floor + walls + drain) - bore
    part.label = "drip_tray"
    part.color = "#d9dde0"
    return part


# ---------------------------------------------------------------- vỏ kín
def housing_shape():
    """Vỏ kín bao quanh cụm ngưng tụ: chỉ 3 cửa (khí vào, khí ra, nước ra)."""
    x0, y0, z0 = -HOUSING_W / 2, Y_PRECOOL, Z_HOUSE
    outer = box_at(x0, y0, z0, HOUSING_W, HOUSING_D, HOUSING_H)
    inner = box_at(x0 + HWALL, y0 + HWALL, z0 + HWALL,
                   HOUSING_W - 2 * HWALL, HOUSING_D - 2 * HWALL,
                   HOUSING_H - 2 * HWALL)
    shell = outer - inner
    # cửa khí vào = tiết diện trong của ống hút (nối kín với ống)
    shell -= box_at(-DUCT_W / 2 + WALL, y0 - 1, WALL,
                    DUCT_W - 2 * WALL, HWALL + 2, DUCT_H - 2 * WALL)
    # cửa khí ra 120 x 80 trên nắp, phía trước
    shell -= box_at(-60, 155, 172, 120, 80, 10)
    # lỗ xả nước Ø13 ở đáy (phễu khay xuyên qua)
    shell -= cyl_z(z0 - 1, z0 + HWALL + 1, -TRAY_W / 2 + TRAY_W - 25,
                   Y_TRAY + TRAY_D - 15, DRAIN_R + 0.5)
    part = shell
    part.label = "housing"
    part.color = "#aab4ba"
    return part


# ---------------------------------------------------------------- tách sương
def demister_shape():
    """Lưới tách sương: 3 tấm inox sau dàn lạnh."""
    part = bd.Compound(children=[
        box_at(-100, 324 + i * 5, 10, 200, 1, 150) for i in range(3)
    ])
    part.label = "demister"
    part.color = "#7d868c"
    return part


# ---------------------------------------------------------------- models
@model
def intake_duct():
    return intake_duct_shape()


@model
def precooler():
    return precooler_shape()


@model
def condenser_core():
    return condenser_core_shape()


@model
def drip_tray():
    return drip_tray_shape()


@model
def condenser_assembly():
    parts = [intake_duct().shape, housing_shape(),
             precooler().shape, demister_shape(), drip_tray().shape]
    core = bd.Pos(10, Y_COIL, DUCT_H / 2) * condenser_core().shape
    parts.append(core)
    asm = bd.Compound(children=parts)
    asm.label = "condenser_assembly"
    return asm


if __name__ == "__main__":
    intake_duct()
    precooler()
    condenser_core()
    drip_tray()
    condenser_assembly()
