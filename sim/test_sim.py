"""
test_sim.py - Bộ test cho sandbox mô phỏng (chạy: python -m unittest test_sim -v).

Nguyên tắc: kiểm tra bất biến vật lý (bảo toàn khối lượng/năng lượng, đơn điệu,
giới hạn) và các giá trị đã biết từ bảng hơi nước chuẩn - không kiểm tra "chạy
không lỗi" là đủ.
"""
import math
import unittest

import coil1d
import compressor
import controller
import fan
import psychro
import system


class TestPsychro(unittest.TestCase):
    def test_saturation_pressure_known_values(self):
        # Bảng hơi nước: es(0) = 0,6112 kPa; es(20) = 2,339 kPa; es(50) = 12,35 kPa
        self.assertAlmostEqual(psychro.es_kpa(0.0), 0.6112, delta=0.002)
        self.assertAlmostEqual(psychro.es_kpa(20.0), 2.339, delta=0.02)
        self.assertAlmostEqual(psychro.es_kpa(50.0), 12.35, delta=0.05)

    def test_dew_point_roundtrip(self):
        # độ ẩm riêng của khí = độ ẩm bão hoà tại điểm sương
        for t, rh in [(20, 0.5), (30, 0.85), (36, 0.6), (45, 0.4)]:
            td = psychro.dew_point(t, rh)
            self.assertAlmostEqual(psychro.humidity_ratio(t, rh), psychro.ws(td), places=6)

    def test_humidity_ratio_design_point(self):
        # 30 °C / 85 % -> 22,9 g/kg (giá trị tham chiếu của giản đồ tâm lý học)
        self.assertAlmostEqual(psychro.humidity_ratio(30, 0.85), 0.0229, delta=2e-4)

    def test_air_composition_sums_to_one(self):
        comp, w = psychro.air_composition(30, 0.85)
        self.assertAlmostEqual(sum(comp.values()), 1.0, places=9)
        self.assertGreater(comp["H2O"], 0.03)

    def test_enthalpy_inversion(self):
        t, w = 25.0, 0.015
        self.assertAlmostEqual(coil1d._t_from_h_w(psychro.enthalpy(t, w), w), t, places=9)


class TestCoil(unittest.TestCase):
    geo = coil1d.CoilGeometry()

    def test_geometry_plausible(self):
        self.assertGreater(self.geo.area_total(), 2.0)
        self.assertLess(self.geo.area_total(), 4.0)
        self.assertGreater(self.geo.sigma(), 0.4)
        self.assertLess(self.geo.sigma(), 0.9)

    def test_fin_efficiency_range(self):
        eta = coil1d.fin_efficiency(45.0, self.geo)
        self.assertGreater(eta, 0.7)
        self.assertLess(eta, 1.0)

    def test_mass_balance(self):
        m_da = 0.02
        r = coil1d.simulate(30.0, 0.85, 8.0, m_da)
        w_in = psychro.humidity_ratio(30.0, 0.85)
        self.assertAlmostEqual(r["water_kg_s"], m_da * (w_in - r["w_out"]), places=9)

    def test_energy_balance(self):
        m_da = 0.02
        r = coil1d.simulate(30.0, 0.85, 8.0, m_da)
        h_in = psychro.enthalpy(30.0, psychro.humidity_ratio(30.0, 0.85))
        h_out = psychro.enthalpy(r["t_out"], r["w_out"])
        self.assertAlmostEqual(r["q_w"], m_da * (h_in - h_out) * 1000.0, delta=0.5)

    def test_colder_evap_more_water(self):
        warm = coil1d.simulate(30.0, 0.85, 12.0, 0.02)
        cold = coil1d.simulate(30.0, 0.85, 6.0, 0.02)
        self.assertGreater(cold["water_kg_s"], warm["water_kg_s"])
        self.assertGreater(cold["q_w"], warm["q_w"])

    def test_outlet_below_inlet(self):
        r = coil1d.simulate(30.0, 0.85, 8.0, 0.02)
        self.assertLess(r["t_out"], 30.0)
        self.assertLess(r["w_out"], psychro.humidity_ratio(30.0, 0.85))
        self.assertGreater(r["dp_pa"], 0.0)


