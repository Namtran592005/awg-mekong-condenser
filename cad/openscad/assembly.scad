// ============================================================================
// assembly.scad - Lắp ráp tổng thể cụm hút khí + ngưng tụ AWG
// Trục y: chiều dòng khí. z: thẳng đứng.
// ============================================================================
include <common.scad>
use <intake_duct.scad>
use <condenser_core.scad>
use <drip_tray.scad>

module precooler() {
    // khối tấm nhôm đối lưu ngược (vẽ rút gọn: vỏ + các tấm)
    translate([(DUCT_W - PRECOOL_W)/2, DUCT_L, (DUCT_H - PRECOOL_H)/2]) {
        difference() {
            cube([PRECOOL_W, PRECOOL_D, PRECOOL_H]);
            translate([WALL, WALL, WALL])
                cube([PRECOOL_W - 2*WALL, PRECOOL_D - 2*WALL, PRECOOL_H - 2*WALL]);
        }
        for (i = [0 : PRECOOL_PLATES - 1])
            translate([WALL, WALL + i * (PRECOOL_GAP + 0.5), WALL])
                cube([PRECOOL_W - 2*WALL, 0.5, PRECOOL_H - 2*WALL]);
    }
}

module compressor() {
    translate([60, DUCT_L + PRECOOL_D + COIL_DEPTH + 60, -COMP_H]) {
        cylinder(d = COMP_D, h = COMP_H);
        translate([0, 0, COMP_H]) sphere(d = COMP_D);
    }
}

module condenser_fan() {
    // quạt 92 mm phía sau dàn nóng
    translate([90, DUCT_L + PRECOOL_D + COIL_DEPTH + 100, 20])
        rotate([0, 90, 0]) cylinder(d = 92, h = 3);
}

module assembly() {
    intake_duct();
    translate([0, 0, 0]) precooler();
    translate([(DUCT_W - COIL_W)/2, DUCT_L + PRECOOL_D + 10, (DUCT_H - COIL_H)/2])
        condenser_core();
    translate([(DUCT_W - TRAY_W)/2, DUCT_L + PRECOOL_D - 10, -TRAY_H - TRAY_SLOPE])
        drip_tray();
    compressor();
    condenser_fan();
}

assembly();
