"""Exercise the existing UI calculation methods without opening desktop windows."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from FB284calculate_AI import FB284Calculator, GearCalcWindow
from gui_AI import PanelColumn


class Value:
    def __init__(self, value=""):
        self.value = str(value)

    def get(self):
        return self.value

    def set(self, value):
        self.value = str(value)


class CalculatorTests(unittest.TestCase):
    def setUp(self):
        self.errors = patch("FB284calculate_AI.messagebox.showerror").start()
        self.addCleanup(patch.stopall)

    def drive(self, **overrides):
        values = dict(
            ratio_n=8388608, ratio_d=10000, enc_res=8388608, rated_spd=3000,
            OverV=100, OverAcc=100, OverDec=100, Velocity=600,
            Epos_Acc_Max=100, Epos_Dec_Max=200, Jog_V_Pct=10,
            Jog_Acc=5, Jog_Dec=10, act_vel_code=1073741824,
            gear_n=10, gear_d=1, mech_type="linear", linear_lead=10,
        )
        values.update(overrides)
        obj = SimpleNamespace(**{k: Value(v) for k, v in values.items()})
        outputs = (
            "pos_cmd unit_convert pos_ref_unit vel_max motor_spd real_spd "
            "epos_acc_t epos_dec_t jog_acc_t jog_dec_t act_vel act_load_vel"
        )
        for name in outputs.split():
            setattr(obj, "res_" + name, Value("---"))
        obj.get_float = lambda var: FB284Calculator.get_float(obj, var)
        FB284Calculator.calc_drive(obj)
        return obj

    def test_linear_unit_conversion(self):
        obj = self.drive()
        self.assertEqual(obj.res_motor_spd.get(), "60.00")
        self.assertEqual(obj.res_real_spd.get(), "1.00")
        self.assertEqual(obj.res_pos_cmd.get(), "10000")
        self.assertEqual(obj.res_unit_convert.get(), "100000")
        self.errors.assert_not_called()

    def test_rotary_unit_conversion(self):
        obj = self.drive(mech_type="rotary")
        self.assertEqual(obj.res_real_spd.get(), "36.00")
        self.assertEqual(obj.res_pos_ref_unit.get(), "LU/360°")

    def test_speed_feedback_and_ramp_times(self):
        obj = self.drive()
        self.assertEqual(obj.res_act_vel.get(), "3000.00")
        self.assertEqual(obj.res_act_load_vel.get(), "50.00")
        self.assertEqual(obj.res_epos_acc_t.get(), "0.100")
        self.assertEqual(obj.res_epos_dec_t.get(), "0.050")
        self.assertEqual(obj.res_jog_acc_t.get(), "0.500")
        self.assertEqual(obj.res_jog_dec_t.get(), "1.000")
        self.assertEqual(obj.res_vel_max.get(), "30000")

    def test_invalid_mechanical_ratio_keeps_drive_results(self):
        obj = self.drive(gear_n="---")
        self.assertEqual(obj.res_real_spd.get(), "---")
        self.assertEqual(obj.res_act_load_vel.get(), "---")
        self.assertEqual(obj.res_motor_spd.get(), "60.00")

    def test_zero_electronic_denominator_reports_error(self):
        self.drive(ratio_d=0)
        self.errors.assert_called_once()

    def test_gear_ratio_is_reduced_exactly(self):
        obj = SimpleNamespace(
            enc_res=Value(8388608), cmd_pulse=Value(10000),
            gear_data=[{"n": Value(10), "d": Value(1)}],
            res_n=Value(), res_d=Value(), has_calculated=False,
        )
        GearCalcWindow.calculate(obj)
        self.assertTrue(obj.has_calculated)
        self.assertEqual(obj.res_n.get(), "1048576")
        self.assertEqual(obj.res_d.get(), "125")
        self.assertEqual(obj.calculated_mech_n, 10)


class StatusWordTests(unittest.TestCase):
    def test_supported_number_formats(self):
        for text in ("1025", "0x401", "16#0401", " 16# 0401 "):
            with self.subTest(text=text):
                self.assertEqual(PanelColumn.parse_value(None, text), 1025)

    def test_invalid_and_empty_values(self):
        self.assertEqual(PanelColumn.parse_value(None, ""), 0)
        for text in ("0xGG", "abc", "1.5"):
            with self.subTest(text=text):
                self.assertIsNone(PanelColumn.parse_value(None, text))

    def test_status_bits(self):
        values = []
        rows = [SimpleNamespace(shift=i, mask=1, set_state=lambda v: values.append(v))
                for i in range(16)]
        PanelColumn.update_bits(SimpleNamespace(rows=rows), 0x401)
        self.assertEqual([i for i, value in enumerate(values) if value], [0, 10])


if __name__ == "__main__":
    unittest.main()
