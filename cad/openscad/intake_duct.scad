// ============================================================================
// intake_duct.scad - Miệng hút, khe lọc, chuyển tiếp về mặt cắt dàn lạnh
// ============================================================================
include <common.scad>

module duct_shell() {
    difference() {
        cube([DUCT_W, DUCT_L, DUCT_H]);
        translate([WALL, WALL, WALL])
            cube([DUCT_W - 2*WALL, DUCT_L + 2, DUCT_H - 2*WALL]);
    }
}

module fan_flange() {
    // mặt bích quạt 120 mm ở đầu vào
    difference() {
        translate([DUCT_W/2, 0, DUCT_H/2]) rotate([-90, 0, 0])
            cylinder(d = FAN_D + 20, h = WALL);
        translate([DUCT_W/2, -1, DUCT_H/2]) rotate([-90, 0, 0])
            cylinder(d = FAN_HOLE, h = WALL + 2);
        for (a = [0 : 90 : 359])
            rotate([0, 0, a])
                translate([DUCT_W/2 + FAN_D/2 + 4, -1, DUCT_H/2])
                    rotate([-90, 0, 0]) cylinder(d = 4.5, h = WALL + 2);
    }
}

module filter_guides() {
    // hai thanh giữ tấm lọc G4 dày 8 mm
    y = 60;
    for (z = [10, DUCT_H - 10 - FILTER_SLOT])
        translate([0, y, z]) difference() {
            cube([DUCT_W, FILTER_SLOT + 6, FILTER_SLOT]);
            translate([-1, 3, -1]) cube([DUCT_W - 2*WALL + 2, FILTER_SLOT, FILTER_SLOT + 2]);
        }
}

module transition() {
    // chuyển tiếp 220x170 -> 200x150 trong 30 mm cuối
    hull() {
        translate([0, DUCT_L - 30, 0]) cube([DUCT_W, 30, DUCT_H]);
        translate([(DUCT_W - COIL_W)/2, DUCT_L, (DUCT_H - COIL_H)/2])
            cube([COIL_W, 1, COIL_H]);
    }
}

module intake_duct() {
    duct_shell();
    fan_flange();
    filter_guides();
    transition();
}

intake_duct();
