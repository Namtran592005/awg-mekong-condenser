// ============================================================================
// common.scad - Tham số chung: cụm hút khí + ngưng tụ AWG ĐBSCL
// Đơn vị: mm
// ============================================================================
$fn = 64;

// --- ống hút khí ---
DUCT_W = 220;        // chiều rộng
DUCT_H = 170;        // chiều cao
DUCT_L = 140;        // chiều dài
WALL   = 3;          // độ dày thành
FAN_D  = 120;        // quạt axial 120 mm
FAN_HOLE = 116;
FILTER_SLOT = 8;     // khe lọc G4

// --- bộ tiền làm lạnh ---
PRECOOL_W = 200;
PRECOOL_H = 150;
PRECOOL_D = 60;
PRECOOL_PLATES = 40;
PRECOOL_GAP = 2;

// --- dàn lạnh ---
COIL_W = 200;        // mặt cắt (x)
COIL_H = 150;        // mặt cắt (z)
COIL_DEPTH = 110;    // chiều sâu dòng khí (y)
COIL_ROWS = 8;       // số hàng ống theo chiều sâu
COIL_COLS = 6;       // số ống mỗi hàng theo chiều cao
TUBE_D = 9.52;
TUBE_PITCH_Y = 15;
TUBE_PITCH_Z = 25;
FIN_PITCH = 2;       // bước cánh thực tế
FIN_T_DRAW = 0.6;    // độ dày vẽ (thực tế 0.12)

// --- khay nước ---
TRAY_W = 230;
TRAY_D = 180;
TRAY_H = 40;
TRAY_SLOPE = 12;     // độ dốc
DRAIN_D = 13;

// --- máy nén / đường ống ---
COMP_D = 90;
COMP_H = 110;

module plate_xy(w, d, t) { cube([w, d, t]); }

module tube_x(x0, x1, y, z, d = TUBE_D) {
    translate([x0, y, z]) rotate([0, 90, 0]) cylinder(d = d, h = x1 - x0);
}

module tube_y(y0, y1, x, z, d = TUBE_D) {
    translate([x, y0, z]) rotate([-90, 0, 0]) cylinder(d = d, h = y1 - y0);
}

module tube_z(z0, z1, x, y, d = TUBE_D) {
    translate([x, y, z0]) cylinder(d = d, h = z1 - z0);
}
