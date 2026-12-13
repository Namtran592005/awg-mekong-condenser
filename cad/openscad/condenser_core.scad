// ============================================================================
// condenser_core.scad - Khối dàn lạnh ngưng tụ (cánh + ống + header)
// Không khí chảy theo trục y; mặt cắt 200 (x) x 150 (z).
// ============================================================================
include <common.scad>

module fins() {
    n = floor(COIL_W / FIN_PITCH);
    for (i = [0 : n - 1])
        translate([i * FIN_PITCH, 0, 0])
            cube([FIN_T_DRAW, COIL_DEPTH, COIL_H]);
}

module tube_bank() {
    for (r = [0 : COIL_ROWS - 1])
        for (c = [0 : COIL_COLS - 1])
            tube_x(-6, COIL_W + 6,
                   TUBE_PITCH_Y/2 + r * TUBE_PITCH_Y,
                   TUBE_PITCH_Z/2 + c * TUBE_PITCH_Z);
}

module headers() {
    // ống góp dọc hai đầu
    tube_z(-10, COIL_H + 10, -10, 8);
    tube_z(-10, COIL_H + 10, COIL_W + 10, COIL_DEPTH - 8);
    // đầu nối vào/ra
    tube_y(-30, 0, -10, 8, 12);
    tube_y(COIL_DEPTH, COIL_DEPTH + 30, COIL_W + 10, COIL_DEPTH - 8, 12);
}

module end_plates() {
    // tấm kẹp hai đầu dàn
    translate([-8, -4, -4]) cube([8, COIL_DEPTH + 8, COIL_H + 8]);
    translate([COIL_W, -4, -4]) cube([8, COIL_DEPTH + 8, COIL_H + 8]);
}

module condenser_core() {
    fins();
    tube_bank();
    headers();
    end_plates();
}

condenser_core();
