"""
condenser_module_drawing.py - Bản vẽ kỹ thuật A3, 2 tờ:
  Tờ 1: cụm ngưng tụ KÍN - nhìn ngoài (ống hút khí + vỏ kín + xả nước).
  Tờ 2: dàn ngưng tụ bên trong - chi tiết ống-cánh.
Chạy: cad run condenser_module_drawing.py
Xuất: ../PDF/condenser_module_drawing.pdf
"""
import build123d as bd
from cad.eng_drawing import Sheet, eng_drawing

from condenser_awg import (
    CORE, HOUSING_D, Y_PRECOOL, condenser_core, drip_tray_shape,
    housing_shape, intake_duct_shape,
)

c = CORE
Y_BOT = (c["depth"] - c["row_pitch"] * (c["rows"] - 1)) / 2
Y_TOP = Y_BOT + c["row_pitch"] * (c["rows"] - 1)
Z_BOT = -(c["cols"] - 1) / 2 * c["col_pitch"]
Z_TOP = -Z_BOT
X_END = c["face_w"] / 2 + 4
FIN_EDGE = -c["face_w"] / 2 + 1 + (c["fin_count"] - 1) * c["fin_pitch"] + c["fin_t"]


@eng_drawing(out="../PDF/condenser_module_drawing.pdf")
def condenser_module_drawing():
    # ------------------------------------------------ tờ 1: cụm kín nhìn ngoài
    # chỉ các chi tiết nhìn thấy từ ngoài (bên trong vỏ kín -> hidden lines omitted)
    envelope = bd.Compound(children=[
        intake_duct_shape(), housing_shape(), drip_tray_shape()])
    s1 = Sheet("A3", scale=0.2,
               title="AWG CONDENSER MODULE - SEALED ASSEMBLY",
               part_number="AWG-COND-M01", material="INOX 304 / Cu / Al",
               revision="A", general_tolerance="ISO 2768-m",
               notes=[
                   "SEALED HOUSING - 3 PORTS ONLY: AIR IN, AIR OUT, DRAIN.",
                   "AIR IN: FROM UPSTREAM FAN/FILTER SECTION (NOT SHOWN).",
                   "DRAIN 13: TO WATER FILTER (NOT SHOWN).",
                   "HIDDEN LINES OMITTED FOR CLARITY.",
               ])
    top, front, right, iso = s1.three_views(envelope, hidden=False, iso=True)
    top.overall()
    front.overall()
    front.dim((-75, 0, 10), (75, 0, 10))                    # mặt bích quạt 150
    top.dim((60, 0, 85), (60, Y_PRECOOL + HOUSING_D, 85))   # chiều dài tổng 395
    front.note("AIR OUT 120x80", at=(66, 235, 180))
    front.note("DRAIN 13 TO FILTER", at=(95.5, 355, -66), offset=(-8, -18))

    # ------------------------------------------------ tờ 2: dàn ngưng bên trong
    s2 = Sheet("A3", scale=0.4,
               title="AWG CONDENSER CORE",
               part_number="AWG-COND-01", material="AL 3003-H14 / Cu C1220",
               revision="A", general_tolerance="ISO 2768-m",
               notes=[
                   "FIN: AL 3003-H14 t=0.12, PITCH 2.0, 100 FINS, HYDROPHILIC COATING.",
                   "TUBE: Cu 9.52x1.0, 8 ROWS x 6 COLUMNS, 6 CIRCUITS x 8 PASSES, U-BENDS.",
                   "HEADER INLET/OUTLET 12x1.0 AT SAME END, 6-BRANCH DISTRIBUTOR.",
                   "BRAZE ISO 17672. LEAK TEST 25 bar, R134a WORKING CHARGE.",
                   "COIL FACE 200x150, DEPTH 110. FACE VELOCITY 0.5-1.5 m/s.",
               ])
    top2, front2, right2, iso2 = s2.three_views(condenser_core().shape,
                                               hidden=False, iso=True)
    top2.overall()
    front2.overall()
    right2.overall()
    top2.dim((X_END, Y_BOT, Z_BOT), (-X_END, Y_BOT, Z_BOT))       # dài ống 208
    top2.dim((X_END, Y_BOT, Z_BOT), (X_END, Y_TOP, Z_BOT))        # khoảng 8 hàng 91
    front2.dim((-X_END, Y_BOT, Z_BOT), (-X_END, Y_BOT, Z_TOP))    # khoảng 6 cột 125
    front2.dim((X_END, Y_TOP, Z_TOP), (FIN_EDGE, Y_TOP, Z_TOP))   # ống nhô khỏi cánh
    right2.hole((X_END, Y_BOT, Z_BOT), c["tube_od"], thru=True,
                count=c["n_tubes"])
    return [s1, s2]


if __name__ == "__main__":
    condenser_module_drawing()