class TestFan(unittest.TestCase):
    def test_operating_point_on_both_curves(self):
        q = fan.operating_point()
        self.assertGreater(q, 0.005)
        self.assertLess(q, fan.Q_MAX)
        self.assertAlmostEqual(fan.fan_pressure(q), fan.system_pressure(q), delta=0.5)

    def test_pressure_drop_increases_with_flow(self):
        self.assertLess(fan.system_pressure(0.010), fan.system_pressure(0.030))


class TestCompressor(unittest.TestCase):
    def test_capacity_trends(self):
        self.assertGreater(compressor.capacity(10, 40), compressor.capacity(5, 40))
        self.assertLess(compressor.capacity(6, 50), compressor.capacity(6, 40))

    def test_cop_trends_and_bounds(self):
        self.assertGreater(compressor.cop(10, 40), compressor.cop(5, 40))
        self.assertLess(compressor.cop(6, 55), compressor.cop(6, 40))
        self.assertGreater(compressor.cop(6, 42), 1.0)
        self.assertLess(compressor.cop(6, 42), compressor.cop(6, 30) + 1e-9)


class TestSystem(unittest.TestCase):
    def test_wetter_air_more_water(self):
        dry = system.run_point(30.0, 0.5)
        wet = system.run_point(30.0, 0.9)
        self.assertGreater(wet["water_lph"], dry["water_lph"])

    def test_envelope_runs(self):
        for t in range(20, 61, 4):
            r = system.run_point(float(t), 0.6)
            self.assertTrue(math.isfinite(r["kwh_per_l"]) or r["water_lph"] == 0)
            self.assertGreaterEqual(r["water_lph"], 0.0)
            self.assertTrue(r["status"])

    def test_over_temp_stops(self):
        r = system.run_point(61.0, 0.6)
        self.assertEqual(r["water_lph"], 0.0)
        self.assertIn("DỪNG", r["status"])

    def test_evap_below_air_and_flow_plausible(self):
        r = system.run_point(30.0, 0.85)
        self.assertLess(r["t_evap"], 30.0)
        self.assertGreater(r["airflow_ls"], 5.0)
        self.assertLess(r["airflow_ls"], 60.0)


class TestController(unittest.TestCase):
    def test_mass_balance(self):
        prod = [(1.0, 250.0)] * 24
        r = controller.simulate_day(prod, tank_start=3.0)
        self.assertAlmostEqual(
            r["produced"], r["delivered"] + r["overflow"] + r["tank_end"] - 3.0, places=6)

    def test_tank_bounds(self):
        r = controller.simulate_day([(3.0, 250.0)] * 24)
        self.assertGreaterEqual(r["tank_end"], 0.0)
        self.assertLessEqual(r["tank_end"], controller.TANK_L + 1e-9)

    def test_no_demand_stops_when_full(self):
        r = controller.simulate_day([(2.0, 250.0)] * 24, demand_scale=0.0)
        self.assertAlmostEqual(r["tank_end"], controller.TANK_L)
        # đầy bồn từ 3 L ở 2 L/h ~ 210 phút rồi dừng (không chạy cả ngày)
        self.assertLess(r["run_min"], 300)
        self.assertGreater(r["run_min"], 200)

    def test_shortage_when_no_production(self):
        r = controller.simulate_day([(0.0, 0.0)] * 24, tank_start=0.0)
        self.assertAlmostEqual(r["unmet"], controller.DEMAND_DAY_L, places=6)

    def test_demand_profile_totals(self):
        total = sum(controller.demand_lpm(m) for m in range(1440))
        self.assertAlmostEqual(total, controller.DEMAND_DAY_L, places=9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
