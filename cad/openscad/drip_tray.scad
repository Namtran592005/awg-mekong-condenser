// ============================================================================
// drip_tray.scad - Khay hứng nước dốc về lỗ thoát Ø13
// ============================================================================
include <common.scad>

module tray_floor() {
    // đáy dốc: cao ở y = 0, thấp ở y = TRAY_D
    hull() {
        translate([0, 0, TRAY_H]) cube([TRAY_W, WALL, WALL]);
        translate([0, TRAY_D - WALL, TRAY_H - TRAY_SLOPE]) cube([TRAY_W, WALL, WALL]);
    }
}

module tray_walls() {
    // thành trước / sau / trái / phải
    translate([0, 0, TRAY_H]) cube([TRAY_W, WALL, TRAY_H]);
    translate([0, 0, TRAY_H]) cube([WALL, TRAY_D, TRAY_H + TRAY_SLOPE + TRAY_H]);
    translate([TRAY_W - WALL, 0, TRAY_H]) cube([WALL, TRAY_D, TRAY_H + TRAY_SLOPE + TRAY_H]);
    translate([0, TRAY_D - WALL, TRAY_H - TRAY_SLOPE]) cube([TRAY_W, WALL, TRAY_H]);
}

module drain_boss() {
    translate([TRAY_W - 25, TRAY_D/2, TRAY_H - TRAY_SLOPE - 1])
        difference() {
            cylinder(d = DRAIN_D + 8, h = TRAY_SLOPE + 6);
            translate([0, 0, -1]) cylinder(d = DRAIN_D, h = TRAY_SLOPE + 8);
        }
}

module drip_tray() {
    union() {
        tray_floor();
        tray_walls();
        drain_boss();
    }
}

drip_tray();
